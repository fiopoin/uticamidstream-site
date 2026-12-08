# Water Capital Wire: "The Waterline". Water fills every card. The big number is half submerged, versus is two tanks
# filled to their levels, the timeline climbs a river gauge staff, the question is two drops.
import math, os
from PIL import Image, ImageDraw
from .common import *

SERIF = "tools/fonts/newsreader-latin-700-normal.ttf"
SANS, SANSM, SANSB, SANSX = (f"tools/fonts/archivo-latin-{w}-normal.ttf" for w in (400, 600, 700, 800))
LOCK = logo_crop("brand/wcw-lockup-white-1200.png")
MAST, BLUE, BLUEINK, PURPLE, GREEN, ORANGE = (11, 26, 43), (46, 155, 230), (31, 111, 209), (122, 60, 194), (140, 198, 63), (233, 162, 59)
WHITE = (255, 255, 255)
SKY = {
 "morning":   dict(sky=(232, 244, 252), ink=(11, 26, 43), mute=(70, 96, 120), top=BLUE, deep=BLUEINK, acc=BLUEINK, wacc=WHITE, label="MORNING: THE WIRE"),
 "afternoon": dict(sky=(244, 246, 238), ink=(11, 26, 43), mute=(88, 100, 90), top=(79, 160, 120), deep=(22, 92, 110), acc=(79, 143, 31), wacc=WHITE, label="AFTERNOON: THE CAPITAL"),
 "evening":   dict(sky=(11, 26, 43), ink=(244, 246, 250), mute=(150, 170, 192), top=PURPLE, deep=(28, 30, 80), acc=ORANGE, wacc=ORANGE, label="EVENING: THE WORLD"),
}
M = 80; MH = 150

def wave_poly(W, H, yw, amp=14, per=260, phase=0):
    pts = [(x, yw + amp * math.sin(2 * math.pi * x / per + phase)) for x in range(0, W + 10, 10)]
    return pts + [(W, H), (0, H)]

def water(im, W, H, yw, T, amp=14):
    g = Image.new("RGB", (W, H), T["top"]); gd = ImageDraw.Draw(g)
    for y in range(int(yw - amp), H):
        t = min(1, max(0, (y - yw) / max(1, H - yw))); gd.line((0, y, W, y), fill=mix(T["top"], T["deep"], t))
    mask = Image.new("L", (W, H), 0); md = ImageDraw.Draw(mask)
    md.polygon(wave_poly(W, H, yw, amp), fill=255)
    im.paste(g, (0, 0), mask)
    dr = ImageDraw.Draw(im)
    dr.line(wave_poly(W, H, yw - 18, amp * 0.6, 200, 1.3)[:-2], fill=mix(T["top"], WHITE, 0.45) if T["sky"][0] > 100 else mix(T["sky"], T["top"], 0.6), width=3)
    return mask

