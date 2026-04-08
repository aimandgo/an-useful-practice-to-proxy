# 02 - Entry Node Setup

The entry node is a simple relay: it accepts encrypted traffic from your client and forwards it to the routing hub. It never decrypts or inspects the traffic content.

## 1. SSH Hardening

```bash
# Connect to your entry node
ssh root@<ENTRY_IP>

# Create a non-root user
adduser proxyuser
usermod -aG sudo proxyuser

# Set up SSH key authentication
mkdir -p /home/proxyuser/.ssh
# Copy your public key
echo "<YOUR_SSH_PUBLIC_KEY>" >> /home/proxyuser/.ssh/authorized_keys
chmod 700 /home/proxyuser/.ssh
chmod 600 /home/proxyuser/.ssh/authorized_keys
chown -R proxyuser:proxyuser /home/proxyuser/.ssh

# Disable password login
sudo sed -i 's/#PasswordAuthentication yes/PasswordAuthentication no/' /etc/ssh/sshd_config
sudo sed -i 's/PasswordAuthentication yes/PasswordAuthentication no/' /etc/ssh/sshd_config
sudo systemctl restart sshd
```

## 2. Firewall (UFW)

```bash
sudo apt update && sudo apt install -y ufw

# Default: deny all incoming, allow all outgoing
sudo ufw default deny incoming
sudo ufw default allow outgoing

# Allow SSH
sudo ufw allow 22/tcp

# Allow client entry port (must match your sing-box config)
sudo ufw allow 20080/tcp

# Enable
sudo ufw enable
sudo ufw status
```

You should see:
```
22/tcp    ALLOW   Anywhere
20080/tcp ALLOW   Anywhere
```

## 3. Install sing-box

**Option A: From official repository** (recommended)

```bash
sudo curl -fsSL https://sing-box.app/gpg.key -o /etc/apt/keyrings/sagernet.asc
echo "deb [signed-by=/etc/apt/keyrings/sagernet.asc] https://deb.sagernet.org/ * *" | \
  sudo tee /etc/apt/sources.list.d/sagernet.list
sudo apt update
sudo apt install -y sing-box
```

**Option B: Manual binary** (if the repo is unreachable)

```bash
# Check latest version at https://github.com/SagerNet/sing-box/releases
VERSION="1.11.0"
wget "https://github.com/SagerNet/sing-box/releases/download/v${VERSION}/sing-box-${VERSION}-linux-amd64.tar.gz"
tar xzf sing-box-${VERSION}-linux-amd64.tar.gz
sudo cp sing-box-${VERSION}-linux-amd64/sing-box /usr/local/bin/
sudo chmod +x /usr/local/bin/sing-box
```

If using manual install, create a systemd service:

```bash
sudo tee /etc/systemd/system/sing-box.service > /dev/null <<'EOF'
[Unit]
Description=sing-box service
After=network.target

[Service]
Type=simple
ExecStart=/usr/local/bin/sing-box run -c /etc/sing-box/config.json
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
```

## 4. Configure sing-box

```bash
sudo mkdir -p /etc/sing-box
sudo nano /etc/sing-box/config.json
```

Use the template from [configs/entry-node/config.json](../configs/entry-node/config.json):

```json
{
  "log": {
    "level": "info",
    "timestamp": true
  },
  "inbounds": [
    {
      "type": "shadowsocks",
      "tag": "ss-in",
      "listen": "::",
      "listen_port": 20080,
      "method": "2022-blake3-aes-256-gcm",
      "password": "<SS_PASSWORD_CLIENT_TO_ENTRY>"
    }
  ],
  "outbounds": [
    {
      "type": "shadowsocks",
      "tag": "routing-hub",
      "server": "<HUB_IP>",
      "server_port": 21080,
      "method": "2022-blake3-aes-256-gcm",
      "password": "<SS_PASSWORD_ENTRY_TO_HUB>"
    }
  ]
}
```

Replace:
- `<SS_PASSWORD_CLIENT_TO_ENTRY>` — the key clients will use to connect
- `<HUB_IP>` — your routing hub's public IP
- `<SS_PASSWORD_ENTRY_TO_HUB>` — the key for the entry-to-hub link

## 5. Validate and Start

```bash
# Validate config
sing-box check -c /etc/sing-box/config.json

# Start the service
sudo systemctl enable sing-box
sudo systemctl start sing-box

# Check status
sudo systemctl status sing-box

# View logs
sudo journalctl -u sing-box -f
```

## 6. Verify

At this point, the entry node is running but the routing hub isn't set up yet. You should see sing-box listening:

```bash
ss -tlnp | grep 20080
```

## Next Step

[03 - Routing Hub Setup](03-routing-hub-setup.md)
