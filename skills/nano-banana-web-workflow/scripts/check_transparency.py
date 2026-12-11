#!/usr/bin/env python3
"""Check transparent PNG cutouts before they go into a site.

For each PNG in a folder, report:
  - whether it has an alpha channel at all (a flattened export has none)
  - the share of fully transparent pixels (near 0% means the background was not removed)
  - the share of "light fringe" pixels: semi-transparent pixels that are almost white,
    the usual sign of a white halo around a cutout

Usage:
    python check_transparency.py assets/cutout
    python check_transparency.py assets/cutout --fringe-limit 0.5

Requires Pillow (pip install pillow). Exit code 1 if any file fails.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image


def analyse(path: Path) -> dict:
    """Return transparency stats for one image."""
    with Image.open(path) as img:
        has_alpha = img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info)
        if not has_alpha:
            return {"has_alpha": False, "transparent_pct": 0.0, "fringe_pct": 0.0}
        rgba = img.convert("RGBA")
        data = rgba.tobytes()  # flat RGBA bytes, 4 per pixel
        total = len(data) // 4
        transparent = 0
        fringe = 0
        for i in range(0, len(data), 4):
            r, g, b, a = data[i], data[i + 1], data[i + 2], data[i + 3]
            if a == 0:
                transparent += 1
            elif a < 250 and min(r, g, b) > 225:
                # Partly transparent and nearly white: a halo left from a white background.
                fringe += 1
        return {
            "has_alpha": True,
            "transparent_pct": 100.0 * transparent / total,
            "fringe_pct": 100.0 * fringe / total,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--min-transparent", type=float, default=5.0,
                        help="Minimum %% of fully transparent pixels expected (default 5)")
    parser.add_argument("--fringe-limit", type=float, default=1.0,
                        help="Maximum %% of light fringe pixels allowed (default 1)")
    args = parser.parse_args()

    files = sorted(args.folder.glob("*.png"))
    if not files:
        print(f"No PNG files in {args.folder}")
        return 1

    failed = False
    for f in files:
        s = analyse(f)
        problems = []
        if not s["has_alpha"]:
            problems.append("no alpha channel (flattened)")
        elif s["transparent_pct"] < args.min_transparent:
            problems.append("background not removed")
        if s["fringe_pct"] > args.fringe_limit:
            problems.append("white fringe on edges")
        status = "OK  " if not problems else "FAIL"
        failed |= bool(problems)
        print(f"{status} {f.name}: transparent {s['transparent_pct']:.1f}%, "
              f"fringe {s['fringe_pct']:.2f}%" + (f"  <- {', '.join(problems)}" if problems else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
