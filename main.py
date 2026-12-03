#!/usr/bin/env python3
"""Entry program: copy the committed news-map image to /output/entry.png.

Standard library only. MAKEFUN_OUTPUT_DIR stands in for /output locally.
The image itself is drawn by draw.py (see README for sources).
"""
import os
from pathlib import Path

here = Path(__file__).resolve().parent
out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
out_dir.mkdir(parents=True, exist_ok=True)
data = (here / "entry.png").read_bytes()
assert data[:8] == b"\x89PNG\r\n\x1a\n", "entry.png is not a PNG"
assert len(data) <= 1048576, "entry.png is over the 1 MiB gate"
(out_dir / "entry.png").write_bytes(data)
print(f"entry.png: {len(data)} bytes -> {out_dir / 'entry.png'}")
