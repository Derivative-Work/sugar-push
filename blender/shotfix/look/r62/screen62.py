"""screen62.py: the picture on her phone (S7.5a): somebody calls, the name blurred beyond reading (it is random letters under the blur); the blue is the window's across the street"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np, random, json
W, H = 1080, 2240; y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None]; b = np.zeros((H, W, 3), np.float32); g = np.exp(-((y - .32) ** 2 / .10 + (x - .5) ** 2 / .5))
for i, (lo, hi) in enumerate(((6, 58), (12, 100), (38, 255))): b[..., i] = lo + (hi - lo) * g * .9
im = Image.fromarray(b.clip(0, 255).astype(np.uint8)); f = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"; random.seed(json.load(open("config/seeds.json")).get("main", 41))
def text(xy, s, size, blur, a):
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).text(xy, s, font=ImageFont.truetype(f, size), fill=255, anchor="mm"); m = m.filter(ImageFilter.GaussianBlur(blur)); im.paste((255, 255, 255), (0, 0), Image.eval(m, lambda v: min(255, int(v * a))))
w = lambda n: "".join(random.choice("aeounmrs") for _ in range(n)).capitalize()
text((W / 2, 470), w(5) + " " + w(6), 150, 24, 1.7); text((W / 2, 660), "mobile", 64, 10, 1.0); d = ImageDraw.Draw(im)
def key(cx, col, rot):
    d.ellipse((cx - 115, 1780, cx + 115, 2010), fill=col); q = Image.new("L", (260, 260)); e = ImageDraw.Draw(q); e.arc((50, 70, 210, 230), 200, 340, fill=255, width=26); e.rounded_rectangle((44, 118, 92, 166), 12, fill=255); e.rounded_rectangle((168, 118, 216, 166), 12, fill=255); q = q.rotate(rot, resample=3); im.paste((255, 255, 255), (cx - 130, 1775), q)
key(270, (222, 58, 52), 0); key(810, (52, 190, 92), 135); im.save("renders/m5/look62/phone/screen.png")
