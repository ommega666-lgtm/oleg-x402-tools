// Package relayvault implements on-chain HTTP 402 (x402) API metering,
// least-privilege agent credit vaults, replay-protected usage receipts,
// and an interactive gnoweb dashboard on Gno.land.
package relayvault

import (
	"chain"
	"chain/banker"
	"chain/runtime"
	"strconv"
	"strings"
)

const Denom = "ugnot"

// Endpoint represents a registered pay-per-request API route.
type Endpoint struct {
	ID          string
	Provider    address
	Slug        string
	Title       string
	Description string
	PriceUgnot  int64
	Active      bool
	Calls       int64
	EarnedUgnot int64
	CreatedAt   int64
}

// AgentVault holds prepaid ugnot credits for an agent with a per-call cap
// and optional delegated operator address.
type AgentVault struct {
	Owner      address
	Operator   address
	Balance    int64
	MaxPerCall int64
	TotalSpent int64
	CallCount  int64
	Paused     bool
}

// Receipt is an immutable on-chain proof of an API call settlement.
type Receipt struct {
	Seq         int64
	RequestID   string
	EndpointID  string
	Provider    address
	Payer       address
	Operator    address
	AmountUgnot int64
	Height      int64
}

var (
	endpoints      map[string]*Endpoint
	endpointOrder  []string
	vaults         map[address]*AgentVault
	vaultOrder     []address
	receipts       []*Receipt
	seenRequestIDs map[string]bool

	totalVolumeUgnot int64
	totalReceipts    int64
	totalEscrowed    int64
)

func init() {
	endpoints = make(map[string]*Endpoint)
	vaults = make(map[address]*AgentVault)
	seenRequestIDs = make(map[string]bool)
}

func endpointKey(provider address, slug string) string {
	return string(provider) + "/" + slug
}

