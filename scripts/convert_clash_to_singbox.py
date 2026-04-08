#!/usr/bin/env python3
"""
Convert a Clash Verge YAML config to a sing-box mobile JSON config.

Usage:
    python3 convert_clash_to_singbox.py <input.yaml> [output.json]

If output is omitted, prints to stdout.
"""

import yaml
import json
import sys

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 convert_clash_to_singbox.py <input.yaml> [output.json]")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    with open(input_file) as f:
        clash = yaml.safe_load(f)

    config = convert(clash)
    result = json.dumps(config, indent=2, ensure_ascii=False)

    if output_file:
        with open(output_file, "w") as f:
            f.write(result)
        print(f"Written to {output_file}")
    else:
        print(result)


def convert(clash):
    """Convert a parsed Clash config dict to a sing-box config dict."""

    # --- Outbounds ---
    ss_proxy = clash["proxies"][0]
    ss_outbound = {
        "type": "shadowsocks",
        "tag": ss_proxy["name"],
        "server": ss_proxy["server"],
        "server_port": ss_proxy["port"],
        "method": ss_proxy["cipher"],
        "password": ss_proxy["password"],
    }

    # Map Clash special names to sing-box tags
    NAME_MAP = {
        "DIRECT": "direct",
        "REJECT": "block",
    }

    def map_name(name):
        return NAME_MAP.get(name, name)

    # Build selector outbounds from proxy-groups
    selectors = []
    for group in clash["proxy-groups"]:
        tag = map_name(group["name"])
        sel = {
            "type": "selector",
            "tag": tag,
            "outbounds": [map_name(p) for p in group["proxies"]],
            "default": map_name(group["proxies"][0]),
        }
        selectors.append(sel)

    outbounds = [
        ss_outbound,
        *selectors,
        {"type": "direct", "tag": "direct"},
        {"type": "block", "tag": "block"},
        {"type": "dns", "tag": "dns-out"},
    ]

    # --- Route rules ---
    route_rules = [{"protocol": "dns", "outbound": "dns-out"}]

    def flush_group(target, domain_suffixes, domains, domain_keywords, ip_cidrs, ip_cidr6s):
        """Create sing-box rule(s) for a group of Clash rules targeting the same outbound."""
        outbound = map_name(target)

        domain_rule = {}
        if domains:
            domain_rule["domain"] = domains
        if domain_suffixes:
            domain_rule["domain_suffix"] = domain_suffixes
        if domain_keywords:
            domain_rule["domain_keyword"] = domain_keywords
        if domain_rule:
            domain_rule["outbound"] = outbound
            route_rules.append(domain_rule)

        all_cidrs = ip_cidrs + ip_cidr6s
        if all_cidrs:
            route_rules.append({"ip_cidr": all_cidrs, "outbound": outbound})

    current_target = None
    domain_suffixes, domains, domain_keywords, ip_cidrs, ip_cidr6s = [], [], [], [], []

    for rule_str in clash.get("rules", []):
        parts = rule_str.split(",")
        rule_type = parts[0].strip()

        if rule_type == "MATCH":
            if current_target:
                flush_group(current_target, domain_suffixes, domains, domain_keywords, ip_cidrs, ip_cidr6s)
            continue

        if rule_type == "GEOIP":
            if current_target:
                flush_group(current_target, domain_suffixes, domains, domain_keywords, ip_cidrs, ip_cidr6s)
                current_target = None
                domain_suffixes, domains, domain_keywords, ip_cidrs, ip_cidr6s = [], [], [], [], []
            route_rules.append({
                "geoip": [parts[1].strip().lower()],
                "outbound": map_name(parts[2].strip()),
            })
            continue

        if rule_type == "PROCESS-NAME":
            # Process rules are not useful on mobile
            continue

        value = parts[1].strip()
        target = parts[2].strip() if len(parts) > 2 else parts[-1].strip()
        if target == "no-resolve" and len(parts) > 3:
            target = parts[2].strip()
        elif target == "no-resolve":
            target = parts[2].strip()

        if target != current_target:
            if current_target:
                flush_group(current_target, domain_suffixes, domains, domain_keywords, ip_cidrs, ip_cidr6s)
            current_target = target
            domain_suffixes, domains, domain_keywords, ip_cidrs, ip_cidr6s = [], [], [], [], []

        if rule_type == "DOMAIN-SUFFIX":
            domain_suffixes.append(value)
        elif rule_type == "DOMAIN":
            domains.append(value)
        elif rule_type == "DOMAIN-KEYWORD":
            domain_keywords.append(value)
        elif rule_type == "IP-CIDR":
            ip_cidrs.append(value)
        elif rule_type == "IP-CIDR6":
            ip_cidr6s.append(value)

    if current_target:
        flush_group(current_target, domain_suffixes, domains, domain_keywords, ip_cidrs, ip_cidr6s)

    # --- DNS ---
    dns_config = {
        "servers": [
            {"tag": "google", "address": "tls://8.8.8.8", "detour": "Proxies"},
            {"tag": "local", "address": "https://223.5.5.5/dns-query", "detour": "direct"},
            {"tag": "fakeip", "address": "fakeip"},
        ],
        "rules": [
            {"outbound": "any", "server": "local"},
            {"query_type": ["A", "AAAA"], "server": "fakeip"},
        ],
        "final": "google",
        "fakeip": {"enabled": True, "inet4_range": "198.18.0.0/15"},
        "independent_cache": True,
    }

    # --- Inbounds (TUN for mobile) ---
    inbounds = [
        {
            "type": "tun",
            "tag": "tun-in",
            "inet4_address": "172.19.0.1/30",
            "auto_route": True,
            "strict_route": True,
            "stack": "system",
            "sniff": True,
            "sniff_override_destination": True,
        }
    ]

    # Determine the final outbound name from MATCH rule
    final_outbound = "Proxies"
    for rule_str in reversed(clash.get("rules", [])):
        if rule_str.startswith("MATCH"):
            final_outbound = map_name(rule_str.split(",")[1].strip())
            break

    # --- Assemble ---
    return {
        "log": {"level": "info", "timestamp": True},
        "dns": dns_config,
        "inbounds": inbounds,
        "outbounds": outbounds,
        "route": {
            "rules": route_rules,
            "final": final_outbound,
            "auto_detect_interface": True,
        },
        "experimental": {
            "clash_api": {
                "external_controller": "127.0.0.1:9090",
                "store_selected": True,
            }
        },
    }


if __name__ == "__main__":
    main()
