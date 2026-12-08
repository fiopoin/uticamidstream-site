# Utica Midstream: "The Drawing". Every card is a sheet from an engineering drawing set: grid, sheet frame with
# zone marks, a title block (drawing number = edition, sheet 1, 2 or 3 of 3 by slot). Numbers are dimension callouts,
# versus is two pipes sized to their values, the timeline is a pipeline with valve stations, the question is a tee.
from PIL import Image, ImageDraw
from .common import *

R = "."
HEAD, SANS, SANSM, SANSB, MONO = (f"{R}/tools/fonts/{n}.ttf" for n in
    ("BarlowSemiCondensed-Bold", "IBMPlexSans-Regular", "IBMPlexSans-Medium", "IBMPlexSans-SemiBold", "IBMPlexMono-SemiBold"))
LOCK_W, LOCK_N = logo_crop(f"{R}/brand/um-lockup-white-1200.png"), logo_crop(f"{R}/brand/um-lockup-navy-1200.png")
AMB, AMBINK, GAS, WATER = (245, 176, 0), (143, 94, 0), (62, 142, 208), (46, 143, 214)
# slot sheets: morning blueprint, midday drafting paper, evening night steel
SHEET = {
 "morning": dict(bg=(19, 38, 58), grid=(30, 55, 80), line=(168, 205, 235), ink=(241, 245, 249), mute=(140, 168, 196), acc=AMB, pipe=GAS, dark=True, n=1),
 "midday":  dict(bg=(245, 244, 239), grid=(228, 225, 214), line=(19, 38, 58), ink=(19, 38, 58), mute=(96, 104, 112), acc=AMBINK, pipe=GAS, dark=False, n=2),
 "evening": dict(bg=(24, 30, 38), grid=(36, 44, 54), line=(245, 176, 0), ink=(241, 245, 249), mute=(150, 160, 172), acc=AMB, pipe=AMB, dark=True, n=3),
}
M = 84

def arrow(dr, x, y, dirn, c, s=18):
    if dirn == "r": dr.polygon([(x, y), (x - s, y - s * 0.45), (x - s, y + s * 0.45)], fill=c)
    elif dirn == "l": dr.polygon([(x, y), (x + s, y - s * 0.45), (x + s, y + s * 0.45)], fill=c)
    elif dirn == "d": dr.polygon([(x, y), (x - s * 0.45, y - s), (x + s * 0.45, y - s)], fill=c)

def valve(dr, x, y, c, bg, s=26):
    dr.polygon([(x - s, y - s * 0.7), (x, y), (x - s, y + s * 0.7)], fill=bg, outline=c, width=4)
    dr.polygon([(x + s, y - s * 0.7), (x, y), (x + s, y + s * 0.7)], fill=bg, outline=c, width=4)

def frame(d, slot, W, H, kicker):
    T = SHEET[slot]; im = Image.new("RGB", (W, H), T["bg"]); dr = ImageDraw.Draw(im)
    for x in range(0, W, 36): dr.line((x, 0, x, H), fill=T["grid"], width=1)
    for y in range(0, H, 36): dr.line((0, y, W, y), fill=T["grid"], width=1)
    o = 30; dr.rectangle((o, o, W - o, H - o), outline=T["line"], width=3)
    dr.rectangle((o + 10, o + 10, W - o - 10, H - o - 10), outline=T["line"], width=1)
    zf = font(MONO, 16)
    for i, z in enumerate("ABCD"):  # zone letters
        yy = o + 10 + (H - 2 * o - 20) * (i + 0.5) / 4
        dr.text((o - 0, yy), z, font=zf, fill=T["mute"], anchor="rm"); dr.text((W - o + 4, yy), z, font=zf, fill=T["mute"], anchor="lm")
    for i in range(4):
        xx = o + 10 + (W - 2 * o - 20) * (i + 0.5) / 4
        dr.text((xx, o - 4), str(i + 1), font=zf, fill=T["mute"], anchor="ms")
    paste_w(im, LOCK_W if T["dark"] else LOCK_N, M, M - 6, 300)
    dr.text((W - M, M + 8), f"SHEET {T['n']} OF 3", font=font(MONO, 24), fill=T["acc"], anchor="ra")
    dr.text((W - M, M + 40), kicker.upper(), font=font(MONO, 20), fill=T["mute"], anchor="ra")
    return im, dr, T, M + 140

