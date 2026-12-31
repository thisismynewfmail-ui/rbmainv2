"""contact sheet: python3 sheet.py out.png cols w file..."""
import sys
from PIL import Image
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
files = sys.argv[4:]
ims = []
for f in files:
    im = Image.open(f).convert("RGB")
    h = int(im.height * w / im.width)
    ims.append(im.resize((w, h), Image.LANCZOS))
rows = (len(ims) + cols - 1) // cols
H = max(i.height for i in ims)
sheet = Image.new("RGB", (cols * w, rows * H), "#222")
for k, im in enumerate(ims):
    sheet.paste(im, ((k % cols) * w, (k // cols) * H))
sheet.save(out)
