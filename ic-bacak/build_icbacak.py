#!/usr/bin/env python3
"""İç bacak Shorts (tek 10 sn klip + 2. hareket için yeni klipten parça), 1080x1920.

Kullanım: python3 build_icbacak.py <ana_klip.mp4> <hareket2_klip.mp4> <cikti.mp4>
- Ana klip: 0–2.958 (1. hareket) ve 6.458–son (3. hareket + kapanış)
- 2. hareket: yeni klibin 2.8–6.3 sn arası (yan açı, iki ayak birlikte kalkıyor)
- Ses: ana klibin tamamı (konuşma kesintisiz)
Yazı stili: kanal Shorts standardı (Montserrat ExtraBold, krem + konu rengi = kehribar).
"""
import os, subprocess, sys

A, B, OUT = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "lenf-drenaji", "fonts")
FB = os.path.join(FONTS, "Montserrat-800-normal.ttf")
FI = os.path.join(FONTS, "Montserrat-600-italic.ttf")
CREAM, AMBER = "0xFFF3E2", "0xFFC27A"
WARM = "colortemperature=temperature=5200:mix=0.15,eq=saturation=1.04"
CUT1, CUT2 = 2.958, 6.458
B0, B1 = 2.8, 6.3


def esc(s):
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")


def alpha(t0, t1, f=0.25):
    return (f"if(lt(t,{t0}),0,if(lt(t,{t0}+{f}),(t-{t0})/{f},"
            f"if(lt(t,{t1}-{f}),1,if(lt(t,{t1}),({t1}-t)/{f},0))))")


def line(s, t0, t1, size, y, color=CREAM, font=FB):
    return (f"drawtext=fontfile={font}:text='{esc(s)}':fontsize={size}:fontcolor={color}"
            f":x=(w-tw)/2:y={y}:shadowcolor=black@0.6:shadowx=0:shadowy=4"
            f":alpha='{alpha(t0, t1)}'")


dur_a = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "csv=p=0", A]).decode())
total = CUT1 + (B1 - B0) + (dur_a - CUT2)
CTA = total - 1.3

draws = [WARM,
         # açılış hook'u (ortada; kas ışığı henüz başlamadan)
         line("MASANDA OTURURKEN", 0, 1.9, 60, 880),
         line("İÇ BACAK", 0, 1.9, 130, 960, AMBER),
         # hareket etiketleri (üstte, tek satır)
         line("1 · ÇANTANI SIKIŞTIR", 0.2, CUT1, 58, 110, AMBER),
         line("2 · DİZLER BİTİŞİK KALDIR", CUT1, CUT1 + B1 - B0, 54, 110, AMBER),
         line("3 · DIŞA DÖNÜK KALDIR", CUT1 + B1 - B0, CTA, 58, 110, AMBER),
         # kapanış
         line("KAYDET", CTA, total + 1, 120, 900, AMBER),
         line("bugün masanda dene", CTA, total + 1, 52, 1045, CREAM, FI),
         "format=yuv420p"]

norm = "scale=1080:1920:flags=lanczos,fps=24,format=yuv420p,setpts=PTS-STARTPTS"
fc = [
    f"[0:v]trim=0:{CUT1},{norm}[p1]",
    f"[1:v]trim={B0}:{B1},{norm}[p2]",
    f"[0:v]trim={CUT2},{norm}[p3]",
    "[p1][p2][p3]concat=n=3:v=1:a=0,format=rgba[base]",
    # üst yazılar açık duvar önünde okunsun diye yukarıdan aşağı kaybolan hafif koyulaşma
    "[2:v]setpts=PTS-STARTPTS[sh]",
    "[base][sh]overlay," + ",".join(draws) + "[v]",
    f"[0:a]aresample=48000,apad,atrim=0:{total:.3f},afade=t=out:st={total - 0.5:.3f}:d=0.5,"
    "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[au]",
]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", A, "-i", B,
                "-f", "lavfi", "-i", f"color=black:s=1080x1920:d={total + 1},format=rgba,"
                "geq=r=0:g=0:b=0:a='max(0\\,140*(1-Y/330))'",
                "-filter_complex", ";".join(fc),
                "-map", "[v]", "-map", "[au]", "-t", f"{total:.3f}",
                "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-profile:v", "high",
                "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-movflags", "+faststart", OUT], check=True)
print(f"{OUT}  ({total:.1f} sn)")
