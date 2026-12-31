import sys
from PIL import Image, ImageDraw
# sheet.py out.png cols width files...
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
files = sys.argv[4:]
ims = [Image.open(f).convert("RGB") for f in files]
h = int(w * ims[0].height / ims[0].width)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * h))
d = ImageDraw.Draw(sheet)
for i, im in enumerate(ims):
    x, y = (i % cols) * w, (i // cols) * h
    sheet.paste(im.resize((w, h), Image.LANCZOS), (x, y))
    name = files[i].split("/")[-1].replace(".png", "")
    d.rectangle([x, y, x + 8 * len(name) + 6, y + 14], fill=(0, 0, 0))
    d.text((x + 3, y + 1), name, fill=(255, 255, 0))
sheet.save(out)
