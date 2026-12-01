#!/usr/bin/env python3
"""Lenf drenajı Shorts: 3 x 10 sn Gemini klibini 1080x1920 tek videoda birleştirir.

Kullanım: python3 build_short.py <klip1.mp4> <klip2.mp4> <klip3.mp4> <cikti.mp4>
Kanal stili: hafif sıcak filtre, Inter Light krem yazılar, -16 LUFS.
Yazılar Shorts arayüzüne çarpmasın diye üst-orta bölgede (sağdaki butonlar ve alttaki
başlık alanı boş bırakılır).
"""
import subprocess, sys

C1, C2, C3, OUT = sys.argv[1:5]
FONT_L = "/usr/share/fonts/opentype/inter/Inter-Light.otf"
FONT_M = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
CREAM = "0xFFF8EE"
WARM = "colortemperature=temperature=5200:mix=0.15,eq=saturation=1.04"
XF = 0.5  # klipler arası yumuşak geçiş


def esc(s):
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).decode())


def fade_alpha(t0, t1, f=0.4):
    return (f"if(lt(t,{t0}),0,if(lt(t,{t0}+{f}),(t-{t0})/{f},"
            f"if(lt(t,{t1}-{f}),1,if(lt(t,{t1}),({t1}-t)/{f},0))))")


def text(s, t0, t1, size, y, font=FONT_L, box=False):
    b = ":box=1:boxcolor=black@0.22:boxborderw=22" if box else ""
    return (f"drawtext=fontfile={font}:text='{esc(s)}':fontsize={size}:fontcolor={CREAM}"
            f":x=(w-tw)/2:y={y}:shadowcolor=black@0.45:shadowx=0:shadowy=3{b}"
            f":alpha='{fade_alpha(t0, t1)}'")


d1, d2, d3 = dur(C1), dur(C2), dur(C3)
s2 = d1 - XF            # 2. klibin videodaki başlangıcı
s3 = s2 + d2 - XF       # 3. klibin başlangıcı
total = s3 + d3

norm = "scale=1080:1920:flags=lanczos,fps=24,format=yuv420p,setpts=PTS-STARTPTS,settb=AVTB"
fc = [
    f"[0:v]{norm}[a]", f"[1:v]{norm}[b]", f"[2:v]{norm}[c]",
    f"[a][b]xfade=transition=fade:duration={XF}:offset={s2:.3f}[ab]",
    f"[ab][c]xfade=transition=fade:duration={XF}:offset={s3:.3f}[abc]",
    "[abc]" + ",".join([
        WARM,
        # Açılış hook'u (ilk 3 sn)
        text("Lenf sistemin şu an böyle akıyor", 0, 3.2, 62, 250, FONT_M, box=True),
        # Adım etiketleri
        text("1. Adım: Köprücük kemiği", 3.0, s2 + 0.2, 46, 250, FONT_M, box=True),
        text("2. Adım: Boyun", s2 + 0.4, s3 + 0.2, 46, 250, FONT_M, box=True),
        text("3. Adım: Karın nefesi", s3 + 0.4, total - 2.6, 46, 250, FONT_M, box=True),
        # Kapanış CTA
        text("Kaydet, sabah dene", total - 2.4, total + 1, 62, 250, FONT_M, box=True),
        "format=yuv420p",
    ]) + "[v]",
    "[0:a]aresample=48000,asetpts=PTS-STARTPTS[x]",
    "[1:a]aresample=48000,asetpts=PTS-STARTPTS[y]",
    "[2:a]aresample=48000,asetpts=PTS-STARTPTS[z]",
    f"[x][y]acrossfade=d={XF}[xy]",
    f"[xy][z]acrossfade=d={XF},afade=t=out:st={total - 0.6:.3f}:d=0.6,"
    "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[au]",
]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", C1, "-i", C2, "-i", C3,
                "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[au]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",
                "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-movflags", "+faststart", OUT],
               check=True)
print(f"{OUT}  ({total:.1f} sn)")
