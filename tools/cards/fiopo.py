# FIOPO Intelligence: "The Board". A split flap departures board. Slot accents follow FIOPO's own color meanings:
# amber = happened (morning), blue = happening (midday), green = next (evening).
import os
from PIL import Image, ImageDraw
from .common import *

FB, FX, FS, FR = (f"tools/fonts/Inter-{w}.otf" for w in ("Bold", "ExtraBold", "SemiBold", "Regular"))
LOGO = logo_crop("brand/fiopo-intelligence-white-1000.png")
MARK = logo_crop("brand/fiopoin-logo-white-900.png")
BOARD, PANEL, TILE, TILE2, HINGE = (12, 16, 24), (20, 26, 37), (34, 41, 54), (27, 33, 45), (8, 10, 15)
WHITE, MUTE = (240, 243, 247), (138, 150, 170)
ACC = {"morning": (233, 162, 59), "midday": (0, 145, 210), "evening": (140, 198, 63)}
NAME = {"morning": "MORNING", "midday": "MIDDAY", "evening": "EVENING"}
M = 72

def flap(dr, x, y, w, h, ch, color, fpath=FX):
    r = max(4, w // 10)
    dr.rounded_rectangle((x, y, x + w, y + h), r, fill=TILE)
    dr.rounded_rectangle((x, y + h // 2, x + w, y + h), r, fill=TILE2)
    f = font(fpath, int(h * 0.74))
    dr.text((x + w / 2, y + h / 2 + h * 0.02), ch, font=f, fill=color, anchor="mm")
    dr.line((x, y + h // 2, x + w, y + h // 2), fill=HINGE, width=max(2, h // 40))
    for sx in (x + 2, x + w - 6):
        dr.rectangle((sx, y + h // 2 - 5, sx + 4, y + h // 2 + 5), fill=HINGE)

def flaps(dr, x, y, text, tw, th, color, gap=6, fpath=FX):
    for i, ch in enumerate(text):
        flap(dr, x + i * (tw + gap), y, tw, th, ch, color, fpath)
    return x + len(text) * (tw + gap) - gap

def frame(slot, W, H, kicker):
    im = Image.new("RGB", (W, H), BOARD); dr = ImageDraw.Draw(im); acc = ACC[slot]
    dr.rounded_rectangle((24, 24, W - 24, H - 24), 28, fill=PANEL)
    for x in (44, W - 52):
        for y in (44, H - 52): dr.ellipse((x, y, x + 8, y + 8), fill=BOARD)
    paste_w(im, LOGO, M, M, 380)
    # slot name as small flaps, top right
    t = NAME[slot]; tw, th = 34, 50
    flaps(dr, W - M - len(t) * 38 + 4, M - 4, t, tw, th, acc, gap=4, fpath=FX)
    dr.text((M, M + 92), kicker.upper(), font=font(FB, 28), fill=acc)
    return im, dr, M + 150

def footer(im, dr, d, slot, W, H):
    acc = ACC[slot]; y = H - M - 70
    dr.rectangle((M, y - 26, W - M, y - 22), fill=acc)
    dr.text((M, y), d["date_long"], font=font(FR, 28), fill=MUTE)
    dr.text((M, y + 36), "Full story: fiopoin.com", font=font(FB, 32), fill=WHITE)
    paste_w(im, MARK, W - M - 210, y + 2, 210)

def big_flaps(dr, x, y, text, maxw, maxh=300):
    n = len(text); gap = 10
    tw = min(int(maxh / 1.4), (maxw - gap * (n - 1)) // n)
    th = int(tw * 1.4)
    return tw, th

def _card(fmt, d, s, slot, W, H, pad):
    im, dr, y = frame(slot, W, H, s.get("kicker", ""))
    y += pad
    acc = ACC[slot]; IW = W - 2 * M
    if fmt == "number":
        val = s["stat"]["value"]; tw, th = big_flaps(dr, M, y, val, IW, 290)
        flaps(dr, M, y + 10, val, tw, th, acc, gap=10)
        y += th + 50
        y = block(dr, M, y, s["stat"]["label"], font(FS, 44), WHITE, IW, 1.22, 3) + 30
        y = block(dr, M, y, s["headline"], fit(dr, s["headline"], FB, (62, 56), IW, 2), MUTE, IW, 1.12)
    elif fmt == "versus":
        v = s["versus"]
        y = block(dr, M, y, s["headline"], fit(dr, s["headline"], FX, (70, 62, 56), IW, 2), WHITE, IW, 1.1) + 30
        dr.text((M, y), v["title"].upper(), font=font(FB, 26), fill=MUTE); y += 52
        for side in ("a", "b"):
            it = v[side]
            dr.text((M, y + 38), it["label"].upper(), font=font(FB, 34), fill=WHITE if side == "b" else MUTE, anchor="lm")
            txt = it["value"]; tw, th = 64, 90
            flaps(dr, W - M - len(txt) * (tw + 6) + 6, y - 6, txt, tw, th, acc if side == "b" else WHITE, gap=6)
            y += 112
        if v.get("delta"):
            dr.text((M, y + 30), "CHANGE", font=font(FB, 28), fill=MUTE, anchor="lm")
            txt = v["delta"]; tw, th = 48, 66
            flaps(dr, W - M - len(txt) * (tw + 5) + 5, y, txt, tw, th, acc, gap=5); y += 96
        if v.get("note"): y = block(dr, M, y + 10, v["note"], font(FR, 34), MUTE, IW, 1.3, 3)
    elif fmt == "timeline":
        y = block(dr, M, y, s["headline"], fit(dr, s["headline"], FX, (70, 62, 56), IW, 2), WHITE, IW, 1.1) + 26
        dr.text((M, y), "WHEN", font=font(FB, 24), fill=MUTE); dr.text((M + 300, y), "WHAT", font=font(FB, 24), fill=MUTE)
        dr.text((W - M, y), "STATUS", font=font(FB, 24), fill=MUTE, anchor="ra"); y += 44
        for i, it in enumerate(s["timeline"][:5]):
            dr.line((M, y - 10, W - M, y - 10), fill=TILE, width=2)
            flaps(dr, M, y, it["when"].upper()[:7], 34, 50, WHITE if i else acc, gap=4, fpath=FB)
            st = it.get("status", "AHEAD").upper()
            dr.text((W - M, y + 25), st, font=font(FB, 26), fill=acc if i == 0 else MUTE, anchor="rm")
            stw = dr.textlength(st, font=font(FB, 26))
            yy = block(dr, M + 300, y + 6, it["what"], font(FS, 32 - 3 * s.get("_t", 0)), WHITE, IW - 300 - stw - 28, 1.2, 2)
            y = max(y + 74, yy + 22)
    elif fmt == "question":
        q = s["question"]
        y = block(dr, M, y, q["ask"], fit(dr, q["ask"], FX, (76, 68, 60), IW, 4), WHITE, IW, 1.08) + 46
        for letter, ans in (("A", q["a"]), ("B", q["b"])):
            dr.text((M, y - 4), "GATE", font=font(FB, 22), fill=MUTE)
            t = s.get("_t", 0); flap(dr, M, y + 26, 110 - 20 * t, 150 - 30 * t, letter, acc, FX)
            yy = block(dr, M + 150, y + 46, ans, font(FB, 42), WHITE, IW - 150, 1.2, 2)
            y += 210 - 40 * t
        y = block(dr, M, y + 6, q["fact"], font(FR, 30), MUTE, IW, 1.3, 2)
        dr.text((M, y + 14), "Board your answer: A or B in the comments.", font=font(FB, 32), fill=acc); y += 60
    footer(im, dr, d, slot, W, H)
    return im, y

def card(fmt, d, s, slot, W=1080, H=1350):
    for t in (0, 1, 2):
        st = dict(s, _t=t)
        im, end = _card(fmt, d, st, slot, W, H, 0)
        if end <= LIMIT(fmt, H): break
    limit = LIMIT(fmt, H); spare = limit - end
    if spare > 60: im, end = _card(fmt, d, st, slot, W, H, int(spare * PADK(fmt)))
    return im if end <= limit else None

def LIMIT(fmt, H): return H - M - 130
def PADK(fmt): return 0.45
