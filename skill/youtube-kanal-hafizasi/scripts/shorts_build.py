#!/usr/bin/env python3
"""Shorts kurgusu: dikey klipleri birleştirir, kelime kelime karaoke altyazı (beyaz -> altın sarısı) ekler.

Kullanım:
  python3 shorts_build.py cikti.mp4 klip1.mp4 klip2.mp4 ... [--title "İNCE ÇİZGİLERİ|ÜTÜLE!"] [--fontsdir DIR]

Gerekenler: ffmpeg, `pip install faster-whisper numpy`, Montserrat ExtraBold (800) TTF fontsdir içinde.
Font yoksa: `npm pack @fontsource/montserrat@5` -> latin + latin-ext 800 woff'larını fontTools ile tek TTF'e birleştir.
Düzeltmeler: FIX sözlüğüne Whisper'ın yanlış yazdığı kelimeleri ekle (ör. nazolabiyel -> nazolabial).
"""
import argparse, json, subprocess, tempfile, os
import numpy as np

FIX = {"nazolabiyel": "nazolabial", "rutinini": "rutinine"}
CAP_SIZE, TITLE_SIZE, TITLE_BIG, TITLE_DUR = 122, 168, 240, 2.6
GOLD, WHITE, SHADOW = "&H0033CCFF", "&H00FFFFFF", "&H45101820"   # ASS renkleri (BBGGRR)

def up(s): return s.replace("i", "İ").replace("ı", "I").upper()
def ts(t):
    t = max(t, 0); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def dur(f):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))

def transcribe(clips):
    from faster_whisper import WhisperModel
    m = WhisperModel("medium", device="cpu", compute_type="int8")
    out, off = [], 0.0
    for c in clips:
        raw = subprocess.check_output(["ffmpeg","-v","error","-i",c,"-ac","1","-ar","16000","-f","f32le","-"])
        segs, _ = m.transcribe(np.frombuffer(raw, np.float32), language="tr", word_timestamps=True)
        ws = [[w.word.strip(), w.start + off, w.end + off] for s in segs for w in s.words]
        out.append(ws); off += dur(c)
    return out, off

def chunks_of(words):
    res = []
    for ws in words:
        cur = []
        for k, (w, s, e) in enumerate(ws):
            core = w.strip(".,?!").lower()
            if core in FIX: w = w.lower().replace(core, FIX[core])
            cur.append([up(w if w.endswith(("?", "!")) else w.strip(".,")), s, e])
            nxt = ws[k+1] if k+1 < len(ws) else None
            L = len(" ".join(x[0] for x in cur))
            if (w[-1] in ".,?!" or len(cur) >= 3 or nxt is None or nxt[1]-e > 0.25
                    or L + 1 + len(nxt[0].strip(".,?!")) > 16):
                res.append(cur); cur = []
    return res

def ass(chunks, total, title):
    ev = []
    for i, c in enumerate(chunks):
        st = c[0][1]
        nx = chunks[i+1][0][1] if i+1 < len(chunks) else None
        en = min(nx if nx and nx - c[-1][2] < 0.6 else c[-1][2] + 0.35, total)
        t, parts = st, []
        for w, s, e in c:
            parts.append(f"{{\\k{int(round((e-t)*100))}}}{w}"); t = e
        txt = " ".join(parts); pop = r"{\fscx88\fscy88\t(0,90,\fscx100\fscy100)}"
        ev.append(f"Dialogue: 0,{ts(st)},{ts(en)},Shadow,,0,0,0,,{{\\blur12}}{pop}{txt}")
        ev.append(f"Dialogue: 1,{ts(st)},{ts(en)},Cap,,0,0,0,,{pop}{txt}")
    if title:
        a, b = title.split("|")
        for lay, sty in ((2, "TitleSh"), (3, "Title")):
            bl = "\\blur14" if sty == "TitleSh" else ""
            ev.append(f"Dialogue: {lay},{ts(0)},{ts(TITLE_DUR)},{sty},,0,0,0,,{{{bl}\\fad(0,300)\\pos(540,290)}}{a}")
            col = "" if sty == "TitleSh" else f"\\c{GOLD}"
            ev.append(f"Dialogue: {lay},{ts(0)},{ts(TITLE_DUR)},{sty},,0,0,0,,{{{bl}{col}\\fad(0,300)\\pos(540,500)\\fs{TITLE_BIG}}}{b}")
    F = "Montserrat ExtraBold"
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{F},{CAP_SIZE},{GOLD},{WHITE},&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,0,0,2,50,50,540,1
Style: Shadow,{F},{CAP_SIZE},{SHADOW},{SHADOW},{SHADOW},&H00000000,0,0,0,0,100,100,1,0,1,10,0,2,50,50,540,1
Style: Title,{F},{TITLE_SIZE},{WHITE},{WHITE},&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,0,0,5,40,40,0,1
Style: TitleSh,{F},{TITLE_SIZE},{SHADOW},{SHADOW},{SHADOW},&H00000000,0,0,0,0,100,100,1,0,1,12,0,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("clips", nargs="+")
    ap.add_argument("--title", default=None, help='"ÜST SATIR|ALTIN SATIR"')
    ap.add_argument("--fontsdir", default=".")
    a = ap.parse_args()
    words, total = transcribe(a.clips)
    ch = chunks_of(words)
    for c in ch: print(" ".join(w for w, _, _ in c))
    tmp = tempfile.mkdtemp(); sub = os.path.join(tmp, "subs.ass")
    open(sub, "w").write(ass(ch, total, a.title))
    json.dump(words, open(os.path.splitext(a.out)[0] + "_kelimeler.json", "w"), ensure_ascii=False)
    n = len(a.clips); ins = sum((["-i", c] for c in a.clips), [])
    cat = "".join(f"[{i}:v][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a];"
    fc = (cat + "[v]scale=1080:1920:flags=lanczos,colorbalance=rs=0.04:gs=0.01:bs=-0.04:rm=0.03:bm=-0.03,"
          f"eq=saturation=1.05,ass={sub}:fontsdir={a.fontsdir},format=yuv420p[vo];"
          "[a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[ao]")
    subprocess.check_call(["ffmpeg","-v","error","-y",*ins,"-filter_complex",fc,"-map","[vo]","-map","[ao]",
        "-c:v","libx264","-preset","slow","-crf","18","-r","24","-c:a","aac","-b:a","192k","-movflags","+faststart",a.out])

if __name__ == "__main__":
    main()
