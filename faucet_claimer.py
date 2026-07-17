import requests
import subprocess
import json
import time

# ============================================================
# CONFIG — baca dari address.txt
# ============================================================
def load_addresses(filepath="address.txt"):
    addrs = {}
    with open(filepath, "r") as f:
        for line in f:
            line = line.strip()
            if not line or "=" not in line:
                continue
            key, val = line.split("=", 1)
            addrs[key.strip()] = val.strip()
    return addrs

WALLETS_RAW = load_addresses()
WALLETS = {
    "solana":  WALLETS_RAW.get("solana", ""),
    "sui":     WALLETS_RAW.get("sui", ""),
    "eth_arb": WALLETS_RAW.get("evm", ""),
}

# Alchemy API key — daftar gratis di dashboard.alchemy.com
ALCHEMY_API_KEY = "API_KEY_LO"

DELAY = 2  # detik antar request


# ============================================================
# 1. SOLANA DEVNET — via RPC (tanpa CLI)
# ============================================================
def claim_solana_rpc(wallet):
    print("\n[SOLANA] Claiming via RPC...")
    url = "https://api.devnet.solana.com"
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "requestAirdrop",
        "params": [wallet, 2_000_000_000]  # 2 SOL dalam lamports
    }
    try:
        r = requests.post(url, json=payload, timeout=15)
        data = r.json()
        if "result" in data:
            print(f"[SOLANA] ✅ TX: {data['result']}")
        else:
            print(f"[SOLANA] ❌ Error: {data.get('error', data)}")
    except Exception as e:
        print(f"[SOLANA] ❌ Exception: {e}")


# ============================================================
# 2. SOLANA DEVNET — via CLI (backup, butuh solana-cli)
# ============================================================
def claim_solana_cli(wallet):
    print("\n[SOLANA CLI] Claiming via solana airdrop...")
    try:
        result = subprocess.run(
            ["solana", "airdrop", "2", wallet, "--url", "devnet"],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode == 0:
            print(f"[SOLANA CLI] ✅ {result.stdout.strip()}")
        else:
            print(f"[SOLANA CLI] ❌ {result.stderr.strip()}")
    except FileNotFoundError:
        print("[SOLANA CLI] ❌ solana-cli tidak terinstall, skip")
    except Exception as e:
        print(f"[SOLANA CLI] ❌ Exception: {e}")


# ============================================================
# 3. SUI TESTNET — via REST API
# ============================================================
def claim_sui(wallet):
    print("\n[SUI] Claiming via faucet API...")
    url = "https://faucet.testnet.sui.io/v1/gas"
    payload = {"FixedAmountRequest": {"recipient": wallet}}
    headers = {"Content-Type": "application/json"}
    try:
        r = requests.post(url, json=payload, headers=headers, timeout=15)
        if r.status_code == 200 or r.status_code == 202:
            print(f"[SUI] ✅ Response: {r.text[:200]}")
        else:
            print(f"[SUI] ❌ Status {r.status_code}: {r.text[:200]}")
    except Exception as e:
        print(f"[SUI] ❌ Exception: {e}")


# ============================================================
# 4. ETH SEPOLIA — via Alchemy
# ============================================================
def claim_eth_sepolia(wallet):
    print("\n[ETH SEPOLIA] Claiming via Alchemy...")
    url = f"https://eth-sepolia.g.alchemy.com/v2/{ALCHEMY_API_KEY}"
    # Alchemy faucet endpoint berbeda — ini via dashboard API
    faucet_url = "https://api.alchemy.com/v2/eth-sepolia/faucet"
    headers = {
        "Authorization": f"Bearer {ALCHEMY_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {"address": wallet}
    try:
        r = requests.post(faucet_url, json=payload, headers=headers, timeout=15)
        if r.status_code == 200:
            print(f"[ETH SEPOLIA] ✅ {r.json()}")
        else:
            print(f"[ETH SEPOLIA] ❌ Status {r.status_code}: {r.text[:300]}")
            print("  → Kalau gagal, coba claim manual di: https://sepoliafaucet.com")
    except Exception as e:
        print(f"[ETH SEPOLIA] ❌ Exception: {e}")


# ============================================================
# 5. ARB SEPOLIA — via Triangle Platform (no auth)
# ============================================================
def claim_arb_sepolia(wallet):
    print("\n[ARB SEPOLIA] Claiming via Triangle Platform...")
    url = "https://faucet.triangleplatform.com/arbitrum/sepolia"
    headers = {
        "Content-Type": "application/json",
        "Origin": "https://faucet.triangleplatform.com",
        "Referer": "https://faucet.triangleplatform.com/arbitrum/sepolia"
    }
    payload = {"address": wallet}
    try:
        r = requests.post(url, json=payload, headers=headers, timeout=15)
        if r.status_code == 200:
            print(f"[ARB SEPOLIA] ✅ {r.text[:200]}")
        else:
            print(f"[ARB SEPOLIA] ❌ Status {r.status_code}: {r.text[:200]}")
    except Exception as e:
        print(f"[ARB SEPOLIA] ❌ Exception: {e}")


# ============================================================
# 6. ARB SEPOLIA — via Chainlink (butuh wallet sign, semi-manual)
# ============================================================
def info_arb_chainlink():
    print("\n[ARB CHAINLINK] ⚠️  Chainlink faucet butuh wallet connect di browser.")
    print("  → Manual: https://faucets.chain.link/arbitrum-sepolia")


# ============================================================
# MAIN
# ============================================================
def main():
    print("=" * 50)
    print("  MULTI-CHAIN TESTNET FAUCET CLAIMER")
    print("=" * 50)

    # Solana
    claim_solana_rpc(WALLETS["solana"])
    time.sleep(DELAY)
    claim_solana_cli(WALLETS["solana"])  # backup
    time.sleep(DELAY)

    # Sui
    claim_sui(WALLETS["sui"])
    time.sleep(DELAY)

    # ETH Sepolia
    claim_eth_sepolia(WALLETS["eth_arb"])
    time.sleep(DELAY)

    # ARB Sepolia
    claim_arb_sepolia(WALLETS["eth_arb"])
    time.sleep(DELAY)

    # ARB Chainlink info
    info_arb_chainlink()

    print("\n" + "=" * 50)
    print("  DONE")
    print("=" * 50)


if __name__ == "__main__":
    main()
