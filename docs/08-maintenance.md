# 08 - Maintenance

## Checking Status

```bash
# Service status
sudo systemctl status sing-box

# Live logs
sudo journalctl -u sing-box -f

# Check listening port
ss -tlnp | grep sing-box
```

## Updating sing-box

### From apt repository

```bash
sudo apt update
sudo apt upgrade sing-box
sudo systemctl restart sing-box
```

### Manual binary update

```bash
VERSION="1.12.0"  # check latest at github.com/SagerNet/sing-box/releases
wget "https://github.com/SagerNet/sing-box/releases/download/v${VERSION}/sing-box-${VERSION}-linux-amd64.tar.gz"
tar xzf sing-box-${VERSION}-linux-amd64.tar.gz
sudo systemctl stop sing-box
sudo cp sing-box-${VERSION}-linux-amd64/sing-box /usr/local/bin/
sudo systemctl start sing-box
```

## Rotating SS2022 Keys

Periodically rotating keys is good practice.

1. Generate a new key:
   ```bash
   sing-box generate rand 32 --base64
   ```

2. Update the key on both ends of the link:
   - **Client-to-Entry key:** update in client config AND entry node inbound
   - **Entry-to-Hub key:** update in entry node outbound AND routing hub inbound

3. Restart sing-box on both servers:
   ```bash
   ssh entry-node "sudo systemctl restart sing-box"
   ssh routing-hub "sudo systemctl restart sing-box"
   ```

4. Reconnect your client with the new config.

**Important:** Update both ends before restarting, or the connection will break.

## Monitoring Bandwidth

```bash
# Current connections (if vnstat is installed)
sudo apt install -y vnstat
vnstat -l  # live monitoring
vnstat -d  # daily stats
vnstat -m  # monthly stats
```

## Backup and Restore

### Backup

```bash
# Backup routing hub config (the most complex one)
scp routing-hub:/etc/sing-box/config.json ./backup-hub-$(date +%Y%m%d).json
```

### Restore

```bash
scp ./backup-hub-20260408.json routing-hub:/etc/sing-box/config.json
ssh routing-hub "sing-box check -c /etc/sing-box/config.json && sudo systemctl restart sing-box"
```

## Rollback

If a config change breaks things:

```bash
# If you kept a backup on the server
ssh routing-hub "sudo cp /etc/sing-box/config.json.bak /etc/sing-box/config.json && sudo systemctl restart sing-box"
```

**Tip:** Before editing, always back up the current config:

```bash
sudo cp /etc/sing-box/config.json /etc/sing-box/config.json.bak
```

## Common Issues

### Connection refused

- Check UFW: `sudo ufw status` — is the port open?
- Check sing-box is running: `sudo systemctl status sing-box`
- Check the port is listening: `ss -tlnp | grep <port>`

### Slow speeds

- Check which exit is being used (logs)
- Try routing high-bandwidth traffic through `direct`
- Check VPS bandwidth limits with your provider
- Run `mtr <exit-ip>` to check for network issues

### Exit IP doesn't match expected

- Check routing rules order — first match wins
- Check logs: `sudo journalctl -u sing-box -f` shows which outbound is used
- Make sure urltest hasn't fallen back to a different exit

### sing-box won't start

```bash
# Always validate before starting
sing-box check -c /etc/sing-box/config.json
# Fix any JSON errors reported
```

## Next Step

[09 - Scaling](09-scaling.md)
