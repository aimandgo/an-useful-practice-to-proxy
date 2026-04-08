# 06 - Client: sing-box Mobile

Use sing-box on iOS (SFI) or Android to route mobile traffic through the chain.

## 1. Install

- **iOS:** [sing-box (SFI)](https://apps.apple.com/app/sing-box/id6451272673) on the App Store
- **Android:** Download from [GitHub releases](https://github.com/SagerNet/sing-box/releases) or F-Droid

## 2. Get Your Config

### Option A: Use the template directly

Edit [configs/client/singbox-mobile.json](../configs/client/singbox-mobile.json) with your server details.

### Option B: Convert from Clash config

If you already have a working Clash config with many rules, convert it:

```bash
python3 scripts/convert_clash_to_singbox.py your-clash-config.yaml > singbox-mobile.json
```

This converts all proxy groups and routing rules automatically.

## 3. Customize

Replace placeholders in the config:

```json
{
  "type": "shadowsocks",
  "tag": "my-proxy",
  "server": "<ENTRY_IP>",
  "server_port": 20080,
  "method": "2022-blake3-aes-256-gcm",
  "password": "<SS_PASSWORD_CLIENT_TO_ENTRY>"
}
```

## 4. Import to Device

### iOS (SFI)

1. Transfer the JSON file to your iPhone (AirDrop, iCloud, etc.)
2. Open SFI → Profiles → Import
3. Select the file
4. Activate the profile

### Android

1. Transfer the JSON to your device
2. Open sing-box → Import Profile
3. Select the file
4. Enable VPN

## 5. Key Differences from Desktop

| Feature | Clash Verge (Desktop) | sing-box (Mobile) |
|---------|----------------------|-------------------|
| Inbound | HTTP/SOCKS proxy | TUN (VPN tunnel) |
| DNS | fake-ip via proxy | fake-ip via TUN |
| Process rules | Supported | Not useful on mobile |
| Config format | YAML | JSON |

The mobile config uses TUN mode, which captures all device traffic automatically — no need to configure per-app proxy settings.

## 6. Verify

1. Enable the VPN profile
2. Open a browser and visit `ifconfig.me`
3. The IP should be your exit node, not your real IP

## Keeping Configs in Sync

When you update your Clash desktop config (e.g., adding new routing rules), re-run the converter to update the mobile config:

```bash
python3 scripts/convert_clash_to_singbox.py clash-verge.yaml > singbox-mobile.json
```

Then transfer the updated file to your device.

## Next Step

[07 - Traffic Splitting Rules](07-traffic-splitting.md)
