# -*- coding: utf-8 -*-
"""
Builds the static QoLRC website from src/content.py.
Run from the repository root:  python3 src/build.py
English pages go in the repository root, Danish pages in /da/.
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import content as C  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["en", "da"]

UI = {
    "skip": {"en": "Skip to main content", "da": "Gå til hovedindhold"},
    "menu": {"en": "Menu", "da": "Menu"},
    "switch": {"en": "Dansk", "da": "English"},
    "switch_label": {"en": "Se siden på dansk", "da": "View this page in English"},
    "read_more_studies": {"en": "See our ongoing studies", "da": "Se vores igangværende studier"},
    "contact_us": {"en": "Contact us", "da": "Kontakt os"},
    "registry": {"en": "ClinicalTrials.gov", "da": "ClinicalTrials.gov"},
    "our_role": {"en": "Our role", "da": "Vores rolle"},
    "visit": {"en": "Visit website", "da": "Besøg hjemmeside"},
    "pages": {"en": "Pages", "da": "Sider"},
    "all_contact": {"en": "All contact details", "da": "Alle kontaktoplysninger"},
    "home": {"en": "Home", "da": "Forside"},
    "breadcrumb": {"en": "Breadcrumb", "da": "Brødkrumme"},
    "figures": {"en": "QoLRC in numbers", "da": "QoLRC i tal"},
    "profile": {"en": "Research profile", "da": "Forskerprofil"},
    "more_info": {"en": "More information", "da": "Mere information"},
    "danish_badge": {"en": "Danish validation", "da": "Dansk validering"},
    "our_paper": {"en": "Our paper", "da": "Vores artikel"},
    "useful_links": {"en": "Useful links", "da": "Nyttige links"},
    "photos": {"en": "Photos:", "da": "Fotos:"},
    "read_more": {"en": "Read more", "da": "Læs mere"},
    "prev_news": {"en": "Earlier news", "da": "Tidligere nyheder"},
    "next_news": {"en": "More news", "da": "Flere nyheder"},
    "pro_pubs": {"en": "PRO publications", "da": "PRO-publikationer"},
    "more_photos": {"en": "More photos", "da": "Flere billeder"},
    "no_news": {"en": "News will appear here.", "da": "Nyheder vises her."},
    "recent_events": {"en": "Recent events", "da": "Seneste nyt"},
    "all_news": {"en": "All news and events", "da": "Alle nyheder"},
    "all": {"en": "All", "da": "Alle"},
    "filter_by": {"en": "Filter by person", "da": "Filtrér efter person"},
    "pub_source": {"en": "From PubMed, updated automatically every week. Last updated", "da": "Fra PubMed, opdateres automatisk hver uge. Senest opdateret"},
    "become_rep": {"en": "Become a patient representative", "da": "Bliv patientrepræsentant"},
    "how_we_help": {"en": "How we can help", "da": "Hvordan vi kan hjælpe"},
    "portrait_of": {"en": "Portrait of", "da": "Portræt af"},
    "photo_missing": {"en": "Photo coming soon", "da": "Foto følger"},
}


def t(value, lang):
    """Return the text for a language; plain strings are used as they are."""
    if isinstance(value, dict):
        return value[lang]
    return value


def esc(text):
    """Escape text and turn TODO(...) markers into visible notes."""
    out = html.escape(text)
    return re.sub(r"TODO\((.*?)\)", r'<mark class="todo">To do: \1</mark>', out)


def page_path(page, lang):
    base = "" if lang == "en" else "da/"
    return base + ("index.html" if page == "about" else page + "/index.html")


def url(page, lang, depth):
    prefix = "../" * depth
    base = "" if lang == "en" else "da/"
    tail = "index.html" if os.environ.get("QOLRC_PREVIEW") else ""
    return prefix + base + ("" if page == "about" else page + "/") + tail


def depth_of(page, lang):
    return (0 if page == "about" else 1) + (1 if lang == "da" else 0)


def layout(page, lang, title, body, description):
    d = depth_of(page, lang)
    up = "../" * d
    other = "da" if lang == "en" else "en"
    labels = {p: (en if lang == "en" else da) for p, en, da in C.NAV}
    current = ' aria-current="page"'
    nav_items = "\n".join(
        f'<li><a href="{url(p, lang, d)}"{current if p == page else ""}>{esc(labels[p])}</a></li>'
        for p, _, _ in C.NAV
    )
    footer_links = "\n".join(
        f'<li><a href="{url(p, lang, d)}">{esc(labels[p])}</a></li>' for p, _, _ in C.NAV
    )
    canonical = C.SITE["domain"] + "/" + page_path(page, lang).replace("index.html", "")
    alt = C.SITE["domain"] + "/" + page_path(page, other).replace("index.html", "")
    full_title = (title + " | " if page != "about" else "") + "QoLRC, " + t(C.SITE["name"], lang)
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="{lang}" href="{canonical}">
<link rel="alternate" hreflang="{other}" href="{alt}">
<link rel="icon" href="{up}assets/favicon.png" type="image/png">
<link rel="stylesheet" href="{up}assets/style.css">
</head>
<body>
<a class="skip" href="#main">{UI['skip'][lang]}</a>
<div class="topbar">
  <div class="wrap topbar-inner">
    <span>{esc(t(C.SITE['affiliation'], lang))}</span>
    <a class="lang-switch" href="{url(page, other, d)}" hreflang="{other}" lang="{other}" aria-label="{UI['switch_label'][lang]}">{UI['switch'][lang]}</a>
  </div>
</div>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{url('about', lang, d)}">
      <img class="brand-logo" src="{up}assets/img/logo.png" alt="Quality of Life Research Center OUH" width="828" height="394">
    </a>
    <a class="button header-cta" href="{url('contact', lang, d)}">{UI['contact_us'][lang]}</a>
  </div>
  <nav class="main-nav" aria-label="{UI['pages'][lang]}">
    <div class="wrap">
      <details class="nav-toggle">
        <summary>{UI['menu'][lang]}</summary>
        <ul>{nav_items}</ul>
      </details>
      <ul class="nav-desktop">{nav_items}</ul>
    </div>
  </nav>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div>
      <a class="brand brand-footer" href="{url('about', lang, d)}">
        <img class="brand-logo" src="{up}assets/img/logo-white.png" alt="Quality of Life Research Center OUH" width="828" height="394">
      </a>
      <p>{esc(t(C.SITE['footer_text'], lang))}</p>
    </div>
    <nav aria-label="{UI['pages'][lang]}">
      <p class="footer-heading">{UI['pages'][lang]}</p>
      <ul class="footer-links">{footer_links}</ul>
    </nav>
    <div>
      <p class="footer-heading">{UI['contact_us'][lang]}</p>
      <address>{"<br>".join(esc(t(line, lang)) for line in C.CONTACT['address'][1:5])}</address>
      <p><a href="mailto:{C.CONTACT['email']}">{C.CONTACT['email']}</a></p>
      <p><a href="{url('contact', lang, d)}">{UI['all_contact'][lang]} &rarr;</a></p>
    </div>
  </div>
  <div class="footer-bottom"><div class="wrap">{esc(t(C.SITE['privacy'], lang))} {UI['photos'][lang]} <a href="https://unsplash.com">Unsplash</a>.</div></div>
</footer>
</body>
</html>
"""


