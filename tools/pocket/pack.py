#!/usr/bin/env python3
"""Pack the pocket studio's photographs into the site's pictures.

    python3 tools/pocket/pack.py <world> <folder of PNGs>

Writes static/img/thumbs/<world>/ exactly as tools/thumbstudio/pack.py does
for the desktop worlds -- card.webp, card-640.webp, <map>.webp, and the join
shuffle's reel.webp with reel.json saying which frame is which -- so the
site needs to know nothing about where a picture came from.  Maps with no new
photograph keep the picture they had (and its frame on the reel).
"""
import json
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
FRAME = (480, 270)


def save(img, path, size, quality):
    img = img.convert("RGB")
    if img.size != size:
        img = img.resize(size, Image.LANCZOS)
    img.save(path, "WEBP", quality=quality, method=6)


def main(world_id, src):
    from app.models import pocket_worlds
    world = pocket_worlds.get(world_id)
    ids = [m["id"] for m in world["maps"]] if world else sorted(
        f[:-4] for f in os.listdir(src) if f.endswith(".png") and f != "card.png")
    dest = os.path.join(ROOT, "static", "img", "thumbs", world_id)
    os.makedirs(dest, exist_ok=True)
    frames, new = [], 0
    for name in ["card"] + ids:
        png = os.path.join(src, name + ".png")
        have = os.path.join(dest, name + ".webp")
        if os.path.exists(png):
            im = Image.open(png)
            if name == "card":
                save(im, have, (1280, 720), 84)
                save(im, os.path.join(dest, "card-640.webp"), (640, 360), 82)
            else:
                save(im, have, (960, 540), 82)
            new += 1
        elif os.path.exists(have):
            im = Image.open(have)
        else:
            continue
        frames.append((name, im.convert("RGB").resize(FRAME, Image.LANCZOS)))
    if not frames:
        print("%s: nothing to pack" % world_id)
        return 1
    sheet = Image.new("RGB", (FRAME[0], FRAME[1] * len(frames)))
    for i, (_name, im) in enumerate(frames):
        sheet.paste(im, (0, FRAME[1] * i))
    sheet.save(os.path.join(dest, "reel.webp"), "WEBP", quality=74, method=6)
    with open(os.path.join(dest, "reel.json"), "w", encoding="utf-8") as fh:
        json.dump({"frames": [name for name, _im in frames], "w": FRAME[0], "h": FRAME[1]}, fh, indent=1)
        fh.write("\n")
    print("packed %s: %d new, %d on the reel" % (world_id, new, len(frames)))
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    raise SystemExit(main(sys.argv[1], sys.argv[2]))
