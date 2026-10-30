import sys
from PIL import Image, ImageDraw, ImageFont

# Usage: make_icon.py FONT TEXT OUT   ("/" in TEXT starts a new line)
font_path, out = sys.argv[1], sys.argv[3]
text = sys.argv[2].replace('/', '\n')
W = 400
INK = (68, 84, 107)          # #44546B, the ink color of the other initials_*.jpg icons
STROKE, SPACING = 3, -10
im = Image.new('RGB', (W, W), 'white')
d = ImageDraw.Draw(im)
size = 200
while True:
    f = ImageFont.truetype(font_path, size)
    l, t, r, b = d.multiline_textbbox((0, 0), text, font=f, stroke_width=STROKE,
                                      align='center', spacing=SPACING)
    if (r - l <= W * 0.80 and b - t <= W * 0.62) or size < 20:
        break
    size -= 2
d.multiline_text(((W - (r - l)) / 2 - l, (W - (b - t)) / 2 - t), text, font=f, fill=INK,
                 stroke_width=STROKE, stroke_fill=INK, align='center', spacing=SPACING)
im.save(out, quality=92)
print(out, size)
