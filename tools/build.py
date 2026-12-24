"""Build the Chemistry Lab site (Whiteboard site's generator, for Chemistry Lab): every page in every language, as plain HTML that search engines can read.

  python tools/build.py

Reads content/strings.json (the site's text in 14 languages), content/strings-pages.json (text of
the separate pages) and content/site.json (languages, tutorials and their screenshots), and writes:

  index.html, features/, tutorials/, support/          English, at the top
  <lang>/index.html, <lang>/features/, ...             the other 13 languages
  sitemap.xml                                          every page, with its language versions

Each page links its other language versions (hreflang), carries a canonical address, a title and
description of its own, and structured data (the app itself on the home page, breadcrumbs on the
others), which is what Google uses to understand the site and may show as sitelinks.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://citromoseper.github.io/Chemistry-Lab-site/'
APP = 'https://citromoseper.github.io/Chemistry-Lab/'
REPO = 'https://github.com/CITROMOSEPER/Chemistry-Lab'
# The app's channels, in the footer and the structured data (brand names, the same in every language).
SOCIALS = []
# The author's other apps, in the footer (name, address).
OTHER_APPS = [('Whiteboard', 'https://citromoseper.github.io/Whiteboard-site/'), ('Circuit Lab', 'https://citromoseper.github.io/Circuit-Lab-site/'), ('Physics Lab', 'https://citromoseper.github.io/Physics-Lab-site/')]
KOFI = 'https://ko-fi.com/citromoseper'

TEXT = json.loads((ROOT / 'content' / 'strings.json').read_text(encoding='utf-8'))
for lang, extra in json.loads((ROOT / 'content' / 'strings-pages.json').read_text(encoding='utf-8')).items():
    TEXT[lang].update(extra)
SITE = json.loads((ROOT / 'content' / 'site.json').read_text(encoding='utf-8'))
LANGS = SITE['langs']                       # [code, own name, English name]
PAGES = ['', 'features/', 'tutorials/', 'support/', 'privacy/']
PRIVACY_SECTIONS = [1, 2, 4, 5, 6, 7, 8]        # pv1t/pv1p … in strings-pages.json (numbered as on the sister sites)
PARA = '\n\n'                               # between paragraphs in a text

e = lambda s: html.escape(s, quote=True)


def prefix(lang):
    return '' if lang == 'en' else lang + '/'


def url(lang, page):
    return BASE + prefix(lang) + page


def page_html(lang, page, body, title, desc, jsonld):
    T = lambda k: e(TEXT[lang].get(k) or TEXT['en'][k])
    depth = (0 if lang == 'en' else 1) + (1 if page else 0)
    root = '../' * depth                              # to the site's top folder
    here = root + prefix(lang)                        # to this language's home
    rtl = lang == 'ar'
    alternates = ''.join(f'<link rel="alternate" hreflang="{l}" href="{url(l, page)}">\n' for l, _, _ in LANGS)
    alternates += f'<link rel="alternate" hreflang="x-default" href="{url("en", page)}">\n'
    langs = ''.join(
        f'<li><a href="{root + prefix(l) + page}" hreflang="{l}" lang="{l}" data-lang="{l}"'
        f'{" aria-current=\"true\"" if l == lang else ""}><span>{e(own)}</span><small>{"" if l == "en" else e(en)}</small></a></li>'
        for l, own, en in LANGS)
    own_name = next(o for l, o, _ in LANGS if l == lang)
    cur = lambda p: ' aria-current="page"' if p == page else ''
    return f'''<!doctype html>
<html lang="{lang}" dir="{'rtl' if rtl else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#fbfbfa" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#161618" media="(prefers-color-scheme: dark)">
<link rel="canonical" href="{url(lang, page)}">
{alternates}<meta property="og:type" content="website">
<meta property="og:site_name" content="Chemistry Lab">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url(lang, page)}">
<meta property="og:image" content="{BASE}img/og.png">
<meta property="og:locale" content="{lang}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}img/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}img/icon-180.png">
<link rel="preload" href="{root}fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{root}fonts/bricolage-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}css/site.css">
<script>
  // The theme before the first paint, so nothing flashes.
  (function () {{ try {{ var t = localStorage.getItem('site.theme'); if (t === 'light' || t === 'dark') document.documentElement.dataset.theme = t; }} catch (e) {{}} }})();
</script>
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
</head>
<body data-root="{root}">
<a class="skip" href="#main">{T('skip')}</a>

<header class="top">
  <nav class="wrap" aria-label="Main">
    <a class="brand" href="{here}">
      <img src="{root}img/icon.svg" alt="" width="34" height="34">
      <span>Chemistry Lab</span>
    </a>
    <div class="nav-links">
      <a class="opt" href="{here}features/"{cur('features/')}>{T('navFeatures')}</a>
      <a class="opt" href="{here}tutorials/"{cur('tutorials/')}>{T('navTutorials')}</a>
      <a class="opt" href="{here}support/"{cur('support/')}>{T('navSupport')}</a>
      <a class="opt" href="{REPO}">GitHub</a>
      <div class="tools">
        <div class="lang">
          <button id="lang-btn" aria-haspopup="true" aria-expanded="false" aria-label="{T('language')}">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.6 3.8 5.6 3.8 9s-1.2 6.4-3.8 9c-2.6-2.6-3.8-5.6-3.8-9S9.4 5.6 12 3z"/></svg>
            <span id="lang-name">{e(own_name)}</span>
          </button>
          <ul id="lang-list" hidden>{langs}</ul>
        </div>
        <button class="theme-switch" id="theme-switch" role="switch" aria-checked="false" aria-label="{T('darkMode')}" title="{T('darkMode')}">
          <span class="knob">
            <svg class="sun" viewBox="0 0 24 24" fill="none" stroke="#ff9500" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></svg>
            <svg class="moon" viewBox="0 0 24 24" fill="#ffe14d" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>
          </span>
        </button>
      </div>
      <a class="btn-pill" href="{APP}">{T('openApp')}</a>
    </div>
  </nav>
</header>

<main id="main">
{body}
</main>

<footer class="bottom">
  <div class="wrap">
    <div class="who">
      <img src="{root}img/icon.svg" alt="" width="24" height="24">
      <span>Nemes Dániel © 2026-now</span>
    </div>
    <nav class="links" aria-label="Footer">
      <a href="{APP}">{T('openApp')}</a>
      <a href="{here}features/">{T('navFeatures')}</a>
      <a href="{here}tutorials/">{T('navTutorials')}</a>
      <a href="{here}support/">{T('navSupport')}</a>
      <a href="{KOFI}">Ko-fi</a>
{''.join(f'      <a href="{u}">{n}</a>' + chr(10) for n, u in SOCIALS)}      <a href="{REPO}">{T('footSource')}</a>
      <a href="{REPO}/blob/main/LICENSE">{T('footLicense')}</a>
      <a href="{REPO}/blob/main/THIRD-PARTY-NOTICES.md">{T('footNotices')}</a>
      <a href="{here}privacy/"{cur('privacy/')}>{T('navPrivacy')}</a>
{''.join(f'      <a href="{u}">{n}</a>' + chr(10) for n, u in OTHER_APPS)}    </nav>
  </div>
</footer>

<script src="{root}js/site.js"></script>
</body>
</html>
'''


# ---- Page bodies ------------------------------------------------------------------------
ARROW = '<svg class="fwd" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

CARD_ICONS = [
    # A real simulation: a flask with what is in it in balance
    '<path d="M13 32h22l3 6a3 3 0 0 1-3 4H13a3 3 0 0 1-3-4z" fill="#ff2d55" fill-opacity="0.28"/><path class="ink" d="M18 6h12M20 6v13L9.5 38a3 3 0 0 0 3 4h23a3 3 0 0 0 3-4L28 19V6" stroke-width="3.5"/><circle cx="20" cy="35" r="2.2" fill="#ff9500" stroke="#ff9500"/><circle cx="28" cy="37" r="2.2" fill="#ff9500" stroke="#ff9500"/>',
    # Pouring: a tilted tube over a beaker
    '<path class="ink" d="M15 24v15a3 3 0 0 0 3 3h14a3 3 0 0 0 3-3V24" stroke-width="3.5"/><path d="M16.5 33h17v7h-17z" fill="#1a6bff" fill-opacity="0.35"/><path d="M41 5L27 13" stroke="#8e8e93" stroke-width="8"/><path d="M25 15v17" stroke="#1a6bff" stroke-width="3"/>',
    # The shelf: three bottles
    '<path class="ink" d="M4 41h40" stroke-width="3.5"/><path d="M8 41V24l2-4v-6h5v6l2 4v17" stroke="#af52de" stroke-width="3" fill="#af52de" fill-opacity="0.22"/><path d="M20 41V20l2-4v-6h5v6l2 4v21" stroke="#34c759" stroke-width="3" fill="#34c759" fill-opacity="0.22"/><path d="M32 41V26l2-4v-5h5v5l2 4v15" stroke="#ff9500" stroke-width="3" fill="#ff9500" fill-opacity="0.22"/>',
    # Colors: tubes from red to violet
    '<path d="M8 22h6v15a3 3 0 0 1-6 0z" fill="#ff3b30"/><path d="M21 22h6v15a3 3 0 0 1-6 0z" fill="#34c759"/><path d="M34 22h6v15a3 3 0 0 1-6 0z" fill="#5e5ce6"/><path class="ink" d="M5.5 7h11M8 7v30a3 3 0 0 0 6 0V7M18.5 7h11M21 7v30a3 3 0 0 0 6 0V7M31.5 7h11M34 7v30a3 3 0 0 0 6 0V7" stroke-width="3"/>',
    # Heat: a flame under a dish
    '<path class="ink" d="M8 9h32c-1 9-6 12-11 12H19C14 21 9 18 8 9z" stroke-width="3.5"/><path d="M24 26c7 6 8 9 6 13a7 7 0 0 1-12 0c-2-4 1-6 3-8 0 2 1 3 2 3 2-2 2-5 1-8z" fill="#ff9500" fill-opacity="0.35" stroke="#ff6a00" stroke-width="3"/>',
    # Currents: two electrodes in a beaker, and the wire
    '<path class="ink" d="M9 20v19a3 3 0 0 0 3 3h24a3 3 0 0 0 3-3V20" stroke-width="3.5"/><path d="M10.5 29h27v11h-27z" fill="#1a6bff" fill-opacity="0.28"/><path d="M17 16v20" stroke="#8e8e93" stroke-width="5"/><path d="M31 16v20" stroke="#c0673a" stroke-width="5"/><path d="M17 14c0-10 14-10 14 0" stroke="#ff3b30" stroke-width="3"/>',
    # Measuring: a titration curve
    '<path class="ink" d="M8 6v34h34" stroke-width="3.5"/><path d="M11 35c10 0 13-1 14-10s3-13 15-14" stroke="#1a6bff" stroke-width="3.5"/><circle cx="25" cy="23" r="3" fill="#ff9500" stroke="#ff9500"/>',
    # Live sharing: two people's pointers on a bar
    '<path class="ink" d="M10 36L38 30" stroke-width="7"/><circle cx="14" cy="14" r="8" fill="#ff3b30" fill-opacity="0.2"/><circle cx="14" cy="14" r="3.5" fill="#ff3b30"/><circle cx="36" cy="12" r="8" fill="#34c759" fill-opacity="0.2"/><circle cx="36" cy="12" r="3.5" fill="#34c759"/>',
    # Exports that open again: a page with the flask inside it
    '<rect class="ink" x="6" y="6" width="30" height="36" rx="4" stroke-width="3.5"/><path d="M18 17h6M19.5 17v6l-6 9.5a1.5 1.5 0 0 0 1.5 2.5h12a1.5 1.5 0 0 0 1.5-2.5l-6-9.5v-6" stroke="#1a6bff" stroke-width="2.6"/><path d="M36 6l6 6" stroke="#ff9500" stroke-width="3"/>',
    # Nova: a sparkle beside a node
    '<path d="M24 4Q28 19 44 24Q28 29 24 44Q20 29 4 24Q20 19 24 4Z" fill="#ff7f7f" fill-opacity="0.35" stroke="#ff7f7f" stroke-width="3.5"/><circle class="ink" cx="24" cy="24" r="3.5" stroke-width="3"/>',
    # The examples: a stack of cards with a play button
    '<rect x="12" y="5" width="30" height="26" rx="5" stroke="#af52de" stroke-width="3" fill="#af52de" fill-opacity="0.2"/><rect class="ink" x="5" y="14" width="32" height="28" rx="5" stroke-width="3.5"/><path d="M17.5 22v12l10-6z" fill="#ff9500" stroke="#ff9500" stroke-width="2"/>',
]
CARD_ORDER = [1, 2, 3, 4, 5, 6, 7, 11, 10, 8, 9]       # the cards f{n}t/f{n}p and CARD_ICONS[n - 1], as they are shown


def cards(T, level='h3'):
    return '<div class="cards">' + ''.join(
        f'<article class="card{" wide" if i == CARD_ORDER[-1] and len(CARD_ICONS) % 3 == 2 else ""}"><svg viewBox="0 0 48 48" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{icon}</svg>'
        f'<{level} class="display">{T(f"f{i}t")}</{level}><p>{T(f"f{i}p")}</p></article>'
        for i, icon in ((n, CARD_ICONS[n - 1]) for n in CARD_ORDER)) + '</div>'


def support_box(T, heading='h2'):
    return f'''<div class="support">
        <div class="text">
          <p class="hand">{T('supHand')}</p>
          <{heading} class="display">{T('supTitle')}</{heading}>
          <p class="lead">{T('supLead')}</p>
        </div>
        <div class="actions">
          <a class="coffee" href="{KOFI}">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9h13v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/><path d="M17 10h1.5a2.5 2.5 0 0 1 0 5H17"/><path d="M8 3v2M12 3v2"/></svg>
            <span>{T('supCoffee')}</span>
          </a>
          <a class="sponsor" href="https://github.com/sponsors/CITROMOSEPER">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>
            <span>{T('supSponsor')}</span>
          </a>
          <a class="star" href="{REPO}">{T('supStar')}</a>
        </div>
      </div>'''


def home_body(lang, T, here):
    teasers = ''.join(
        f'<a class="teaser" href="{here}tutorials/#{tu["key"]}"><img data-shot="{tu.get("teaser") or tu["steps"][0][1]}" src="{{ROOT}}img/shots/{tu.get("teaser") or tu["steps"][0][1]}-light.webp" alt="" width="1536" height="960" loading="lazy"><span>{T(tu["key"])}</span></a>'
        for tu in SITE['tutorials'] if tu['key'] in SITE['teasers'])
    return f'''<section class="hero" id="top">
    <div class="wrap">
      <div class="hero-text">
        <h1 class="display"><span>{T('heroTitleA')}</span> <mark>{T('heroTitleB')}</mark></h1>
        <p class="lead">{T('heroLead')}</p>
        <div class="ctas">
          <a class="btn btn-primary" href="{APP}"><span>{T('ctaStart')}</span> {ARROW}</a>
          <a class="btn btn-ghost" href="{here}tutorials/">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 5h16v11H4z"/><path d="M9 20h6M12 16v4"/><path d="M8 11l3 2 5-5" stroke="#ff3b30"/></svg>
            <span>{T('ctaTour')}</span>
          </a>
        </div>
      </div>
      <div class="hero-art">
        <img class="hero-clip" data-shot="hero" src="{{ROOT}}img/hero-light.webp" alt="{T('heroClipAlt')}" width="960" height="600" fetchpriority="high">
      </div>
    </div>
  </section>

  <section class="strip" aria-label="Chemistry Lab">
    <div class="wrap">
      <span>{T('fact1')}</span><span>{T('fact2')}</span><span>{T('fact3')}</span><span>{T('fact4')}</span><span>{T('fact5')}</span>
    </div>
  </section>

  <section class="block">
    <div class="wrap">
      <div class="section-head">
        <h2 class="display">{T('featTitle')}</h2>
        <p>{T('featLead')}</p>
      </div>
      {cards(T)}
      <a class="more" href="{here}features/">{T('seeAll')} {ARROW}</a>
    </div>
  </section>

  <section class="block">
    <div class="wrap">
      <div class="section-head">
        <h2 class="display">{T('tutTitle')}</h2>
        <p>{T('tutLead')}</p>
      </div>
      <div class="teasers">{teasers}</div>
      <a class="more" href="{here}tutorials/">{T('openTutorials')} {ARROW}</a>
    </div>
  </section>

  <section class="block last">
    <div class="wrap">{support_box(T)}</div>
  </section>'''


def features_body(lang, T, here):
    topics = ''.join(
        f'''<section class="topic" id="{tu['key']}">
          <h2 class="display">{T(tu['key'])}</h2>
          <ul>{''.join(f"<li><b>{T(k + 'T')}</b><span>{T(k + 'P')}</span></li>" for k, _ in tu['steps'])}</ul>
          <a class="more" href="{here}tutorials/#{tu['key']}">{T('toTutorial')} {ARROW}</a>
        </section>''' for tu in SITE['tutorials'])
    return f'''<section class="block first">
    <div class="wrap">
      <div class="section-head">
        <h1 class="display">{T('allTitle')}</h1>
        <p>{T('allLead')}</p>
      </div>
      {cards(T, 'h2')}
      <div class="topics">{topics}</div>
      <a class="btn btn-primary cta-end" href="{APP}"><span>{T('ctaStart')}</span> {ARROW}</a>
    </div>
  </section>'''


def tutorials_body(lang, T, here):
    data = {
        'tutorials': [{'key': tu['key'], 'name': TEXT[lang].get(tu['key']) or TEXT['en'][tu['key']],
                       'steps': [{'shot': shot, 't': TEXT[lang].get(k + 'T') or TEXT['en'][k + 'T'], 'p': TEXT[lang].get(k + 'P') or TEXT['en'][k + 'P']}
                                 for k, shot in tu['steps']]} for tu in SITE['tutorials']],
    }
    first = data['tutorials'][0]
    # The first tutorial is written into the page too, so it reads without scripts.
    steps = ''.join(f'<li><button{" aria-current=\"step\"" if i == 0 else ""}><span class="num">{i + 1}</span><b>{e(s["t"])}</b><span class="t">{e(s["p"])}</span></button></li>'
                    for i, s in enumerate(first['steps']))
    tabs = ''.join(f'<button role="tab" id="tab-{i}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{e(tu["name"])}</button>'
                   for i, tu in enumerate(data['tutorials']))
    return f'''<section class="block first" id="tutorials">
    <div class="wrap">
      <div class="tut-head">
        <div class="section-head">
          <h1 class="display">{T('tutTitle')}</h1>
          <p>{T('tutLead')}</p>
        </div>
        <a href="{REPO}#readme">{T('tutGuide')}</a>
      </div>
      <div class="tabs" role="tablist" id="tut-tabs">{tabs}</div>
      <div class="tutorial" role="tabpanel" id="tut-panel" aria-labelledby="tab-0">
        <figure class="shot">
          <img id="tut-img" src="{{ROOT}}img/shots/{first['steps'][0]['shot']}-light.webp" alt="{e(first['steps'][0]['t'])}" width="1536" height="960">
          <button class="nav-btn prev" id="tut-prev" aria-label="{T('prev')}" disabled><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button>
          <button class="nav-btn next" id="tut-next" aria-label="{T('next')}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button>
        </figure>
        <ol class="steps" id="tut-steps">{steps}</ol>
      </div>
      <script type="application/json" id="tut-data">{json.dumps(data, ensure_ascii=False).replace('</', '<\\/')}</script>
    </div>
  </section>'''


def support_body(lang, T, here):
    return f'''<section class="block first">
    <div class="wrap">
      {support_box(T, 'h1')}
      <div class="issues">
        <h2 class="display">{T('issuesT')}</h2>
        <p>{T('issuesP')}</p>
        <a class="btn btn-ghost" href="{REPO}/issues/new">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7.5v5.5M12 16.5v.01"/></svg>
          <span>{T('issuesLink')}</span>
        </a>
      </div>
    </div>
  </section>'''


def privacy_body(lang, T, here):
    # Paragraphs are separated by blank lines in the text.
    paras = lambda k: ''.join(f'<p>{p}</p>' for p in T(k).split(PARA))
    sections = ''.join(f'<section><h2 class="display">{T(f"pv{i}t")}</h2>{paras(f"pv{i}p")}</section>'
                       for i in PRIVACY_SECTIONS)
    note = '' if lang == 'en' else f'<p class="policy-note">{T("privEn")} <a href="{here.rsplit(lang + "/", 1)[0]}privacy/" hreflang="en" lang="en">English</a></p>'
    return f'''<section class="block first">
    <div class="wrap">
      <article class="policy">
        <div class="section-head">
          <h1 class="display">{T('privT')}</h1>
          <p>{T('privLead')}</p>
          <p class="policy-date">{T('privDate')}</p>
        </div>
        {note}
        {sections}
        <a class="btn btn-ghost" href="{REPO}/issues/new">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7.5v5.5M12 16.5v.01"/></svg>
          <span>{T('privAsk')}</span>
        </a>
      </article>
    </div>
  </section>'''


BODIES = {'': home_body, 'features/': features_body, 'tutorials/': tutorials_body, 'support/': support_body, 'privacy/': privacy_body}
NAV_KEY = {'features/': 'navFeatures', 'tutorials/': 'navTutorials', 'support/': 'navSupport', 'privacy/': 'navPrivacy'}


def main():
    sitemap = []
    for lang, _, _ in LANGS:
        L = TEXT[lang]
        T = lambda k, L=L: e(L.get(k) or TEXT['en'][k])
        raw = lambda k, L=L: L.get(k) or TEXT['en'][k]
        for page in PAGES:
            depth = (0 if lang == 'en' else 1) + (1 if page else 0)
            root = '../' * depth
            here = root + prefix(lang)
            body = BODIES[page](lang, T, here).replace('{ROOT}', root)
            if page == '':
                title, desc = raw('pageTitle'), raw('pageDesc')
                jsonld = {'@context': 'https://schema.org', '@graph': [
                    {'@type': 'WebSite', 'name': 'Chemistry Lab', 'url': url(lang, ''), 'inLanguage': lang},
                    {'@type': 'WebApplication', 'name': 'Chemistry Lab', 'url': APP, 'applicationCategory': 'EducationalApplication',
                     'operatingSystem': 'Any (runs in a web browser)', 'browserRequirements': 'A modern web browser',
                     'description': desc, 'image': BASE + 'img/og.png', 'inLanguage': [l for l, _, _ in LANGS],
                     'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'},
                     'author': {'@type': 'Person', 'name': 'Nemes Dániel', 'url': 'https://github.com/CITROMOSEPER'},
                     'sameAs': [REPO] + [u for _, u in SOCIALS], 'softwareHelp': url(lang, 'tutorials/')},
                ]}
            else:
                name = raw(NAV_KEY[page])
                title = f'{name} – Chemistry Lab'
                desc = {'features/': raw('allLead'), 'tutorials/': raw('tutLead'), 'support/': raw('supLead'), 'privacy/': raw('privLead')}[page]
                desc = raw('heroLead') + ' ' + desc if page not in ('support/', 'privacy/') else desc
                if page == 'privacy/': title = f"{raw('privT')} – Chemistry Lab"
                jsonld = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                    {'@type': 'ListItem', 'position': 1, 'name': raw('home'), 'item': url(lang, '')},
                    {'@type': 'ListItem', 'position': 2, 'name': name, 'item': url(lang, page)}]}
            out = ROOT / prefix(lang) / page / 'index.html'
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(page_html(lang, page, body, title, desc, jsonld), encoding='utf-8', newline='\n')
            sitemap.append((lang, page))
    # Sitemap: every page once, each listing all its language versions.
    rows = []
    for lang, page in sitemap:
        alts = ''.join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{url(l, page)}"/>' for l, _, _ in LANGS)
        alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{url("en", page)}"/>'
        rows.append(f'  <url>\n    <loc>{url(lang, page)}</loc>{alts}\n  </url>')
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
                                      + '\n'.join(rows) + '\n</urlset>\n', encoding='utf-8', newline='\n')
    print(f'{len(sitemap)} pages in {len(LANGS)} languages, and sitemap.xml')


if __name__ == '__main__':
    main()
