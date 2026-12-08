"""Story permalinks: one crawlable page per story, plus a Google News sitemap.

Every edition already has its own archive page. This module gives each lead story and each
brief its own URL at news/<date>/<slug>.html, so search engines and AI assistants can index,
rank and cite individual stories instead of only the front page.

Shared by fiopoin.com, carbonenergynexus.com, uticamidstream.com and watercapitalwire.com.
Each build.py supplies an extract(d) function that turns one edition into a list of story dicts:
  {key, section, region?, headline, dek?, paras[], blocks[]{title, items[] or text}, sources[]{name,url}}
The raw content object (obj) may carry deep{sections[]{title, paras[]}, sources[]{name,url}}: the original
analysis printed only on the story page (Raj, Dec 7, 2026), so each page carries 300 to 500 words of its own.
key is the story id (used to link the edition page to the permalink). Slugs come from the date
and headline, so a published URL never changes when the build reruns.
"""
import html, json, os, re
from datetime import datetime, timedelta

SISTERS = {
    "fiopoin": ("FIOPO Intelligence", "https://fiopoin.com/", "the daily brief on markets, money and the world",
                ("market", "stock", "inflation", "rate", "central bank", "tariff", "trade", "economy", "consumer", "gdp", "fed ")),
    "cen": ("Carbon Energy Nexus", "https://carbonenergynexus.com/", "carbon capture, hydrogen, power, critical minerals and climate capital",
            ("carbon", "co2", "ccs", "ccus", "hydrogen", "emission", "climate", "renewable", "solar", "wind", "geothermal", "nuclear",
             "lithium", "rare earth", "mineral", "data center", "grid", "power")),
    "utica": ("Utica Midstream", "https://uticamidstream.com/", "oil and gas prices, pipelines, LNG and the policy that moves them",
              ("oil", "crude", "brent", "wti", "gas", "lng", "pipeline", "refin", "opec", "drill", "permian", "barrel", "midstream", "offshore")),
    "wcw": ("Water Capital Wire", "https://watercapitalwire.com/", "the business of water: utilities, reuse, desalination and water capital",
            ("water", "desalin", "reuse", "pfas", "drought", "utility", "utilities", "sewer", "brine", "produced water", "aquifer", "flood")),
}


def slugify(text, maxlen=72):
    t = text.lower().replace("&", " and ").replace("%", " percent ").replace("$", "")
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    if len(t) > maxlen:
        t = t[:maxlen].rsplit("-", 1)[0]
    return t or "story"


def plan(data, extract):
    """Attach a stable relative URL to every story. Returns {date: [story, ...]}."""
    out = {}
    for d in data:
        seen, items = set(), []
        for s in extract(d):
            slug = slugify(s["headline"])
            base, n = slug, 2
            while slug in seen:
                slug, n = f"{base}-{n}", n + 1
            seen.add(slug)
            s["rel"] = f"news/{d['date']}/{slug}.html"
            items.append(s)
        out[d["date"]] = items
    return out


def related(text, me, limit=2):
    t = " " + text.lower() + " "
    scored = []
    for k, (nm, url, focus, words) in SISTERS.items():
        if k == me:
            continue
        hits = sum(t.count(w) for w in words)
        if hits:
            scored.append((hits, nm, url, focus))
    scored.sort(reverse=True)
    return [(nm, url, focus) for _, nm, url, focus in scored[:limit]]


def _e(x):
    return html.escape(str(x), quote=True)