func validateSlug(slug string) {
	if len(slug) < 2 || len(slug) > 48 {
		panic("slug length must be between 2 and 48 characters")
	}
	for i := 0; i < len(slug); i++ {
		c := slug[i]
		ok := (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '-' || c == '_'
		if !ok {
			panic("slug may only contain lowercase letters, digits, '-' or '_'")
		}
	}
}

// RegisterEndpoint registers or updates a metered API endpoint owned by the caller.
func RegisterEndpoint(cur realm, slug, title, description string, priceUgnot int64) string {
	validateSlug(slug)
	title = strings.TrimSpace(title)
	if title == "" || len(title) > 80 {
		panic("title must be 1..80 characters")
	}
	if priceUgnot <= 0 {
		panic("priceUgnot must be > 0")
	}

	caller := cur.Previous().Address()
	id := endpointKey(caller, slug)

	if ep, exists := endpoints[id]; exists {
		ep.Title = title
		ep.Description = strings.TrimSpace(description)
		ep.PriceUgnot = priceUgnot
		ep.Active = true
	} else {
		endpoints[id] = &Endpoint{
			ID:          id,
			Provider:    caller,
			Slug:        slug,
			Title:       title,
			Description: strings.TrimSpace(description),
			PriceUgnot:  priceUgnot,
			Active:      true,
			CreatedAt:   runtime.ChainHeight(),
		}
		endpointOrder = append(endpointOrder, id)
	}

	chain.Emit(
		"EndpointRegistered",
		"id", id,
		"provider", string(caller),
		"price_ugnot", strconv.FormatInt(priceUgnot, 10),
	)
	return id
}

// SetEndpointActive toggles whether an endpoint accepts new metered calls.
func SetEndpointActive(cur realm, slug string, active bool) {
	caller := cur.Previous().Address()
	id := endpointKey(caller, slug)
	ep, exists := endpoints[id]
	if !exists {
		panic("endpoint not found")
	}
	if ep.Provider != caller {
		panic("only endpoint provider can toggle active state")
	}
	ep.Active = active
}

// Deposit funds the caller's AgentVault with attached ugnot coins and sets
// optional per-call spending cap and delegated operator.
func Deposit(cur realm, maxPerCall int64, operator address) int64 {
	caller := cur.Previous().Address()
	ro := banker.NewReadonlyBanker()
	realmBal := ro.GetCoin(cur.Address(), Denom)
	amt := realmBal - totalEscrowed
	if amt <= 0 {
		panic("must send positive ugnot to deposit")
	}
	totalEscrowed += amt

	v, exists := vaults[caller]
	if !exists {
		if maxPerCall <= 0 {
			maxPerCall = amt
		}
		v = &AgentVault{
			Owner:      caller,
			Operator:   operator,
			Balance:    amt,
			MaxPerCall: maxPerCall,
		}
		vaults[caller] = v
		vaultOrder = append(vaultOrder, caller)
	} else {
		v.Balance += amt
		if maxPerCall > 0 {
			v.MaxPerCall = maxPerCall
		}
		if operator != "" {
			v.Operator = operator
		}
	}

	chain.Emit(
		"VaultDeposited",
		"owner", string(caller),
		"amount_ugnot", strconv.FormatInt(amt, 10),
		"balance_ugnot", strconv.FormatInt(v.Balance, 10),
	)
	return v.Balance
}

// ConfigureVault updates spending cap, delegated operator, or pause flag.
func ConfigureVault(cur realm, maxPerCall int64, operator address, paused bool) {
	caller := cur.Previous().Address()
	v, exists := vaults[caller]
	if !exists {
		panic("vault not found")
	}
	if maxPerCall <= 0 {
		panic("maxPerCall must be > 0")
	}
	v.MaxPerCall = maxPerCall
	v.Operator = operator
	v.Paused = paused
}

// Withdraw returns up to amountUgnot from the caller's vault back to the owner.
func Withdraw(cur realm, amountUgnot int64) int64 {
	caller := cur.Previous().Address()
	v, exists := vaults[caller]
	if !exists {
		panic("vault not found")
	}
	if amountUgnot <= 0 || amountUgnot > v.Balance {
		panic("invalid withdraw amount")
	}

	v.Balance -= amountUgnot
	totalEscrowed -= amountUgnot
	b := banker.NewBanker(banker.BankerTypeRealmSend, cur)
	b.SendCoins(cur.Address(), caller, chain.NewCoins(chain.NewCoin(Denom, amountUgnot)))

	chain.Emit(
		"VaultWithdrawn",
		"owner", string(caller),
		"amount_ugnot", strconv.FormatInt(amountUgnot, 10),
		"balance_ugnot", strconv.FormatInt(v.Balance, 10),
	)
	return v.Balance
}

// ConsumeReceipt atomically settles one metered HTTP 402 request from payer's
// vault to the endpoint provider, enforcing cap, authorization, and replay protection.
func ConsumeReceipt(cur realm, payer address, provider address, slug, requestID string) int64 {
	requestID = strings.TrimSpace(requestID)
	if len(requestID) < 4 || len(requestID) > 96 {
		panic("requestID must be 4..96 characters")
	}
	if seenRequestIDs[requestID] {
		panic("duplicate requestID: replay rejected")
	}

	id := endpointKey(provider, slug)
	ep, exists := endpoints[id]
	if !exists {
		panic("endpoint not found")
	}
	if !ep.Active {
		panic("endpoint is inactive")
	}

	v, vExists := vaults[payer]
	if !vExists {
		panic("payer vault not found")
	}
	if v.Paused {
		panic("payer vault is paused")
	}

	caller := cur.Previous().Address()
	if caller != v.Owner && (v.Operator == "" || caller != v.Operator) {
		panic("caller not authorized for payer vault")
	}
	if ep.PriceUgnot > v.MaxPerCall {
		panic("endpoint price exceeds vault maxPerCall cap")
	}
	if ep.PriceUgnot > v.Balance {
		panic("insufficient vault balance")
	}

	// Effects before interaction
	seenRequestIDs[requestID] = true
	v.Balance -= ep.PriceUgnot
	totalEscrowed -= ep.PriceUgnot
	v.TotalSpent += ep.PriceUgnot
	v.CallCount++

	ep.Calls++
	ep.EarnedUgnot += ep.PriceUgnot

	totalReceipts++
	totalVolumeUgnot += ep.PriceUgnot

	rec := &Receipt{
		Seq:         totalReceipts,
		RequestID:   requestID,
		EndpointID:  id,
		Provider:    provider,
		Payer:       payer,
		Operator:    caller,
		AmountUgnot: ep.PriceUgnot,
		Height:      runtime.ChainHeight(),
	}
	receipts = append(receipts, rec)

	// Settle ugnot directly to the API provider
	b := banker.NewBanker(banker.BankerTypeRealmSend, cur)
	b.SendCoins(cur.Address(), provider, chain.NewCoins(chain.NewCoin(Denom, ep.PriceUgnot)))

	chain.Emit(
		"ReceiptSettled",
		"seq", strconv.FormatInt(rec.Seq, 10),
		"request_id", requestID,
		"endpoint", id,
		"payer", string(payer),
		"provider", string(provider),
		"amount_ugnot", strconv.FormatInt(ep.PriceUgnot, 10),
	)
	return rec.Seq
}

// GetVaultBalance returns the remaining ugnot balance for owner, or 0 if none.
func GetVaultBalance(owner address) int64 {
	if v, ok := vaults[owner]; ok {
		return v.Balance
	}
	return 0
}

// HasReceipt returns true if requestID was already settled on-chain.
func HasReceipt(requestID string) bool {
	return seenRequestIDs[requestID]
}

// Render provides the gnoweb Markdown UI for RelayVault.
func Render(path string) string {
	path = strings.Trim(path, "/")

	if path == "receipts" {
		return renderReceipts()
	}
	if strings.HasPrefix(path, "vault/") {
		return renderVault(address(strings.TrimPrefix(path, "vault/")))
	}

	var sb strings.Builder
	sb.WriteString("# RelayVault — On-Chain HTTP 402 Metering for AI Agents\n\n")
	sb.WriteString("Scoped `ugnot` credit vaults, per-call spending caps, delegated operators, and replay-protected usage receipts on **Gno.land**.\n\n")

	sb.WriteString("## Network Telemetry\n\n")
	sb.WriteString("| Metric | Value |\n|---|---|\n")
	sb.WriteString("| Registered Endpoints | " + strconv.Itoa(len(endpointOrder)) + " |\n")
	sb.WriteString("| Active Agent Vaults | " + strconv.Itoa(len(vaultOrder)) + " |\n")
	sb.WriteString("| Settled Receipts | " + strconv.FormatInt(totalReceipts, 10) + " |\n")
	sb.WriteString("| Total Settled Volume | " + strconv.FormatInt(totalVolumeUgnot, 10) + " ugnot |\n\n")

	sb.WriteString("## Metered API Directory\n\n")
	if len(endpointOrder) == 0 {
		sb.WriteString("_No endpoints registered yet. Call `RegisterEndpoint(slug, title, description, priceUgnot)` to publish one._\n\n")
	} else {
		sb.WriteString("| Endpoint | Title | Price (ugnot) | Calls | Earned (ugnot) | Status |\n|---|---|---|---|---|---|\n")
		for _, id := range endpointOrder {
			ep := endpoints[id]
			st := "Active"
			if !ep.Active {
				st = "Paused"
			}
			sb.WriteString("| `" + ep.Slug + "` | " + ep.Title + " | " +
				strconv.FormatInt(ep.PriceUgnot, 10) + " | " +
				strconv.FormatInt(ep.Calls, 10) + " | " +
				strconv.FormatInt(ep.EarnedUgnot, 10) + " | " + st + " |\n")
		}
		sb.WriteString("\n")
	}

	sb.WriteString("## Navigation\n\n")
	sb.WriteString("- [View Settled Receipts Ledger](:receipts)\n")
	for _, owner := range vaultOrder {
		sb.WriteString("- [Vault `" + string(owner) + "`](:vault/" + string(owner) + ")\n")
	}
	return sb.String()
}

func renderReceipts() string {
	var sb strings.Builder
	sb.WriteString("# RelayVault — Settled Receipts Ledger\n\n")
	sb.WriteString("[← Back to Dashboard](:)\n\n")
	if len(receipts) == 0 {
		sb.WriteString("_No receipts settled yet._\n")
		return sb.String()
	}
	sb.WriteString("| # | Request ID | Endpoint | Payer | Amount (ugnot) | Height |\n|---|---|---|---|---|---|\n")
	for i := len(receipts) - 1; i >= 0; i-- {
		r := receipts[i]
		sb.WriteString("| " + strconv.FormatInt(r.Seq, 10) +
			" | `" + r.RequestID + "` | `" + r.EndpointID + "` | `" + string(r.Payer) +
			"` | " + strconv.FormatInt(r.AmountUgnot, 10) +
			" | " + strconv.FormatInt(r.Height, 10) + " |\n")
	}
	return sb.String()
}

func renderVault(owner address) string {
	var sb strings.Builder
	sb.WriteString("# RelayVault — Agent Vault\n\n")
	sb.WriteString("[← Back to Dashboard](:)\n\n")
	v, ok := vaults[owner]
	if !ok {
		sb.WriteString("No vault found for `" + string(owner) + "`.\n")
		return sb.String()
	}
	status := "Active"
	if v.Paused {
		status = "Paused"
	}
	sb.WriteString("- **Owner**: `" + string(v.Owner) + "`\n")
	sb.WriteString("- **Operator**: `" + string(v.Operator) + "`\n")
	sb.WriteString("- **Balance**: " + strconv.FormatInt(v.Balance, 10) + " ugnot\n")
	sb.WriteString("- **Max Per Call**: " + strconv.FormatInt(v.MaxPerCall, 10) + " ugnot\n")
	sb.WriteString("- **Total Spent**: " + strconv.FormatInt(v.TotalSpent, 10) + " ugnot (" + strconv.FormatInt(v.CallCount, 10) + " calls)\n")
	sb.WriteString("- **Status**: " + status + "\n")
	return sb.String()
}
