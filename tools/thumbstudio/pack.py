#!/usr/bin/env python3
"""Pack the thumbnail studio's renders into the site's pictures.

    python3 tools/thumbstudio/pack.py            # every world rendered so far
    python3 tools/thumbstudio/pack.py rail_rivals

For each world, from tools/thumbstudio/out/<world>/*.png:

    static/img/thumbs/<world>/card.webp       the world's own picture, 1280x720
    static/img/thumbs/<world>/card-640.webp   ...at card size, 640x360
    static/img/thumbs/<world>/<map>.webp      each map's picture, 960x540
    static/img/thumbs/<world>/reel.webp       the join shuffle's reel sheet: the
                                              card and every map, 480x270 each,
                                              stacked top to bottom
    static/img/thumbs/<world>/reel.json       which frame of the sheet is which

The site reads these through app/models/worlds.py (thumb_url, reel_sheet);
a world or map without a picture falls back to its live diorama.
"""
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "out")
DEST = os.path.join(ROOT, "static", "img", "thumbs")
FRAME = (480, 270)


def manifest():
    with open(os.path.join(HERE, "build", "worlds.js"), encoding="utf-8") as fh:
        text = fh.read()
    return json.loads(text[text.index("["):text.rindex("]") + 1])


def save(img, path, size, quality):
    img = img.convert("RGB")
    if img.size != size:
        img = img.resize(size, Image.LANCZOS)
    img.save(path, "WEBP", quality=quality, method=6)


def pack(world):
    src = os.path.join(OUT, world["id"])
    if not os.path.isdir(src):
        return 0
    dest = os.path.join(DEST, world["id"])
    os.makedirs(dest, exist_ok=True)
    frames = []
    n = 0
    card = os.path.join(src, "card.png")
    if os.path.exists(card):
        im = Image.open(card)
        save(im, os.path.join(dest, "card.webp"), (1280, 720), 84)
        save(im, os.path.join(dest, "card-640.webp"), (640, 360), 82)
        frames.append(("card", im))
        n += 1
    for m in world["maps"]:
        path = os.path.join(src, m["id"] + ".png")
        if not os.path.exists(path):
            continue
        im = Image.open(path)
        save(im, os.path.join(dest, m["id"] + ".webp"), (960, 540), 82)
        frames.append((m["id"], im))
        n += 1
    if frames:
        sheet = Image.new("RGB", (FRAME[0], FRAME[1] * len(frames)))
        for i, (_, im) in enumerate(frames):
            sheet.paste(im.convert("RGB").resize(FRAME, Image.LANCZOS), (0, FRAME[1] * i))
        sheet.save(os.path.join(dest, "reel.webp"), "WEBP", quality=74, method=6)
        with open(os.path.join(dest, "reel.json"), "w", encoding="utf-8") as fh:
            json.dump({"frames": [f for f, _ in frames], "w": FRAME[0], "h": FRAME[1]}, fh, indent=1)
            fh.write("\n")
    return n


def main():
    want = set(sys.argv[1:])
    total = 0
    for world in manifest():
        if want and world["id"] not in want:
            continue
        n = pack(world)
        if n:
            print("packed %s: %d pictures" % (world["id"], n))
        total += n
    print("packed %d pictures into %s" % (total, os.path.relpath(DEST, ROOT)))


if __name__ == "__main__":
    main()
