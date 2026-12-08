# uticamidstream.com: Utica Midstream

Static site on GitHub Pages (repo fiopoin/uticamidstream-site, branch main, custom domain uticamidstream.com via GoDaddy DNS). Same process as fiopoin.com and carbonenergynexus.com.

## Build
- One JSON file per edition in `content/YYYY-MM-DD.json` (America/Chicago date); the newest becomes the homepage. Copy the latest file and replace every field.
- `python3 tools/build.py` writes index.html, archive/, method.html, privacy.html, feed.xml, sitemap.xml, robots.txt, llms.txt and the social graphics (social/<date>.png, -story.png, -midday, -evening, captions, social/today.json). Never hand edit generated files; never block crawlers.
- Needs jinja2 and Pillow. Fonts in tools/fonts (Barlow Semi Condensed, IBM Plex Sans, IBM Plex Mono, all OFL). `tools/render_brand.py` re-renders brand PNGs (Playwright) only when brand SVGs change.

## Content schema
date, date_long, edition,
prices{asof, rows[]{group Crude|Gas|Products, name, value, unit, change, pct, note?, source{name,url}}, spreads[]{name, value, note}},
markets{asof, indexes[]{name,value,change,pct}, index_source, read, read_source, stocks[]{ticker,name,segment,price?,pct?,note,source}},
lead{kicker, chain[] of upstream|midstream|downstream|market that the story touches, headline (under 110 chars), dek, body[3], flow{upstream,midstream,downstream,market}, use[4]{who,text}, sources[]},
briefs[4 to 6]{id, segment Upstream|Midstream|Downstream|Gas and LNG|Cross-industry|Regulation, setting (Onshore, Offshore, Refining, CCUS, Global...), region, headline, text, why, sources[]},
docket[]{agency, action, date, status, means, source}, basins[]{name, setting, line, source},
leader{week_of, name, role, summary, path, why, sources[]}, events[]{when, name, where, note, url},
social{kicker "Morning: the flow", headline, points[3], watch, caption, stat?{value,label}}, social_slots{midday{kicker "Midday: the money",..., stat{value,label}}, evening{kicker "Evening: the world",...}}. stat is the hero number on the midday card (for example "$2.1B", "Reuters' estimate for the 70% stake"), taken from a sourced fact; if absent the builder picks the first number in points.
Brief ids "money" and "world" must exist.

## Daily rules
- Coverage: oil and gas across upstream, midstream (including midstream water), downstream; onshore and offshore; conventional and unconventional; LNG; commodity prices; equity indexes and major oil and gas stocks; regulation (DOE, FERC, PHMSA, EPA, BOEM, BLM, Texas RRC, state agencies, OPEC+, foreign governments); cross-industry (CCUS, hydrogen, power and data centers, produced water, critical minerals). Global, with a US industry reader in mind.
- Prices: take the latest quotes available at build time from a page that shows them with a time (OilPrice.com price charts works); write the time in prices.asof and mark stale rows in note. Spreads are calculated from the quotes shown and labeled "Calculated". Never invent or estimate a number.
- Stocks: show price and pct only when the source shows a dated close for the last trading day; otherwise leave them out and keep the news line. Indexes are the prior session's close (AP "How major US stock indexes fared" is reliable).
- Leader of the week: change it on Mondays (or the first edition of a week); keep it unchanged the rest of the week. Profile from public, sourced facts; paraphrase; no photos of people.
- Events: keep upcoming industry events in date order, drop past ones, add new ones when announced (official site first). Keep Produced Water Society events listed.
- Docket: keep items until a week after they pass; add new decisions with status as reported.
- Every fact sourced, dated and linked. Paraphrase; at most one short quote per source. No em or en dashes as punctuation. Plain, direct, human prose. Politically neutral. General information, not investment advice.
- Social variety (Raj, Nov 21, 2026: posts must not look copy and paste). The builder rotates six layouts: morning (pipeline schematic or chain bar), midday (light paper big number or navy number block), evening (blue world band or quote style), alternating by date, and four palettes (navy, deepwater, steel, crude) that shift by date and slot, so every slot changes color each day, the three slots of a day never share a palette, and a slot repeats its exact look only every eight days. Optional per slot override "design": {"palette": "..."} only to break an accidental repeat. Do not hand edit graphics. Captions must vary too: never reuse the same structure two posts running. Rotate openings (a number, a place, a company, a question the reader is asking, a plain statement of what changed), lengths (two lines to three short paragraphs), and the closing line (a takeaway, what to watch with a date, a who-is-affected line, or none). Do not reuse stock phrases such as "Across the chain:" or always end with "More: uticamidstream.com"; vary the link line ("Full edition", "Details and sources", "Prices and the full read", or the link alone). Points on the card and caption wording should not repeat each other word for word. Check the previous three days of captions before writing.
- Social headline under 60 chars, points under 40, caption under 600 with 4 to 6 hashtags; caption first paragraph is the page description (under 300 chars). Morning post is written for a US reader; midday and evening for a global reader.

