#!/usr/bin/env bash
#
# Quick health check for the proxy chain.
# Tests connectivity through the chain by checking the exit IP.
#
# Usage: ./health-check.sh
#
# Prerequisites:
#   - Clash Verge or sing-box client running locally
#   - System proxy enabled (or use the SOCKS5 port directly)

set -euo pipefail

SOCKS_PORT="${SOCKS_PORT:-7891}"
CHECK_URL="https://ifconfig.me"

echo "=== Proxy Chain Health Check ==="
echo ""

# Test 1: Direct connection (no proxy)
echo "[1] Direct IP (no proxy):"
DIRECT_IP=$(curl -s --max-time 5 "$CHECK_URL" 2>/dev/null || echo "FAILED")
echo "    ${DIRECT_IP}"
echo ""

# Test 2: Through proxy chain
echo "[2] Proxied IP (via SOCKS5 localhost:${SOCKS_PORT}):"
PROXY_IP=$(curl -s --max-time 10 --socks5-hostname "127.0.0.1:${SOCKS_PORT}" "$CHECK_URL" 2>/dev/null || echo "FAILED")
echo "    ${PROXY_IP}"
echo ""

# Compare
if [ "$PROXY_IP" = "FAILED" ]; then
    echo "[FAIL] Proxy chain is not working."
    echo "  - Is your client (Clash Verge / sing-box) running?"
    echo "  - Is SOCKS port ${SOCKS_PORT} correct?"
    exit 1
elif [ "$DIRECT_IP" = "$PROXY_IP" ]; then
    echo "[WARN] Direct and proxied IPs are the same. Proxy may not be active."
    exit 1
else
    echo "[OK] Proxy chain is working. Exit IP: ${PROXY_IP}"
fi
