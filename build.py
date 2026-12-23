#!/usr/bin/env python3
"""Build fkads.dat (V2Ray / Xray geosite format) from GOODBYEADS ad-domain.txt."""

import ipaddress
import re
import urllib.request
from pathlib import Path

SOURCE_URL = "https://raw.githubusercontent.com/8680/GOODBYEADS/master/data/rules/ad-domain.txt"
OUTPUT = Path(__file__).resolve().parent / "fkads.dat"
CATEGORY = "FKADS"

LABEL_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "fkads-build/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8", errors="ignore")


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


def collect_domains(text):
    domains = set()
    for raw in text.splitlines():
        domain = normalize(raw)
        if domain:
            domains.add(domain)

    # RootDomain matches the domain and all subdomains, so drop redundant subdomains.
    result = []
    for domain in sorted(domains):
        labels = domain.split(".")
        if any(".".join(labels[i:]) in domains for i in range(1, len(labels))):
            continue
        result.append(domain)
    return result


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


def build_dat(domains):
    # GeoSiteList{ entry: GeoSite{ code: "FKADS", domain: [Domain{ type: RootDomain(2), value }] } }
    # Xray uppercases the requested code before lookup, so the code must be stored in uppercase.
    site = bytearray(field_bytes(1, CATEGORY.encode("ascii")))
    for domain in domains:
        domain_msg = field_varint(1, 2) + field_bytes(2, domain.encode("ascii"))
        site += field_bytes(2, domain_msg)
    return field_bytes(1, bytes(site))


def main():
    text = fetch(SOURCE_URL)
    domains = collect_domains(text)
    if not domains:
        raise SystemExit("No domains collected")
    data = build_dat(domains)
    OUTPUT.write_bytes(data)
    print(f"Wrote {OUTPUT.name}: {len(domains)} domains, {len(data)} bytes")


if __name__ == "__main__":
    main()
