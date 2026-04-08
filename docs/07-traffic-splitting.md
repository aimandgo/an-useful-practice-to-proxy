# 07 - Traffic Splitting Rules

Traffic splitting is the key advantage of this architecture. All routing decisions happen on the routing hub — change it once, and every client benefits immediately.

## How It Works

```
Traffic arrives at routing hub
        |
        v
  Match domain rules?
   /     |     \      \
  yes   yes   yes     no
   |     |     |       |
  exit  exit  direct  auto-fallback
  -us   -hk           (urltest)
```

The routing hub evaluates rules top-to-bottom. First match wins. Unmatched traffic goes to `final` (the auto-fallback group).

## Rule Types

| Type | sing-box Field | Example | Matches |
|------|---------------|---------|---------|
| Domain suffix | `domain_suffix` | `google.com` | `google.com`, `www.google.com`, `mail.google.com` |
| Exact domain | `domain` | `specific.host.com` | Only `specific.host.com` |
| Keyword | `domain_keyword` | `openai` | Any domain containing "openai" |
| IP range | `ip_cidr` | `91.108.4.0/22` | IPs in that CIDR block |

**Important:** Do NOT use leading dots in `domain_suffix`. Use `google.com`, not `.google.com`.

## Adding a New Rule

### Step 1: Identify the Domains

Find what domains a service uses. Common methods:
- Check your Clash Verge connection log
- Use browser dev tools (Network tab)
- Search online for "[service name] domain list"

### Step 2: Choose the Exit

Decide which outbound to route it through:
- `exit-jp` / `exit-hk` / `exit-us` — specific region
- `direct` — routing hub's own IP (best for high-bandwidth)
- `auto-fallback` — let urltest pick the fastest

### Step 3: Add the Rule

Edit the routing hub config:

```bash
ssh your-hub
sudo nano /etc/sing-box/config.json
```

Add a new rule object in the `route.rules` array:

```json
{
  "domain_suffix": [
    "spotify.com",
    "scdn.co",
    "spotifycdn.com"
  ],
  "outbound": "exit-us"
}
```

### Step 4: Deploy

```bash
sing-box check -c /etc/sing-box/config.json
sudo systemctl restart sing-box
```

Or use the deploy script:

```bash
./scripts/deploy.sh routing-hub /etc/sing-box/config.json
```

## Common Routing Patterns

### AI Services → US Exit

```json
{
  "domain_suffix": [
    "openai.com", "chatgpt.com", "oaistatic.com", "oaiusercontent.com",
    "anthropic.com", "claude.ai",
    "huggingface.co",
    "cohere.ai"
  ],
  "domain_keyword": ["openai"],
  "outbound": "exit-us"
}
```

### Streaming → Region-Specific Exit

```json
{
  "domain_suffix": [
    "netflix.com", "netflix.net", "nflxvideo.net",
    "nflxso.net", "nflximg.net", "nflximg.com", "nflxext.com"
  ],
  "outbound": "exit-hk"
}
```

### High-Bandwidth → Direct

```json
{
  "domain_suffix": [
    "dropbox.com", "dropboxapi.com", "dropboxstatic.com",
    "dropboxusercontent.com"
  ],
  "outbound": "direct"
}
```

### Messaging → Proxy

```json
{
  "domain_suffix": ["telegram.org", "t.me", "telesco.pe"],
  "ip_cidr": [
    "91.108.4.0/22", "91.108.8.0/22", "91.108.12.0/22",
    "91.108.16.0/22", "91.108.56.0/22", "149.154.160.0/20"
  ],
  "outbound": "auto-fallback"
}
```

## Tips

- **Order matters:** Rules are evaluated top-to-bottom. Put specific rules before general ones.
- **Test incrementally:** Add one rule at a time and verify.
- **Check logs:** `sudo journalctl -u sing-box -f` shows which outbound each connection uses.
- **Keep it lean:** Only add rules for services that actually need specific routing. Everything else falls through to auto-fallback, which works fine for most traffic.

## Next Step

[08 - Maintenance](08-maintenance.md)
