#!/usr/bin/env python3
"""Shorts #1 — "Kramp mı var? 30 saniye bunu dene" (Video 1, Sahne 4 + 5 + 6), 1080x1920.

Kullanım: python3 shorts_01.py <sahne4.mp4> <sahne5.mp4> <sahne6.mp4> <cikti.mp4>
Konuşan klipler geri oynatılmaz (dudak oynar ama ses olmaz); uzatma için sessiz Sahne 6 kullanılır.
Düzen: bulanık arka plan + ortada kare kırpılmış video + üstte hook, altta adım yazısı.
"""
import subprocess, sys

S4, S5, S6, OUT = sys.argv[1:5]
FL = "/usr/share/fonts/opentype/inter/Inter-Light.otf"
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FM = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
CREAM, TERRA = "0xFFF8EE", "0xC98B6B"
WARM = "colortemperature=temperature=5200:mix=0.15,eq=saturation=1.04"


def esc(s):
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")


def txt(font, text, size, y, color=CREAM, en="1", extra="", raw=False):
    return (f"drawtext=fontfile={font}:text='{text if raw else esc(text)}':fontsize={size}:fontcolor={color}"
            f":x=(w-tw)/2:y={y}:shadowcolor=black@0.45:shadowx=0:shadowy=3:enable='{en}'{extra}")


fc = (
    # Sahne 4: 10 sn olduğu gibi (karakter ortada)
    "[0:v]crop=720:720:280:0,setpts=PTS-STARTPTS[a];"
    # Sahne 5: karakter biraz sağda
    "[1:v]crop=720:720:400:0,setpts=PTS-STARTPTS[b];"
    # Sahne 6: yan yatmış, gözler kapalı, konuşma yok (baş solda)
    "[2:v]crop=720:720:60:0,setpts=PTS-STARTPTS[c];"
    "[a][b][c]concat=n=3:v=1:a=0,fps=30," + WARM + ",split[fg0][bg0];"
    "[bg0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.12[bg];"
    "[fg0]scale=1080:1080:flags=lanczos[fg];"
    "[bg][fg]overlay=0:400,"
    + txt(FB, "Kramp mı var?", 96, 130) + ","
    + txt(FM, "30 saniye bunu dene", 58, 250) + ","
    # adım yazıları (alt bölüm)
    + f"drawbox=x=90:y=1540:w=900:h=110:color={TERRA}@0.92:t=fill:enable='lt(t,10)',"
    + txt(FM, "1. Sıcak su torbası karnına", 52, 1567, "white", "lt(t,10)") + ","
    + f"drawbox=x=90:y=1540:w=900:h=110:color={TERRA}@0.92:t=fill:enable='between(t,10,27)',"
    + txt(FM, "2. Dizlerini çek, hafifçe sallan", 52, 1567, "white", "between(t,10,20)") + ","
    + txt(FM, "3. Yan yat, nefesini yavaşlat", 52, 1567, "white", "between(t,20,27)") + ","
    + txt(FL, "%{eif\\:ceil(30-t)\\:d} sn", 64, 1690, CREAM, "between(t,10,27)", raw=True) + ","
    # kapanış çağrısı
    + f"drawbox=x=90:y=1540:w=900:h=110:color={TERRA}@0.92:t=fill:enable='gte(t,27)',"
    + txt(FM, "Tüm rutin: ilgili videoda", 52, 1567, "white", "gte(t,27)") + ","
    + "format=yuv420p[v];"
    # Ses: üç klibin kendi sesi (Sahne 6 sessiz oda tonu)
    "[0:a]atrim=0:10,asetpts=PTS-STARTPTS[x];[1:a]atrim=0:10,asetpts=PTS-STARTPTS[y];"
    "[2:a]atrim=0:10,asetpts=PTS-STARTPTS[z];"
    "[x][y][z]concat=n=3:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[au]"
)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", S4, "-i", S5, "-i", S6, "-filter_complex", fc,
                "-map", "[v]", "-map", "[au]", "-t", "30", "-c:v", "libx264", "-preset", "slow", "-crf", "19",
                "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
