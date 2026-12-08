# Story formats for the social cards (Raj, Dec 7, 2026: "they look copy paste each day; try new ways").
# Each format is a different composition, not a recolor: a giant number, a head to head comparison,
# a dated timeline, a reader question with two answers, a pull quote. The site's build.py passes a
# theme (fonts, colors, logo and footer callables) so the same code serves every brand.
#
# A slot picks its format with "format" in the content JSON. Without it, pick_format() chooses from the
# formats whose data exists, rotating by date so the three slots of a day never share a format and a
# slot never repeats yesterday's. Every number on a card comes from the content JSON; nothing is made up.
import re
from datetime import datetime
from PIL import Image, ImageDraw

FORMATS = ("number", "versus", "timeline", "question", "quote", "classic")
NUM = re.compile(r"[€$£]?\d[\d,.]*\s?(?:%|bn|billion|million|B|M|K|GW|MW|GWh|Mt|Bcf/d|MMcf/d|b/d|mtpa|bcm|km|t)?")


def wrap(dr, text, font, width):
    words, lines, cur = str(text).split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if dr.textlength(t, font=font) <= width: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines


def block(dr, x, y, text, font, fill, width, lead=1.18, maxl=None):
    ls = wrap(dr, text, font, width)
    if maxl: ls = ls[:maxl]
    for line in ls:
        dr.text((x, y), line, font=font, fill=fill); y += int(font.size * lead)
    return y


def fit(dr, text, T, face, sizes, width, maxl):
    for sz in sizes:
        f = T["F"](face, int(sz * T.get("_c", 1)))
        if len(wrap(dr, text, f, width)) <= maxl: return f
    return T["F"](face, int(sizes[-1] * T.get("_c", 1)))


def S(T, n): return max(12, int(n * T.get("_c", 1)))


def stat_of(s):
    if s.get("stat"): return s["stat"]["value"], s["stat"].get("label", "")
    for p in s.get("points", []):
        m = NUM.search(p)
        if m and len(m.group().strip()) >= 2 and not re.fullmatch(r"(19|20)\d\d", m.group().strip()):
            return m.group().strip(), p
    return None, None


def tag(dr, T, x, y, text, fill):
    f = T["F"](T["label"], S(T, 30))
    dr.text((x, y), text.upper() if T.get("upper", True) else text, font=f, fill=fill)
    return y + 56


# 1. NUMBER: one figure fills the card. No bullets.
def f_number(im, dr, d, s, T, W, H, M, pad):
    val, lab = stat_of(s)
    if not val: return None
    y = M + T["logo"](im, M, M, S(T, 400)) + S(T, 60) + pad
    y = tag(dr, T, M, y, s["kicker"], T["acc"])
    size = S(T, 420)
    while dr.textlength(val, font=T["F"](T["head"], size)) > W - 2 * M and size > 140: size -= 10
    vf = T["F"](T["head"], size)
    dr.text((M - 8, y - int(size * 0.18)), val, font=vf, fill=T["acc"]); y += int(size * 0.92)
    dr.rectangle((M, y, M + 200, y + 12), fill=T["acc2"]); y += 48
    y = block(dr, M, y, lab or "", T["F"](T["bodyM"], S(T, 46)), T["fg"], W - 2 * M, 1.25, maxl=3) + 40
    hf = fit(dr, s["headline"], T, T["head"], (72, 64, 58), W - 2 * M, 2)
    y = block(dr, M, y, s["headline"], hf, T["mute"], W - 2 * M, 1.08)
    return y