def page_header(page, title, intro, lang):
    d = depth_of(page, lang)
    src, has_photo = art(f"header-{page}", "", "../" * d)
    style = (f' style="background-image:linear-gradient(100deg, rgba(10,42,51,.94) 0%, rgba(15,61,74,.85) 45%, rgba(15,61,74,.45) 100%), url(\'{src}\')"'
             if has_photo else "")
    return f"""<section class="page-head{' page-head-photo' if has_photo else ''}"{style}>
  <div class="wrap">
    <nav class="crumbs" aria-label="{UI['breadcrumb'][lang]}">
      <a href="{url('about', lang, d)}">{UI['home'][lang]}</a> <span aria-hidden="true">/</span> <span aria-current="page">{esc(title)}</span>
    </nav>
    <h1>{esc(title)}</h1>
    <p class="lead">{esc(t(intro, lang))}</p>
  </div>
</section>"""


def nav_label(page, lang):
    for p, en, da in C.NAV:
        if p == page:
            return en if lang == "en" else da


# ------------------------------------------------------------------ pages

def art(photo_name, fallback, up):
    """Use a real photo from assets/img/photos/ if it exists, otherwise the generated artwork."""
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        if os.path.exists(os.path.join(ROOT, "assets", "img", "photos", photo_name + ext)):
            return f"{up}assets/img/photos/{photo_name}{ext}", True
    return f"{up}assets/img/{fallback}", False


