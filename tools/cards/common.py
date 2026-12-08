# Shared helpers for the brand card systems (design round, Dec 7, 2026).
from PIL import Image, ImageDraw, ImageFont
import math

_cache = {}
def font(path, size):
    k = (path, int(size))
    if k not in _cache: _cache[k] = ImageFont.truetype(path, int(size))
    return _cache[k]

def wrap(dr, text, f, width):
    words, lines, cur = str(text).split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if dr.textlength(t, font=f) <= width: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def fit(dr, text, path, sizes, width, maxl):
    for sz in sizes:
        f = font(path, sz)
        if len(wrap(dr, text, f, width)) <= maxl: return f
    return font(path, sizes[-1])

def block(dr, x, y, text, f, fill, width, lead=1.2, maxl=None):
    ls = wrap(dr, text, f, width)
    if maxl: ls = ls[:maxl]
    for l in ls:
        dr.text((x, y), l, font=f, fill=fill); y += int(f.size * lead)
    return y

def paste_w(im, src, x, y, w):
    s = src.resize((int(w), int(w * src.height / src.width)), Image.LANCZOS)
    im.paste(s, (int(x), int(y)), s if s.mode == "RGBA" else None); return s.height

def paste_h(im, src, x, y, h):
    s = src.resize((int(h * src.width / src.height), int(h)), Image.LANCZOS)
    im.paste(s, (int(x), int(y)), s if s.mode == "RGBA" else None); return s.width

def tint(src, rgb):
    a = src.convert("RGBA").split()[3]
    out = Image.new("RGBA", src.size, rgb + (255,)); out.putalpha(a); return out

def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def logo_crop(p):
    i = Image.open(p).convert("RGBA"); return i.crop(i.getbbox())


BRAND_FORMATS = ("number", "versus", "timeline", "question")

def prepare(s, stat_of):
    """Fill the small gaps a card needs from what the edition already has, so a slot never fails on a missing key."""
    s = dict(s)
    if "stat" not in s or not s["stat"].get("value"):
        v, lab = stat_of(s)
        if v: s["stat"] = {"value": v, "label": lab or s.get("headline", "")}
    if s.get("question"):
        q = dict(s["question"]); q.setdefault("fact", (s.get("points") or [""])[0]); s["question"] = q
    s.setdefault("kicker", "")
    return s
