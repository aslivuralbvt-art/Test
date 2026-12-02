#!/usr/bin/env python3
"""Aşil tendonu Shorts — tıklatan dinamik kapak (1080x1920), videonun kendi karesinden.

Kullanım: python3 kapak_dinamik.py <hareket2_klip.mp4> <saniye> <cikti.jpg>
Stil: eğik sarı-turuncu bant, Anton (dar, kalın) harfler, ateş geçişli yazı + kalın siyah kontur
+ turuncu parıltı, hareket okları. Yazılar Shorts güvenli alanında (alttan %30 ve sağ buton şeridi boş).
"""
import math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CLIP, T, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
ANTON = os.path.join(HERE, "..", "lenf-drenaji", "fonts", "Anton-Regular.ttf")
W, H = 1080, 1920
tmp = OUT + ".base.png"

# 1) Kare: tam kadraj (yüz ve ayaklar görünsün); hafif sıcak + canlı
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", T, "-i", CLIP, "-frames:v", "1", "-vf",
                "scale=1080:1920:flags=lanczos,"
                "colortemperature=temperature=5200:mix=0.15,eq=saturation=1.15:contrast=1.05,"
                "vignette=PI/5", tmp], check=True)
img = Image.open(tmp).convert("RGBA")
os.remove(tmp)


def font(size):
    return ImageFont.truetype(ANTON, size)


def vgrad(w, h, stops):
    """Dikey renk geçişi: stops = [(konum 0-1, (r,g,b)), ...]"""
    g = Image.new("RGBA", (w, h))
    px = g.load()
    for y in range(h):
        p = y / max(1, h - 1)
        for i in range(len(stops) - 1):
            (p0, c0), (p1, c1) = stops[i], stops[i + 1]
            if p0 <= p <= p1:
                k = (p - p0) / (p1 - p0)
                c = tuple(int(c0[j] + (c1[j] - c0[j]) * k) for j in range(3))
                break
        for x in range(w):
            px[x, y] = c + (255,)
    return g


def fire_text(lines, sizes, right_x, top_y, gap=6, stroke=11):
    """Sağa yaslı ateş renkli satırlar: parıltı + siyah kontur + geçişli dolgu."""
    layer = Image.new("RGBA", (W, H))
    y = top_y
    for txt, size in zip(lines, sizes):
        f = font(size)
        l, t, r, b = f.getbbox(txt, stroke_width=stroke)
        tw, th = r - l, b - t
        x = right_x - tw
        # parıltı
        glow = Image.new("RGBA", (W, H))
        ImageDraw.Draw(glow).text((x - l, y - t), txt, font=f, fill=(255, 120, 0, 200),
                                  stroke_width=stroke + 14, stroke_fill=(255, 120, 0, 200))
        layer = Image.alpha_composite(layer, glow.filter(ImageFilter.GaussianBlur(18)))
        # siyah kontur + gölge
        d = ImageDraw.Draw(layer)
        d.text((x - l + 6, y - t + 8), txt, font=f, fill=(0, 0, 0, 170),
               stroke_width=stroke, stroke_fill=(0, 0, 0, 170))
        d.text((x - l, y - t), txt, font=f, fill=(0, 0, 0, 255),
               stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        # ateş geçişli dolgu
        mask = Image.new("L", (W, H))
        ImageDraw.Draw(mask).text((x - l, y - t), txt, font=f, fill=255)
        grad = vgrad(tw, th, [(0, (255, 236, 90)), (0.5, (255, 150, 20)), (1, (232, 52, 24))])
        full = Image.new("RGBA", (W, H))
        full.paste(grad, (x, y))
        layer = Image.composite(full, layer, mask)
        y += th + gap
    return layer


# 2) Eğik bant: "MASANDA" beyaz + "OTURURKEN" siyah
bw, bh = 1000, 170
band = Image.new("RGBA", (bw + 80, bh + 80))
grad = Image.new("RGBA", (bw, bh))
gp = grad.load()
for x in range(bw):
    k = x / bw
    c = (255, int(214 - 90 * k), int(40 - 30 * k))
    for y in range(bh):
        gp[x, y] = c + (255,)
shadow = Image.new("RGBA", band.size)
ImageDraw.Draw(shadow).rectangle([48, 52, 48 + bw, 52 + bh], fill=(0, 0, 0, 150))
band = Image.alpha_composite(band, shadow.filter(ImageFilter.GaussianBlur(10)))
band.paste(grad, (40, 40))
d = ImageDraw.Draw(band)
f = font(128)
w1 = f.getbbox("AŞİL ", stroke_width=8)[2]
w2 = f.getbbox("TENDONUN")[2]
bx = 40 + (bw - (w1 + w2)) // 2
d.text((bx, 40 + 6), "AŞİL", font=f, fill="white", stroke_width=8, stroke_fill="black")
d.text((bx + w1, 40 + 6), "TENDONUN", font=f, fill="black")
band = band.rotate(3, resample=Image.BICUBIC, expand=True)
img.alpha_composite(band, ((W - band.width) // 2, 20))

# 3) Ana başlık: büyük "NEDEN KOPAR?" + camgöbeği alt satır
img = Image.alpha_composite(img, fire_text(["NEDEN", "KOPAR?"], [230, 230], right_x=1000, top_y=300))
f3 = font(96)
t3 = "3 BÜYÜK RİSK"
l3, _, r3, _ = f3.getbbox(t3, stroke_width=9)
glow3 = Image.new("RGBA", (W, H))
ImageDraw.Draw(glow3).text((1000 - (r3 - l3), 860), t3, font=f3, fill=(60, 230, 240, 220),
                           stroke_width=22, stroke_fill=(60, 230, 240, 160))
img = Image.alpha_composite(img, glow3.filter(ImageFilter.GaussianBlur(16)))
ImageDraw.Draw(img).text((1000 - (r3 - l3), 860), t3, font=f3, fill=(170, 250, 250),
                         stroke_width=9, stroke_fill="black")


# 4) Parlayan hareket okları (bacakların yukarı kalktığını vurgular)
def arrow(points, head_dir):
    lay = Image.new("RGBA", (W, H))
    dd = ImageDraw.Draw(lay)
    dd.line(points, fill=(255, 170, 40, 255), width=26, joint="curve")
    (x, y), a = points[-1], head_dir
    tri = [(x + 46 * math.cos(a), y + 46 * math.sin(a)),
           (x + 30 * math.cos(a + 2.3), y + 30 * math.sin(a + 2.3)),
           (x + 30 * math.cos(a - 2.3), y + 30 * math.sin(a - 2.3))]
    dd.polygon(tri, fill=(255, 170, 40, 255))
    glow = lay.filter(ImageFilter.GaussianBlur(16))
    core = Image.new("RGBA", (W, H))
    cd = ImageDraw.Draw(core)
    cd.line(points, fill=(255, 250, 220, 255), width=10, joint="curve")
    cd.polygon(tri, fill=(255, 250, 220, 255))
    return Image.alpha_composite(Image.alpha_composite(glow, glow), core)


def curve(cx, cy, r, a0, a1, n=24):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n))
            for i in range(n + 1)]


pts = curve(700, 1040, 240, math.radians(-15), math.radians(80))   # sağdan kırmızı tendona doğru
img = Image.alpha_composite(img, arrow(pts, math.radians(170)))

img.convert("RGB").save(OUT, quality=93)
print(OUT)
