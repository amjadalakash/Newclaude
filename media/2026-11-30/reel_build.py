import os, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(os.path.dirname(BASE), "artifact-files", "69a7958d-7f0b-4530-9242-2ccc1704a887")
OUT = os.path.join(BASE, "reels"); os.makedirs(OUT, exist_ok=True)
W, H, FPS, DUR = 1080, 1920, 30, 24.0
N = int(FPS * DUR)
GREEN, GREEN2, GOLD, SAND, DARK, RED, WHITE = (21,71,52), (15,92,77), (200,163,77), (245,241,230), (10,50,37), (226,88,74), (255,255,255)
BPM = 112; BEAT = 60 / BPM

def F(n, s): return ImageFont.truetype(os.path.join(A, "fonts", n), s)
AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

# ---------- static background ----------
bg = Image.new("RGB", (W, H)); d = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(GREEN[i]*(1-t)+GREEN2[i]*t) for i in range(3)))
mark = Image.open(os.path.join(A, "benchmark-logo-mark.png")).convert("RGBA"); mark.thumbnail((900, 900))
wm = Image.new("RGBA", mark.size, (255,255,255,0)); wm.putalpha(mark.getchannel("A").point(lambda v: int(v*0.05)))
logo = Image.open(os.path.join(A, "benchmark-logo-wordmark.png")).convert("RGBA"); logo.thumbnail((360, 110))
card = Image.new("RGBA", (logo.width+52, logo.height+40), (0,0,0,0))
ImageDraw.Draw(card).rounded_rectangle([0,0,card.width-1,card.height-1], 20, fill=SAND+(255,)); card.paste(logo, (26,20), logo)
bigcard = Image.new("RGBA", (logo.width*2+80, logo.height*2+60), (0,0,0,0))
lg2 = logo.resize((logo.width*2, logo.height*2), Image.LANCZOS)
ImageDraw.Draw(bigcard).rounded_rectangle([0,0,bigcard.width-1,bigcard.height-1], 30, fill=SAND+(255,)); bigcard.paste(lg2, (40,30), lg2)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def back(t):
    t = max(0, min(1, t)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

def txt_img(text, font, fill, rtl=True):
    dd = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    kw = dict(direction="rtl", language="ar") if rtl else {}
    l, t, r, b = dd.textbbox((0, 0), text, font=font, **kw)
    im = Image.new("RGBA", (r - l + 20, b - t + 20), (0,0,0,0))
    ImageDraw.Draw(im).text((10 - l, 10 - t), text, font=font, fill=fill, **kw)
    return im

def put(frame, im, cx, cy, alpha=1.0, scale=1.0, right=None):
    if alpha <= 0: return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width*scale)), max(1, int(im.height*scale))), Image.LANCZOS)
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v*alpha)))
    x = (right - im.width) if right is not None else int(cx - im.width/2)
    frame.paste(im, (int(x), int(cy + 170 - im.height/2)), im)

# cached text
T = {}
def ti(key, text, font, fill, rtl=True):
    if key not in T: T[key] = txt_img(text, font, fill, rtl)
    return T[key]

fB = lambda s: F("Cairo-Bold.ttf", s); fS = lambda s: F("Cairo-SemiBold.ttf", s); fR = lambda s: F("Cairo-Regular.ttf", s)
problems = ["وصفات بلا تكلفة محسوبة", "هدر في المطبخ لا يُسجَّل", "أسعار موردين تتغير بصمت"]
fixes = ["تكلفة كل طبق تُحسب تلقائيًا", "جرد يومي يكشف الهدر فورًا", "ربح كل صنف لحظة بلحظة"]

def footer(fr, a):
    if a <= 0: return
    ov = Image.new("RGBA", (W, 170), DARK + (int(255*a),)); dd = ImageDraw.Draw(ov)
    ph = "٠٧٩٢٣٤٤٢٣٤  |  ٠٧٧٥٨٢١٥٤٥"
    dd.text((W/2 - dd.textlength(ph, font=fS(44))/2, 22), ph, font=fS(44), fill=SAND + (int(255*a),))
    w = "benchmark-ta.com"; dd.text((W/2 - dd.textlength(w, font=fR(36))/2, 95), w, font=fR(36), fill=GOLD + (int(255*a),))
    fr.paste(ov, (0, H-170), ov)