def about(lang):
    a = C.ABOUT
    d = depth_of("about", lang)
    up = "../" * d
    hero_src, _ = art("hero", "hero-art.svg", up)
    band_src, band_photo = art("band", "band-art.svg", up)
    band_overlay = "linear-gradient(90deg, rgba(10,42,51,.92), rgba(10,42,51,.7)), " if band_photo else ""
    paras = "\n".join(f"<p>{md_links(p)}</p>" for p in a["intro"][lang])
    cards = "\n".join(
        f"""<li class="card theme">
  <div class="card-icon"><img src="{up}assets/img/icons/theme-{i}.svg" alt="" width="56" height="56"></div>
  <div class="card-body">
    <h3>{esc(t(th['title'], lang))}</h3>
    <p>{esc(t(th['text'], lang))}</p>
    {f'<p><a href="{url("patients", lang, d)}">{UI["become_rep"][lang]} &rarr;</a></p>' if i == 6 else ""}
  </div>
</li>"""
        for i, th in enumerate(a["themes"], 1)
    )
    figures = "\n".join(
        f'<li><span class="fig-value">{esc(f["value"])}</span><span class="fig-label">{esc(t(f["label"], lang))}</span></li>'
        for f in a["figures"]
    )
    latest = sorted_news()[:9]
    recent = (f"""<section class="section news-section">
  <div class="wrap">
    <div class="section-head"><h2 class="section-title">{UI['recent_events'][lang]}</h2>
      <a href="{url('news', lang, d)}">{UI['all_news'][lang]} &rarr;</a></div>
    <div class="news-carousel">
      <button type="button" class="news-arrow news-prev" aria-label="{UI['prev_news'][lang]}" disabled><svg viewBox="0 0 60 170" aria-hidden="true"><path d="M46 12 L14 85 L46 158"/></svg></button>
      <ul class="news-track">{news_cards(latest, lang, up, teaser=True)}</ul>
      <button type="button" class="news-arrow news-next" aria-label="{UI['next_news'][lang]}"><svg viewBox="0 0 60 170" aria-hidden="true"><path d="M14 12 L46 85 L14 158"/></svg></button>
    </div>
  </div>
</section>
<script>
(function () {{
  document.querySelectorAll('.news-teaser').forEach(function (c) {{
    var t = c.querySelector('.news-text'), m = c.querySelector('.news-more');
    if (t && m && t.scrollHeight <= t.clientHeight + 1) m.hidden = true;
  }});
  var box = document.querySelector('.news-carousel');
  if (!box) return;
  var track = box.querySelector('.news-track'), prev = box.querySelector('.news-prev'), next = box.querySelector('.news-next');
  var step = function () {{ var c = track.querySelector('li'); return c ? c.getBoundingClientRect().width + parseFloat(getComputedStyle(track).columnGap || 0) : track.clientWidth; }};
  var ends = function () {{
    var max = track.scrollWidth - track.clientWidth - 2;
    prev.disabled = track.scrollLeft <= 2; next.disabled = track.scrollLeft >= max;
    box.classList.toggle('news-static', max <= 0);
  }};
  // Hovering an arrow scrolls slowly in that direction; a click or tap moves one card.
  var dir = 0, raf = 0;
  var glide = function () {{ if (!dir) return; track.scrollLeft += dir * 4; ends(); raf = requestAnimationFrame(glide); }};
  [[prev, -1], [next, 1]].forEach(function (p) {{
    var b = p[0], d = p[1];
    b.addEventListener('pointerenter', function (e) {{ if (e.pointerType !== 'mouse' || b.disabled) return; dir = d; track.classList.add('gliding'); cancelAnimationFrame(raf); raf = requestAnimationFrame(glide); }});
    b.addEventListener('pointerleave', function () {{ dir = 0; cancelAnimationFrame(raf); track.classList.remove('gliding'); }});
    b.addEventListener('click', function () {{ track.scrollBy({{ left: d * step(), behavior: 'smooth' }}); }});
  }});
  track.addEventListener('scroll', ends, {{ passive: true }});
  new ResizeObserver(ends).observe(track);
  ends();
}})();
</script>""" if latest else "")
    body = f"""<section class="hero" style="background-image:url('{hero_src}')">
  <div class="wrap">
    <div class="hero-panel">
      <p class="eyebrow">{esc(t(C.SITE['affiliation'], lang))}</p>
      <h1>{esc(t(a['hero_title'], lang))}</h1>
      <p class="hero-lead">{esc(t(a['hero_lead'], lang))}</p>
      <p class="hero-actions"><a class="button" href="{url('studies', lang, d)}">{UI['read_more_studies'][lang]} &rarr;</a></p>
    </div>
  </div>
</section>
<section class="figures" aria-label="{UI['figures'][lang]}">
  <div class="wrap"><ul class="figures-list">{figures}</ul></div>
</section>
<section class="section">
  <div class="wrap split">
    <div class="prose">
      <p class="kicker">QoLRC</p>
      <h2>{esc(t(a['intro_heading'], lang))}</h2>
      {paras}
    </div>
    <aside class="contact-box" aria-labelledby="cb-h">
      <h2 id="cb-h">{esc(t(a['contact_box_heading'], lang))}</h2>
      <p>{esc(t(a['contact_box_text'], lang))}</p>
      <p><a class="button button-accent" href="{url('contact', lang, d)}">{UI['contact_us'][lang]} &rarr;</a></p>
    </aside>
  </div>
</section>
<section class="quote-band">
  <div class="wrap quote-inner">
    <img class="quote-photo" src="{up}assets/img/photos/divider.jpg" alt=""  width="1400" height="787">
    <blockquote class="quote-text"><p>{esc(t(a['quote'], lang))}</p></blockquote>
  </div>
</section>
<section class="section section-tint">
  <div class="wrap">
    <h2 class="section-title">{esc(t(a['themes_heading'], lang))}</h2>
    <ul class="grid grid-3">{cards}</ul>
  </div>
</section>
<section class="slim-band">
  <div class="wrap slim-inner">
    <p class="slim-text">{esc(t(C.INVOLVE_BAND, lang))}</p>
    <p class="slim-action"><a class="button button-accent" href="{url('patients', lang, d)}">{UI['become_rep'][lang]} &rarr;</a></p>
  </div>
</section>
{recent}
{collab_section(lang, "about", compact=True, tint=True)}
<section class="band" style="background-image:{band_overlay}url('{band_src}')">
  <div class="wrap band-inner">
    <div>
      <h2>{esc(t(a['advice_heading'], lang))}</h2>
      <p>{esc(t(a['advice_text'], lang))}</p>
    </div>
    <p><a class="button button-accent" href="{url('pro', lang, d)}">{UI['how_we_help'][lang]} &rarr;</a></p>
  </div>
</section>"""
    return layout("about", lang, nav_label("about", lang), body, t(a["hero_lead"], lang))


