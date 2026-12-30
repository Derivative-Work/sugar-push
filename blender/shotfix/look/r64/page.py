"""page.py: the status page on the DJ's laptop (no real company's: a plain page, nothing but the words of the brief's callback); every service up, while the hall is dark"""
from PIL import Image, ImageDraw, ImageFont
W, H = 1240, 800; im = Image.new("RGB", (W, H), "#f3f8f4"); d = ImageDraw.Draw(im); F = lambda s, b=0: ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf", s)
d.rectangle((0, 0, W, 70), fill="#e3efe6"); d.text((50, 18), "Status", font=F(32, 1), fill="#29503a")
d.rounded_rectangle((50, 110, W - 50, 300), 18, fill="#2fae5e"); d.text((W / 2, 205), "All Systems Operational", font=F(78, 1), fill="#ffffff", anchor="mm")
for i, n in enumerate(("Lights", "Music", "Floor", "Doors")):
    y = 350 + i * 108; d.text((50, y), n, font=F(34, 1), fill="#22382b"); d.text((W - 50, y), "Operational", font=F(30), fill="#2a9a54", anchor="ra")
    for k in range(76): d.rounded_rectangle((50 + k * 15, y + 50, 60 + k * 15, y + 88), 3, fill="#46c078")
im.save("renders/m5/look64/page.png")