def frame(slot, W, H):
    T = SKY[slot]; im = Image.new("RGB", (W, H), T["sky"]); dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, W, MH), fill=MAST)
    paste_w(im, LOCK, M, (MH - 64) // 2, 384)
    dr.text((W - M, MH // 2), T["label"], font=font(SANSX, 24), fill=ORANGE, anchor="rm")
    for i, c in enumerate((BLUE, BLUE, PURPLE, PURPLE, GREEN)):
        dr.rectangle((i * W // 5, MH, (i + 1) * W // 5, MH + 8), fill=c)
    return im, dr, T, MH + 70

def footer(dr, d, W, H):
    dr.text((M, H - M - 60), d["date_long"], font=font(SANS, 28), fill=(220, 232, 244))
    dr.text((M, H - M - 22), "watercapitalwire.com", font=font(SANSX, 36), fill=WHITE)

def drop(cx, cy, r):
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(-50, 231, 10)]
    return pts + [(cx, cy - 2.1 * r)]

def _card(fmt, d, s, slot, W, H, pad):
    im, dr, T, y = frame(slot, W, H); y += pad
    IW = W - 2 * M; ink, mute, acc = T["ink"], T["mute"], T["acc"]
    if fmt == "number":
        y += 60
        val = s["stat"]["value"]; sz = 420
        while dr.textlength(val, font=font(SERIF, sz)) > IW and sz > 160: sz -= 10
        vf = font(SERIF, sz); bb = dr.textbbox((M, y), val, font=vf)
        yw = (bb[1] + bb[3]) // 2 + 10
        mask = water(im, W, H, yw, T, 16); dr = ImageDraw.Draw(im)
        dr.text((M, y), val, font=vf, fill=ink)
        lay = Image.new("L", (W, H), 0); ImageDraw.Draw(lay).text((M, y), val, font=vf, fill=255)
        from PIL import ImageChops
        im.paste(Image.new("RGB", (W, H), T["wacc"] if slot != "evening" else ORANGE), (0, 0), ImageChops.multiply(lay, mask))
        y = bb[3] + 50
        y = block(dr, M, y, s["stat"]["label"], font(SANSB, 42), WHITE, IW, 1.25, 3) + 26
        y = block(dr, M, y, s["headline"], fit(dr, s["headline"], SERIF, (62, 56), IW, 2), mix(WHITE, T["top"], 0.25), IW, 1.1)
    else:
        water(im, W, H, H - 215, T, 12); dr = ImageDraw.Draw(im)
    if fmt == "versus":
        v = s["versus"]
        y = block(dr, M, y, s["headline"], fit(dr, s["headline"], SERIF, (78, 70, 62), IW, 2), ink, IW, 1.08) + 20
        dr.text((M, y), v["title"].upper(), font=font(SANSX, 22), fill=mute); y += 70
        th = 400 - 80 * s.get("_t", 0); tw = (IW - 80) // 2; top = max(v["a"]["n"], v["b"]["n"])
        for k, side in enumerate(("a", "b")):
            it = v[side]; x = M + k * (tw + 80)
            lvl = int((th - 40) * it["n"] / top)
            yt = y + 110
            dr.text((x + tw / 2, y + 40), it["value"], font=font(SERIF, 104), fill=acc if side == "b" else ink, anchor="mm")
            tank = Image.new("RGB", (tw, th), T["sky"]); tm = Image.new("L", (tw, th), 0)
            ImageDraw.Draw(tm).polygon(wave_poly(tw, th, th - lvl, 8, 140, k), fill=255)
            tank.paste(Image.new("RGB", (tw, th), T["top"] if side == "b" else mix(T["top"], T["sky"], 0.45)), (0, 0), tm)
            im.paste(tank, (x, yt)); dr = ImageDraw.Draw(im)
            dr.rounded_rectangle((x, yt, x + tw, yt + th), 18, outline=ink, width=5)
            dr.text((x + 24, yt + th - 54), it["label"].upper(), font=font(SANSX, 26), fill=WHITE)
        y += 110 + th + 34
        if v.get("note"): y = block(dr, M, y, v["note"], font(SANSM, 32), mute, IW, 1.3, 2)
    elif fmt == "timeline":
        y = block(dr, M, y, s["headline"], fit(dr, s["headline"], SERIF, (78, 70, 62), IW, 2), ink, IW, 1.08) + 50
        sx = M; first = y; items = s["timeline"][:4]
        for i, it in enumerate(items):
            dr.text((M + 110, y - 4), it["when"].upper(), font=font(SANSX, 28), fill=acc)
            yy = block(dr, M + 110, y + 38, it["what"], font(SANSM, 38 - 4 * s.get("_t", 0)), ink, IW - 110, 1.22, 2)
            dr.ellipse((sx + 52, y + 6, sx + 76, y + 30), fill=acc)
            y = yy + 40
        # gauge staff
        for k, yy in enumerate(range(first - 10, y - 20, 24)):
            dr.rectangle((sx, yy, sx + 22, yy + 24), fill=ink if k % 2 == 0 else T["sky"], outline=ink, width=2)
            if k % 2 == 0: dr.rectangle((sx + 22, yy, sx + 40, yy + 6), fill=ink)
    elif fmt == "question":
        q = s["question"]
        y = block(dr, M, y, q["ask"], fit(dr, q["ask"], SERIF, (80, 72, 64, 58), IW, 4), ink, IW, 1.08) + 60
        for letter, ans, col in (("A", q["a"], BLUE), ("B", q["b"], GREEN if slot != "evening" else ORANGE)):
            t = s.get("_t", 0); cx, cy, r = M + 64, y + 100 - 15 * t, 62 - 10 * t
            dr.polygon(drop(cx, cy, r), fill=col)
            dr.text((cx, cy + 4), letter, font=font(SANSX, 64), fill=WHITE, anchor="mm")
            block(dr, M + 170, cy - 32, ans, font(SANSB, 42), ink, IW - 170, 1.2, 2)
            y += 210 - 40 * t
        y = block(dr, M, y, q["fact"], font(SANS, 30), mute, IW, 1.3, 2)
        dr.text((M, y + 12), "Make a splash: A or B in the comments.", font=font(SANSX, 32), fill=acc); y += 60
    footer(dr, d, W, H)
    return im, y

def card(fmt, d, s, slot, W=1080, H=1350):
    for t in (0, 1, 2):
        st = dict(s, _t=t)
        im, end = _card(fmt, d, st, slot, W, H, 0)
        if end <= LIMIT(fmt, H): break
    limit = LIMIT(fmt, H); spare = limit - end
    if spare > 60: im, end = _card(fmt, d, st, slot, W, H, int(spare * PADK(fmt)))
    return im if end <= limit else None

def LIMIT(fmt, H): return (H - M - 130) if fmt == "number" else (H - 270)
def PADK(fmt): return 0.3 if fmt == "number" else 0.45