def studies(lang):
    sections = []
    for gid, gtitle in C.STUDY_GROUPS:
        items = []
        for s in [x for x in C.STUDIES if x.get("group") == gid]:
            reg = ""
            if s["nct"]:
                reg = (f'<a class="tag tag-link" href="https://clinicaltrials.gov/study/{s["nct"]}">'
                       f'{UI["registry"][lang]}: {s["nct"]}</a>')
            if s.get("euct"):
                reg += (f' <a class="tag tag-link" href="https://euclinicaltrials.eu/ctis-public/view/{s["euct"]}">'
                        f'EU CT: {s["euct"]}</a>')
            status = f'<span class="tag tag-status">{esc(t(s["status"], lang))}</span>' if s.get("status") else ""
            role = t(s.get("role", ""), lang) if s.get("role") else ""
            role_html = f'<p class="meta"><strong>{UI["our_role"][lang]}:</strong> {esc(role)}</p>' if role else ""
            items.append(f"""<li class="card study">
  <p class="tags">{status}<span class="tag">{esc(t(s['disease'], lang))}</span>{reg}</p>
  <h3>{esc(t(s['title'], lang))}</h3>
  <p>{esc(t(s['text'], lang))}</p>
  {role_html}
</li>""")
        sections.append(f"""<h2 class="section-title study-group">{esc(t(gtitle, lang))}</h2>
<ul class="grid grid-2 study-grid">{''.join(items)}</ul>""")
    body = page_header("studies", nav_label("studies", lang), C.STUDIES_INTRO, lang) + f"""
<section class="section studies-scene">
  <div class="wrap">{''.join(sections)}</div>
</section>
<script>
(function () {{
  var cards = document.querySelectorAll('.studies-scene .study');
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  cards.forEach(function (c) {{ c.classList.add('float-in'); }});
  var io = new IntersectionObserver(function (es) {{
    es.forEach(function (e) {{ if (e.isIntersecting) {{ e.target.classList.add('in'); io.unobserve(e.target); }} }});
  }}, {{ rootMargin: '0px 0px -8% 0px' }});
  cards.forEach(function (c) {{ io.observe(c); }});
}})();
</script>"""
    return layout("studies", lang, nav_label("studies", lang), body, t(C.STUDIES_INTRO, lang))


def md_links(text):
    """Escape text, then turn [label](https://...) into links."""
    out = esc(text)
    return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', out)


def pro(lang):
    P = C.PRO
    d = depth_of("pro", lang)
    groups = []
    for g in P["instrument_groups"]:
        rows = []
        for i in g["items"]:
            name = (f'<a href="{i["url"]}">{esc(i["name"])}</a>' if i.get("url") else esc(i["name"]))
            badge = f' <span class="tag tag-dk">{UI["danish_badge"][lang]}</span>' if i.get("danish") else ""
            paper = (f' <a class="paper-link" href="https://doi.org/{html.escape(i["doi"])}">{UI["our_paper"][lang]}</a>'
                     if i.get("doi") else "")
            rows.append(f'<li><span class="inst-name">{name}</span>{badge}<span class="inst-what">{esc(t(i["what"], lang))}{paper}</span></li>')
        groups.append(f'''<div class="card inst-group"><h3>{esc(t(g["title"], lang))}</h3><ul class="inst-list">{"".join(rows)}</ul></div>''')
    def adv_cards(items):
        return "\n".join(
            f"""<li class="card theme-plain"><h3>{esc(t(a['title'], lang))}</h3><p>{esc(t(a['text'], lang))}</p></li>"""
            for a in items)
    adv = adv_cards(P["advice"][:2])
    collab = adv_cards(P["advice"][2:])
    links = "\n".join(f'<li><a href="{l["url"]}">{esc(l["name"])}</a></li>' for l in P["links"])
    body = page_header("pro", nav_label("pro", lang), P["intro"], lang) + f"""
<section class="section photo-scene">
  <div class="wrap">
    <h2 class="section-title">{esc(t(P['instruments_heading'], lang))}</h2>
    <p class="lead-dark">{esc(t(P['instruments_note'], lang))}</p>
    <div class="grid grid-2 inst-grid">{''.join(groups)}</div>
  </div>
</section>
<section class="section section-tint">
  <div class="wrap">
    <h2 class="section-title">{esc(t(P['advice_heading'], lang))}</h2>
    <ul class="grid grid-2">{adv}</ul>
    <h2 class="section-title study-group">{esc(t(P['collab_heading'], lang))}</h2>
    <p class="lead-dark">{esc(t(P['collab_intro'], lang))}</p>
    <ul class="grid grid-2">{collab}</ul>
    <p class="center-cta"><a class="button" href="{url('contact', lang, d)}">{UI['contact_us'][lang]} &rarr;</a></p>
  </div>
</section>
<section class="section">
  <div class="wrap split">
    <div class="prose">
      <h2>{esc(t(P['resources_heading'], lang))}</h2>
      <p class="resource-callout">{md_links(t(P['proteus'], lang))}</p>
    </div>
    <aside class="card">
      <h3>{UI['useful_links'][lang]}</h3>
      <ul class="link-list">{links}</ul>
    </aside>
  </div>
</section>"""
    return layout("pro", lang, nav_label("pro", lang), body, t(P["intro"], lang))


