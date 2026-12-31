#!/usr/bin/env python3
"""sheet.py out.png cols width img... -- a contact sheet with file names."""
import sys, os
from PIL import Image, ImageDraw
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
files = sys.argv[4:]
ims = []
for f in files:
    im = Image.open(f).convert("RGB")
    h = int(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 8 + 7 * len(os.path.basename(f)), 16], fill=(0, 0, 0))
    d.text((4, 2), os.path.basename(f), fill=(255, 255, 255))
    ims.append(im)
rows = (len(ims) + cols - 1) // cols
h = max(i.height for i in ims)
sheet = Image.new("RGB", (cols * w, rows * h))
for k, im in enumerate(ims):
    sheet.paste(im, ((k % cols) * w, (k // cols) * h))
sheet.save(out)
print(out, sheet.size)
