from PIL import Image, ImageDraw, ImageFont
import os

OUT = r'C:\Users\u\Documents\Strata\Workspace\github-dashboard\public'
os.makedirs(OUT, exist_ok=True)

C1 = (20, 184, 166)   # #14b8a6
C2 = (13, 94, 88)     # #0d5e58

def render(size, radius=0.22):
    S = size * 4  # supersample
    grad = Image.new('RGBA', (S, S))
    gd = ImageDraw.Draw(grad)
    for y in range(S):
        t = y / S
        col = tuple(int(C1[i] + (C2[i] - C1[i]) * t) for i in range(3))
        gd.line([(0, y), (S, y)], fill=col + (255,))
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    mask = Image.new('L', (S, S), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * radius), fill=255)
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(r'C:\Windows\Fonts\consolab.ttf', int(S * 0.58))
    bbox = d.textbbox((0, 0), 'ot', font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((S - w) / 2 - bbox[0], (S - h) / 2 - bbox[1] - S * 0.01),
           'ot', font=font, fill=(255, 255, 255, 255))
    return img.resize((size, size), Image.LANCZOS)

# apple-touch-icon 180
render(180, radius=0.24).save(os.path.join(OUT, 'apple-touch-icon.png'))
# 多尺寸 ico
icons = [render(32), render(48), render(64)]
icons[0].save(
    os.path.join(OUT, 'favicon.ico'),
    format='ICO',
    sizes=[(32, 32), (48, 48), (64, 64)],
    append_images=icons[1:],
)
print('done:', os.listdir(OUT))