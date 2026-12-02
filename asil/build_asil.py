#!/usr/bin/env python3
"""Aşil tendonu Shorts: tanıtım + risk klibi (2 x 10 sn), 1080x1920.

Kullanım: python3 build_asil.py <tanitim.mp4> <risk.mp4> <cikti.mp4>
Kanal Shorts stili: Montserrat ExtraBold büyük harf; krem + konu renkleri
(tendon = camgöbeği, risk = kırmızı). Yazılar güvenli alanda; yüz göründüğü anlarda yazı ortada.
"""
import os, subprocess, sys
from PIL import ImageFont

C1, C2, OUT = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "lenf-drenaji", "fonts")
FB = os.path.join(FONTS, "Montserrat-800-normal.ttf")
CREAM, CYAN, RED = "0xFFF3E2", "0x8FF3F0", "0xFF5A4A"
WARM = "colortemperature=temperature=5200:mix=0.12,eq=saturation=1.04"
XF = 0.5
MAXW = 960


def esc(s):
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")


def fit(s, size):
    f = ImageFont.truetype(FB, size)
    while f.getlength(s) > MAXW:
        size -= 2
        f = ImageFont.truetype(FB, size)
    return size


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).decode())


def alpha(t0, t1, f=0.3):
    return (f"if(lt(t,{t0}),0,if(lt(t,{t0}+{f}),(t-{t0})/{f},"
            f"if(lt(t,{t1}-{f}),1,if(lt(t,{t1}),({t1}-t)/{f},0))))")


def line(s, t0, t1, size, y, color=CREAM):
    size = fit(s, size)
    return (f"drawtext=fontfile={FB}:text='{esc(s)}':fontsize={size}:fontcolor={color}"
            f":x=(w-tw)/2:y={y}:shadowcolor=black@0.6:shadowx=0:shadowy=4"
            f":alpha='{alpha(t0, t1)}'")


d1, d2 = dur(C1), dur(C2)
s2 = d1 - XF          # 2. klibin başlangıcı (≈9.5)
total = s2 + d2
R = s2 + 3.0          # sıçrama anından hemen önce risk listesi başlar
draws = [WARM,
         # Açılış hook'u (yüz üstte, yazı ortada)
         line("AŞİL TENDONUN", 0, 2.6, 64, 930),
         line("NEDEN KOPAR?", 0, 2.6, 112, 1010, RED),
         # Tanım (kamera bacağa indiğinde, üstte)
         line("VÜCUDUN EN GÜÇLÜ", 4.6, 7.2, 50, 170),
         line("TENDONU", 4.6, 7.2, 84, 235, CYAN),
         line("ONUNLA", 7.2, s2 + 0.3, 50, 170),
         line("YÜRÜR, KOŞAR, ZIPLARIZ", 7.2, s2 + 0.3, 70, 235, CYAN),
         # Riskler (2. klip, sırayla beliren satırlar)
         line("KOPMA RİSKİ", R, s2 + 7.0, 50, 150),
         line("ISINMADAN ANİ SIÇRAMA", R + 0.2, s2 + 7.0, 62, 215, RED),
         line("SIKI BALDIR", R + 1.2, s2 + 7.0, 62, 295, RED),
         line("BAZI İLAÇLAR", R + 2.2, s2 + 7.0, 62, 375, RED),
         # Önlem + kapanış (yüz üstte göründüğü için ortada)
         line("ÖNLEM", s2 + 7.1, total - 1.2, 54, 1020),
         line("ISIN VE ESNE", s2 + 7.1, total - 1.2, 100, 1090, CYAN),
         line("KAYDET", total - 1.2, total + 1, 120, 1040, CYAN),
         "format=yuv420p"]


def shade(cy, half, a):
    return (f"color=black:s=1080x1920:d={total + 1},format=rgba,"
            f"geq=r=0:g=0:b=0:a='max(0\\,{a}*(1-abs(Y-{cy})/{half}))'")


norm = "scale=1080:1920:flags=lanczos,fps=24,format=yuv420p,setpts=PTS-STARTPTS,settb=AVTB"
fc = [
    f"[0:v]{norm}[a]", f"[1:v]{norm}[b]",
    f"[a][b]xfade=transition=fade:duration={XF}:offset={s2:.3f},format=rgba[base]",
    "[2:v]setpts=PTS-STARTPTS[sm]", "[3:v]setpts=PTS-STARTPTS[st]",
    f"[base][sm]overlay=enable='lt(t,2.6)+gte(t,{s2 + 7.0})'[o1]",
    f"[o1][st]overlay=enable='between(t,4.5,{s2 + 7.0})'[o2]",
    "[o2]" + ",".join(draws) + "[v]",
    "[0:a]aresample=48000,asetpts=PTS-STARTPTS[x]",
    "[1:a]aresample=48000,asetpts=PTS-STARTPTS[y]",
    f"[x][y]acrossfade=d={XF},afade=t=out:st={total - 0.6:.3f}:d=0.6,"
    "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[au]",
]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", C1, "-i", C2,
                "-f", "lavfi", "-i", shade(1060, 280, 120),
                "-f", "lavfi", "-i", shade(260, 300, 125),
                "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[au]", "-t", f"{total:.3f}",
                "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-profile:v", "high",
                "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-movflags", "+faststart", OUT], check=True)
print(f"{OUT}  ({total:.1f} sn)")
