# 04 - Exit Nodes

Exit nodes are the final hop — where your traffic enters the public internet. They determine your visible IP and geographic location.

## Types of Exit Nodes

| Type | Pros | Cons |
|------|------|------|
| Residential SOCKS5 proxy | Real residential IP, hard to detect | Costs money, limited bandwidth |
| Another VPS | Full control, high bandwidth | Datacenter IP, may be blocked by streaming |
| Hub direct egress | Free, highest bandwidth | Single region, hub IP exposed |

## Adding an Exit Node

### Step 1: Get SOCKS5 Credentials

From your proxy provider, you need:
- IP address
- Port
- Username
- Password

### Step 2: Add Outbound to Routing Hub

SSH into your routing hub and edit the config:

```bash
ssh your-hub
sudo nano /etc/sing-box/config.json
```

Add a new outbound entry in the `outbounds` array:

```json
{
  "type": "socks",
  "tag": "exit-sg",
  "server": "1.2.3.4",
  "server_port": 7778,
  "username": "your_username",
  "password": "your_password",
  "version": "5"
}
```

### Step 3: Add to Failover Group

Add the new exit to your `urltest` group:

```json
{
  "type": "urltest",
  "tag": "auto-fallback",
  "outbounds": ["exit-jp", "exit-hk", "exit-us", "exit-sg"],
  "url": "https://www.gstatic.com/generate_204",
  "interval": "15m"
}
```

### Step 4: (Optional) Add Routing Rules

If you want specific traffic to always use the new exit:

```json
{
  "domain_suffix": ["example.com", "example.net"],
  "outbound": "exit-sg"
}
```

### Step 5: Deploy

```bash
# Validate
sing-box check -c /etc/sing-box/config.json

# Restart
sudo systemctl restart sing-box

# Verify
sudo journalctl -u sing-box -f
```

## Testing Exit IP

To verify which exit is being used, you can curl through the chain:

```bash
# From your client machine
curl ifconfig.me
```

Or use a site like `ping0.cc` to check the IP's geographic location and ISP type.

## Removing an Exit Node

1. Remove the outbound entry from `outbounds`
2. Remove it from the `urltest` group
3. Remove any routing rules that reference it
4. Validate and restart

## Tips

- **Naming convention:** Use `exit-{country}` (e.g., `exit-jp`, `exit-hk`, `exit-us`) for clarity
- **Health check interval:** 15 minutes is a good balance. Too frequent wastes bandwidth; too rare delays failover
- **Bandwidth:** Residential proxies often have bandwidth limits. Route high-bandwidth traffic (cloud storage, downloads) through `direct` instead

## Next Step

[05 - Client: Clash Verge](05-client-clash.md)