## Brand
Navy #13263A, navy2 #1C3550, pipeline marker amber #F5B000 (amber ink #8F5E00 on light), gas blue #3E8ED0, water blue #2E8FD6, paper #F5F4EF. Mark (chosen by Raj, Nov 18, 2026): a pipe rack seen end on, three pipes on a support beam: crude (navy, white on dark), gas (amber, raised in the middle) and water (blue). Wordmark: UTICA (Barlow Semi Condensed Bold) over spaced MIDSTREAM in amber. Files in brand/, social kit in brand/social/.

## Schedule (America/Chicago)
- Daily edition: 04:48 (Raj, Nov 19, 2026; was 05:47).
- Social (Raj, Nov 19, 2026, Central time focus): morning "the flow" 09:27, midday "the money" 12:47, evening "the world" 16:37.
- All three brands keep at least 60 minutes apart. Daily order: 05:37 CEN midday, 06:42 FIOPO, 09:27 Utica, 11:42 FIOPO, 12:47 Utica, 13:47 CEN evening, 16:37 Utica, 20:17 CEN morning, 22:32 FIOPO.

## Publish and verify
Commit as user "fiopoin" (noreply@fiopoin.com) and push to main. Verify the live site (desktop and phone) after every update before reporting done.

## Search engines (Raj, Nov 19, 2026)
- After every published edition is verified live, notify search engines with IndexNow: WebFetch https://api.indexnow.org/indexnow?url=https://uticamidstream.com/&key=85451c8b7550b63f7aad1cfd0189034c and then the same with url=https://uticamidstream.com/archive/<date>.html. The key file `85451c8b7550b63f7aad1cfd0189034c.txt` at the site root must stay in place (do not delete or rename it; its value is site.json indexnow_key). A 200 or 202 reply means accepted; a failure here never blocks publishing.
- Google Search Console and Bing Webmaster Tools verification codes go in site.json (google_site_verification, bing_site_verification); the template prints them.
- The homepage title leads with the brand name; archive pages lead with the headline. Footers link the sister sites (FIOPO Intelligence, Carbon Energy Nexus, Water Capital Wire at watercapitalwire.com, Utica Midstream; Raj, Nov 21, 2026).


- Never name the owner or FIOPO LLC anywhere on the site.

## Story permalinks and news sitemap (Raj, Nov 29, 2026)
- build.py calls tools/permalinks.py, which writes one page per story at news/<date>/<slug>.html (the lead and every brief; on fiopoin the four stories), with NewsArticle and BreadcrumbList schema, a news desk byline, sources, links to the rest of the edition and contextual links to the sister publications. Headlines on the edition pages link to these pages. Never hand edit news/; never rename a published slug (slugs come from the date and headline, so do not edit a headline after the edition is published).
- The build also writes news-sitemap.xml (Google News format, last two days) and adds every story URL to sitemap.xml; robots.txt lists both sitemaps.
- IndexNow after each verified publish: besides the homepage and archive URL, WebFetch https://api.indexnow.org/indexnow?url=<story URL>&key=85451c8b7550b63f7aad1cfd0189034c for each of today's news/<date>/*.html pages on https://uticamidstream.com/.

