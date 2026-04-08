# 09 - Scaling

## Adding More Exit Nodes

The simplest way to grow. See [04-exit-nodes.md](04-exit-nodes.md) for step-by-step instructions.

Common regions to add:
- **Singapore** — good for Southeast Asian services
- **Taiwan** — alternative for Chinese-language streaming
- **Germany/UK** — European services

Each new exit is just one `socks` outbound + adding it to the `urltest` group.

## Multiple Entry Nodes

If you have clients in different regions, you can run multiple entry nodes all pointing to the same routing hub:

```
Client A (Beijing)  → Entry Node A (Beijing VPS)  ─┐
                                                    ├→ Routing Hub (Japan) → exits
Client B (Shanghai) → Entry Node B (Shanghai VPS) ─┘
```

Each entry node has:
- Its own SS2022 key for the client-to-entry link
- The same entry-to-hub key (shared with the routing hub)
- Its own UFW rules

The routing hub doesn't need any changes — it just sees more incoming connections.

## Replacing a VPS

When migrating to a new server:

1. Set up the new server following the relevant guide
2. Copy the config from the old server
3. Update any references to the old IP:
   - If replacing **entry node:** update client configs
   - If replacing **routing hub:** update entry node outbound
4. Test the new server
5. Switch DNS/configs to the new IP
6. Decommission the old server

## High Availability

For critical setups, you can run redundant routing hubs:

```json
{
  "type": "urltest",
  "tag": "hub-selector",
  "outbounds": ["hub-jp-1", "hub-jp-2"],
  "url": "https://www.gstatic.com/generate_204",
  "interval": "5m"
}
```

This requires the entry node to have multiple outbounds and its own urltest group, adding complexity. Only do this if uptime is critical.

## Performance Tips

- **Keep entry node close to clients** — minimizes first-hop latency
- **Route bulk traffic direct** — cloud storage, updates, large downloads
- **Use TCP only** — UDP adds complexity; TCP with SS2022 is already fast
- **Monitor with vnstat** — track bandwidth and catch anomalies early
- **Prune unused rules** — fewer rules = faster matching
