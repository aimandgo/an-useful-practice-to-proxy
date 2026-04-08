# leon-practice-to-proxy-chain

A practical guide to building a multi-hop proxy chain with server-side traffic splitting using [sing-box](https://sing-box.sagernet.org/) and Shadowsocks 2022.

## Architecture

```
Client (Clash Verge / sing-box mobile)
  |
  |  Shadowsocks 2022 (encrypted)
  v
+------------------+
| Entry Node       |  Region A (e.g., cloud VPS close to you)
| sing-box relay   |  Accepts client connections, forwards upstream
+--------+---------+
         |  Shadowsocks 2022 (encrypted)
         v
+------------------+
| Routing Hub      |  Region B (e.g., Japan, neutral location)
| sing-box router  |  Domain-based traffic splitting
|                  |  urltest auto-failover across exits
+--+----+----+--+--+
   |    |    |  |
   v    v    v  v
  Exit Exit Exit Direct
  (JP) (HK) (US) (hub native egress)
```

## Why Multi-Hop?

Most self-hosted proxy guides cover single-hop setups. This architecture adds:

- **Relay isolation** — your entry node never touches the open internet; it only talks to your routing hub
- **Server-side traffic splitting** — route Netflix through Hong Kong, OpenAI through the US, high-bandwidth downloads direct — configured once on the server, not per client
- **Multi-exit failover** — urltest health checks automatically pick the fastest exit node
- **Dual client support** — one server config serves both desktop (Clash Verge) and mobile (sing-box) clients

## What You Need

| Component | Minimum | Purpose |
|-----------|---------|---------|
| Entry VPS | 1 | Relay near you (e.g., same country) |
| Routing Hub VPS | 1 | Traffic router in a neutral region |
| Exit nodes | 0+ | SOCKS5 proxies for regional routing (optional — hub can be the exit) |
| Client | 1 | Clash Verge Rev (desktop) or sing-box SFI (mobile) |

Estimated cost: $5-15/month for 2 VPS.

## Quick Start

1. [Prerequisites](docs/01-prerequisites.md) — what to buy, what to install
2. [Entry Node Setup](docs/02-entry-node-setup.md) — deploy the relay server
3. [Routing Hub Setup](docs/03-routing-hub-setup.md) — deploy the router with traffic splitting
4. [Exit Nodes](docs/04-exit-nodes.md) — add regional exit points
5. [Client: Clash Verge](docs/05-client-clash.md) — desktop client configuration
6. [Client: sing-box Mobile](docs/06-client-singbox-mobile.md) — iOS/Android setup
7. [Traffic Splitting Rules](docs/07-traffic-splitting.md) — customize routing per service
8. [Maintenance](docs/08-maintenance.md) — monitoring, updating, troubleshooting
9. [Scaling](docs/09-scaling.md) — growing your setup

## Template Configs

All configs use `<PLACEHOLDER>` values. See [configs/](configs/) for ready-to-customize templates:

- [Entry Node config](configs/entry-node/config.json)
- [Routing Hub config](configs/routing-hub/config.json)
- [Clash Verge client](configs/client/clash-verge.yaml)
- [sing-box mobile client](configs/client/singbox-mobile.json)
- [Routing rule examples](configs/examples/)

## Scripts

- [`convert_clash_to_singbox.py`](scripts/convert_clash_to_singbox.py) — convert Clash YAML to sing-box JSON for mobile
- [`deploy.sh`](scripts/deploy.sh) — deploy config to server (scp + validate + restart)
- [`health-check.sh`](scripts/health-check.sh) — quick connectivity test through the chain

## Disclaimer

This is a privacy and networking tool. It is designed to give you control over your own internet traffic routing. It is not an anonymity tool — your entry node provider can still see that you are connecting.

Use responsibly and in accordance with the laws of your jurisdiction.

## License

[MIT](LICENSE)