## Social formats and reach (Raj, Dec 7, 2026: "they look copy paste each day; try new ways and be creative")
What the numbers said on Dec 7 (FIOPO Intelligence, the oldest of the brand pages): LinkedIn averaged about 40 impressions a post and zero comments ever; Instagram has 14 followers and under one like a post. Posts led by a named company or a deal (Tesla and SpaceX, Sanofi and Insmed, Nvidia's CEO at the Senate) drew 3 to 4 times the impressions of the rest. Tanker attack posts drew almost none on LinkedIn. Every card used the same skeleton (kicker, headline, three bullets, watch), so the feed looked like one post repeated.
- Formats (tools/formats.py): the card's shape now changes with the story. Set "format" on social and on each social_slots entry, and fill that format's data from facts already sourced in the edition:
  - "number": one figure fills the card. Uses stat{value,label}; label is one plain sentence saying what the number is.
  - "versus": two values head to head with bars. "versus": {"title", "a": {"label","value","n"}, "b": {"label","value","n"}, "note"}; value is the text shown, n the plain number for the bar; note is one or two sentences of context.
  - "timeline": three or four dated steps. "timeline": [{"when","what"}], when short ("Dec 9", "Q1 2027", "2029"), what under 60 characters.
  - "question": a real question to the reader with two answers, built to get comments. "question": {"ask" (under 80 characters), "a", "b" (each under 45 characters, both fair, neither a strawman), "fact" (one sourced line)}. Never on deaths, injuries or attacks; politically neutral; no investment calls.
  - "quote": one short attributed line. "quote": {"text" (under 120 characters, exact words from the cited source), "who", "role"}. At most one per day.
  - "classic": the older layouts. Use it only when nothing else fits.
- The three slots of a day must use three different formats, and a slot should not repeat yesterday's format. If "format" is missing, the builder rotates among the formats whose data exists.
- Lead the social slots with companies, deals, prices and decisions people can act on. Use conflict news as the reason something moved, not as the hook.
- Captions, first line: the first 125 characters carry the number or the stake and who it hits; attribution goes in the second sentence. Example shape: "Brent hit $93.05 Monday after Iran said two tankers struck mines near Hormuz." not "Iran's Revolutionary Guards said...".
- When the slot's format is "question", the caption ends with the same question and "A or B?" so the comment prompt matches the card.
- Check the card with Read after every build: nothing clipped, numbers right, the format looks like itself.

## Card design system (Raj approved Dec 7, 2026)
Each site has its own look for the number, versus, timeline and question formats, in tools/cards/<brand>.py (shared helpers in tools/cards/common.py): FIOPO "The Board" (split flap departures board; amber morning, blue midday, green evening), Utica Midstream "The Drawing" (engineering drawing sheet, sheet 1, 2 or 3 of 3), Carbon Energy Nexus "The Element" (periodic table tile on a hexagon lattice), Water Capital Wire "The Waterline" (water fills the card). The three daily posts of a site share its system and change color by slot; never borrow another site's system. build.py tries the brand card first and falls back to tools/formats.py, then the classic layouts, only when the text does not fit. Keep question asks under 80 characters and answers under 45 so the brand card fits. The FIOPO and Water Capital Wire modules are kept in the uticamidstream-site repo under tools/cards/ so those sites can fetch them.

## IndexNow and visit counting (Raj, Dec 7, 2026)
- IndexNow now runs from GitHub Actions (.github/workflows/indexnow.yml): after every push to main it waits for the Pages deploy, then POSTs every new or changed .html page to api.indexnow.org with this site's key (site.json indexnow_key). WebFetch calls to api.indexnow.org fail from the agent (client error), so they never reached the engines; do not rely on them. Check the run under the repo's Actions tab if needed. A manual run (workflow_dispatch) submits the whole sitemap.
- Google ignores IndexNow. Google learns pages from sitemap.xml, news-sitemap.xml and links, and indexing requests in Search Console (about 10 a day per account), which the daily traffic report task makes.
- Visits are counted with GoatCounter (site.json goatcounter = "uticamidstream", dashboard https://uticamidstream.goatcounter.com). No cookies, no personal data; build.py adds the script to every page, widens the CSP for gc.zgo.at and the counter host only, and switches privacy.html to the GoatCounter wording. Never add other third party scripts.

## Deep story pages (Raj, Dec 7, 2026)
Google leaves short pages that summarize other outlets unindexed. So the story pages carry original analysis that exists nowhere else, printed only on news/<date>/<slug>.html, never on the front page.
- Which stories: the lead and the briefs with ids "money" and "world". Add it to the story object in the content JSON as "deep": {"sections": [{"title", "paras": []}], "sources": [{"name", "url"}]}. Other stories may have one when there is material.
- Length and shape: 300 to 500 words across three or four sections with these titles in this order, skipping one only when there is nothing solid to say: "How we got here" (the decisions, prices or events that led here, with dates), "The numbers in context" (today's figure against last year, the prior period, peers or the market size, each comparison sourced), "Who is exposed" (named companies, regions, buyers, ratepayers or investors and how), "What comes next" (dated catalysts: votes, filings, earnings, start ups, deadlines).
- It is analysis written by the desk, not a longer paraphrase of the main article: bring in at least two sources beyond the story's own (filings, agency data, company releases, earlier reporting) and list them in deep.sources. Every number and claim is sourced and dated; never invent, estimate or round up a figure; if a comparison cannot be sourced, leave it out. Paraphrase; at most one short quote per source. No em or en dashes. Plain, declarative, human prose; no filler, no "in conclusion", no hype. Politically neutral; general information, not investment advice.
- Check one story page with Read or Playwright after the build: the sections print under the story, the sources list merges both sets, nothing is cut off.


## Search engines and AI crawlers (Raj, Dec 8, 2026)
- robots.txt (built by build.py) names and welcomes Google (and Google-Extended for Gemini), Bing (which also feeds DuckDuckGo, Yahoo and Copilot), DuckDuckGo, Apple, Yandex, Seznam, Naver, Petal, OpenAI (GPTBot, OAI-SearchBot, ChatGPT-User), Anthropic (ClaudeBot, Claude-SearchBot, Claude-User), Perplexity, Meta, Amazon, Mistral, You.com, Common Crawl, Cohere and ByteDance, plus a catch-all for any other crawler (xAI names no crawler for Grok, so the catch-all covers it). Never block or remove any of them. llms.txt is the guide for AI assistants.
- fiopoin-site runs .github/workflows/crawler-access.yml every morning (13:17 UTC): it fetches all five sites as each of these crawlers and fails if any is blocked or gets an error. The daily indexing monitor reads its result.