def title_block(dr, d, T, W, H):
    top = H - M - 108; x0, x1 = M, W - M
    dr.rectangle((x0, top, x1, H - M + 6), fill=T["bg"], outline=T["line"], width=3)
    c1, c2 = x0 + 430, x0 + 680
    for x in (c1, c2): dr.line((x, top, x, H - M + 6), fill=T["line"], width=2)
    mid = top + 57; dr.line((c1, mid, x1, mid), fill=T["line"], width=2)
    lf, vf = font(MONO, 15), font(MONO, 22)
    dr.text((x0 + 18, top + 14), "PROJECT", font=lf, fill=T["mute"])
    dr.text((x0 + 18, top + 40), "uticamidstream.com", font=font(SANSB, 34), fill=T["ink"])
    dr.text((c1 + 14, top + 10), "DWG NO", font=lf, fill=T["mute"]); dr.text((c1 + 14, top + 28), f"UM-{int(d.get('edition', 0)):04d}-{T['n']}", font=vf, fill=T["ink"])
    dr.text((c2 + 14, top + 10), "DATE", font=lf, fill=T["mute"]); dr.text((c2 + 14, top + 28), __import__("datetime").datetime.strptime(d["date"], "%Y-%m-%d").strftime("%b %-d, %Y").upper(), font=vf, fill=T["ink"])
    dr.text((c1 + 14, mid + 8), "SHEET", font=lf, fill=T["mute"]); dr.text((c1 + 14, mid + 26), f"{T['n']} OF 3", font=vf, fill=T["acc"])
    dr.text((c2 + 14, mid + 8), "CHECKED", font=lf, fill=T["mute"]); dr.text((c2 + 14, mid + 26), "SOURCED", font=vf, fill=T["ink"])
    return top