# 2. VERSUS: two values head to head with bars scaled to each other.
def f_versus(im, dr, d, s, T, W, H, M, pad):
    v = s.get("versus")
    if not v or "a" not in v or "b" not in v: return None
    y = M + T["logo"](im, M, M, S(T, 400)) + S(T, 60) + pad
    y = tag(dr, T, M, y, s["kicker"], T["acc"])
    hf = fit(dr, s["headline"], T, T["head"], (86, 76, 66), W - 2 * M, 3)
    y = block(dr, M, y, s["headline"], hf, T["fg"], W - 2 * M, 1.06) + 40
    if v.get("title"):
        dr.text((M, y), v["title"], font=T["F"](T["bodyB"], S(T, 32)), fill=T["mute"]); y += 64
    a, b = v["a"], v["b"]
    na, nb = float(a.get("n", 0) or 0), float(b.get("n", 0) or 0)
    top = max(na, nb, 1e-9)
    for side, n, col in ((a, na, T["acc2"]), (b, nb, T["acc"])):
        dr.text((M, y), side["label"], font=T["F"](T["bodyM"], S(T, 38)), fill=T["fg"])
        vf = T["F"](T["head"], S(T, 96))
        tw = dr.textlength(side["value"], font=vf)
        dr.text((W - M - tw, y - 34), side["value"], font=vf, fill=col)
        y += 78
        bw = int((W - 2 * M) * (n / top)) if top else 0
        dr.rectangle((M, y, W - M, y + 26), fill=T["line"])
        dr.rectangle((M, y, M + max(bw, 8), y + 26), fill=col)
        y += 70
    if v.get("note"):
        y = block(dr, M, y + 6, v["note"], T["F"](T["body"], S(T, 36)), T["mute"], W - 2 * M, 1.3, maxl=3)
    return y


# 3. TIMELINE: three or four dated steps on a vertical rail.
def f_timeline(im, dr, d, s, T, W, H, M, pad):
    tl = s.get("timeline") or []
    if len(tl) < 3: return None
    tl = tl[:4]
    y = M + T["logo"](im, M, M, S(T, 400)) + S(T, 60) + pad
    y = tag(dr, T, M, y, s["kicker"], T["acc"])
    hf = fit(dr, s["headline"], T, T["head"], (84, 74, 64), W - 2 * M, 3)
    y = block(dr, M, y, s["headline"], hf, T["fg"], W - 2 * M, 1.06) + 56
    x0 = M + 18; first = y
    for i, it in enumerate(tl):
        dr.ellipse((x0 - 18, y + 4, x0 + 18, y + 40), fill=T["acc"] if i == 0 else T["bg"], outline=T["acc"], width=6)
        dr.text((M + 70, y), it["when"].upper(), font=T["F"](T["mono"], S(T, 34)), fill=T["acc"])
        y = block(dr, M + 70, y + 50, it["what"], T["F"](T["bodyM"], S(T, 40)), T["fg"], W - 2 * M - 70, 1.25, maxl=3) + 34
    dr.line((x0, first + 44, x0, y - 60), fill=T["acc"], width=4)
    return y


