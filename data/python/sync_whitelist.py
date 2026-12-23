#!/usr/bin/env python3
"""Sync data/mod/whitelist.txt from GOODBYEADS when upstream changes."""

import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
TARGET = BASE / "data" / "mod" / "whitelist.txt"
URL = "https://raw.githubusercontent.com/8680/GOODBYEADS/master/data/mod/whitelist.txt"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "fkads-sync/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def main():
    remote = fetch(URL)
    local = TARGET.read_bytes() if TARGET.exists() else b""
    if remote == local:
        print("whitelist.txt is up to date")
        return
    TARGET.write_bytes(remote)
    print(f"Updated whitelist.txt: {len(local)} -> {len(remote)} bytes")


if __name__ == "__main__":
    main()
