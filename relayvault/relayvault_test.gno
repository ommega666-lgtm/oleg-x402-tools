package relayvault

import (
	"chain"
	"strings"
	"testing"
)

const testPkgPath = "gno.land/r/g1sxkns7k6w27cf7czm6s6eujlyzzx3r4yqpddgj/relayvault"

func resetState() {
	endpoints = make(map[string]*Endpoint)
	endpointOrder = nil
	vaults = make(map[address]*AgentVault)
	vaultOrder = nil
	receipts = nil
	seenRequestIDs = make(map[string]bool)
	totalVolumeUgnot = 0
	totalReceipts = 0
	totalEscrowed = 0
}

func TestRegisterAndUpdateEndpoint(cur realm, t *testing.T) {
	resetState()
	provider := address("g1provider000000000000000000000000000001")
	testing.SetRealm(testing.NewUserRealm(provider))

	id := RegisterEndpoint(cross(cur), "price-feed", "Solana Price Feed", "Real-time token quote", 250)
	if id != string(provider)+"/price-feed" {
		t.Fatalf("unexpected endpoint id: %s", id)
	}
	if endpoints[id].PriceUgnot != 250 || !endpoints[id].Active {
		t.Fatalf("endpoint not stored properly")
	}

	RegisterEndpoint(cross(cur), "price-feed", "Solana Price Feed v2", "Updated quote", 500)
	if endpoints[id].PriceUgnot != 500 || len(endpointOrder) != 1 {
		t.Fatalf("update should overwrite without duplicating order")
	}
}

func TestInvalidSlugAndPriceRejected(cur realm, t *testing.T) {
	resetState()
	provider := address("g1provider000000000000000000000000000011")
	testing.SetRealm(testing.NewUserRealm(provider))

	if r := revive(func() {
		RegisterEndpoint(cross(cur), "BAD SLUG!", "Title", "Desc", 100)
	}); r == nil {
		t.Fatalf("expected invalid slug to panic")
	}
	if r := revive(func() {
		RegisterEndpoint(cross(cur), "valid-slug", "Title", "Desc", 0)
	}); r == nil {
		t.Fatalf("expected zero price to panic")
	}
}

func TestDepositAndConsumeByOperator(cur realm, t *testing.T) {
	resetState()
	provider := address("g1provider000000000000000000000000000002")
	payer := address("g1payer000000000000000000000000000000002")
	operator := address("g1operator000000000000000000000000000002")
	realmAddr := chain.PackageAddress(testPkgPath)

	testing.SetRealm(testing.NewUserRealm(provider))
	RegisterEndpoint(cross(cur), "verify-json", "JSON Schema Verifier", "Validates payloads", 1000)

	testing.SetRealm(testing.NewUserRealm(payer))
	testing.SetOriginSend(chain.NewCoins(chain.NewCoin(Denom, 5000)))
	testing.IssueCoins(realmAddr, chain.NewCoins(chain.NewCoin(Denom, 5000)))
	bal := Deposit(cross(cur), 2000, operator)
	if bal != 5000 {
		t.Fatalf("expected balance 5000, got %d", bal)
	}

	testing.SetRealm(testing.NewUserRealm(operator))
	seq := ConsumeReceipt(cross(cur), payer, provider, "verify-json", "req-2026-0001")
	if seq != 1 {
		t.Fatalf("expected seq 1, got %d", seq)
	}
	if GetVaultBalance(payer) != 4000 {
		t.Fatalf("expected remaining balance 4000, got %d", GetVaultBalance(payer))
	}
	if !HasReceipt("req-2026-0001") {
		t.Fatalf("expected receipt to be indexed")
	}
	if totalVolumeUgnot != 1000 || totalReceipts != 1 {
		t.Fatalf("unexpected totals: vol=%d count=%d", totalVolumeUgnot, totalReceipts)
	}
}

