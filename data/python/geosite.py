#!/usr/bin/env python3
"""Build fkads.dat (V2Ray / Xray geosite format) from generated domain lists."""

import ipaddress
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
SOURCE = BASE / "data" / "rules" / "ad-domain.txt"
ALLOW_SOURCE = BASE / "data" / "rules" / "allow.txt"
OUTPUT = BASE / "fkads.dat"
CATEGORY = "FKADS"
WHITELIST_CATEGORY = "FKADS-WHITELIST"

LABEL_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
ALLOW_RE = re.compile(r"@@\|\|([A-Za-z0-9.-]+)\^")


def normalize(line):
    line = line.strip().lower()
    if not line or line.startswith("#"):
        return None
    if line.startswith("*."):
        line = line[2:]
    elif line.startswith("*"):
        line = line[1:]
    if not line or len(line) > 253:
        return None
    try:
        ipaddress.ip_address(line)
        return None
    except ValueError:
        pass
    labels = line.split(".")
    if len(labels) < 2:
        return None
    if not all(LABEL_RE.match(label) for label in labels):
        return None
    return line


def remove_redundant(domains):
    # RootDomain matches the domain and all subdomains, so drop redundant subdomains.
    result = []
    for domain in sorted(domains):
        labels = domain.split(".")
        if any(".".join(labels[i:]) in domains for i in range(1, len(labels))):
            continue
        result.append(domain)
    return result


def collect_domains(text):
    domains = set()
    for raw in text.splitlines():
        domain = normalize(raw)
        if domain:
            domains.add(domain)
    return remove_redundant(domains)


def collect_whitelist(text):
    domains = set()
    for line in text.splitlines():
        match = ALLOW_RE.search(line)
        if not match:
            continue
        domain = normalize(match.group(1))
        if domain:
            domains.add(domain)
    return remove_redundant(domains)


def varint(value):
    out = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            return bytes(out)


def field_varint(number, value):
    return varint((number << 3) | 0) + varint(value)


def field_bytes(number, value):
    return varint((number << 3) | 2) + varint(len(value)) + value


def build_site(category, domains):
    # GeoSite{ code: category, domain: [Domain{ type: RootDomain(2), value }] }
    # Xray uppercases the requested code before lookup, so codes are stored in uppercase.
    site = bytearray(field_bytes(1, category.encode("ascii")))
    for domain in domains:
        domain_msg = field_varint(1, 2) + field_bytes(2, domain.encode("ascii"))
        site += field_bytes(2, domain_msg)
    return bytes(site)


def build_dat(sites):
    # GeoSiteList{ entry: [...] }
    return b"".join(field_bytes(1, site) for site in sites)


def main():
    block_domains = collect_domains(SOURCE.read_text(encoding="utf-8", errors="ignore"))
    whitelist_domains = collect_whitelist(ALLOW_SOURCE.read_text(encoding="utf-8", errors="ignore"))
    if not block_domains:
        raise SystemExit("No domains collected")
    data = build_dat(
        [
            build_site(CATEGORY, block_domains),
            build_site(WHITELIST_CATEGORY, whitelist_domains),
        ]
    )
    OUTPUT.write_bytes(data)
    print(
        f"Wrote {OUTPUT.name}: {len(block_domains)} block domains, "
        f"{len(whitelist_domains)} whitelist domains, {len(data)} bytes"
    )


if __name__ == "__main__":
    main()