def patients(lang):
    P = C.PATIENTS
    d = depth_of("patients", lang)
    why = "\n".join(f"<p>{esc(x)}</p>" for x in P["why"][lang])
    tasks = "\n".join(
        f"""<li class="card theme-plain"><h3>{esc(t(x['title'], lang))}</h3><p>{esc(t(x['text'], lang))}</p></li>"""
        for x in P["tasks"])
    who = "\n".join(f"<li>{esc(x)}</li>" for x in P["who"][lang])
    practical = "\n".join(f"<li>{esc(x)}</li>" for x in P["practical"][lang])
    email = P["join_email"]
    email_html = (f'<a class="button button-accent" href="mailto:{email}">{esc(email)}</a>'
                  if "@" in email and "TODO" not in email else esc(email))
    title = t(P["title"], lang)
    body = page_header("patients", title, P["intro"], lang) + f"""
<section class="section">
  <div class="wrap split">
    <div class="prose">
      <h2>{esc(t(P['why_heading'], lang))}</h2>
      {why}
    </div>
    <aside class="contact-box">
      <h2>{esc(t(P['join_heading'], lang))}</h2>
      <p>{esc(t(P['join_text'], lang))}</p>
      <p>{email_html}</p>
      <p class="small-note">{esc(t(P['join_privacy'], lang))}</p>
    </aside>
  </div>
</section>
<section class="section section-tint">
  <div class="wrap">
    <h2 class="section-title">{esc(t(P['tasks_heading'], lang))}</h2>
    <ul class="grid grid-2">{tasks}</ul>
  </div>
</section>
<section class="quote-band quote-band-flip">
  <div class="wrap quote-inner">
    <img class="quote-photo" src="{"../" * d}assets/img/photos/involve.jpg" alt="" width="918" height="1224" loading="lazy">
    <blockquote class="quote-text"><p>{esc(t(P['quote'], lang))}</p></blockquote>
  </div>
</section>
<section class="section">
  <div class="wrap grid grid-2">
    <div class="card"><h2>{esc(t(P['who_heading'], lang))}</h2><ul class="checklist">{who}</ul></div>
    <div class="card"><h2>{esc(t(P['practical_heading'], lang))}</h2><ul class="checklist">{practical}</ul></div>
  </div>
</section>"""
    return layout("patients", lang, title, body, t(P["intro"], lang))


MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "da": ["januar", "februar", "marts", "april", "maj", "juni", "juli", "august", "september", "oktober", "november", "december"],
}


def fmt_date(d, lang):
    y, m, day = d.split("-")
    if lang == "da":
        return f"{int(day)}. {MONTHS['da'][int(m) - 1]} {y}"
    return f"{MONTHS['en'][int(m) - 1]} {int(day)}, {y}"


def news_id(n):
    """Anchor id of a news item on the News page (date + first words of the English title)."""
    slug = re.sub(r"[^a-z0-9]+", "-", t(n["title"], "en").lower()).strip("-")[:40].strip("-")
    return f"n-{n['date']}-{slug}"


def news_cards(posts, lang, up, teaser=False):
    """News cards. teaser=True (homepage): equal-height cards, text cut to a few lines,
    and a Read more link to the item on the News page when the text is cut."""
    out = []
    d_news = url("news", lang, up.count("../"))
    for n in posts:
        img = (f'<img class="news-img" src="{up}assets/img/news/{n["photo"]}" alt="" width="1200" height="900">'
               if n.get("photo") else "")
        if teaser:
            link = f'<p class="news-more"><a href="{d_news}#{news_id(n)}">{UI["read_more"][lang]} &rarr;</a></p>'
            out.append(f"""<li class="card news-card news-teaser">
  {img}
  <div class="card-body">
    <p class="news-date"><time datetime="{n['date']}">{fmt_date(n['date'], lang)}</time></p>
    <h3>{esc(t(n['title'], lang))}</h3>
    <p class="news-text">{esc(t(n['text'], lang))}</p>
    {link}
  </div>
</li>""")
            continue
        link = (f'<p><a href="{n["link"]}">{UI["read_more"][lang]} &rarr;</a></p>' if n.get("link") else "")
        gallery = ""
        if n.get("gallery"):
            items = "".join(
                f'<li><a href="{up}assets/img/news/{g.get("full", g["file"])}">'
                f'<img src="{up}assets/img/news/{g["file"]}" alt="{esc(t(g["alt"], lang))}" width="900" height="900"></a></li>'
                for g in n["gallery"])
            gallery = f'<ul class="news-gallery" aria-label="{UI["more_photos"][lang]}">{items}</ul>'
        link = gallery + link
        out.append(f"""<li class="card news-card" id="{news_id(n)}">
  {img}
  <div class="card-body">
    <p class="news-date"><time datetime="{n['date']}">{fmt_date(n['date'], lang)}</time></p>
    <h3>{esc(t(n['title'], lang))}</h3>
    <p>{esc(t(n['text'], lang))}</p>
    {link}
  </div>
</li>""")
    return "".join(out)