# 4. QUESTION: a real question to the reader with two answers. Built for comments.
def f_question(im, dr, d, s, T, W, H, M, pad):
    q = s.get("question")
    if not q or not q.get("ask") or not q.get("a") or not q.get("b"): return None
    y = M + T["logo"](im, M, M, S(T, 400)) + S(T, 60) + pad
    y = tag(dr, T, M, y, s["kicker"], T["acc"])
    r = S(T, 56)
    dr.ellipse((M, y, M + 2 * r, y + 2 * r), fill=T["acc"])
    dr.text((M + r, y + r), "?", font=T["F"](T["head"], S(T, 84)), fill=T["bg"], anchor="mm")
    y += 2 * r + S(T, 36)
    qf = fit(dr, q["ask"], T, T["head"], (92, 82, 72, 64), W - 2 * M, 4)
    y = block(dr, M, y, q["ask"], qf, T["fg"], W - 2 * M, 1.06) + 50
    for letter, ans, col in (("A", q["a"], T["acc2"]), ("B", q["b"], T["acc"])):
        lines = wrap(dr, ans, T["F"](T["bodyM"], S(T, 40)), W - 2 * M - 140)[:2]
        bh = 44 + 52 * len(lines)
        dr.rounded_rectangle((M, y, W - M, y + bh), 18, outline=col, width=4)
        dr.text((M + 34, y + bh // 2), letter, font=T["F"](T["head"], S(T, 64)), fill=col, anchor="lm")
        yy = y + 22
        for line in lines:
            dr.text((M + 120, yy), line, font=T["F"](T["bodyM"], S(T, 40)), fill=T["fg"]); yy += 52
        y += bh + 24
    fact = q.get("fact") or (s.get("points") or [""])[0]
    y = block(dr, M, y + 14, fact, T["F"](T["body"], S(T, 36)), T["mute"], W - 2 * M, 1.3, maxl=2)
    dr.text((M, y + 16), "Answer A or B in the comments.", font=T["F"](T["bodyB"], S(T, 36)), fill=T["fg"])
    return y + 70


# 5. QUOTE: one short, attributed line, set large.
def f_quote(im, dr, d, s, T, W, H, M, pad):
    q = s.get("quote")
    if not q or not q.get("text") or not q.get("who"): return None
    y = M + T["logo"](im, M, M, S(T, 400)) + S(T, 60) + pad
    y = tag(dr, T, M, y, s["kicker"], T["acc"])
    dr.text((M - 6, y - S(T, 40)), "“", font=T["F"](T["bodyB"], S(T, 220)), fill=T["acc"])
    y += S(T, 150)
    qf = fit(dr, q["text"], T, T["quote"], (84, 76, 68, 60), W - 2 * M, 5)
    y = block(dr, M, y, q["text"], qf, T["fg"], W - 2 * M, 1.14) + 40
    dr.rectangle((M, y, M + 90, y + 8), fill=T["acc2"]); y += 36
    dr.text((M, y), q["who"], font=T["F"](T["bodyB"], S(T, 40)), fill=T["fg"]); y += 54
    if q.get("role"):
        y = block(dr, M, y, q["role"], T["F"](T["body"], S(T, 34)), T["mute"], W - 2 * M, 1.3, maxl=2)
    hf = T["F"](T["bodyM"], S(T, 38))
    y = block(dr, M, y + 40, s["headline"], hf, T["mute"], W - 2 * M, 1.3, maxl=3)
    return y


RENDER = {"number": f_number, "versus": f_versus, "timeline": f_timeline, "question": f_question, "quote": f_quote}


def available(s):
    out = []
    if s.get("quote", {}).get("text"): out.append("quote")
    if s.get("question", {}).get("ask"): out.append("question")
    if s.get("versus"): out.append("versus")
    if len(s.get("timeline") or []) >= 3: out.append("timeline")
    if stat_of(s)[0]: out.append("number")
    out.append("classic")
    return out


ORDER = ("number", "timeline", "classic", "versus", "question", "quote")
SLOT_K = {"morning": 0, "midday": 1, "evening": 2}


def pick_formats(d, slots):
    """slots: {slot: s}. Returns {slot: format}. An explicit s['format'] wins when its data exists.
    Otherwise rotate by date so slots differ within the day and from the same slot yesterday."""
    n = datetime.strptime(d["date"], "%Y-%m-%d").toordinal()
    used, out = set(), {}
    for slot, s in slots.items():
        want = s.get("format")
        if want in FORMATS and want in available(s) and want not in used:
            out[slot] = want; used.add(want)
    for slot, s in slots.items():
        if slot in out: continue
        av = available(s)
        start = (n + 2 * SLOT_K.get(slot, 0)) % len(ORDER)
        rot = [ORDER[(start + j) % len(ORDER)] for j in range(len(ORDER))]
        choice = next((f for f in rot if f in av and f not in used), "classic")
        out[slot] = choice; used.add(choice)
    return out


def render(fmt, d, s, T, W, H, path, pad=0):
    """Draw one card. Returns the last y used, or None if the content does not fit this format."""
    M = 84
    for c in (1.0, 0.9, 0.8, 0.72):
        T = dict(T, _c=c)
        im = Image.new("RGB", (W, H), T["bg"]); dr = ImageDraw.Draw(im)
        end = RENDER[fmt](im, dr, d, s, T, W, H, M, pad)
        if end is not None and end <= H - M - 130: break
    else:
        return None
    T["footer"](im, dr, d, W, H)
    im.save(path, optimize=True)
    return end
