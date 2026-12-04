"""Crimea RU cover picture: clean source (no lettering) -> 3840 wide, title КРЫМСКОЕ ХАНСТВО on top in semi-transparent serif, like the English PERSIA.
usage: python3 mk_persia_ru_picture.py [SPAN] [Y] [ALPHA]   (title width in px at 4K, vertical centre of the letters, opacity 0-255)"""
from PIL import Image, ImageDraw, ImageFont
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); SPAN = int(sys.argv[1]) if len(sys.argv) > 1 else 3560; Y = int(sys.argv[2]) if len(sys.argv) > 2 else 250; AL = int(sys.argv[3]) if len(sys.argv) > 3 else 185
src = Image.open(f"{HERE}/src/crimea_ru_picture_clean.png").convert("RGB"); W = 3840
im = src.resize((W, round(src.height * W / src.width)), Image.LANCZOS).convert("RGBA")
TCOL = tuple(int(v) for v in os.environ.get("TCOL", "128,22,30").split(",")); txt = os.environ.get("TITLE", "КРЫМСКОЕ ХАНСТВО"); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov); size = 900
while True:
    fnt = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf", size); ws = [do.textlength(c, font=fnt) for c in txt]; sp = (SPAN - sum(ws)) / (len(txt) - 1)
    if sp >= size * 0.06: break
    size -= 4
x = (W - SPAN) / 2
for c, w in zip(txt, ws): do.text((x, Y), c, font=fnt, fill=TCOL + (AL,), anchor="lm"); x += w + sp
from PIL import ImageFilter
sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(ov.getchannel("A").point(lambda v: int(v * 0.35)).filter(ImageFilter.GaussianBlur(10)))
im.alpha_composite(sh, (6, 10)); im.alpha_composite(ov); im.convert("RGB").save(f"{HERE}/src/crimea_ru_picture.png"); print("size", size)