def write(data, stories, *, site, name, me, org, published, shell, desk_url, image_for, theme="#13263A"):
    """Write every story page. Returns sitemap rows [(url, date)] and the news sitemap text."""
    rows = []
    by_date = {d["date"]: d for d in data}
    for date, items in stories.items():
        d = by_date[date]
        os.makedirs(f"news/{date}", exist_ok=True)
        pub = published(d)
        edition_url = f"{site}archive/{date}.html"
        for s in items:
            url = site + s["rel"]
            deep = (s.get("obj") or {}).get("deep") or {}
            deep_secs = [x for x in deep.get("sections", []) if x.get("title") and any(x.get("paras", []))]
            srcs, seen_urls = [], set()
            for x in list(s.get("sources", [])) + list(deep.get("sources", [])):
                if x.get("url") and x["url"] not in seen_urls:
                    seen_urls.add(x["url"]); srcs.append(x)
            text_all = " ".join([s["headline"], s.get("dek", "")] + s["paras"] + [p for x in deep_secs for p in x.get("paras", [])])
            desc = (s.get("dek") or s["paras"][0] if s["paras"] else s["headline"]).strip()
            if len(desc) > 300:
                desc = desc[:300].rsplit(" ", 1)[0].rstrip(",;:") + "..."
            others = [o for o in items if o is not s]
            img = image_for(d)
            ld = {"@context": "https://schema.org", "@graph": [org, {
                "@type": "NewsArticle", "@id": url + "#article", "url": url, "mainEntityOfPage": url,
                "headline": s["headline"][:110], "description": desc, "image": [img],
                "datePublished": pub, "dateModified": pub, "inLanguage": "en-US", "isAccessibleForFree": True,
                "articleSection": s["section"], "author": {"@type": "Organization", "name": f"{name} news desk", "url": desk_url},
                "publisher": {"@id": site + "#org"}, "isPartOf": {"@type": "CreativeWork", "url": edition_url, "name": f"{name}, {d['date_long']} edition"},
                "citation": [x["url"] for x in s.get("sources", []) if x.get("url")],
                **({"contentLocation": {"@type": "Place", "name": s["region"]}} if s.get("region") else {})},
                {"@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": name, "item": site},
                    {"@type": "ListItem", "position": 2, "name": d["date_long"], "item": edition_url},
                    {"@type": "ListItem", "position": 3, "name": s["headline"][:110], "item": url}]}]}
            ld_json = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
            head = (f'<meta property="og:type" content="article"><meta property="og:site_name" content="{_e(name)}">'
                    f'<meta property="og:title" content="{_e(s["headline"])}"><meta property="og:description" content="{_e(desc)}">'
                    f'<meta property="og:url" content="{url}"><meta property="og:image" content="{img}">'
                    f'<meta property="article:published_time" content="{pub}"><meta property="article:section" content="{_e(s["section"])}">'
                    f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{_e(s["headline"])}">'
                    f'<meta name="twitter:description" content="{_e(desc)}"><meta name="twitter:image" content="{img}">'
                    f'<script type="application/ld+json">{ld_json}</script>')
            kick = " · ".join(x for x in (s["section"], s.get("region")) if x)
            body = [f'<article class="sp" style="--sp-accent:{theme}">',
                    f'<nav class="sp-crumbs" aria-label="Breadcrumb"><a href="../../">{_e(name)}</a> <span>/</span> <a href="../../archive/{date}.html">{_e(d["date_long"])}</a></nav>',
                    f'<p class="sp-kick">{_e(kick)}</p><h1>{_e(s["headline"])}</h1>']
            if s.get("dek"):
                body.append(f'<p class="sp-dek">{_e(s["dek"])}</p>')
            body.append(f'<p class="sp-by">By the <a href="{desk_url}">{_e(name)} news desk</a> · <time datetime="{pub}">{_e(d["date_long"])}</time></p>')
            body += [f"<p>{_e(p)}</p>" for p in s["paras"] if p]
            for x in deep_secs:
                body.append(f'<section class="sp-deep"><h2>{_e(x["title"])}</h2>' + "".join(f"<p>{_e(p)}</p>" for p in x["paras"] if p) + "</section>")
            for b in s.get("blocks", []):
                if b.get("items"):
                    lis = "".join(f"<li>{('<b>' + _e(i[0]) + '.</b> ' + _e(i[1])) if isinstance(i, (list, tuple)) else _e(i)}</li>" for i in b["items"])
                    body.append(f'<section class="sp-box"><h2>{_e(b["title"])}</h2><ul>{lis}</ul></section>')
                elif b.get("text"):
                    body.append(f'<section class="sp-box"><h2>{_e(b["title"])}</h2><p>{_e(b["text"])}</p></section>')
            if srcs:
                src = "".join(f'<li><a href="{_e(x["url"])}" rel="noopener">{_e(x["name"])}</a></li>' for x in srcs)
                body.append(f'<section class="sp-src"><h2>Sources</h2><ul>{src}</ul></section>')
            body.append(f'<p class="sp-full"><a href="../../archive/{date}.html">Read the full {_e(d["date_long"])} edition</a></p>')
            if others:
                body.append('<section class="sp-more"><h2>More from this edition</h2><ul>'
                            + "".join(f'<li><a href="../../{o["rel"]}">{_e(o["headline"])}</a></li>' for o in others) + "</ul></section>")
            rel = related(text_all, me)
            if rel:
                body.append('<section class="sp-sister"><h2>Related coverage from our sister publications</h2><ul>'
                            + "".join(f'<li><a href="{u}">{_e(n)}</a>: {_e(f)}.</li>' for n, u, f in rel) + "</ul></section>")
            body.append("</article>")
            page = shell(s["headline"], desc, url, "\n".join(body), "../../", head)
            open(s["rel"], "w").write(page)
            rows.append((url, date, s["headline"], pub))
    # Google News sitemap: stories from the last two days only, as Google asks.
    newest = max(stories) if stories else None
    recent = []
    if newest:
        cut = (datetime.strptime(newest, "%Y-%m-%d") - timedelta(days=2)).strftime("%Y-%m-%d")
        recent = [r for r in rows if r[1] >= cut]
    news = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n'
            + "\n".join(f"<url><loc>{u}</loc><news:news><news:publication><news:name>{_e(name)}</news:name><news:language>en</news:language>"
                        f"</news:publication><news:publication_date>{p}</news:publication_date><news:title>{_e(h)}</news:title></news:news></url>"
                        for u, _, h, p in recent) + "\n</urlset>\n")
    open("news-sitemap.xml", "w").write(news)
    return rows