func TestReplayProtectionPanics(cur realm, t *testing.T) {
	resetState()
	provider := address("g1provider000000000000000000000000000003")
	payer := address("g1payer000000000000000000000000000000003")
	realmAddr := chain.PackageAddress(testPkgPath)

	testing.SetRealm(testing.NewUserRealm(provider))
	RegisterEndpoint(cross(cur), "ocr", "OCR API", "Extract text", 500)

	testing.SetRealm(testing.NewUserRealm(payer))
	testing.SetOriginSend(chain.NewCoins(chain.NewCoin(Denom, 3000)))
	testing.IssueCoins(realmAddr, chain.NewCoins(chain.NewCoin(Denom, 3000)))
	Deposit(cross(cur), 1000, "")

	ConsumeReceipt(cross(cur), payer, provider, "ocr", "req-unique-99")

	if r := revive(func() {
		ConsumeReceipt(cross(cur), payer, provider, "ocr", "req-unique-99")
	}); r == nil {
		t.Fatalf("expected duplicate requestID to panic")
	}
}

func TestCapAndUnauthorizedRejection(cur realm, t *testing.T) {
	resetState()
	provider := address("g1provider000000000000000000000000000004")
	payer := address("g1payer000000000000000000000000000000004")
	attacker := address("g1attacker000000000000000000000000000004")
	realmAddr := chain.PackageAddress(testPkgPath)

	testing.SetRealm(testing.NewUserRealm(provider))
	RegisterEndpoint(cross(cur), "expensive", "Expensive Inference", "Heavy model", 2500)
	RegisterEndpoint(cross(cur), "cheap", "Cheap Ping", "Ping", 100)

	testing.SetRealm(testing.NewUserRealm(payer))
	testing.SetOriginSend(chain.NewCoins(chain.NewCoin(Denom, 5000)))
	testing.IssueCoins(realmAddr, chain.NewCoins(chain.NewCoin(Denom, 5000)))
	Deposit(cross(cur), 1000, "")

	if r := revive(func() {
		ConsumeReceipt(cross(cur), payer, provider, "expensive", "req-cap-1")
	}); r == nil {
		t.Fatalf("expected cap overflow to panic")
	}

	testing.SetRealm(testing.NewUserRealm(attacker))
	if r := revive(func() {
		ConsumeReceipt(cross(cur), payer, provider, "cheap", "req-auth-1")
	}); r == nil {
		t.Fatalf("expected unauthorized caller to panic")
	}
}

func TestInsufficientBalanceRejected(cur realm, t *testing.T) {
	resetState()
	provider := address("g1provider000000000000000000000000000012")
	payer := address("g1payer00000000000000000000000000000012")
	realmAddr := chain.PackageAddress(testPkgPath)

	testing.SetRealm(testing.NewUserRealm(provider))
	RegisterEndpoint(cross(cur), "heavy", "Heavy", "Heavy", 900)

	testing.SetRealm(testing.NewUserRealm(payer))
	testing.SetOriginSend(chain.NewCoins(chain.NewCoin(Denom, 500)))
	testing.IssueCoins(realmAddr, chain.NewCoins(chain.NewCoin(Denom, 500)))
	Deposit(cross(cur), 1000, "")

	if r := revive(func() {
		ConsumeReceipt(cross(cur), payer, provider, "heavy", "req-insuff-1")
	}); r == nil {
		t.Fatalf("expected insufficient balance to panic")
	}
}

func TestPauseEndpointRejectsConsume(cur realm, t *testing.T) {
	resetState()
	provider := address("g1provider000000000000000000000000000013")
	payer := address("g1payer00000000000000000000000000000013")
	realmAddr := chain.PackageAddress(testPkgPath)

	testing.SetRealm(testing.NewUserRealm(provider))
	RegisterEndpoint(cross(cur), "toggle", "Toggle API", "Desc", 200)
	SetEndpointActive(cross(cur), "toggle", false)

	testing.SetRealm(testing.NewUserRealm(payer))
	testing.SetOriginSend(chain.NewCoins(chain.NewCoin(Denom, 1000)))
	testing.IssueCoins(realmAddr, chain.NewCoins(chain.NewCoin(Denom, 1000)))
	Deposit(cross(cur), 500, "")

	if r := revive(func() {
		ConsumeReceipt(cross(cur), payer, provider, "toggle", "req-inactive-1")
	}); r == nil {
		t.Fatalf("expected inactive endpoint to panic")
	}
}

