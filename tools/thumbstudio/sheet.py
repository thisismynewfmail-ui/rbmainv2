#!/usr/bin/env python3
"""A contact sheet of rendered shots, for review.

    python3 tools/thumbstudio/sheet.py rail_rivals            # every shot of a world
    python3 tools/thumbstudio/sheet.py rail_rivals:card,last_light:town --out /tmp/x.png

Each shot shows as it was last rendered, a preview or the final picture.
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def rendered(world, shot):
    """The latest render of a shot, or ""."""
    found = [p for p in (os.path.join(OUT, world, shot + end) for end in (".png", ".preview.png"))
             if os.path.exists(p)]
    return max(found, key=os.path.getmtime) if found else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("which")
    ap.add_argument("--out", default="")
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--width", type=int, default=640)
    args = ap.parse_args()
    files = []
    for part in args.which.split(","):
        if ":" in part:
            world, shot = part.split(":", 1)
            files.append((part, rendered(world, shot)))
        else:
            folder = os.path.join(OUT, part)
            names = os.listdir(folder) if os.path.isdir(folder) else []
            for shot in sorted({name.split(".")[0] for name in names if name.endswith(".png")}):
                files.append((part + ":" + shot, rendered(part, shot)))
    files = [f for f in files if f[1]]
    if not files:
        sys.exit("nothing rendered")
    w = args.width
    h = w * 9 // 16
    cols = min(args.cols, len(files))
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 6) + 6, rows * (h + 26) + 6), (24, 24, 28))
    draw = ImageDraw.Draw(sheet)
    for i, (label, path) in enumerate(files):
        im = Image.open(path).convert("RGB").resize((w, h), Image.LANCZOS)
        x = 6 + (i % cols) * (w + 6)
        y = 6 + (i // cols) * (h + 26)
        sheet.paste(im, (x, y + 20))
        draw.text((x + 2, y + 4), label, fill=(230, 230, 230))
    out = args.out or os.path.join(OUT, "sheet_" + args.which.replace(",", "+").replace(":", "-")[:60] + ".png")
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main()