def sorted_news():
    return sorted(getattr(C, "NEWS", []), key=lambda n: n["date"], reverse=True)


def news(lang):
    d = depth_of("news", lang)
    posts = sorted_news()
    inner = f'<ul class="grid grid-3 news-grid">{news_cards(posts, lang, "../" * d)}</ul>' if posts else f"<p>{UI['no_news'][lang]}</p>"
    body = page_header("news", nav_label("news", lang), C.NEWS_INTRO, lang) + f"""
<section class="section">
  <div class="wrap">{inner}</div>
</section>"""
    return layout("news", lang, nav_label("news", lang), body, t(C.NEWS_INTRO, lang))


def initials(name):
    if name.startswith("TODO"):
        return "?"
    parts = [p for p in name.split() if p[0].isalpha()]
    return (parts[0][0] + parts[-1][0]).upper()


def members(lang):
    d = depth_of("team", lang)
    up = "../" * d
    def card(m):
        photo_file = os.path.join(ROOT, "assets", "img", "people", m["photo"]) if m["photo"] else ""
        if photo_file and os.path.exists(photo_file):
            pic = f'<img class="portrait" src="{up}assets/img/people/{m["photo"]}" alt="{esc(UI["portrait_of"][lang])} {esc(m["name"])}" width="400" height="500">'
        else:
            pic = (f'<div class="portrait portrait-placeholder" role="img" aria-label="{esc(UI["photo_missing"][lang])}">'
                   f'<img src="{up}assets/img/portrait-placeholder.svg" alt="" width="400" height="500">'
                   f'<span>{esc(UI["photo_missing"][lang])}</span></div>')
        links = ""
        if m["email"]:
            links += f'<p><a href="mailto:{m["email"]}">{esc(m["email"])}</a></p>'
        if m.get("profile"):
            links += f'<p><a href="{m["profile"]}">{UI["profile"][lang]}<span class="visually-hidden">: {esc(m["name"])}</span> &rarr;</a></p>'
        if m.get("orcid"):
            links += f'<p class="orcid"><a href="https://orcid.org/{m["orcid"]}">ORCID {m["orcid"]}</a></p>'
        return f"""<li class="card member">
  {pic}
  <div class="member-body">
    <h3>{esc(m['name'])}</h3>
    <p class="role">{esc(t(m['title'], lang))}</p>
    <p>{esc(t(m['bio'], lang))}</p>
    {links}
  </div>
</li>"""
    sections = []
    for gid, gtitle in C.MEMBER_GROUPS:
        by_name = {m["name"]: m for m in C.MEMBERS}
        people = [by_name[nm] for nm, g in C.MEMBER_GROUP_OF.items() if g == gid and nm in by_name]
        if people:
            sections.append(f'<h2 class="section-title study-group">{esc(t(gtitle, lang))}</h2>'
                            f'<ul class="grid grid-3 members-grid">{"".join(card(m) for m in people)}</ul>')
    missing = [m["name"] for m in C.MEMBERS if m["name"] not in C.MEMBER_GROUP_OF]
    assert not missing, f"members without group: {missing}"
    body = page_header("team", nav_label("team", lang), C.MEMBERS_INTRO, lang) + f"""
<section class="section">
  <div class="wrap">{''.join(sections)}</div>
</section>"""
    return layout("team", lang, nav_label("team", lang), body, t(C.MEMBERS_INTRO, lang))


