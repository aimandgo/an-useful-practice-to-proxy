# 03 - Routing Hub Setup

The routing hub is the brain of the chain. It receives traffic from the entry node and decides which exit to use based on domain rules.

## 1. Base Setup

Follow the same SSH hardening and UFW steps from [02-entry-node-setup.md](02-entry-node-setup.md), but with this firewall rule instead:

```bash
sudo ufw allow 22/tcp
sudo ufw allow 21080/tcp    # incoming from entry node
sudo ufw enable
```

## 2. Install sing-box

Same as the entry node — see [Step 3 in 02-entry-node-setup.md](02-entry-node-setup.md#3-install-sing-box).

## 3. Configure sing-box

```bash
sudo mkdir -p /etc/sing-box
sudo nano /etc/sing-box/config.json
```

Use the template from [configs/routing-hub/config.json](../configs/routing-hub/config.json). Here's the structure explained:

### Inbound

Accepts SS2022 traffic from the entry node:

```json
{
  "type": "shadowsocks",
  "tag": "ss-in",
  "listen": "::",
  "listen_port": 21080,
  "method": "2022-blake3-aes-256-gcm",
  "password": "<SS_PASSWORD_ENTRY_TO_HUB>"
}
```

The password must match the outbound password on the entry node.

### Outbounds

Define your exit nodes and fallback behavior:

```json
"outbounds": [
  {
    "type": "socks",
    "tag": "exit-jp",
    "server": "<EXIT_JP_IP>",
    "server_port": 7778,
    "username": "<EXIT_JP_USER>",
    "password": "<EXIT_JP_PASS>",
    "version": "5"
  },
  {
    "type": "urltest",
    "tag": "auto-fallback",
    "outbounds": ["exit-jp", "exit-hk", "exit-us"],
    "url": "https://www.gstatic.com/generate_204",
    "interval": "15m"
  },
  {
    "type": "direct",
    "tag": "direct"
  }
]
```

- **SOCKS5 exits** — one per region, each pointing to a residential proxy or another VPS
- **urltest** — automatically picks the fastest exit; health checks every 15 minutes
- **direct** — uses the routing hub's own IP (good for high-bandwidth, non-sensitive traffic)

### Route Rules

Domain-based traffic splitting:

```json
"route": {
  "rules": [
    {
      "domain_suffix": ["dropbox.com", "dropboxapi.com"],
      "outbound": "direct"
    },
    {
      "domain_suffix": ["openai.com", "chatgpt.com", "anthropic.com"],
      "outbound": "exit-us"
    },
    {
      "domain_suffix": ["netflix.com", "nflxvideo.net"],
      "outbound": "exit-hk"
    }
  ],
  "final": "auto-fallback"
}
```

**Rule types you can use:**
- `domain_suffix` — matches domain and all subdomains (e.g., `google.com` matches `www.google.com`)
- `domain` — exact domain match
- `domain_keyword` — matches if the keyword appears anywhere in the domain
- `ip_cidr` — matches destination IP ranges

**Important:** In sing-box `domain_suffix` rules, do NOT include a leading dot. Use `google.com`, not `.google.com`.

Unmatched traffic goes to `final` — in this case, the auto-fallback group.

## 4. Minimal Setup (No Exit Nodes)

If you don't have exit nodes yet, you can start with just `direct`:

```json
{
  "log": { "level": "info", "timestamp": true },
  "inbounds": [
    {
      "type": "shadowsocks",
      "tag": "ss-in",
      "listen": "::",
      "listen_port": 21080,
      "method": "2022-blake3-aes-256-gcm",
      "password": "<SS_PASSWORD_ENTRY_TO_HUB>"
    }
  ],
  "outbounds": [
    { "type": "direct", "tag": "direct" }
  ]
}
```

This routes everything through the routing hub's own IP. You can add exit nodes later without changing anything on the entry node or clients.

## 5. Validate and Start

```bash
sing-box check -c /etc/sing-box/config.json
sudo systemctl enable sing-box
sudo systemctl start sing-box
sudo journalctl -u sing-box -f
```

## 6. Verify the Chain

From your local machine (with the client configured):

```bash
# Check your exit IP
curl ifconfig.me

# Should show the routing hub's IP (if using direct)
# or an exit node's IP (if exits are configured)
```

## Next Step

[04 - Exit Nodes](04-exit-nodes.md)
