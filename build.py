#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static page builder for SkyBreeze.

Shell (topbar, nav, footer, contact modal, closing CTA) lives here once and is
stamped into every page. All editable business content is read from content/*.json
so it can be driven from Google Drive — see sync_drive.py and CONTENT-EDITING.md.

    python3 parts.py && python3 build.py
"""

import json
import os
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from siteload import LANG, SEEN, bundle, load, ui  # content loader with code-level overrides

ROOT = pathlib.Path(__file__).parent
PARTS = ROOT / "parts" / ("ru" if LANG == "ru" else "")
OUT = ROOT / ("ru" if LANG == "ru" else "")
PRE = "ru/" if LANG == "ru" else ""
CONTENT = ROOT / "content"
NL = "\n"


SITE = dict(load("site.json"), lang=LANG)
GTM_ID = SITE["gtm_id"]

# The brand mark: two rounded parallelograms split by a diagonal negative-space
# channel, on the SkyBreeze blue gradient. Fixed colour (the wordmark carries the
# light/dark theme). The gradient id is shared; duplicate ids across inlined copies
# resolve to the first, which is intended — every mark takes the same gradient.
MARK = ('<svg class="mark" viewBox="0 0 110 96" aria-hidden="true">'
        '<defs><linearGradient id="sbMark" x1="0.05" y1="0" x2="0.5" y2="1">'
        '<stop offset="0" stop-color="#4C93FF"/><stop offset="0.55" stop-color="#2266EE"/>'
        '<stop offset="1" stop-color="#123FCC"/></linearGradient></defs>'
        '<g fill="url(#sbMark)" stroke="url(#sbMark)" stroke-width="6" stroke-linejoin="round">'
        '<polygon points="30,12 88,12 64,46 6,46"/>'
        '<polygon points="80,84 22,84 46,50 104,50"/></g>'
        '</svg>')


def logo(context="nav"):
    return (f'<a href="index.html" class="logo logo--{context}" aria-label="{SITE["brand"]} — на головну">'
            f'<span class="logo__mark">{MARK}</span>'
            f'<span class="logo__word">{SITE["brand"]}</span></a>')


GTM_HEAD = (
    '  <!-- Google Tag Manager -->\n'
    '  <script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({\'gtm.start\':\n'
    'new Date().getTime(),event:\'gtm.js\'});var f=d.getElementsByTagName(s)[0],\n'
    'j=d.createElement(s),dl=l!=\'dataLayer\'?\'&l=\'+l:\'\';j.async=true;j.src=\n'
    '\'https://www.googletagmanager.com/gtm.js?id=\'+i+dl;f.parentNode.insertBefore(j,f);\n'
    f'}})(window,document,\'script\',\'dataLayer\',\'{GTM_ID}\');</script>\n'
    '  <!-- End Google Tag Manager -->\n'
)
GTM_NOSCRIPT = (
    '  <!-- Google Tag Manager (noscript) -->\n'
    f'  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}"\n'
    'height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>\n'
    '  <!-- End Google Tag Manager (noscript) -->\n'
)


def head(title, desc, extra=""):
    return (f'''<!DOCTYPE html>
<html lang="{SITE["lang"]}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
{GTM_HEAD}  <title>{title}</title>
  <meta name="description" content="{desc}" />
  <meta name="theme-color" content="#0B0F14" />
  <link rel="icon" href="public/brand/favicon.svg" type="image/svg+xml" />
  <link rel="apple-touch-icon" href="public/apple-touch-icon.png" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="{SITE["brand"]}" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:url" content="https://{SITE["domain"]}/" />
  <meta property="og:image" content="https://{SITE["domain"]}/public/brand/og.png" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="{SITE["brand"]} — сайт + Google Ads для бізнесу" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{title}" />
  <meta name="twitter:description" content="{desc}" />
  <meta name="twitter:image" content="https://{SITE["domain"]}/public/brand/og.png" />
{extra}  <link rel="preload" href="public/fonts/inter-cyrillic.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="preload" href="public/fonts/inter-tight-cyrillic.woff2" as="font" type="font/woff2" crossorigin />
  <script>document.documentElement.classList.add('js');</script>
  <link rel="stylesheet" href="styles.css" />
</head>
<body>
{GTM_NOSCRIPT}  <div class="grain" aria-hidden="true"></div>
  <a class="skip-link" href="#main">Перейти до основного вмісту</a>
''')


def lang_switch(current):
    """UA / RU links to the same page in the other language."""
    page = "" if current == "index.html" else current
    if LANG == "ru":
        uk, ru = "../" + page, page or "./"
    else:
        uk, ru = page or "./", "ru/" + page
    on = ' aria-current="true"'
    return (f'<div class="lang" role="group" aria-label="Мова сайту"><a href="{uk}" hreflang="uk" lang="uk"{on if LANG == "uk" else ""}>UA</a>'
            f'<a href="{ru}" hreflang="ru" lang="ru"{on if LANG == "ru" else ""}>RU</a></div>')


def nav(current):
    links, sheet = [], []
    for item in SITE["nav"]:
        label, href, page = item["label"], item["href"], item["page"]
        target = href if (page == current or not href.startswith('#')) else 'index.html' + href
        cur = ' aria-current="page"' if (page == current and not href.startswith('#')) else ''
        links.append(f'          <a href="{target}"{cur}>{label}</a>')
        sheet.append(f'      <a href="{target}">{label}</a>')
    promo = ('#packages' if current == 'index.html' else 'index.html#packages')
    phone = SITE["phone"]; phone_href = SITE["phone_href"]
    return f'''
  <div class="topbar">
    <a href="{promo}">{SITE["topbar"]} <span class="btn__arrow">→</span></a>
  </div>

  <header class="nav" id="nav">
    <div class="nav__inner">
      {logo("nav")}

      <nav class="nav__links" aria-label="Основна навігація">
{NL.join(links)}
      </nav>

      <div class="nav__right">
        {lang_switch(current)}
        <a class="nav__phone" href="tel:{phone_href}" aria-label="Зателефонувати {phone}">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6.5 3h3l1.5 4-2 1.4a12 12 0 0 0 5.6 5.6L16 12l4 1.5v3a2 2 0 0 1-2.2 2A16.8 16.8 0 0 1 3 6.2 2 2 0 0 1 5 4z"/></svg><span>{phone}</span>
        </a>
        <button class="btn btn--primary" data-modal-open>{SITE["cta_button"]} <span class="btn__arrow">→</span></button>
        <button class="nav__burger" id="navBurger" aria-label="Відкрити меню" aria-expanded="false" aria-controls="navSheet">
          <span></span><span></span>
        </button>
      </div>
    </div>
    <span class="nav__progress" id="navProgress" aria-hidden="true"></span>
  </header>

  <div class="nav__sheet" id="navSheet">
    <nav aria-label="Мобільна навігація">
{NL.join(sheet)}
    </nav>
    <button class="btn btn--primary btn--lg btn--wide" data-modal-open>{SITE["cta_button"]} <span class="btn__arrow">→</span></button>
  </div>
'''


def footer():
    f = SITE["footer"]
    return f'''
  <footer class="footer band band--dark" data-nav-dark>
    <div class="shell">
      <div class="footer__grid">
        <div class="footer__about">
          {logo("footer")}
          <p>{f["about"]}</p>
          <button class="btn btn--primary" data-modal-open>{SITE["cta_button"]} <span class="btn__arrow">→</span></button>
        </div>
        <div class="footer__col">
          <h4>Сайти</h4>
{NL.join(f'          <a href="{x}">{SERVICE_PAGES[x]["short"]}</a>' for x in FOOT_SITES)}
        </div>
        <div class="footer__col">
          <h4>Послуги</h4>
{NL.join(f'          <a href="{x}">{SERVICE_PAGES[x]["short"]}</a>' for x in FOOT_SERVICES)}
          <a href="index.html#packages">Пакети та ціни</a>
        </div>
        <div class="footer__col">
          <h4>Поради</h4>
{NL.join(f'          <a href="{x}">{g["short"]}</a>' for x, g in GUIDES.items())}
        </div>
        <div class="footer__col">
          <h4>Контакти</h4>
          <a href="tel:{SITE["phone_href"]}">{SITE["phone"]}</a>
          <a href="{SITE["telegram_url"]}" target="_blank" rel="noopener">Telegram</a>
          <a href="mailto:{SITE["email"]}">{SITE["email"]}</a>
          <a href="contacts.html">Форма заявки</a>
          <a href="portfolio.html">Портфоліо</a>
        </div>
      </div>
      <div class="footer__bottom">
        <span>{f["copyright"]}</span>
        <span>{f["location"]}</span>
      </div>
    </div>
  </footer>
'''


def form(prefix, note=True, topic=None):
    opts = NL.join(f'            <option{" selected" if t == topic else ""}>{t}</option>' for t in SITE["form_topics"])
    tail = ('\n        <p class="form__note">Безкоштовна консультація · Без зобов\'язань</p>'
            if note else '')
    return f'''<div class="field">
          <label for="{prefix}Contact">Телефон або Telegram</label>
          <input id="{prefix}Contact" name="contact" type="text" autocomplete="tel" placeholder="+380… або @нік" minlength="5" required />
        </div>
        <div class="field">
          <label for="{prefix}Topic">Що потрібно?</label>
          <select id="{prefix}Topic" name="topic">
{opts}
          </select>
        </div>
        <button class="btn btn--primary btn--wide btn--lg" type="submit">Надіслати заявку <span class="btn__arrow">→</span></button>{tail}'''


def modal():
    m = SITE["modal"]
    return f'''
  <div class="modal" id="contactModal" role="dialog" aria-modal="true" aria-labelledby="modalTitle" hidden>
    <div class="modal__backdrop" data-modal-close></div>
    <div class="modal__dialog">
      <button class="modal__close" type="button" aria-label="Закрити вікно" data-modal-close>✕</button>
      <h2 id="modalTitle">{m["title"]}</h2>
      <p class="modal__lead">{m["lead"]}</p>
      <form id="contactForm" data-lead novalidate>
        {form("f")}
        <p class="form__status" id="formStatus" role="status" aria-live="polite"></p>
      </form>
    </div>
  </div>
'''


TG_ICON = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21.6 4.2 18.4 19c-.2 1-.9 1.3-1.7.8l-4.8-3.5-2.3 2.2c-.3.3-.5.5-1 .5l.4-4.9 8.9-8c.4-.4-.1-.5-.6-.2L6.300 12.800 1.600 11.300c-1-.3-1-1 .2-1.500L20.200 2.700c.9-.3 1.700.2 1.400 1.500Z"/></svg>')
PHONE_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6.5 3h3l1.5 4-2 1.4a12 12 0 0 0 5.6 5.6L16 12l4 1.5v3a2 2 0 0 1-2.2 2A16.8 16.8 0 0 1 3 6.200 2 2 0 0 1 5 4z"/></svg>')

ACTIONBAR = f'''
  <div class="actionbar" id="actionBar">
    <span class="actionbar__price"><span>Сайт + Google Ads</span><strong>9 999 ₴</strong></span>
    <button class="btn btn--primary" data-modal-open>{SITE["cta_button"]} <span class="btn__arrow">→</span></button>
  </div>

  <a class="fab-call" href="{SITE["telegram_url"]}" target="_blank" rel="noopener" aria-label="Написати в Telegram">
    {TG_ICON}
  </a>
'''

TICK = ('<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true"><path d="m4 10.5 4 4 8-9"/></svg>')
TAIL = ACTIONBAR + '''
  <script src="script.js" defer></script>
</body>
</html>
'''


def cta(topic=None):
    """Closing block of every page: the form itself, not a button that opens it."""
    f = HOME["final"]
    points = "".join(f"<li>{TICK}<span>{x}</span></li>" for x in f["points"])
    return f'''
    <section class="final band band--dark" id="order" data-nav-dark>
      <div class="channel channel--top" aria-hidden="true"></div>
      <div class="shell">
        <div class="final__text">
          <h2>{f["title"]} <span class="tt">{f["title_2"]}</span></h2>
          <p class="lead">{f["lead"]}</p>
          <ul class="checklist">{points}</ul>
          <p class="final__or">{f["or"]}</p>
          <div class="final__contacts">
            <a class="btn btn--line-ink" href="{SITE["telegram_url"]}" target="_blank" rel="noopener">{TG_ICON} Telegram</a>
            <a class="btn btn--line-ink" href="tel:{SITE["phone_href"]}">{PHONE_ICON} {SITE["phone"]}</a>
          </div>
        </div>
        <form class="final__card" data-lead novalidate>
          {form("e", topic=topic)}
          <p class="form__status" role="status" aria-live="polite"></p>
        </form>
      </div>
    </section>
'''


def part(name):
    return (PARTS / name).read_text(encoding="utf-8")


# ---------- service landing pages (content/pages.json) ----------
SERVICES = {i["id"]: i for i in load("services.json")["items"]}
_PACKS = load("pricing.json")["packages"]
PRICES = {
    **{k: v["price"] for k, v in SERVICES.items()},
    "seo_month": SERVICES["seo"]["extra_price"]["price"],
    "motion_system": SERVICES["motion"]["extra_price"]["price"],
    "web_term": _PACKS[0]["term"],
    "pack": _PACKS[0]["amount"], "pack_pro": _PACKS[1]["amount"], "pack_pro_term": _PACKS[1]["term"],
}
_SAVE = bundle(PRICES["web"], PRICES["ads"], PRICES["pack"])
PRICES["save"] = _SAVE[1] if _SAVE else ""


def fill(v):
    """Put live prices from services.json / pricing.json into {tokens}."""
    if isinstance(v, str):
        if not PRICES["save"]:  # the package stopped being cheaper: say nothing about it
            v = re.sub(r", в[иы]года \{save\}", "", v)
        return re.sub(r"\{(\w+)\}", lambda m: PRICES[m.group(1)], v)
    if isinstance(v, list):
        return [fill(i) for i in v]
    if isinstance(v, dict):
        return {k: (i if k == "_help" else fill(i)) for k, i in v.items()}
    return v


_PG = load("pages.json")
PAGES_UPDATED = _PG["updated"]
PRICES = {k: v.replace(" ", "\u00a0") for k, v in PRICES.items()}  # a price never wraps mid-number
SERVICE_PAGES = {p["file"]: dict(p, title=p["title"].replace("\u00a0", " "), desc=p["desc"].replace("\u00a0", " "))
                 for p in fill(_PG)["pages"]}
HOME = fill(load("home.json"))
FOOT_SERVICES = [f for f, p in SERVICE_PAGES.items() if p["service"] != "web"]
FOOT_SITES = [f for f, p in SERVICE_PAGES.items() if p["service"] == "web"]
_GD = load("guides.json")
GUIDES = {g["file"]: dict(g, title=g["title"].replace("\u00a0", " "), desc=g["desc"].replace("\u00a0", " "))
          for g in fill(_GD)["items"]}
HUB = "porady.html"
CASES = {c["slug"]: c for c in load("portfolio.json")["cases"]}

PAGE_PATHS = {"index.html": "", "portfolio.html": "portfolio.html", "contacts.html": "contacts.html",
              **{f: f for f in SERVICE_PAGES}, HUB: HUB, **{f: f for f in GUIDES}}


def offer(price):
    """'9 999 ₴' -> UAH offer, '$400' -> USD offer."""
    return {"@type": "Offer", "price": re.sub(r"\D", "", price),
            "priceCurrency": "USD" if "$" in price else "UAH"}


def service_graph(p, base, url):
    plain = lambda t: re.sub(r"<[^>]+>", "", t)
    offers = [offer(p.get("price") or SERVICES[p["service"]]["price"])]
    if p["file"] == "stvorennya-saitiv.html":
        offers = [dict(offers[0], name="Сайт")] + [dict(offer(k["amount"]), name=k["title"]) for k in _PACKS]
    return [
        {"@type": "WebPage", "@id": url + "#page", "url": url, "name": p["title"], "description": p["desc"],
         "inLanguage": SITE["lang"], "dateModified": PAGES_UPDATED, "about": {"@id": url + "#service"}},
        {"@type": "Service", "@id": url + "#service", "name": p["short"], "serviceType": p["short"],
         "description": plain(p["lead"]), "url": url, "provider": {"@id": base + "#org"},
         "areaServed": {"@type": "Country", "name": "Україна"}, "offers": offers},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Головна", "item": base + PRE},
            {"@type": "ListItem", "position": 2, "name": p["short"], "item": url}]},
        {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": i["q"], "acceptedAnswer": {"@type": "Answer", "text": plain(i["a"])}}
            for i in p["faq"]]},
    ]


def home_faq():
    """Motion questions live on the motion page, the homepage keeps the buying ones."""
    return [i for i in load("faq.json")["items"] if "motion" not in i["q"].lower()]


def guide_graph(g, base, url):
    plain = lambda t: re.sub(r"<[^>]+>", "", t)
    return [
        {"@type": "Article", "@id": url + "#article", "headline": g["h1"], "description": g["desc"],
         "url": url, "mainEntityOfPage": url, "image": base + "public/brand/og.png", "inLanguage": SITE["lang"],
         "datePublished": g.get("published", _GD["published"]), "dateModified": g.get("updated", _GD["updated"]),
         "author": {"@id": base + "#org"}, "publisher": {"@id": base + "#org"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Головна", "item": base + PRE},
            {"@type": "ListItem", "position": 2, "name": "Поради", "item": base + PRE + HUB},
            {"@type": "ListItem", "position": 3, "name": g["short"], "item": url}]},
        {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": i["q"], "acceptedAnswer": {"@type": "Answer", "text": plain(i["a"])}}
            for i in g["faq"]]},
    ]


def seo(name, html):
    """Canonical, per-page og:url and structured data for indexable pages."""
    if name not in PAGE_PATHS:
        return html
    base = f'https://{SITE["domain"]}/'
    url = base + PRE + PAGE_PATHS[name]
    html = html.replace(f'<meta property="og:url" content="{base}" />',
                        f'<meta property="og:url" content="{url}" />', 1)
    graph = [{
        "@type": "ProfessionalService", "@id": base + "#org", "name": SITE["brand"], "url": base,
        "logo": base + "public/icon-512.png", "image": base + "public/brand/og.png",
        "description": SITE["footer"]["about"], "telephone": SITE["phone_href"], "email": SITE["email"],
        "address": {"@type": "PostalAddress", "addressLocality": "Київ", "addressCountry": "UA"},
        "areaServed": {"@type": "Country", "name": "Україна"}, "sameAs": [SITE["telegram_url"]],
        "priceRange": f'{PRICES["web"]} – {PRICES["pack_pro"]}',
        "knowsAbout": [p["short"] for p in SERVICE_PAGES.values() if "Біла Церква" not in p["short"]],
    }]
    if name == "index.html":
        graph.append({"@type": "WebSite", "@id": base + "#website", "url": base, "name": SITE["brand"],
                      "inLanguage": SITE["lang"], "publisher": {"@id": base + "#org"}})
        graph.append({"@type": "FAQPage", "@id": base + "#faq", "mainEntity": [
            {"@type": "Question", "name": i["q"], "acceptedAnswer": {"@type": "Answer", "text": i["a"]}}
            for i in home_faq()]})
    if name in SERVICE_PAGES:
        graph += service_graph(SERVICE_PAGES[name], base, url)
    if name in GUIDES:
        graph += guide_graph(GUIDES[name], base, url)
        html = html.replace('<meta property="og:type" content="website" />', '<meta property="og:type" content="article" />', 1)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("<", "\\u003c")
    verify = '  <meta name="google-site-verification" content="Z7uyYjRQ8F4qOd7Nu0nrORZaXLGE4guAdWhJu_nKBUA" />' + NL
    tags = (verify if name == "index.html" and LANG == "uk" else "") + (f'  <link rel="canonical" href="{url}" />{NL}'
            f'  <link rel="alternate" hreflang="uk" href="{base}{PAGE_PATHS[name]}" />{NL}'
            f'  <link rel="alternate" hreflang="ru" href="{base}ru/{PAGE_PATHS[name]}" />{NL}'
            f'  <link rel="alternate" hreflang="x-default" href="{base}{PAGE_PATHS[name]}" />{NL}'
            f'  <meta property="og:locale" content="{"ru_UA" if LANG == "ru" else "uk_UA"}" />{NL}'
            f'  <script type="application/ld+json">{ld}</script>{NL}')
    return html.replace("</head>", tags + "</head>", 1)


def build_crawl_files():
    base = f'https://{SITE["domain"]}/'
    def entry(p, pre):
        mod = _GD["updated"] if p in GUIDES else PAGES_UPDATED
        alt = "".join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{base}{x}{p}"/>' for h, x in (("uk", ""), ("ru", "ru/"), ("x-default", "")))
        return f"  <url><loc>{base}{pre}{p}</loc><lastmod>{mod}</lastmod>{alt}</url>{NL}"
    urls = "".join(entry(p, pre) for pre in ("", "ru/") for p in PAGE_PATHS.values())
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>{NL}<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">{NL}{urls}</urlset>{NL}',
        encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *{NL}Allow: /{NL}{NL}Sitemap: {base}sitemap.xml{NL}", encoding="utf-8")
    faq = "".join(f'### {i["q"]}{NL}{i["a"]}{NL}{NL}' for i in home_faq())
    services = "".join(f'- [{p["short"]}]({base}{f}): {p["desc"]}{NL}' for f, p in SERVICE_PAGES.items())
    (ROOT / "llms.txt").write_text(
        f'# {SITE["brand"]}{NL}{NL}> {SITE["footer"]["about"]} {SITE["footer"]["location"]}.{NL}{NL}'
        f'## Сторінки{NL}- [Головна]({base}){NL}- [Портфоліо]({base}portfolio.html){NL}- [Контакти]({base}contacts.html){NL}- [Русская версия]({base}ru/){NL}{NL}'
        f'## Послуги{NL}{services}{NL}'
        f'## Поради{NL}' + "".join(f'- [{g["h1"]}]({base}{f}): {g["desc"]}{NL}' for f, g in GUIDES.items()) + NL +
        f'## Контакти{NL}- Телефон: {SITE["phone"]}{NL}- Email: {SITE["email"]}{NL}- Telegram: {SITE["telegram_url"]}{NL}{NL}'
        f'## Часті запитання{NL}{NL}{faq}', encoding="utf-8")


def plain_price(t):
    return fill(t).replace("\u00a0", " ")


def tiles(items):
    """Linked tiles: (href, title, text, small label)."""
    return NL.join(f'''          <a class="tile" href="{h}"><span class="tile__title">{t}</span><span class="tile__text">{x}</span><span class="tile__foot"><span>{s}</span><span aria-hidden="true">→</span></span></a>''' for h, t, x, s in items)


SITE_TILES = {
    "landing.html": "Одна послуга чи товар і швидкий старт реклами",
    "sait-vizytka.html": "Коротко про вас, послуги, ціни та контакти",
    "korporatyvnyi-sait.html": "Кілька напрямів, окрема сторінка для кожного",
    "internet-magazyn.html": "Каталог, кошик і замовлення онлайн",
    "sait-dlya-salonu-krasy.html": "Послуги, майстри та запис",
    "sait-dlya-avtoservisu.html": "Ціни, дзвінок і запис на час",
    "sait-dlya-hoteliu.html": "Номери, галерея та бронювання",
}


def shot(slug, name, eager=False):
    """A project's real desktop screen with its phone view on top."""
    load_ = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img class="shot__desk" src="public/assets/work/{slug}.webp" width="960" height="600" alt="{name}" {load_} />'
            f'<img class="shot__phone" src="public/assets/work/{slug}-m.webp" width="320" height="692" alt="" {load_} />')


def home_hero():
    h = load("sections.json")["hero"]
    trust = "".join(f"<li>{TICK}<span>{x}</span></li>" for x in HOME["hero_trust"])
    return f'''
    <section class="hero hero--split band band--dark" data-nav-dark>
      <div class="hero__field" aria-hidden="true"><span class="hero__mark hero__mark--a">{MARK}</span><span class="hero__grid"></span></div>
      <div class="shell">
        <div class="hero__inner" data-hero>
          <p class="pill"><span class="pill__dot" aria-hidden="true"></span>{h["pill"]}</p>
          <h1>{h["title"]} <span class="hero__channel">{h["title_channel"]}</span></h1>
          <p class="hero__sub lead">{h["sub"]}</p>
          <div class="hero__actions">
            <a class="btn btn--primary btn--lg" href="#calc">{HOME["hero_primary"]} <span class="btn__arrow">→</span></a>
            <a class="btn btn--line-ink btn--lg" href="#works">{HOME["hero_secondary"]}</a>
          </div>
          <ul class="hero__trust">{trust}</ul>
        </div>
        <figure class="hero__shot shot">{shot("sapsan", "Sapsan Resort", True)}<figcaption>{HOME["hero_caption"]}</figcaption></figure>
      </div>
    </section>
'''


def show_card(slug, name, tag, body, live, topic, open_, want, more=""):
    return f'''          <article class="show" data-reveal>
            <a class="show__media shot shot--{slug}" href="{live}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">{shot(slug, name)}</a>
            <div class="show__body">
              <span class="work__tag">{tag}</span>
              <h3>{name}</h3>
              {body}
              <div class="show__actions">
                <button class="btn btn--primary" data-modal-open data-modal-topic="{topic}">{want}</button>
                <a class="show__link" href="{live}" target="_blank" rel="noopener">{open_} ↗</a>
              </div>{more}
            </div>
          </article>'''


def home_works():
    w = HOME["works"]
    cards = NL.join(show_card(i["slug"], i["name"], i["place"], f'<p>{i["text"]}</p>', CASES[i["slug"]]["live"], i["topic"],
                              w["open"], w["want"]) for i in w["items"])
    return f'''
    <section class="section band band--light" id="works">
      <div class="shell">
        <div class="head" data-reveal><h2>{w["title"]} <span class="tt">{w["title_2"]}</span></h2></div>
        <div class="shows">
{cards}
        </div>
        <a class="section-link" href="portfolio.html"><span>{w["all"]}</span><span class="arrow-loop">→</span></a>
      </div>
    </section>
'''


def site_pack():
    s = HOME["site_pack"]
    items = "".join(f"<li>{TICK}<span>{x}</span></li>" for x in s["items"])
    return f'''          <article class="pkg" data-reveal>
            <h3 class="pkg__title">{s["title"]}</h3>
            <p class="pkg__price"><span class="pkg__amount">{PRICES["web"]}</span><span class="pkg__term">{PRICES["web_term"]}</span></p>
            <ul class="checklist">{items}</ul>
            <button class="btn btn--line btn--wide btn--lg pkg__cta" data-modal-open data-modal-topic="{s["topic"]}">{s["cta"]} <span class="btn__arrow">→</span></button>
          </article>'''


def home_calc():
    c = HOME["calc"]
    num = lambda p: f'data-price="{re.sub(chr(92) + "D", "", p)}" data-cur="{"usd" if "$" in p else "uah"}"'
    base = NL.join(f'''              <label class="opt"><input type="radio" name="calc-base" value="{b["title"]}" {num(b["price"])} data-term="{b["term"]}"{" data-from" if b.get("from") else ""}{" checked" if b.get("on") else ""} />
                <span class="opt__box"><span class="opt__title">{b["title"]}</span><span class="opt__text">{b["text"]}</span><span class="opt__price">{c["from"] + " " if b.get("from") else ""}{b["price"]}</span></span></label>''' for b in c["base"])
    extra = NL.join(f'''              <label class="opt"><input type="checkbox" value="{b["title"]}" {num(b["price"])} />
                <span class="opt__box"><span class="opt__title">{b["title"]}</span><span class="opt__text">{b["text"]}</span><span class="opt__price">+ {b["price"]}</span></span></label>''' for b in c["extra"])
    on = next(b for b in c["base"] if b.get("on"))
    return f'''
    <section class="section band band--light" id="calc">
      <div class="shell">
        <div class="head" data-reveal><h2>{c["title"]} <span class="tt">{c["title_2"]}</span></h2></div>
        <form class="calc" data-lead data-calc data-word-from="{c["from"]}" novalidate>
          <div class="calc__opts">
            <fieldset><legend>{c["step1"]}</legend><div class="opts">
{base}
            </div></fieldset>
            <fieldset><legend>{c["step2"]}</legend><div class="opts">
{extra}
            </div></fieldset>
          </div>
          <div class="calc__sum">
            <p class="calc__label">{c["total"]}</p>
            <p class="calc__total" aria-live="polite"><strong data-total>{on["price"]}</strong><span data-term>{on["term"]}</span></p>
            <input type="hidden" name="topic" value="{on["title"]}" />
            <div class="field"><label for="cContact">Телефон або Telegram</label>
              <input id="cContact" name="contact" type="text" autocomplete="tel" placeholder="+380… або @нік" minlength="5" required /></div>
            <button class="btn btn--primary btn--wide btn--lg" type="submit">{c["cta"]} <span class="btn__arrow">→</span></button>
            <p class="form__status" role="status" aria-live="polite"></p>
            <p class="calc__note">{c["note"]}</p>
          </div>
        </form>
      </div>
    </section>
'''


def home_services():
    s = HOME["services"]
    items = [(i["page"], i["title"], i["text"], (HOME["calc"]["from"] + " " if i.get("from") else "") + i["price"]) for i in s["items"]]
    return f'''
    <section class="section band band--light rule" id="services">
      <div class="shell"><div class="head" data-reveal><h2>{s["title"]} <span class="tt">{s["title_2"]}</span></h2></div></div>
      <div class="shell shell--bleed"><div class="tiles tiles--3">
{tiles(items)}
      </div></div>
    </section>
'''


def home_sites():
    items = [(f, SERVICE_PAGES[f]["short"], x, SERVICE_PAGES[f]["card"]["price"]) for f, x in SITE_TILES.items()]
    items.append(("stvorennya-saitiv.html", "Не знаєте, що обрати?", "Порівняйте всі варіанти та ціни на одній сторінці", "Порівняти"))
    return f'''
    <section class="section band band--light rule" id="sites">
      <div class="shell"><div class="head" data-reveal><h2>{HOME["sites"]["title"]} <span class="tt">{HOME["sites"]["title_2"]}</span></h2></div></div>
      <div class="shell shell--bleed"><div class="tiles">
{tiles(items)}
      </div></div>
    </section>
'''


def home_guides():
    items = [(f, g["short"], g["card"], "Читати") for f, g in list(GUIDES.items())[:4]]
    return f'''
    <section class="section band band--light rule" id="guides">
      <div class="shell"><div class="head" data-reveal><h2>Розберіться перед замовленням. <span class="tt">Ціни та поради простими словами.</span></h2></div></div>
      <div class="shell shell--bleed"><div class="tiles">
{tiles(items)}
      </div></div>
      <div class="shell"><a class="section-link" href="{HUB}"><span>Усі поради</span><span class="arrow-loop">→</span></a></div>
    </section>
'''


def table_html(t):
    esc = lambda x: x.replace('"', "&quot;")
    thead = "".join(f'<th scope="col">{h}</th>' if h else "<td></td>" for h in t["head"])
    rows = "".join('<tr><th scope="row">' + r[0] + "</th>"
                   + "".join(f'<td data-label="{esc(h)}">{c}</td>' for h, c in zip(t["head"][1:], r[1:])) + "</tr>"
                   for r in t["rows"])
    return f'<table class="ptable"><thead><tr>{thead}</tr></thead><tbody>{rows}</tbody></table>'


def faq_html(items):
    return NL.join(f'''          <div class="faq__item">
            <h3><button class="faq__q" aria-expanded="false" aria-controls="faq-a{i}" id="faq-q{i}">{q["q"]}<span class="faq__icon" aria-hidden="true"></span></button></h3>
            <div class="faq__a" id="faq-a{i}" role="region" aria-labelledby="faq-q{i}"><div><p>{q["a"]}</p></div></div>
          </div>''' for i, q in enumerate(items, 1))


def build_guide(name):
    g = GUIDES[name]
    blocks, n = [], 1
    for s in g["sections"]:
        body = "".join(f"<p>{x}</p>" for x in s.get("p", []))
        if s.get("shot"):  # a project from the portfolio, linked to the live site
            k = CASES[s["shot"]]
            body += f'<a class="shot shot--link" href="{k["live"]}" target="_blank" rel="noopener">{shot(k["slug"], k["name"])}</a>'
        if s.get("table"):
            body += table_html(s["table"])
        if s.get("ol"):
            start = f' start="{n}"' if name == "audyt-saitu.html" and n > 1 else ""
            body += f"<ol{start}>" + "".join(f"<li>{x}</li>" for x in s["ol"]) + "</ol>"
            n += len(s["ol"])
        if s.get("list"):
            body += "<ul>" + "".join(f"<li>{x}</li>" for x in s["list"]) + "</ul>"
        if s.get("note"):
            body += f'<p class="prose__note">{s["note"]}</p>'
        blocks.append(f'          <section class="prose__block"><h2>{s["h2"]}</h2><div>{body}</div></section>')
    sp = SERVICE_PAGES[g["service"]]
    c = sp["card"]
    others = [(f, o["short"], o["card"], "Читати") for f, o in GUIDES.items() if f != name]
    return (
        head(g["title"], g["desc"]) + nav(name) + f'''
  <main id="main">
    <article>
    <header class="page-head page-head--guide band band--dark" data-nav-dark>
      <div class="shell">
        <nav class="crumbs" aria-label="Навігаційний ланцюжок"><a href="index.html">Головна</a><span aria-hidden="true">/</span><a href="{HUB}">Поради</a><span aria-hidden="true">/</span><span aria-current="page">{g["short"]}</span></nav>
        <h1>{g["h1"]}</h1>
        <p class="lead">{g["lead"]}</p>
        <p class="byline">Команда SkyBreeze · Оновлено <time datetime="{_GD["updated"]}">{_GD["updated_text"]}</time></p>
      </div>
    </header>

    <section class="section band band--light">
      <div class="shell"><div class="prose">
{NL.join(blocks)}
      </div></div>
    </section>
    </article>

    <section class="section section--offer band band--light rule">
      <div class="shell"><div class="guide-offer">
        <div><p class="offer__title">{sp["short"]} від SkyBreeze</p>
          <p class="offer__price"><strong>{c["price"]}</strong><span>{c["term"]}</span></p>
          <p class="guide-offer__more"><a href="{g["service"]}">Що входить у ціну</a></p></div>
        <div class="page-head__actions">
          <button class="btn btn--primary btn--lg" data-modal-open data-modal-topic="{g["topic"]}">{g["cta"]} <span class="btn__arrow">→</span></button>
          <a class="btn btn--line btn--lg" href="{SITE["telegram_url"]}" target="_blank" rel="noopener">Написати в Telegram</a>
        </div>
      </div></div>
    </section>

    <section class="section band band--light rule" id="faq">
      <div class="shell"><div class="head"><h2>Часті запитання</h2></div></div>
      <div class="shell shell--bleed"><div class="faq">
{faq_html(g["faq"])}
      </div></div>
    </section>

    <section class="section band band--light rule">
      <div class="shell"><div class="head"><h2>Читайте також</h2></div></div>
      <div class="shell shell--bleed"><div class="tiles">
{tiles(others)}
      </div></div>
    </section>
'''
        + cta(g["topic"]) + "  </main>\n" + footer() + modal() + TAIL
    )


def build_hub():
    return (
        head("Поради: сайт, реклама в Google та SEO для бізнесу — SkyBreeze",
             "Скільки коштує сайт і реклама в Google, що таке лендінг, як створити інтернет-магазин і перевірити свій сайт. "
             "Пояснюємо простими словами, з цінами.")
        + nav(HUB) + f'''
  <main id="main">
    <section class="page-head page-head--guide band band--dark" data-nav-dark>
      <div class="shell">
        <nav class="crumbs" aria-label="Навігаційний ланцюжок"><a href="index.html">Головна</a><span aria-hidden="true">/</span><span aria-current="page">Поради</span></nav>
        <h1>Поради для бізнесу</h1>
        <p class="lead">Скільки це коштує, з чого почати та що перевірити до оплати. Відповідаємо на те, про що нас питають перед замовленням сайту чи реклами.</p>
      </div>
    </section>
    <section class="section band band--light">
      <div class="shell shell--bleed"><h2 class="sr-only">Усі статті</h2><div class="tiles tiles--3">
{tiles([(f, g["h1"], g["card"], "Читати") for f, g in GUIDES.items()] + [("stvorennya-saitiv.html", "Ціни на наші сайти", "Усі варіанти на одній сторінці: що входить і скільки часу займає.", PRICES["web"])])}
      </div></div>
    </section>
'''
        + cta() + "  </main>\n" + footer() + modal() + TAIL
    )


def build_index():
    return (
        head("Створення сайтів у Києві та Google Ads під ключ — SkyBreeze",
             plain_price("Веб-студія SkyBreeze: сайт під ключ — {web}, разом із Google Ads — {pack}. "
                         "Лендінги, магазини, корпоративні сайти, SEO. Запуск за {web_term}. Київ і вся Україна."))
        + nav("index.html")
        + '\n  <main id="main">\n'
        + home_hero() + home_works() + part("pricing.html").replace("<!--site-pack-->", site_pack()) + home_calc()
        + home_services() + part("bento.html") + home_sites() + part("after.html")
        + home_guides() + part("faq.html")
        + cta()
        + '  </main>\n' + footer() + modal() + TAIL
    )


CASE_PAGE = {"loodgieter": "stvorennya-saitiv.html", "ferdinant": "internet-magazyn.html", "formulaoil": "sait-dlya-avtoservisu.html",
             "sapsan": "sait-dlya-hoteliu.html", "jaydee": "landing.html"}


def portfolio_body():
    pf, w = load("portfolio.json"), HOME["works"]
    cards = NL.join(show_card(
        c["slug"], c["name"], c["tag"],
        f'<dl class="case"><dt>Задача</dt><dd>{c["task"]}</dd><dt>Рішення</dt><dd>{c["solution"]}</dd><dt>Результат</dt><dd>{c["result"]}</dd></dl>',
        c["live"], "Тільки сайт", w["open"], w["want"],
        f'<a class="work__more" href="{CASE_PAGE[c["slug"]]}">{SERVICE_PAGES[CASE_PAGE[c["slug"]]]["short"]}: що входить і ціна</a>')
        for c in pf["cases"] if not c.get("hidden") and c["slug"] in CASE_PAGE)
    return f'''    <section class="page-head band band--dark" data-nav-dark>
      <div class="shell"><div data-hero>
        <h1>{pf["title"]} <span class="tt">{pf["title_2"]}</span></h1>
        <p class="lead">{pf["lead"]}</p>
      </div></div>
    </section>
    <section class="section band band--light">
      <div class="shell"><div class="shows">
{cards}
          <a class="show show--yours" href="index.html#calc"><span class="show__plus" aria-hidden="true">+</span><strong>Тут може бути ваш сайт</strong><span>Порахуйте вартість за пів хвилини</span></a>
      </div></div>
    </section>
'''


def build_portfolio():
    return (
        head("Портфоліо: приклади сайтів для бізнесу — SkyBreeze",
             "Приклади сайтів SkyBreeze: автосервіс, барбершоп, сантехнік у Бельгії, база відпочинку. Задача, рішення і посилання на живий сайт у кожному проєкті.")
        + nav("portfolio.html")
        + '\n  <main id="main">\n' + portfolio_body()
        + cta()
        + '  </main>\n' + footer() + modal() + TAIL
    )


def build_service(name):
    p = SERVICE_PAGES[name]
    if p["topic"] not in SITE["form_topics"]:
        print(f'  ! {name}: topic "{p["topic"]}" is not in form_topics')
    esc = lambda t: t.replace('"', "&quot;")
    order = f'data-modal-open data-modal-topic="{esc(p["topic"])}"'
    t = p["table"]
    thead = "".join(f'<th scope="col">{h}</th>' if h else "<td></td>" for h in t["head"])
    rows = NL.join('              <tr><th scope="row">' + r[0] + "</th>"
                   + "".join(f'<td data-label="{esc(h)}">{c}</td>' for h, c in zip(t["head"][1:], r[1:])) + "</tr>"
                   for r in t["rows"])
    blocks = []
    for sec in p["sections"]:
        body = "".join(f"<p>{x}</p>" for x in sec.get("p", []))
        if sec.get("list"):
            body += "<ul>" + "".join(f"<li>{x}</li>" for x in sec["list"]) + "</ul>"
        blocks.append(f'          <section class="prose__block"><h2>{sec["h2"]}</h2><div>{body}</div></section>')
    gets = "".join(f'<li><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" '
                   f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 10.5 4 4 8-9"/></svg>'
                   f'<span>{g}</span></li>' for g in p.get("gets") or SERVICES[p["service"]]["gets"])
    steps = NL.join(f'''          <li class="flow__item">
            <span class="flow__num">{i:02d}</span>
            <div><h3>{h}</h3><p>{d}</p></div>
          </li>''' for i, (h, d) in enumerate(p["steps"], 1))
    faq = NL.join(f'''          <div class="faq__item">
            <h3><button class="faq__q" aria-expanded="false" aria-controls="faq-a{i}" id="faq-q{i}">{q["q"]}<span class="faq__icon" aria-hidden="true"></span></button></h3>
            <div class="faq__a" id="faq-a{i}" role="region" aria-labelledby="faq-q{i}"><div><p>{q["a"]}</p></div></div>
          </div>''' for i, q in enumerate(p["faq"], 1))
    w = HOME["works"]
    cards = NL.join(show_card(c["slug"], c["name"], c["tag"], f'<p>{c["result"]}</p>', c["live"], p["topic"], w["open"], w["want"])
                    for c in (CASES[x] for x in p["cases"] if x in CASES))
    works = f'''
    <section class="section band band--light rule" id="works">
      <div class="shell"><div class="head"><h2>Приклади робіт</h2></div>
        <div class="shows shows--{len(p["cases"])}">
{cards}
        </div>
        <a class="section-link" href="portfolio.html"><span>Усі роботи в портфоліо</span><span class="arrow-loop">→</span></a></div>
    </section>
''' if cards else ""
    extra = part("motion.html") if name == "motion-design.html" else ""
    others = "".join(f'<a href="{f}">{o["short"]}</a>' for f, o in SERVICE_PAGES.items() if f != name)
    reads = "".join(f'<a href="{f}">{GUIDES[f]["short"]}</a>' for f in p.get("guides", []))
    c = p["card"]
    price = c["price"]
    cta_text = p.get("cta") or SERVICES[p["service"]]["cta"]
    tick = ('<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><path d="m4 10.5 4 4 8-9"/></svg>')
    card_items = "".join(f"<li>{tick}<span>{i}</span></li>" for i in c["items"])
    bar = TAIL.replace("<span>Сайт + Google Ads</span><strong>9 999 ₴</strong>",
                       f'<span>{p["short"]}</span><strong>{price}</strong>')
    return (
        head(p["title"], p["desc"]) + nav(name) + f'''
  <main id="main">
    <section class="page-head page-head--service band band--dark" data-nav-dark>
      <div class="shell">
        <div class="page-head__main">
        <nav class="crumbs" aria-label="Навігаційний ланцюжок"><a href="index.html">Головна</a><span aria-hidden="true">/</span><span aria-current="page">{p["short"]}</span></nav>
        <h1>{p["h1"]} <span class="tt">{p["h1_2"]}</span></h1>
        <p class="lead">{p["lead"]}</p>
        <div class="page-head__actions">
          <button class="btn btn--primary btn--lg" {order}>{cta_text} <span class="btn__arrow">→</span></button>
          <a class="btn btn--line-ink btn--lg" href="{SITE["telegram_url"]}" target="_blank" rel="noopener">Написати в Telegram</a>
        </div>
        </div>
        <aside class="offer" aria-label="Ціна">
          <p class="offer__title">{c["title"]}</p>
          <p class="offer__price"><strong>{c["price"]}</strong><span>{c["term"]}</span></p>
          <ul class="checklist">{card_items}</ul>
          <p class="offer__alt">{c["alt"]}</p>
        </aside>
      </div>
    </section>

    <section class="section band band--light">
      <div class="shell">
        <div class="head"><h2>{t["title"]}</h2></div>
        <table class="ptable">
          <thead><tr>{thead}</tr></thead>
          <tbody>
{rows}
          </tbody>
        </table>
        <p class="small muted-note">{t["note"]} Ціни актуальні на {_PG["updated_text"]} року.</p>
      </div>
    </section>
{extra}{works}
    <section class="section band band--light rule">
      <div class="shell">
        <div class="prose">
          <section class="prose__block"><h2>Що ви отримаєте</h2><div><ul class="checklist">{gets}</ul></div></section>
{NL.join(blocks)}
        </div>
      </div>
    </section>

    <section class="section band band--light rule">
      <div class="shell"><div class="head"><h2>Як ми працюємо</h2></div></div>
      <div class="shell shell--bleed">
        <ol class="flow">
{steps}
        </ol>
      </div>
    </section>
    <section class="section band band--light rule" id="faq">
      <div class="shell"><div class="head"><h2>Часті запитання</h2></div></div>
      <div class="shell shell--bleed">
        <div class="faq">
{faq}
        </div>
      </div>
      <div class="shell"><nav class="related" aria-label="Інші послуги"><span>Інші послуги:</span>{others}</nav>
        <nav class="related related--next" aria-label="Корисно прочитати"><span>Корисно прочитати:</span>{reads}</nav></div>
    </section>
'''
        + cta(p["topic"]) + "  </main>\n" + footer() + modal() + bar
    )


def build_thanks():
    body = '''
    <section class="thanks band band--dark" data-nav-dark>
      <div class="shell">
        <div class="thanks__inner" data-hero>
          <span class="thanks__check" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m4 12.5 5 5L20 6.5"/></svg>
          </span>
          <span class="tag tag--ok">Заявку прийнято</span>
          <h1>Дякуємо! <span class="tt">Ми вже отримали вашу заявку.</span></h1>
          <p class="lead">
            Зв’яжемося <strong>протягом робочого дня</strong> — уточнимо задачу та запропонуємо
            оптимальний варіант. Якщо питання термінове, телефонуйте просто зараз.
          </p>
          <div class="thanks__actions">
            <a class="btn btn--primary btn--lg" href="tel:''' + SITE["phone_href"] + '''">Зателефонувати <span class="btn__arrow">→</span></a>
            <a class="btn btn--line-ink btn--lg" href="''' + SITE["telegram_url"] + '''" target="_blank" rel="noopener">Написати в Telegram <span class="btn__arrow">→</span></a>
          </div>
        </div>
      </div>
    </section>

    <section class="section band band--light">
      <div class="shell shell--bleed">
        <ol class="flow">
          <li class="flow__item" data-reveal>
            <span class="flow__num">01</span>
            <div><h3>Читаємо заявку</h3><p>Дивимося, що ви написали про бізнес і яку задачу треба вирішити.</p></div>
          </li>
          <li class="flow__item" data-reveal>
            <span class="flow__num">02</span>
            <div><h3>Телефонуємо або пишемо</h3><p>Коротко уточнимо деталі — нішу, строки та що вже пробували.</p></div>
          </li>
          <li class="flow__item" data-reveal>
            <span class="flow__num">03</span>
            <div><h3>Надсилаємо пропозицію</h3><p>Формат роботи, строки та вартість — без зобов’язань з вашого боку.</p></div>
          </li>
        </ol>
      </div>
      <div class="shell">
        <a class="section-link" href="portfolio.html" data-reveal>
          <span>Поки чекаєте — подивіться наші роботи</span>
          <span class="arrow-loop">→</span>
        </a>
      </div>
    </section>
'''
    gate = (
        '  <meta name="robots" content="noindex, nofollow" />\n'
        "  <script>(function(){try{var raw=sessionStorage.getItem('skybreeze:lead');"
        "var ok=raw&&(Date.now()-parseInt(raw,10))<30*60*1000;"
        "if(!ok){location.replace('index.html');}}catch(e){}})();</script>\n"
    )
    return (
        head("Дякуємо за заявку — SkyBreeze",
             "Заявку прийнято. Зв'яжемося протягом робочого дня.",
             extra=gate)
        + nav("thanks.html")
        + '\n  <main id="main">\n' + body + '  </main>\n'
        + footer() + modal() + TAIL
    )


def build_404():
    """GitHub Pages serves /404.html for every missing address, at any depth, in both languages.
    So all links and assets here are root-relative, and the page offers both language versions."""
    body = '''
    <section class="thanks band band--dark" data-nav-dark>
      <div class="shell">
        <div class="thanks__inner" data-hero>
          <span class="tag">Помилка 404</span>
          <h1>Сторінку не знайдено <span class="tt">Можливо, адреса змінилася.</span></h1>
          <p class="lead">
            Перевірте адресу або перейдіть на головну. Якщо шукали щось конкретне, напишіть нам, підкажемо.
            <br><span lang="ru">Страница не найдена. Перейдите на <a href="/ru/">русскую версию сайта</a>.</span>
          </p>
          <div class="thanks__actions">
            <a class="btn btn--primary btn--lg" href="/">На головну <span class="btn__arrow">→</span></a>
            <a class="btn btn--line-ink btn--lg" href="/portfolio.html">Портфоліо <span class="btn__arrow">→</span></a>
            <a class="btn btn--line-ink btn--lg" href="/contacts.html">Контакти <span class="btn__arrow">→</span></a>
          </div>
        </div>
      </div>
    </section>
'''
    html = (
        head("Сторінку не знайдено — SkyBreeze",
             "Такої сторінки немає на сайті SkyBreeze. Перейдіть на головну, у портфоліо або напишіть нам.",
             extra='  <meta name="robots" content="noindex" />\n')
        + nav("404.html")
        + '\n  <main id="main">\n' + body + '  </main>\n'
        + footer() + modal() + TAIL
    )
    # there is no /ru/404.html, so the language switch points to both home pages
    html = re.sub(r'<div class="lang"[^>]*>.*?</div>',
                  '<div class="lang" role="group" aria-label="Мова сайту"><a href="/" hreflang="uk" lang="uk" aria-current="true">UA</a>'
                  '<a href="/ru/" hreflang="ru" lang="ru">RU</a></div>', html, count=1, flags=re.S)
    # relative links break on deep missing addresses (/ru/a/b), so make them root-relative
    html = re.sub(r'(href|src)="(?!/|#|https?:|tel:|mailto:|data:|javascript:)(?:\./)?', r'\1="/', html)
    return html.replace('href="/index.html', 'href="/')


def build_contacts():
    body = f'''
    <section class="page-head band band--dark" data-nav-dark>
      <div class="shell">
        <div data-hero>
          <span class="tag">Контакти</span>
          <h1>Зв'язатися <span class="tt">з нами</span></h1>
          <p class="lead">
            Розкажіть про свій бізнес — ми безкоштовно проаналізуємо нішу, конкурентів
            та запропонуємо оптимальний варіант запуску.
          </p>
        </div>
      </div>
    </section>

    <section class="band band--light">
      <div class="shell">
        <div class="contact-grid">
          <div data-reveal>
            <h2 class="h-sm">Напишіть нам</h2>
            <ul class="contact-list">
              <li><a href="mailto:{SITE["email"]}"><span class="k">Email</span><span class="v">{SITE["email"]}</span></a></li>
              <li><a href="{SITE["telegram_url"]}" target="_blank" rel="noopener"><span class="k">Telegram</span><span class="v">{SITE["telegram_handle"]}</span></a></li>
              <li><a href="tel:{SITE["phone_href"]}"><span class="k">Телефон</span><span class="v">{SITE["phone"]}</span></a></li>
            </ul>
            <p class="small muted-note">
              Відповідаємо протягом робочого дня. Консультація безкоштовна та без зобов'язань.
            </p>
          </div>

          <div data-reveal>
            <h2 class="h-sm">Залишити заявку</h2>
            <p class="small form-card__lead">Заповніть коротку форму — ми зв'яжемося та запропонуємо рішення.</p>
            <form id="pageForm" data-lead novalidate>
              {form("p", note=False)}
              <p class="form__status" id="pageFormStatus" role="status" aria-live="polite"></p>
            </form>
          </div>
        </div>
      </div>
    </section>
'''
    return (
        head("Контакти: замовити сайт або рекламу — SkyBreeze",
             "Контакти SkyBreeze: телефон, Telegram і форма заявки. Безкоштовно проаналізуємо нішу та порахуємо вартість сайту й Google Ads. Київ і вся Україна.")
        + nav("contacts.html")
        + '\n  <main id="main">\n' + body + '  </main>\n'
        + footer() + modal() + TAIL
    )


if __name__ == "__main__":
    for name, builder in (("index.html", build_index),
                          ("portfolio.html", build_portfolio),
                          ("contacts.html", build_contacts),
                          ("thanks.html", build_thanks),
                          *((f, (lambda f=f: build_service(f))) for f in SERVICE_PAGES),
                          (HUB, build_hub),
                          *((f, (lambda f=f: build_guide(f))) for f in GUIDES)):
        html = seo(name, builder())
        # link to "/" rather than its duplicate address /index.html
        html = html.replace('href="index.html"', 'href="./"').replace('href="index.html#', 'href="./#')
        if LANG == "ru":
            html = ui(html)
            html = re.sub(r'(href|src)="(public/|styles\.css|script\.js)', r'\1="../\2', html)
        OUT.mkdir(exist_ok=True)
        (OUT / name).write_text(html, encoding="utf-8")
        print("wrote", PRE + name)
    if LANG == "uk":
        (OUT / "404.html").write_text(build_404(), encoding="utf-8")
        print("wrote 404.html")
        build_crawl_files()
        # the Russian copy is the same build with content/ru.json applied
        env = dict(os.environ, SITE_LANG="ru", PYTHONUTF8="1")
        for step in ("parts.py", "build.py"):
            subprocess.run([sys.executable, str(ROOT / step)], env=env, check=True)
    else:
        text = "".join((OUT / n).read_text(encoding="utf-8") for n in [p.name for p in OUT.glob("*.html")]).replace("\u00a0", " ")
        missing = [t for t in SEEN if fill(t).replace("\u00a0", " ") in text]
        if missing:
            print(f"  ! no Russian translation for {len(missing)} strings (content/ru.json)")
            if os.environ.get("RU_DUMP"):
                pathlib.Path(os.environ["RU_DUMP"]).write_text(json.dumps(missing, ensure_ascii=False, indent=0), encoding="utf-8")
