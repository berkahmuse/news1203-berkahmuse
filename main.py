#!/usr/bin/env python3
"""Entrypoint: deliver the committed news-map PNG to the output folder.

The picture itself is rendered locally by draw.py and committed beside
this file as entry.png.  Running this program only validates that file
against the competition gate (a real PNG, at most 1 MiB) and copies it
byte for byte, so repeated runs always produce identical output.
MAKEFUN_OUTPUT_DIR overrides the default /output for local checks.
"""
import os
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
BYTE_LIMIT = 1_048_576


def load_entry_image():
    """Read entry.png from beside this file and check the gate limits."""
    payload = (Path(__file__).resolve().parent / "entry.png").read_bytes()
    if payload[:8] != PNG_MAGIC:
        raise SystemExit("entry.png does not start with the PNG signature")
    if len(payload) > BYTE_LIMIT:
        raise SystemExit(f"entry.png is {len(payload)} bytes, over 1 MiB")
    return payload


def main():
    payload = load_entry_image()
    destination = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    destination.mkdir(parents=True, exist_ok=True)
    target = destination / "entry.png"
    target.write_bytes(payload)
    print(f"entry.png: {len(payload)} bytes -> {target}")


if __name__ == "__main__":
    main()
