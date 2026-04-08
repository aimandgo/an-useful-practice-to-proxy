# 05 - Client: Clash Verge (Desktop)

[Clash Verge Rev](https://github.com/clash-verge-rev/clash-verge-rev) is a modern Clash GUI for macOS, Windows, and Linux.

## 1. Install

Download the latest release from the [Clash Verge Rev releases page](https://github.com/clash-verge-rev/clash-verge-rev/releases).

## 2. Import Config

Use the template from [configs/client/clash-verge.yaml](../configs/client/clash-verge.yaml).

### Option A: Import as local profile

1. Open Clash Verge
2. Go to Profiles
3. Click "New" → "Local"
4. Paste the config content
5. Save

### Option B: File import

1. Save the config file to your machine
2. In Clash Verge → Profiles → Import from file

## 3. Customize

Replace the placeholders in the config:

```yaml
proxies:
  - name: my-proxy
    type: ss
    server: <ENTRY_IP>        # Your entry node's public IP
    port: 20080               # Entry node's listening port
    cipher: 2022-blake3-aes-256-gcm
    password: <SS_PASSWORD_CLIENT_TO_ENTRY>   # The client-to-entry key
```

## 4. Understanding the Config

### DNS

```yaml
dns:
  enhanced-mode: fake-ip
  nameserver:      # Used for China domains
    - 119.29.29.29
    - 223.5.5.5
  fallback:        # Used for everything else
    - 8.8.8.8
    - 1.0.0.1
```

The fake-ip mode assigns virtual IPs to domains, avoiding DNS leaks and improving performance.

### Proxy Groups

The template includes common groups:

| Group | Purpose |
|-------|---------|
| Proxies | General proxy traffic |
| AI | OpenAI, Anthropic, etc. |
| Streaming | Netflix, YouTube, etc. |
| Google | Google services |
| Microsoft | Microsoft/Office services |
| Apple | Apple services |
| Telegram | Telegram messaging |
| Final | Catch-all for unmatched traffic |

Each group is a `select` type — you can switch between `my-proxy` and `DIRECT` per group.

### Rules

Rules are evaluated top-to-bottom. The first match wins:

```yaml
rules:
  - DOMAIN-SUFFIX,openai.com,AI       # OpenAI → AI group
  - GEOIP,CN,DIRECT                   # China IPs → direct
  - MATCH,Final                        # Everything else → Final group
```

**Rule types:**
- `DOMAIN-SUFFIX` — domain and all subdomains
- `DOMAIN` — exact match
- `DOMAIN-KEYWORD` — keyword anywhere in domain
- `IP-CIDR` — IP range
- `GEOIP` — country by IP geolocation
- `MATCH` — catch-all (must be last)

## 5. Expanding Rules

The template includes a starter set of ~50 rules. For comprehensive coverage, you can import rule sets from the community:

- [Loyalsoldier/clash-rules](https://github.com/loyalsoldier/clash-rules) — maintained China/proxy rule sets
- Or gradually add rules as you discover services that need routing

## 6. Verify

1. Enable the profile in Clash Verge
2. Turn on "System Proxy" or "TUN Mode"
3. Visit `ifconfig.me` in your browser — it should show your exit node's IP, not your real IP
4. Check the Connections tab in Clash Verge to see traffic routing in real time

## Next Step

[06 - Client: sing-box Mobile](06-client-singbox-mobile.md)