CSS = """
/* Story permalink pages (tools/permalinks.py) */
.sp{max-width:760px;margin:0 auto;padding:36px 0 56px;line-height:1.65;font-size:18px}
.sp-crumbs{font-size:14px;opacity:.75;margin-bottom:18px}.sp-crumbs a{color:inherit}.sp-crumbs span{margin:0 6px}
.sp-kick{text-transform:uppercase;letter-spacing:.08em;font-size:13px;font-weight:700;color:var(--sp-accent);margin:0 0 8px}
.sp h1{font-size:clamp(28px,4.4vw,42px);line-height:1.15;margin:0 0 14px}
.sp-dek{font-size:20px;opacity:.85;margin:0 0 14px}
.sp-by{font-size:14px;opacity:.75;border-bottom:1px solid rgba(127,127,127,.3);padding-bottom:14px;margin-bottom:22px}.sp-by a{color:inherit}
.sp p{margin:0 0 16px}
.sp-deep{margin:22px 0 0}.sp-deep h2{color:var(--sp-accent)}
.sp h2{font-size:15px;text-transform:uppercase;letter-spacing:.06em;margin:0 0 10px}
.sp-box,.sp-src,.sp-more,.sp-sister{border-top:1px solid rgba(127,127,127,.3);padding-top:18px;margin-top:26px}
.sp-box{border-left:4px solid var(--sp-accent);border-top:0;padding:4px 0 4px 18px}
.sp ul{margin:0;padding-left:20px}.sp li{margin:0 0 8px}
.sp-src,.sp-more,.sp-sister{font-size:16px}
.sp-full{margin-top:26px;font-weight:700}
@media(max-width:640px){.sp{font-size:17px;padding:24px 0 40px}}
"""
