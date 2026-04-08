# 01 - Prerequisites

## What You Need

### Servers (VPS)

You need at least **2 VPS instances**:

| Role | Location | Recommended Specs | Purpose |
|------|----------|-------------------|---------|
| Entry Node | Close to you (same country/region) | 1 CPU, 512MB RAM, 500GB+ bandwidth | Client-facing relay |
| Routing Hub | Neutral region (e.g., Japan, Singapore) | 1 CPU, 512MB RAM, 1TB+ bandwidth | Traffic router + optional direct exit |

**Optional: Exit Nodes**

Exit nodes are SOCKS5 proxies in different regions. Without them, all traffic exits through the routing hub's IP. With them, you can route traffic through specific countries.

Common providers for residential SOCKS5 exits include various proxy services — search for "residential SOCKS5 proxy" and pick one that fits your budget and region needs.

### Operating System

- Ubuntu 22.04 LTS or newer (recommended)
- Debian 12 or newer
- Any Linux with systemd

### Software

| Software | Version | Where |
|----------|---------|-------|
| sing-box | 1.11+ | Both servers |
| Clash Verge Rev | 2.x | Desktop client |
| sing-box SFI | Latest | Mobile client (optional) |

### Client Devices

- **Desktop:** macOS, Windows, or Linux with Clash Verge Rev
- **Mobile:** iOS with SFI (sing-box for iOS) or Android with sing-box

## Budget Estimate

| Component | Typical Cost |
|-----------|-------------|
| Entry VPS | $3-5/month |
| Routing Hub VPS | $3-5/month |
| Exit nodes (optional) | $2-10/month per region |
| **Total** | **$6-20/month** |

## Generating SS2022 Keys

You will need 2 separate SS2022 keys:
1. **Client-to-Entry key** — used between your client and the entry node
2. **Entry-to-Hub key** — used between the entry node and routing hub

Generate each key with:

```bash
sing-box generate rand 32 --base64
```

Save these keys somewhere safe. You will use them across multiple configs.

## Before You Start

1. Purchase your VPS instances and note down their public IPs
2. Generate 2 SS2022 keys
3. Have SSH access to both servers (preferably key-based)
4. (Optional) Purchase SOCKS5 exit nodes for the regions you want

## Next Step

[02 - Entry Node Setup](02-entry-node-setup.md)
