#!/usr/bin/env python3
"""Pack the thumbnail studio's renders into the site's pictures.

    python3 tools/thumbstudio/pack.py                    # every world rendered so far
    python3 tools/thumbstudio/pack.py rail_rivals        # one world
    python3 tools/thumbstudio/pack.py last_light:town    # one picture, and no reel sheet
    python3 tools/thumbstudio/pack.py --reels            # the reel sheets alone, every world
    python3 tools/thumbstudio/pack.py --reels last_light

For each world, from tools/thumbstudio/out/<world>/*.png:

    static/img/thumbs/<world>/card.webp       the world's own picture, 1280x720
    static/img/thumbs/<world>/card-640.webp   ...at card size, 640x360
    static/img/thumbs/<world>/<map>.webp      each map's picture, 960x540
    static/img/thumbs/<world>/reel.webp       the join shuffle's reel sheet: the
                                              card and every map, 480x270 each,
                                              stacked top to bottom
    static/img/thumbs/<world>/reel.json       which frame of the sheet is which

The reel sheet is made of the packed pictures, every one there is, so it
needs no renders of its own: maps drawn side by side each pack their one
picture, and the sheets are made once when they are all in.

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


def manifest(fresh=False):
    """The worlds and their maps, in order: build/worlds.js, exported again
    when it has to be ``fresh`` or was never written."""
    path = os.path.join(HERE, "build", "worlds.js")
    if fresh or not os.path.exists(path):
        import export_items
        export_items.main()
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    return json.loads(text[text.index("["):text.rindex("]") + 1])


def save(img, path, size, quality):
    img = img.convert("RGB")
    if img.size != size:
        img = img.resize(size, Image.LANCZOS)
    img.save(path, "WEBP", quality=quality, method=6)


def pack(world, only=()):
    """The world's pictures, from its renders (just the shots in ``only``,
    when it names some); returns how many there were."""
    src = os.path.join(OUT, world["id"])
    dest = os.path.join(DEST, world["id"])
    n = 0
    for shot in ["card"] + [m["id"] for m in world["maps"]]:
        path = os.path.join(src, shot + ".png")
        if (only and shot not in only) or not os.path.exists(path):
            continue
        os.makedirs(dest, exist_ok=True)
        im = Image.open(path)
        if shot == "card":
            save(im, os.path.join(dest, "card.webp"), (1280, 720), 84)
            save(im, os.path.join(dest, "card-640.webp"), (640, 360), 82)
        else:
            save(im, os.path.join(dest, shot + ".webp"), (960, 540), 82)
        n += 1
    return n


def reel(world):
    """The world's reel sheet, out of its packed pictures: the card and the
    maps, in the world's order; returns how many frames it has."""
    dest = os.path.join(DEST, world["id"])
    frames = [shot for shot in ["card"] + [m["id"] for m in world["maps"]]
              if os.path.exists(os.path.join(dest, shot + ".webp"))]
    if frames:
        sheet = Image.new("RGB", (FRAME[0], FRAME[1] * len(frames)))
        for i, shot in enumerate(frames):
            im = Image.open(os.path.join(dest, shot + ".webp")).convert("RGB")
            sheet.paste(im.resize(FRAME, Image.LANCZOS), (0, FRAME[1] * i))
        sheet.save(os.path.join(dest, "reel.webp"), "WEBP", quality=74, method=6)
        with open(os.path.join(dest, "reel.json"), "w", encoding="utf-8") as fh:
            json.dump({"frames": frames, "w": FRAME[0], "h": FRAME[1]}, fh, indent=1)
            fh.write("\n")
    return len(frames)


def main():
    args = sys.argv[1:]
    reels_only = "--reels" in args
    want = {}                           # world id -> the shots asked for (none: all of it)
    for name in args:
        if name != "--reels":
            world_id, _, shot = name.partition(":")
            want.setdefault(world_id, set()).add(shot)
    listed = manifest(fresh=reels_only)
    for world_id, shots in sorted(want.items()):
        world = next((w for w in listed if w["id"] == world_id), None)
        known = {"", "card"} | {m["id"] for m in world["maps"]} if world else set()
        unknown = sorted(shots - known)
        if not world or unknown:
            sys.exit("no such world or map: %s" % ", ".join(
                "%s:%s" % (world_id, shot) if shot else world_id for shot in unknown or [""]))
    total = 0
    for world in listed:
        if want and world["id"] not in want:
            continue
        shots = want.get(world["id"], {""})
        whole = "" in shots
        if not reels_only:
            n = pack(world, () if whole else shots)
            if n:
                print("packed %s: %d picture%s" % (
                    world["id"] if whole else ", ".join("%s:%s" % (world["id"], s) for s in sorted(shots)),
                    n, "" if n == 1 else "s"))
            total += n
        if reels_only or (whole and n):
            print("%s's reel sheet: %d frames" % (world["id"], reel(world)))
    if not reels_only:
        print("packed %d picture%s into %s" % (total, "" if total == 1 else "s", os.path.relpath(DEST, ROOT)))


if __name__ == "__main__":
    main()