def load_pubmed():
    path = os.path.join(ROOT, "src", "publications.json")
    if not os.path.exists(path):
        return None
    import json
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def publications(lang):
    data = load_pubmed()
    if not data or not data.get("publications"):
        inner = f"<p>{esc(t(C.PUBLICATIONS_EMPTY, lang))}</p>"
    else:
        pubs = data["publications"]
        match = {m: [re.compile(rx) for rx in rxs] for m, rxs in data.get("author_match", {}).items()}
        present = {m for p in pubs for m in p["members"]}
        team_order = list(C.MEMBER_GROUP_OF)
        members = [m for m in team_order if m in present] + sorted(present - set(team_order))
        has_pro = any("pro" in p for p in pubs)
        n_pro = sum(1 for p in pubs if p.get("pro"))
        chips = []
        if has_pro:
            chips.append(f'<button type="button" class="chip chip-pro" aria-pressed="true" data-filter="pro">{UI["pro_pubs"][lang]} ({n_pro})</button>')
        for m in members:
            n = sum(1 for p in pubs if m in p["members"])
            chips.append(f'<button type="button" class="chip" aria-pressed="false" data-filter="{esc(m)}">{esc(m)} ({n})</button>')
        chips.append(f'<button type="button" class="chip" aria-pressed="{"false" if has_pro else "true"}" data-filter="all">{UI["all"][lang]} ({len(pubs)})</button>')
        out, year = [], None
        for p in pubs:
            if p["year"] != year:
                if year is not None:
                    out.append("</ol></section>")
                year = p["year"]
                year_hidden = has_pro and not any(q.get("pro") for q in pubs if q["year"] == year)
                out.append(f'<section class="pub-year" data-year="{year}"{" hidden" if year_hidden else ""}><h2 class="year">{year or ""}</h2><ol class="pubs">')
            flags = [any(rx.search(a) for rxs in match.values() for rx in rxs) for a in p["authors"]]
            names, gap = [], False
            n = len(p["authors"])
            for k, (a, is_member) in enumerate(zip(p["authors"], flags)):
                keep = n <= 12 or k < 10 or k == n - 1 or is_member
                if keep:
                    if gap:
                        names.append("…")
                        gap = False
                    names.append(f"<strong>{esc(a)}</strong>" if is_member else esc(a))
                else:
                    gap = True
            cite = esc(p["journal"])
            if p.get("volume"):
                cite += f" {esc(p['volume'])}"
                if p.get("issue"):
                    cite += f"({esc(p['issue'])})"
            if p.get("pages"):
                cite += f":{esc(p['pages'])}"
            links = f'<a href="https://pubmed.ncbi.nlm.nih.gov/{p["pmid"]}/">PubMed</a>'
            if p.get("doi"):
                links += f' · <a href="https://doi.org/{html.escape(p["doi"])}">DOI</a>'
            hid = " hidden" if has_pro and not p.get("pro") else ""
            out.append(f'''<li data-members="{esc("|".join(p["members"]))}" data-pro="{1 if p.get("pro") else 0}"{hid}><span class="pub-title">{esc(p["title"])}</span> <span class="pub-authors">{", ".join(names)}.</span> <em>{cite}</em>. {p["year"]}. <span class="pub-links">{links}</span></li>''')
        out.append("</ol></section>")
        inner = f"""<div class="pub-tools">
  <p class="pub-updated">{UI['pub_source'][lang]} {esc(data.get('updated', ''))}.</p>
  <div class="chips" role="group" aria-label="{UI['filter_by'][lang]}">{''.join(chips)}</div>
</div>
{''.join(out)}
<script>
(function () {{
  var chips = document.querySelectorAll('.chip');
  chips.forEach(function (c) {{
    c.addEventListener('click', function () {{
      var f = c.getAttribute('data-filter');
      chips.forEach(function (o) {{ o.setAttribute('aria-pressed', o === c ? 'true' : 'false'); }});
      document.querySelectorAll('.pubs li').forEach(function (li) {{
        li.hidden = !(f === 'all' || (f === 'pro' ? li.getAttribute('data-pro') === '1' : li.getAttribute('data-members').split('|').indexOf(f) > -1));
      }});
      document.querySelectorAll('.pub-year').forEach(function (sec) {{
        sec.hidden = !sec.querySelector('li:not([hidden])');
      }});
    }});
  }});
}})();
</script>"""
    body = page_header("publications", nav_label("publications", lang), C.PUBLICATIONS_INTRO, lang) + f"""
<section class="section">
  <div class="wrap prose-wide">{inner}</div>
</section>"""
    return layout("publications", lang, nav_label("publications", lang), body, t(C.PUBLICATIONS_INTRO, lang))


def sponsors_section(lang, up):
    items = []
    for sp in getattr(C, "SPONSORS", []):
        f = os.path.join(ROOT, "assets", "img", "sponsors", sp.get("logo") or "")
        if sp.get("logo") and os.path.exists(f):
            inner = f'<img src="{up}assets/img/sponsors/{sp["logo"]}" alt="{esc(sp["name"])}">'
        else:
            inner = f'<span class="sponsor-name">{esc(sp["name"])}</span>'
        if sp.get("url"):
            inner = f'<a href="{sp["url"]}">{inner}</a>'
        items.append(f'<li class="sponsor">{inner}</li>')
    if not items:
        return ""
    return f"""
<section class="section section-tint">
  <div class="wrap">
    <h2 class="section-title">{esc(t(C.SPONSORS_HEADING, lang))}</h2>
    <p class="lead-dark">{esc(t(C.SPONSORS_INTRO, lang))}</p>
    <ul class="sponsor-grid">{''.join(items)}</ul>
  </div>
</section>"""


