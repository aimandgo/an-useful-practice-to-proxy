#!/usr/bin/env bash
#
# Deploy a sing-box config to a remote server.
# Usage: ./deploy.sh <ssh-alias> <local-config-path>
#
# Example:
#   ./deploy.sh routing-hub ./configs/routing-hub/config.json
#   ./deploy.sh entry-node ./configs/entry-node/config.json

set -euo pipefail

if [ $# -lt 2 ]; then
    echo "Usage: $0 <ssh-alias> <local-config-path>"
    echo ""
    echo "Example:"
    echo "  $0 routing-hub ./configs/routing-hub/config.json"
    exit 1
fi

SSH_HOST="$1"
LOCAL_CONFIG="$2"
REMOTE_CONFIG="/etc/sing-box/config.json"

echo "==> Deploying to ${SSH_HOST}"

# Step 1: Backup current config on remote
echo "  [1/4] Backing up current config..."
ssh "$SSH_HOST" "sudo cp ${REMOTE_CONFIG} ${REMOTE_CONFIG}.bak 2>/dev/null || true"

# Step 2: Upload new config
echo "  [2/4] Uploading config..."
scp "$LOCAL_CONFIG" "${SSH_HOST}:/tmp/sing-box-config.json"
ssh "$SSH_HOST" "sudo mv /tmp/sing-box-config.json ${REMOTE_CONFIG}"

# Step 3: Validate
echo "  [3/4] Validating config..."
if ssh "$SSH_HOST" "sing-box check -c ${REMOTE_CONFIG}"; then
    echo "  Config validation passed."
else
    echo "  ERROR: Config validation failed! Rolling back..."
    ssh "$SSH_HOST" "sudo cp ${REMOTE_CONFIG}.bak ${REMOTE_CONFIG}"
    exit 1
fi

# Step 4: Restart sing-box
echo "  [4/4] Restarting sing-box..."
ssh "$SSH_HOST" "sudo systemctl restart sing-box"

echo "==> Done. sing-box restarted on ${SSH_HOST}"
echo ""
echo "To verify: ssh ${SSH_HOST} 'sudo journalctl -u sing-box --no-pager -n 10'"
