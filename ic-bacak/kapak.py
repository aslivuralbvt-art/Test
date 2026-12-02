#!/usr/bin/env python3
"""İç bacak Shorts için iki kapak (1080x1920).

Kullanım: python3 kapak.py <ana_klip.mp4> <hareket2_klip.mp4> <cikti_klasoru>
A) Kanal standardı: yüz görünür, ortada krem + kehribar + ince italik yazı, yumuşak koyulaşma.
B) Dinamik: tekme anı, hafif eğik başlık, "3 HAREKET · 10 SN" rozeti ve 3 hareketin küçük kareleri.
Yazılar Shorts güvenli alanında (alttan %30 ve sağ kenar boş).
"""
import os, subprocess, sys

A, B, OUT = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "lenf-drenaji", "fonts")
FB = os.path.join(FONTS, "Montserrat-800-normal.ttf")
FI = os.path.join(FONTS, "Montserrat-600-italic.ttf")
CREAM, AMBER, INK = "0xFFF3E2", "0xFFC27A", "0x1E1A17"
WARM = "colortemperature=temperature=5200:mix=0.15,eq=saturation=1.06"


def run(args):
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + args, check=True)


def esc(s):
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")


def txt(s, size, y, color=CREAM, font=FB, extra=""):
    return (f"drawtext=fontfile={font}:text='{esc(s)}':fontsize={size}:fontcolor={color}"
            f":x=(w-tw)/2:y={y}:shadowcolor=black@0.6:shadowx=0:shadowy=5{extra}")


def shade(cy, half, a):
    return (f"color=black:s=1080x1920,format=rgba,"
            f"geq=r=0:g=0:b=0:a='max(0\\,{a}*(1-abs(Y-{cy})/{half}))'")


# --- A: kanal standardı ---------------------------------------------------------
# Görüntüyü hafif yakınlaştır (figür büyüsün), yazı bloğu gövde hizasında (%33–%52).
fa = (f"[0:v]crop=640:1138:40:0,scale=1080:1920:flags=lanczos,{WARM},format=rgba[bg];"
      f"[bg][1:v]overlay,"
      + ",".join([txt("MASANDA OTURURKEN", 66, 650),
                  txt("İÇ BACAK", 170, 730, AMBER),
                  txt("SIKILAŞTIRAN 3 HAREKET", 58, 925, CREAM, FI)])
      + ",format=yuv420p")
run(["-ss", "1.8", "-i", A, "-f", "lavfi", "-i", shade(800, 330, 150),
     "-filter_complex", fa, "-frames:v", "1", "-q:v", "2", os.path.join(OUT, "kapak_A_kanal_stili.jpg")])

# --- B: dinamik -----------------------------------------------------------------
title = ("color=black@0:s=1080x700,format=rgba,"
         + txt("OTURDUĞUN YERDE", 70, 80) + ","
         + txt("İÇ BACAK", 190, 160, AMBER) + "[tt0];"
         + "color=0xFFC27A:s=560x88,format=rgba,"
         + f"drawtext=fontfile={FB}:text='{esc('3 HAREKET · 10 SN')}':fontsize=52:fontcolor={INK}"
           ":x=(w-tw)/2:y=(h-th)/2[badge];"
         + "[tt0][badge]overlay=x=(W-w)/2:y=390,"
         + "rotate=-4*PI/180:c=none:ow=rotw(4*PI/180):oh=roth(4*PI/180)")
S = 300  # küçük kare boyutu
insets = [  # (klip, saniye, kırpma x, y, kenar)
    (A, 2.3, 80, 600, 560),
    (B, 3.0, 40, 560, 620),
    (A, 7.3, 0, 520, 600),
]
inputs = ["-ss", "7.3", "-i", A, "-f", "lavfi", "-i", shade(860, 420, 160)]
for clip, t, *_ in insets:
    inputs += ["-ss", str(t), "-i", clip]
fb = [f"[0:v]crop=640:1138:40:0,scale=1080:1920:flags=lanczos,{WARM},format=rgba[bg]",
      "[bg][1:v]overlay[b0]",
      title + "[ttl]",
      "[b0][ttl]overlay=x=(W-w)/2:y=470[b1]"]
gap = 30
x0 = (1080 - 3 * S - 2 * gap) // 2
cur = "b1"
for i, (_, _, cx, cy, side) in enumerate(insets):
    k = i + 2
    fb.append(f"[{k}:v]crop={side}:{side}:{cx}:{cy},scale={S}:{S},{WARM},"
              f"pad={S + 12}:{S + 12}:6:6:color=0xFFC27A,"
              f"drawtext=fontfile={FB}:text='{i + 1}':fontsize=54:fontcolor={INK}"
              f":x=14:y=12:box=1:boxcolor=0xFFC27A:boxborderw=10[i{i}]")
    fb.append(f"[{cur}][i{i}]overlay=x={x0 + i * (S + gap) - 6}:y=1030[c{i}]")
    cur = f"c{i}"
fb.append(f"[{cur}]format=yuv420p")
run(inputs + ["-filter_complex", ";".join(fb), "-frames:v", "1", "-q:v", "2",
              os.path.join(OUT, "kapak_B_dinamik.jpg")])
print("tamam")