def collab_section(lang, page, compact=False, tint=False):
    """Collaboration map (assets/js/collab-map.js). Data comes from MAP_COUNTRIES, STUDIES and MAP_EXTRA."""
    import json
    d = depth_of(page, lang)
    up = "../" * d
    T = C.COLLAB
    studies = []
    for s in list(C.STUDIES) + list(C.MAP_EXTRA):
        if not s.get("countries"):
            continue
        title = t(s["title"], lang)
        short = t(s["short"], lang) if s.get("short") else title.split(":")[0]
        link, label = s.get("link", ""), s.get("link_label", "")
        if not link and s.get("nct"):
            link, label = "https://clinicaltrials.gov/study/" + s["nct"], s["nct"]
        if not link and s.get("euct"):
            link, label = "https://euclinicaltrials.eu/ctis-public/view/" + s["euct"], "EU CT " + s["euct"]
        studies.append({"t": title, "s": short, "r": t(s.get("role", {"en": "", "da": ""}), lang),
                        "c": s["countries"], "l": link, "ll": label})
    data = {
        "countries": {k: {"n": t(v["name"], lang), "ll": v["anchor"], "id": v["id"]} for k, v in C.MAP_COUNTRIES.items()},
        "studies": studies,
        "text": {k: t(v, lang) for k, v in T.items()},
    }
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    fig = f"""<div class="collab-map"><svg role="img" aria-label="{esc(t(T['map_label'], lang))}"></svg>
      <p class="collab-loading">{esc(t(T['loading'], lang))}</p><div class="collab-tip" hidden></div></div>"""
    scripts = f"""<script src="{up}assets/js/vendor/d3-array.min.js" defer></script>
<script src="{up}assets/js/vendor/d3-geo.min.js" defer></script>
<script src="{up}assets/js/vendor/topojson-client.min.js" defer></script>
<script src="{up}assets/js/collab-map.js" defer></script>"""
    if compact:
        inner = f"""<div class="wrap collab-teaser">
    <div class="prose">
      <h2>{esc(t(T['heading'], lang))}</h2>
      <p>{esc(t(T['home_intro'], lang))}</p>
      <p><a class="button" href="{url('partners', lang, d)}">{esc(t(T['home_link'], lang))} &rarr;</a></p>
    </div>
    {fig}
  </div>"""
    else:
        inner = f"""<div class="wrap">
    <h2 class="section-title">{esc(t(T['heading'], lang))}</h2>
    <p class="collab-intro">{esc(t(T['intro'], lang))}</p>
    <div class="collab-grid">
      {fig}
      <aside class="collab-panel" aria-live="polite"></aside>
    </div>
    <div class="collab-chips" role="group" aria-label="{esc(t(T['filter'], lang))}"></div>
  </div>"""
    return f"""<section class="section{' section-tint' if tint else ''} collab{' collab-compact' if compact else ''}" data-shapes="{up}assets/data/world.json">
  {inner}
  <script type="application/json" class="collab-data">{payload}</script>
</section>
{scripts}"""


def partners(lang):
    cards = []
    for p in C.PARTNERS:
        link = (f'<p><a href="{p["url"]}">{UI["visit"][lang]}<span class="visually-hidden">: '
                f'{esc(t(p["name"], lang))}</span></a></p>') if p["url"] else ""
        cards.append(f"""<li class="card partner">
  <p class="tags"><span class="tag">{esc(t(p['country'], lang))}</span></p>
  <h2>{esc(t(p['name'], lang))}</h2>
  <p>{esc(t(p['text'], lang))}</p>
  {link}
</li>""")
    body = page_header("partners", nav_label("partners", lang), C.PARTNERS_INTRO, lang) + collab_section(lang, "partners", tint=True) + f"""
<section class="section">
  <div class="wrap">
    <ul class="grid grid-3">{''.join(cards)}</ul>
  </div>
</section>""" + sponsors_section(lang, "../" * depth_of("partners", lang))
    return layout("partners", lang, nav_label("partners", lang), body, t(C.PARTNERS_INTRO, lang))


def contact(lang):
    c = C.CONTACT
    addr = "<br>".join(esc(t(line, lang)) for line in c["address"])
    email = c["email"]
    email_html = (f'<a href="mailto:{email}">{esc(email)}</a>' if "@" in email and "TODO" not in email
                  else esc(email))
    body = page_header("contact", nav_label("contact", lang), c["intro"], lang) + f"""
<section class="section">
  <div class="wrap grid grid-3 contact-grid">
    <div class="card">
      <h2>{esc(t(c['address_heading'], lang))}</h2>
      <address>{addr}</address>
    </div>
    <div class="card">
      <h2>{esc(t(c['email_heading'], lang))}</h2>
      <p>{email_html}</p>
      <h2>{esc(t(c['phone_heading'], lang))}</h2>
      <p>{esc(t(c['phone'], lang))}</p>
    </div>
    <div class="card card-note">
      <h2>{esc(t(c['patients_heading'], lang))}</h2>
      <p>{esc(t(c['patients'], lang))}</p>
    </div>
  </div>
</section>"""
    return layout("contact", lang, nav_label("contact", lang), body, t(c["intro"], lang))


PAGES = {
    "about": about,
    "studies": studies,
    "pro": pro,
    "patients": patients,
    "team": members,
    "publications": publications,
    "news": news,
    "partners": partners,
    "contact": contact,
}


def main():
    for lang in LANGS:
        for page, fn in PAGES.items():
            path = os.path.join(ROOT, page_path(page, lang))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(fn(lang))
            print("wrote", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