def frame(i):
    rt = i / FPS
    t = rt*10.0/18.5 if rt < 18.5 else 10.0 + (rt-18.5)*3.0/5.5
    fr = bg.copy().convert("RGBA")
    # slow drifting watermark
    fr.paste(wm, (int(W - mark.width + 260 + 40*math.sin(t*0.6)), int(H - mark.height - 260)), wm)
    # beat pulse ring
    ph = (t % BEAT) / BEAT
    ring = Image.new("RGBA", (W, H), (0,0,0,0)); rd = ImageDraw.Draw(ring)
    r = 300 + 260*ph; a = int(40*(1-ph))
    rd.ellipse([W/2-r, 1070-r, W/2+r, 1070+r], outline=GOLD+(a,), width=6)
    fr = Image.alpha_composite(fr, ring)
    if True: fr.paste(card, (60, 90), card)
    R = W - 70

    # ---- Scene 1: 0-3.2s hook + counter
    if t < 3.4:
        out = 1 - ease((t - 3.0) / 0.4)
        put(fr, ti("h1", "مطبخك يرمي أرباحك", fB(82), WHITE), W/2, 560, ease(t/0.4)*out, 0.8 + 0.2*back(t/0.5))
        k = ease((t - 0.5) / 1.6); val = int(30 * k)
        num = txt_img(f"{val}".translate(AR) + "٪", fB(190), GOLD)
        pop = 1 + 0.12 * max(0, 1 - abs(t - 2.15) / 0.2) if t > 2.0 else 1
        put(fr, num, W/2, 860, min(1, (t-0.4)/0.3)*out, pop)
        put(fr, ti("h1b", "من تكلفة الطعام تضيع هدرًا؟", fS(72), SAND), W/2, 1110, ease((t-2.2)/0.4)*out)
    # ---- Scene 2: 3.2-6.6 problems
    if 3.2 <= t < 6.8:
        s = t - 3.2; out = 1 - ease((t - 6.4) / 0.4)
        put(fr, ti("h2", "لماذا يحدث؟", fB(96), GOLD), W/2, 520, ease(s/0.35)*out, 0.85+0.15*back(s/0.45))
        for j, p in enumerate(problems):
            st = 0.6 + j*0.65; e = ease((s - st)/0.4)
            if e <= 0: continue
            y = 760 + j*200
            row = Image.new("RGBA", (W-140, 150), (0,0,0,0)); rd = ImageDraw.Draw(row)
            rd.rounded_rectangle([0,0,row.width-1,149], 28, fill=(255,255,255,26), outline=RED+(200,), width=3)
            rd.ellipse([row.width-120, 35, row.width-40, 115], fill=RED)
            rd.line([row.width-100, 55, row.width-60, 95], fill=WHITE, width=9); rd.line([row.width-60, 55, row.width-100, 95], fill=WHITE, width=9)
            tx = ti("p%d" % j, p, fS(54), SAND); row.paste(tx, (row.width-150-tx.width, int(75 - tx.height/2)), tx)
            put(fr, row, W/2 + (1-e)*500, y, e*out)
    # ---- Scene 3: 6.6-10 fixes
    if 6.6 <= t < 10.2:
        s = t - 6.6; out = 1 - ease((t - 9.8) / 0.4)
        put(fr, ti("h3", "الحل مع بنشمارك", fB(96), WHITE), W/2, 500, ease(s/0.35)*out, 0.85+0.15*back(s/0.45))
        put(fr, ti("h3b", "Benchmark ERP على أودو للمطاعم", fS(46), GOLD), W/2, 610, ease((s-0.2)/0.4)*out)
        for j, p in enumerate(fixes):
            st = 0.7 + j*0.6; e = ease((s - st)/0.4)
            if e <= 0: continue
            y = 800 + j*200
            row = Image.new("RGBA", (W-140, 150), (0,0,0,0)); rd = ImageDraw.Draw(row)
            rd.rounded_rectangle([0,0,row.width-1,149], 28, fill=GOLD+(40,), outline=GOLD+(230,), width=3)
            rd.ellipse([row.width-120, 35, row.width-40, 115], fill=GOLD)
            rd.line([row.width-100, 77, row.width-85, 95], fill=DARK, width=10); rd.line([row.width-85, 95, row.width-58, 55], fill=DARK, width=10)
            tx = ti("f%d" % j, p, fS(52), WHITE); row.paste(tx, (row.width-150-tx.width, int(75 - tx.height/2)), tx)
            put(fr, row, W/2, y + (1-e)*120, e*out, 0.9 + 0.1*e)
    # ---- Scene 4: 10-13 CTA
    if t >= 10.0:
        s = t - 10.0
        put(fr, bigcard, W/2, 470, ease(s/0.4), 0.7 + 0.3*back(s/0.5))
        put(fr, ti("c1", "اكشف التكاليف الخفية", fB(80), WHITE), W/2, 800, ease((s-0.3)/0.4))
        put(fr, ti("c2", "تقييم مجاني لمطعمك في دقائق", fS(50), GOLD), W/2, 920, ease((s-0.5)/0.4))
        pulse = 1 + 0.05*math.sin(s*2*math.pi*2) if s > 0.9 else ease((s-0.6)/0.3)
        btn = ti("btn", "benchmark-ta.com/Assesement", fB(48), DARK, rtl=False)
        b = Image.new("RGBA", (btn.width+90, btn.height+50), (0,0,0,0))
        ImageDraw.Draw(b).rounded_rectangle([0,0,b.width-1,b.height-1], b.height//2, fill=GOLD); b.paste(btn, (45, 25), btn)
        put(fr, b, W/2, 1130, ease((s-0.6)/0.3), pulse)
    footer(fr, 1.0 if t < 10 else 1.0)
    return fr.convert("RGB")

import sys; sys.path.insert(0, BASE)
from music_oriental import make_music
wav = os.path.join(OUT, "music.wav")
make_music(wav, DUR, seed=6, maqam="kurd", bpm=BPM, rhythm="malfuf", tonic=261.63, riser_at=DUR-6.5)
# ---------- render ----------
mp4 = os.path.join(OUT, "reel.mp4")
p = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                      "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", mp4],
                     stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
for i in range(N):
    f = frame(i); p.stdin.write(f.tobytes())
    if i in (100, 150, 330, 470, 700): f.save(os.path.join(OUT, f"check_{i:03d}.png"))
p.stdin.close(); p.wait(); print("done", mp4)