func TestPauseAndWithdraw(cur realm, t *testing.T) {
	resetState()
	provider := address("g1provider000000000000000000000000000005")
	payer := address("g1payer000000000000000000000000000000005")
	realmAddr := chain.PackageAddress(testPkgPath)

	testing.SetRealm(testing.NewUserRealm(provider))
	RegisterEndpoint(cross(cur), "ping", "Ping", "Health", 100)

	testing.SetRealm(testing.NewUserRealm(payer))
	testing.SetOriginSend(chain.NewCoins(chain.NewCoin(Denom, 2000)))
	testing.IssueCoins(realmAddr, chain.NewCoins(chain.NewCoin(Denom, 2000)))
	Deposit(cross(cur), 500, "")
	ConfigureVault(cross(cur), 500, "", true)

	if r := revive(func() {
		ConsumeReceipt(cross(cur), payer, provider, "ping", "req-paused-1")
	}); r == nil {
		t.Fatalf("expected paused vault to reject consume")
	}

	rem := Withdraw(cross(cur), 1500)
	if rem != 500 || GetVaultBalance(payer) != 500 {
		t.Fatalf("expected 500 remaining after withdraw, got %d", rem)
	}
}

func TestTopUpExistingVault(cur realm, t *testing.T) {
	resetState()
	payer := address("g1payer00000000000000000000000000000014")
	realmAddr := chain.PackageAddress(testPkgPath)

	testing.SetRealm(testing.NewUserRealm(payer))
	testing.SetOriginSend(chain.NewCoins(chain.NewCoin(Denom, 1000)))
	testing.IssueCoins(realmAddr, chain.NewCoins(chain.NewCoin(Denom, 1000)))
	Deposit(cross(cur), 400, "")

	testing.SetOriginSend(chain.NewCoins(chain.NewCoin(Denom, 2500)))
	testing.IssueCoins(realmAddr, chain.NewCoins(chain.NewCoin(Denom, 2500)))
	bal := Deposit(cross(cur), 800, "")
	if bal != 3500 || vaults[payer].MaxPerCall != 800 {
		t.Fatalf("expected topup balance 3500 and cap 800, got %d / %d", bal, vaults[payer].MaxPerCall)
	}
}

func TestRenderViews(cur realm, t *testing.T) {
	resetState()
	provider := address("g1provider000000000000000000000000000006")
	payer := address("g1payer000000000000000000000000000000006")
	realmAddr := chain.PackageAddress(testPkgPath)

	testing.SetRealm(testing.NewUserRealm(provider))
	RegisterEndpoint(cross(cur), "audit", "Audit API", "Smart audit", 300)

	testing.SetRealm(testing.NewUserRealm(payer))
	testing.SetOriginSend(chain.NewCoins(chain.NewCoin(Denom, 1000)))
	testing.IssueCoins(realmAddr, chain.NewCoins(chain.NewCoin(Denom, 1000)))
	Deposit(cross(cur), 500, "")
	ConsumeReceipt(cross(cur), payer, provider, "audit", "req-render-1")

	home := Render("")
	if !strings.Contains(home, "RelayVault") || !strings.Contains(home, "Audit API") {
		t.Fatalf("home render missing expected content: %s", home)
	}
	rec := Render("receipts")
	if !strings.Contains(rec, "req-render-1") {
		t.Fatalf("receipts render missing settled request id")
	}
	vault := Render("vault/" + string(payer))
	if !strings.Contains(vault, "700 ugnot") {
		t.Fatalf("vault render missing updated balance: %s", vault)
	}
}
