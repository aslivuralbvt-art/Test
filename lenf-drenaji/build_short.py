#!/usr/bin/env python3
"""Lenf drenajı Shorts: 3 x 10 sn Gemini klibini 1080x1920 tek videoda birleştirir.

Kullanım: python3 build_short.py <klip1.mp4> <klip2.mp4> <klip3.mp4> <cikti.mp4>

Yazı stili (kanal standardı, kullanıcının kapağından):
- Montserrat ExtraBold, BÜYÜK HARF, ortalı
- Üst/ara satır krem, ana satır konunun rengi (lenf = nane yeşili), alt başlık ince italik krem
- Yazı arkasında keskin bant yok; yumuşak, dikeyde kaybolan koyulaşma
- Shorts güvenli alan: yazılar alttan %30'a ve sağ kenara girmez
"""
import os, subprocess, sys

C1, C2, C3, OUT = sys.argv[1:5]
HERE = os.path.dirname(os.path.abspath(__file__))
FB = os.path.join(HERE, "fonts", "Montserrat-800-normal.ttf")
FI = os.path.join(HERE, "fonts", "Montserrat-600-italic.ttf")
CREAM = "0xFFF3E2"
MINT = "0xA8F0C6"
WARM = "colortemperature=temperature=5200:mix=0.15,eq=saturation=1.04"
XF = 0.5  # klipler arası yumuşak geçiş


def esc(s):
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).decode())


def alpha(t0, t1, f=0.35):
    return (f"if(lt(t,{t0}),0,if(lt(t,{t0}+{f}),(t-{t0})/{f},"
            f"if(lt(t,{t1}-{f}),1,if(lt(t,{t1}),({t1}-t)/{f},0))))")


def line(s, t0, t1, size, y, color=CREAM, font=FB):
    return (f"drawtext=fontfile={font}:text='{esc(s)}':fontsize={size}:fontcolor={color}"
            f":x=(w-tw)/2:y={y}:shadowcolor=black@0.55:shadowx=0:shadowy=4"
            f":alpha='{alpha(t0, t1)}'")


d1, d2, d3 = dur(C1), dur(C2), dur(C3)
s2 = d1 - XF
s3 = s2 + d2 - XF
total = s3 + d3
END = total - 2.6  # kapanış yazısının başlangıcı

# Yazı blokları: (başlangıç, bitiş, merkez y, [(metin, boyut, renk, font, y)])
HOOK = [("LENF SİSTEMİN", 64, CREAM, FB, 930), ("ŞU AN BÖYLE", 96, MINT, FB, 1015),
        ("AKIYOR", 96, MINT, FB, 1120)]
STEPS = [
    (3.0, s2 + 0.2, "1. ADIM", "KÖPRÜCÜK KEMİĞİ"),
    (s2 + 0.4, s3 + 0.2, "2. ADIM", "BOYUN"),
    (s3 + 0.4, END - 0.1, "3. ADIM", "KARIN NEFESİ"),
]
CTA = [("KAYDET", 110, MINT, FB, 960), ("yarın sabah benimle dene", 50, CREAM, FI, 1095)]

draws = [WARM]
for txt, size, col, font, y in HOOK:
    draws.append(line(txt, 0, 3.2, size, y, col, font))
for t0, t1, top, main in STEPS:
    draws.append(line(top, t0, t1, 50, 190, CREAM))
    draws.append(line(main, t0, t1, 80, 255, MINT))
for txt, size, col, font, y in CTA:
    draws.append(line(txt, END, total + 1, size, y, col, font))
draws.append("format=yuv420p")


def shade(cy, half, a_max):
    """Yatayda tam genişlik, dikeyde merkezden kenara yumuşakça kaybolan koyulaşma."""
    return (f"color=black:s=1080x1920:d={total + 1},format=rgba,"
            f"geq=r=0:g=0:b=0:a='max(0\\,{a_max}*(1-abs(Y-{cy})/{half}))'")


norm = "scale=1080:1920:flags=lanczos,fps=24,format=yuv420p,setpts=PTS-STARTPTS,settb=AVTB"
fc = [
    f"[0:v]{norm}[a]", f"[1:v]{norm}[b]", f"[2:v]{norm}[c]",
    f"[a][b]xfade=transition=fade:duration={XF}:offset={s2:.3f}[ab]",
    f"[ab][c]xfade=transition=fade:duration={XF}:offset={s3:.3f}[abc]",
    "[abc]format=rgba[base]",
    # orta blok (hook + kapanış) ve üst blok (adımlar) için yumuşak koyulaşma
    f"[3:v]setpts=PTS-STARTPTS[sh_mid]",
    f"[4:v]setpts=PTS-STARTPTS[sh_top]",
    f"[base][sh_mid]overlay=enable='lt(t,3.2)+gte(t,{END})'[o1]",
    f"[o1][sh_top]overlay=enable='between(t,3,{END - 0.1})'[o2]",
    "[o2]" + ",".join(draws) + "[v]",
    "[0:a]aresample=48000,asetpts=PTS-STARTPTS[x]",
    "[1:a]aresample=48000,asetpts=PTS-STARTPTS[y]",
    "[2:a]aresample=48000,asetpts=PTS-STARTPTS[z]",
    f"[x][y]acrossfade=d={XF}[xy]",
    f"[xy][z]acrossfade=d={XF},afade=t=out:st={total - 0.6:.3f}:d=0.6,"
    "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[au]",
]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", C1, "-i", C2, "-i", C3,
                "-f", "lavfi", "-i", shade(1040, 300, 120),
                "-f", "lavfi", "-i", shade(250, 230, 105),
                "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[au]", "-t", f"{total:.3f}",
                "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",
                "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-movflags", "+faststart", OUT],
               check=True)
print(f"{OUT}  ({total:.1f} sn)")