def _card(fmt, d, s, slot, W, H, pad):
    im, dr, T, y = frame(d, slot, W, H, s.get("kicker", "")); y += pad
    IW = W - 2 * M; ink, mute, acc, line = T["ink"], T["mute"], T["acc"], T["line"]
    if fmt == "number":
        dr.text((M, y), "DETAIL A", font=font(MONO, 24), fill=acc); y += 50
        val = s["stat"]["value"]; sz = 380
        while dr.textlength(val, font=font(HEAD, sz)) > IW - 40 and sz > 160: sz -= 10
        vf = font(HEAD, sz); tw = dr.textlength(val, font=vf)
        dr.text((M + 20, y - sz * 0.16), val, font=vf, fill=ink)
        y += int(sz * 0.86)
        # dimension line under the figure
        x0, x1 = M + 20, M + 20 + tw
        for x in (x0, x1): dr.line((x, y - 20, x, y + 44), fill=line, width=2)
        dr.line((x0, y + 26, x1, y + 26), fill=line, width=2); arrow(dr, x0, y + 26, "l", line); arrow(dr, x1, y + 26, "r", line)
        y += 72
        y = block(dr, M, y, s["stat"]["label"], font(SANSM, 40), ink, IW, 1.25, 3) + 26
        y = block(dr, M, y, s["headline"], fit(dr, s["headline"], HEAD, (64, 58), IW, 2), mute, IW, 1.05)
    elif fmt == "versus":
        v = s["versus"]
        y = block(dr, M, y, s["headline"], fit(dr, s["headline"], HEAD, (84, 76, 68), IW, 2), ink, IW, 1.02) + 34
        dr.text((M, y), "SECTION B-B: " + v["title"].upper(), font=font(MONO, 20), fill=mute); y += 56
        top = max(v["a"]["n"], v["b"]["n"]); maxd = 150 - 35 * s.get("_t", 0)
        for k, side in enumerate(("a", "b")):
            it = v[side]; dia = max(26, int(maxd * it["n"] / top))
            dr.text((M + 10, y), it["label"].upper(), font=font(MONO, 22), fill=mute); y += 40
            cy = y + maxd // 2; px0, px1 = M + 10, W - M - 250
            dr.rectangle((px0, cy - dia // 2, px1, cy + dia // 2), fill=T["pipe"] if side == "b" else T["grid"], outline=line, width=3)
            for fx in (px0 + 40, px1 - 40):
                dr.rectangle((fx - 7, cy - dia // 2 - 12, fx + 7, cy + dia // 2 + 12), fill=T["bg"], outline=line, width=3)
            arrow(dr, px1 - 80, cy, "r", T["bg"] if side == "b" else line, 26)
            # tag bubble with value
            bx = W - M - 120
            dr.line((px1, cy, bx - 100, cy), fill=line, width=2)
            vs = 92  # shrink long values so they never run into the pipe
            while vs > 52 and dr.textlength(it["value"], font=font(HEAD, vs)) > (W - M) - px1 - 16: vs -= 4
            dr.text((W - M, cy - 18), it["value"], font=font(HEAD, vs), fill=acc if side == "b" else ink, anchor="rm")
            y += maxd + 40
        if v.get("note"): y = block(dr, M, y, v["note"], font(SANS, 34), mute, IW, 1.3, 3)
    elif fmt == "timeline":
        y = block(dr, M, y, s["headline"], fit(dr, s["headline"], HEAD, (84, 76, 68), IW, 2), ink, IW, 1.02) + 46
        x = M + 40; first = y
        items = s["timeline"][:4]; ys = []
        for i, it in enumerate(items):
            ys.append(y)
            dr.text((M + 110, y - 6), it["when"].upper(), font=font(MONO, 28), fill=acc)
            yy = block(dr, M + 110, y + 36, it["what"], font(SANSM, 38 - 4 * s.get("_t", 0)), ink, IW - 110, 1.22, 2)
            y = yy + 40
        dr.rectangle((x - 9, first, x + 9, ys[-1] + 24), fill=T["pipe"], outline=line, width=2)
        for i, yy in enumerate(ys):
            valve(dr, x, yy + 14, line, T["bg"] if i else acc)
            dr.text((x - 52, yy + 14), f"V{i + 1}", font=font(MONO, 16), fill=mute, anchor="rm") if False else None
        arrow(dr, x, ys[-1] + 60, "d", line, 30)
    elif fmt == "question":
        q = s["question"]
        y = block(dr, M, y, q["ask"], fit(dr, q["ask"], HEAD, (84, 76, 68, 62), IW, 4), ink, IW, 1.02) + 40
        # tee: inlet from the left, branches up to A and down to B
        t = s.get('_t', 0); tx = M + 120; ay = y + 50; by = y + 250 - 40 * t; cy = (ay + by) // 2
        dr.rectangle((M, cy - 14, tx, cy + 14), fill=T["pipe"], outline=line, width=2)
        dr.rectangle((tx - 14, ay, tx + 14, by), fill=T["pipe"], outline=line, width=2)
        for yy, letter, ans in ((ay, "A", q["a"]), (by, "B", q["b"])):
            dr.rectangle((tx, yy - 14, tx + 90, yy + 14), fill=T["pipe"], outline=line, width=2)
            valve(dr, tx + 60, yy, line, T["bg"], 20)
            bx = tx + 110
            dr.ellipse((bx, yy - 42, bx + 84, yy + 42), fill=T["bg"], outline=acc, width=5)
            dr.text((bx + 42, yy + 2), letter, font=font(HEAD, 60), fill=acc, anchor="mm")
            block(dr, bx + 110, yy - 28, ans, font(SANSB, 40), ink, IW - (bx + 110 - M), 1.2, 2)
        y = by + 80
        y = block(dr, M, y, q["fact"], font(SANS, 30), mute, IW, 1.3, 2)
        dr.text((M, y + 12), "Pick a branch: A or B in the comments.", font=font(SANSB, 32), fill=acc); y += 60
    title_block(dr, d, T, W, H)
    return im, y

def card(fmt, d, s, slot, W=1080, H=1350):
    for t in (0, 1, 2):
        st = dict(s, _t=t)
        im, end = _card(fmt, d, st, slot, W, H, 0)
        if end <= LIMIT(fmt, H): break
    limit = LIMIT(fmt, H); spare = limit - end
    if spare > 60: im, end = _card(fmt, d, st, slot, W, H, int(spare * PADK(fmt)))
    return im if end <= limit else None

def LIMIT(fmt, H): return H - M - 150
def PADK(fmt): return 0.45
