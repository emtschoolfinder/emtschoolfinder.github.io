#!/usr/bin/env python3
"""Build EMTSchoolFinder.com static pages from data files.

Usage:  python3 build.py
Output: HTML pages, sitemap.xml and robots.txt in the repo root (served by GitHub Pages).

Adding a page or program: see README.md. Pages are listed in data/pages.json;
states are listed in data/states.json; program listings live in
data/programs/<state>.json (data/texas_programs.json is kept as a copy of the Texas list).
"""
import html
import json
import os
import re
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://emtschoolfinder.com"
SITE_NAME = "EMTSchoolFinder"

def nav_items():
    """Top nav links: Home, every state in data/states.json, About. New states appear automatically."""
    return [("/", "Home")] + [("/%s/" % st["slug"], st["name"]) for st in STATES] + [("/about/", "About")]


def menu_html(page):
    """Hamburger quick-links panel: Home, each state's guide + programs, About. Built from data/states.json."""
    path = page["path"]

    def link(href, label, current, name=None):
        aria = ' aria-label="%s"' % e(name) if name else ""
        return '<a href="%s"%s%s>%s</a>' % (href, aria, ' aria-current="page"' if current else "", e(label))

    items = ['<li>%s</li>' % link("/", "Home", path == "/")]
    for st in STATES:
        slug, name = st["slug"], st["name"]
        guide, progs = "/%s/" % slug, "/%s/programs/" % slug
        items.append(
            '<li class="menu-state"><span class="menu-state-name">%s</span><ul>'
            '<li>%s</li><li>%s</li></ul></li>'
            % (e(name), link(guide, "Guide", path == guide, "%s guide" % name), link(progs, "Programs", path == progs, "%s programs" % name))
        )
    items.append('<li>%s</li>' % link("/about/", "About", path == "/about/"))
    return (
        '<button type="button" class="menu-toggle" aria-label="Menu" aria-expanded="false" aria-controls="quick-menu" hidden>'
        '<span class="menu-bars" aria-hidden="true"></span></button>\n'
        '<nav class="quick" id="quick-menu" aria-label="Quick links" hidden><ul>%s</ul></nav>' % "".join(items)
    )


MENU_JS = """<script>
(function(){
var b=document.querySelector('.menu-toggle'),m=document.getElementById('quick-menu');
if(!b||!m)return;
var h=b.closest('header');
document.documentElement.classList.add('js');
b.hidden=false;
function setOpen(o){b.setAttribute('aria-expanded',o?'true':'false');m.hidden=!o;h.classList.toggle('menu-open',o);}
function isOpen(){return b.getAttribute('aria-expanded')==='true';}
b.addEventListener('click',function(){setOpen(!isOpen());});
m.addEventListener('click',function(ev){if(ev.target.closest('a'))setOpen(false);});
document.addEventListener('keydown',function(ev){if(ev.key==='Escape'&&isOpen()){setOpen(false);b.focus();}});
document.addEventListener('click',function(ev){if(isOpen()&&!h.contains(ev.target))setOpen(false);});
})();
</script>
"""


def e(s):
    return html.escape(str(s or ""), quote=True)


def load(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return json.load(f)


STATES = []
PROGRAMS = {}
STATE_MAPS = {}


def load_states():
    global STATES, STATE_MAPS
    STATES = load("data/states.json")
    maps_path = os.path.join(ROOT, "data/state_maps.json")
    STATE_MAPS = load("data/state_maps.json") if os.path.exists(maps_path) else {}
    for s in STATES:
        path = s["programs_file"]
        if not os.path.exists(os.path.join(ROOT, path)) and s.get("legacy_file"):
            path = s["legacy_file"]
        PROGRAMS[s["slug"]] = load(path) if os.path.exists(os.path.join(ROOT, path)) else []


def state_by_slug(slug):
    for s in STATES:
        if s["slug"] == slug:
            return s
    raise KeyError(slug)


def layout(page, body, jsonld=None, extra_head="", extra_body=""):
    url = SITE + page["path"]
    canonical = "" if page.get("no_canonical") else '<link rel="canonical" href="%s">\n' % e(url)
    def current(href):
        if href == "/":
            return page["path"] == "/"
        return page["path"].startswith(href)
    nav = "".join(
        '<li><a href="%s"%s>%s</a></li>' % (href, ' aria-current="page"' if current(href) else "", e(label))
        for href, label in nav_items()
    )
    menu = menu_html(page)
    ld = ""
    if jsonld:
        ld = '<script type="application/ld+json">%s</script>' % json.dumps(jsonld, ensure_ascii=False)
    state_links = " · ".join(
        '<a href="/%s/">%s EMS guide</a> · <a href="/%s/programs/">%s programs</a>' % (s["slug"], e(s["name"]), s["slug"], e(s["name"]))
        for s in STATES
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="impact-site-verification" value="381a3df7-7a82-42e9-84e0-f45b6960d878">
<title>{e(page["title"])}</title>
<meta name="description" content="{e(page["description"])}">
{canonical}<meta property="og:title" content="{e(page["title"])}">
<meta property="og:description" content="{e(page["description"])}">
<meta property="og:url" content="{e(url)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:locale" content="en_US">
<meta property="og:image" content="{SITE}/assets/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="EMTSchoolFinder: Find EMT &amp; Paramedic Schools in Texas, Louisiana, Oklahoma, New Mexico and Arkansas">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(page["title"])}">
<meta name="twitter:description" content="{e(page["description"])}">
<meta name="twitter:image" content="{SITE}/assets/og-image.png">
<meta name="twitter:image:alt" content="EMTSchoolFinder: Find EMT &amp; Paramedic Schools in Texas, Louisiana, Oklahoma, New Mexico and Arkansas">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-48x48.png" type="image/png" sizes="48x48">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#0f2f4a">
<link rel="stylesheet" href="/assets/style.css">
{extra_head}{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap">
<a class="brand" href="/"><img class="mark" src="/favicon.svg" alt="" width="32" height="32">EMTSchoolFinder</a>
<nav class="main" aria-label="Main"><ul>{nav}</ul></nav>
{menu}
</div></header>
<main id="main"><div class="wrap">
{body}
</div></main>
<footer class="site"><div class="wrap">
<p><strong>EMTSchoolFinder.com</strong> is an independent directory of EMT and paramedic training programs in Texas, Louisiana, Oklahoma, New Mexico and Arkansas. It is not affiliated with any state EMS office, the National Registry of EMTs, or any school.</p>
<p>Program details change. Always confirm costs, schedules, admission requirements and approval status directly with the program before you enroll.</p>
<p><a href="/about/">About</a> · <a href="mailto:info@emtschoolfinder.com">Contact</a> · <a href="/disclaimer/">Disclaimer</a> · <a href="/privacy/">Privacy policy</a> · <a href="/terms/">Terms of use</a> · <a href="/affiliate-disclosure/">Affiliate disclosure</a></p>
<p>{state_links}</p>
</div></footer>
{extra_body}{MENU_JS}</body>
</html>
"""


def crumbs(items):
    parts = []
    for href, label in items:
        parts.append('<a href="%s">%s</a>' % (href, e(label)) if href else e(label))
    return '<p class="crumbs">' + " › ".join(parts) + "</p>"


def breadcrumb_ld(items):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": label, **({"item": SITE + href} if href else {})}
            for i, (href, label) in enumerate(items)
        ],
    }


def level_key(label):
    l = label.lower()
    if "paramedic" in l:
        return "paramedic"
    if "aemt" in l or "advanced" in l or "intermediate" in l:
        return "aemt"
    if "emr" in l or "eca" in l or "responder" in l:
        return "emr-eca" if ("eca" in l) else "emr"
    if "emt" in l:
        return "emt"
    return re.sub(r"[^a-z0-9]+", "-", l).strip("-")


def program_card(p, state):
    levels = p.get("levels") or []
    tags = "".join("<li>%s</li>" % e(l) for l in levels) or "<li>Contact program for levels offered</li>"
    rows = []
    rows.append(("Levels offered", ", ".join(levels) if levels else "Contact program"))
    rows.append(("Schedule / format", p.get("schedule") or "Contact program"))
    rows.append(("Cost", p.get("cost") or "Contact program"))
    if p.get("accreditation"):
        rows.append(("Accreditation", p["accreditation"]))
    if p.get("address"):
        rows.append(("Address", p["address"]))
    if p.get("phone"):
        rows.append(("Phone", p["phone"]))
    rows.append(("Program website", '<a href="%s" rel="noopener">%s</a>' % (e(p["website"]), e(re.sub(r"^https?://", "", p["website"]).rstrip("/")))))
    if p.get("notes"):
        rows.append(("Notes", p["notes"]))
    dl = "".join("<dt>%s</dt><dd>%s</dd>" % (e(k), v if k == "Program website" else e(v)) for k, v in rows)
    cta = '<p class="cta"><a class="btn" href="%s" rel="noopener">Visit program website<span class="vh">: %s</span></a></p>' % (e(p["website"]), e(p["name"]))
    counties = p.get("county", "")
    search = " ".join([p["name"], p["city"], counties, p.get("region", ""), " ".join(levels)]).lower()
    if state.get("texas_source"):
        level_attr = " ".join(l.lower().replace("/", "-") for l in levels)
    else:
        level_attr = " ".join(sorted(set(level_key(l) for l in levels)))
    if state.get("texas_source"):
        src = (
            '<p class="src">Source: <a href="%s" rel="noopener">program page</a>. '
            'Listed by Texas DSHS as an EMS Initial Education Program in its %s (license %s). '
            'Last checked: %s.</p>' % (e(p["source_url"]), "December 1, 2026 education program roster" if p.get("dshs_list") == "December 2026" else "August 2022 program map data", e(p.get("dshs_license", "")), e(p.get("last_checked", "")))
        )
    else:
        listed = ""
        if p.get("state_list_note"):
            listed = e(p["state_list_note"]) + " "
        src = (
            '<p class="src">Source: <a href="%s" rel="noopener">program page</a>. '
            '%sLast checked: %s.</p>' % (e(p["source_url"]), listed, e(p.get("last_checked", "")))
        )
    word = state.get("county_word", "County")
    plural = word[:-1] + "ies" if word.endswith("y") else word + "s"
    county_txt = ("%s %s · " % (e(counties), plural if "/" in counties else word)) if counties else ""
    region_txt = e(p.get("region", ""))
    meta = "%s · %s%s" % (e(p["city"]), county_txt, region_txt)
    meta = meta.rstrip(" ·")
    return f"""<article class="program" id="{e(p["slug"])}" data-search="{e(search)}" data-levels="{e(level_attr)}" data-region="{e(p.get("region",""))}">
<h3>{e(p["name"])}</h3>
<p class="meta">{meta}</p>
<ul class="tags" aria-label="Levels offered">{tags}</ul>
<dl class="details">{dl}</dl>
{cta}
{src}
</article>"""


def region_order(programs, state):
    regions = []
    for p in programs:
        if p.get("region", "") not in regions:
            regions.append(p.get("region", ""))
    first = state.get("first_region", "")
    return sorted(regions, key=lambda r: (r != first, r))


def render_programs(programs, state):
    regions = region_order(programs, state)
    opts_region = "".join('<option value="%s">%s</option>' % (e(r), e(r)) for r in regions if r)
    opts_level = "".join('<option value="%s">%s</option>' % (e(v), e(l)) for v, l in state["level_options"])
    placeholder = "School, city or parish" if state.get("county_word") == "Parish" else "School, city or county"
    region_filter = ('<label>Region<select id="region"><option value="">All regions</option>%s</select></label>' % opts_region) if opts_region else ""
    filters = f"""<form class="filters" role="search" aria-label="Filter programs" onsubmit="return false">
<label>Search<input type="search" id="q" placeholder="{placeholder}"></label>
<label>Level<select id="level"><option value="">All levels</option>{opts_level}</select></label>
{region_filter}
</form>
<p id="count" class="meta" aria-live="polite"></p>"""
    sections = []
    for r in regions:
        cards = "".join(program_card(p, state) for p in programs if p.get("region", "") == r)
        head = "<h2>%s</h2>" % e(r) if r else ""
        sections.append('<section class="region" data-region="%s">%s%s</section>' % (e(r), head, cards))
    script = """<script>
(function(){
var q=document.getElementById('q'),lv=document.getElementById('level'),rg=document.getElementById('region'),cnt=document.getElementById('count');
function apply(){
 var t=(q.value||'').toLowerCase().trim(),l=lv.value,r=rg?rg.value:'',n=0,total=0;
 document.querySelectorAll('article.program').forEach(function(a){
  total++;
  var ok=(!t||a.dataset.search.indexOf(t)>-1)&&(!l||(' '+a.dataset.levels+' ').indexOf(' '+l+' ')>-1)&&(!r||a.dataset.region===r);
  a.hidden=!ok; if(ok)n++;
 });
 document.querySelectorAll('section.region').forEach(function(s){
  s.hidden=!Array.prototype.some.call(s.querySelectorAll('article.program'),function(a){return !a.hidden;});
 });
 cnt.textContent='Showing '+n+' of '+total+' programs';
}
[q,lv,rg].forEach(function(el){if(el){el.addEventListener('input',apply);el.addEventListener('change',apply);}});
apply();
})();
</script>"""
    return filters + "\n".join(sections), script


def itemlist_ld(programs, path, state):
    return {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "%s EMT and paramedic training programs" % state["name"],
        "url": SITE + path,
        "numberOfItems": len(programs),
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "item": {
                    "@type": "EducationalOrganization",
                    "name": p["name"],
                    "url": p["website"],
                    "address": {"@type": "PostalAddress", "addressLocality": p["city"], "addressRegion": state["abbr"], "addressCountry": "US"},
                },
            }
            for i, p in enumerate(programs)
        ],
    }


def state_picker():
    cards = []
    for s in STATES:
        n = len(PROGRAMS.get(s["slug"], []))
        cards.append(
            '<div class="card state"><h3><a href="/%s/programs/">%s</a></h3>'
            '<p>%d programs listed</p>'
            '<p><a class="btn" href="/%s/programs/">%s programs</a> <a class="btn alt" href="/%s/">%s certification guide</a></p></div>'
            % (s["slug"], e(s["name"]), n, s["slug"], e(s["name"]), s["slug"], e(s["name"]))
        )
    return '<div class="grid states" id="states">' + "".join(cards) + "</div>"


def out_path(path):
    rel = path.strip("/")
    return os.path.join(ROOT, rel, "index.html") if rel else os.path.join(ROOT, "index.html")


MGO_AFFILIATE_URL = "https://medicalgearoutfitters.com?aff=512"


def gear_section():
    """Optional gear section for guides. Include with {{GEAR_SECTION}} in a content file."""
    return """<section class="gear" aria-labelledby="gear-for-emt-students">
<h2 id="gear-for-emt-students">Gear for EMT students</h2>
<p>EMT students often need a stethoscope, trauma shears, a penlight and a blood pressure cuff. Check your program's supply list before buying anything.</p>
<p>Medical Gear Outfitters is a small, paramedic-owned, family-operated business that sells first aid and trauma kits, trauma shears and EMS bags. <a href="%s" rel="sponsored noopener">Visit Medical Gear Outfitters</a>.</p>
<p class="affiliate-note">This is an affiliate link: we may earn a commission at no extra cost to you. <a href="/affiliate-disclosure/">Affiliate disclosure</a>.</p>
</section>""" % e(MGO_AFFILIATE_URL)

PHOTOS = {
    "ems-paramedic-radio": {
        "alt": "Paramedic in uniform communicating on an ambulance radio during an emergency medical exercise",
        "caption": "Paramedic coordinating by radio inside an ambulance during a National Disaster Medical Systems exercise (U.S. Air Force photo, public domain).",
    },
    "ems-ambulance-crew": {
        "alt": "Two emergency medical technicians preparing a stretcher inside the back of an ambulance during a training exercise",
        "caption": "Emergency medical technicians preparing an ambulance stretcher during a training exercise (U.S. Air Force photo, public domain).",
    },
    "ems-simulation-lab": {
        "alt": "EMT students practicing airway assessment with a penlight and stethoscope on a training mannequin inside an ambulance simulator",
        "caption": "EMT students practicing patient assessment in an ambulance simulation lab (COD Newsroom, CC BY 2.0).",
    },
    "ems-trauma-training": {
        "alt": "Emergency medical technician in blue gloves checking a simulated patient wearing a cervical collar and oxygen mask during a training drill",
        "caption": "EMT practicing trauma stabilization during a simulated vehicle-accident training drill (U.S. Air Force photo, public domain).",
    },
}


def hero_photo(slug, eager=False, in_hero=False):
    meta = PHOTOS.get(slug)
    if not meta:
        return ""
    load_attr = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    cls = "page-photo hero-photo" if in_hero else "page-photo"
    return (
        f'<figure class="{cls}">'
        f'<img src="/assets/img/{slug}.webp" '
        f'srcset="/assets/img/{slug}-600.webp 600w, /assets/img/{slug}.webp 1000w" '
        f'sizes="(max-width: 640px) 100vw, 1000px" '
        f'alt="{e(meta["alt"])}" width="1000" height="563" {load_attr} decoding="async">'
        f'</figure>'
    )


def gear_callout(compact=False):
    """Prominent EMT student gear affiliate callout. Use {{GEAR_CALLOUT}} or {{GEAR_CALLOUT_COMPACT}}."""
    if compact:
        return (
            '<aside class="gear-callout compact" aria-label="EMT student gear">'
            '<div class="gear-callout-body">'
            '<p class="gear-callout-title"><strong>Need EMT school gear?</strong> Shop stethoscopes, trauma shears, penlights &amp; kits at Medical Gear Outfitters.</p>'
            '<p class="affiliate-note">Affiliate link — we may earn a commission at no extra cost to you. <a href="/affiliate-disclosure/">Disclosure</a>.</p>'
            '</div>'
            '<a class="btn gear-btn" href="%s" rel="sponsored noopener" target="_blank">Shop EMT gear</a>'
            '</aside>' % e(MGO_AFFILIATE_URL)
        )
    return (
        '<aside class="gear-callout" aria-label="EMT student gear">'
        '<div class="gear-callout-body">'
        '<p class="gear-callout-title"><strong>Starting EMT school?</strong> Get your stethoscope, trauma shears, penlight &amp; BP cuff from Medical Gear Outfitters (paramedic-owned).</p>'
        '<p class="affiliate-note">Affiliate link — we may earn a commission at no extra cost to you. <a href="/affiliate-disclosure/">Affiliate disclosure</a>.</p>'
        '</div>'
        '<a class="btn gear-btn" href="%s" rel="sponsored noopener" target="_blank">Shop EMT student gear</a>'
        '</aside>' % e(MGO_AFFILIATE_URL)
    )


def render_state_map(state, programs, same_page=False):
    """Inline self-hosted SVG program map for a state, grouped by city coordinates."""
    m = STATE_MAPS.get(state["slug"])
    if not m:
        return "", ""
    # Group programs with lat/lng by rounded coordinate pair
    groups = {}
    plotted = 0
    for p in programs:
        lat, lng = p.get("lat"), p.get("lng")
        if lat is None or lng is None:
            continue
        plotted += 1
        key = (round(float(lat), 4), round(float(lng), 4))
        groups.setdefault(key, []).append(p)
    if not groups:
        return "", ""

    w, h = m["width"], m["height"]
    min_lng, max_lat = m["min_lng"], m["max_lat"]
    cos_lat, scale, pad = m["cos_lat"], m["scale"], m["pad"]

    def proj(lng, lat):
        x = round(pad + (lng - min_lng) * cos_lat * scale, 1)
        y = round(pad + (max_lat - lat) * scale, 1)
        return x, y

    clusters = []
    # Sort so larger clusters render on top (later in SVG DOM)
    sorted_groups = sorted(groups.items(), key=lambda kv: (len(kv[1]), kv[1][0].get("city", "")))
    dots_svg = []
    base_href = "" if same_page else ("/%s/programs/" % state["slug"])
    for idx, ((lat, lng), plist) in enumerate(sorted_groups):
        x, y = proj(lng, lat)
        city = plist[0].get("city", "")
        count = len(plist)
        r = 6.5 if count == 1 else (9.5 if count < 10 else 11.0)
        names_preview = ", ".join(p["name"] for p in plist[:2])
        if count > 2:
            names_preview += " (+%d more)" % (count - 2)
        aria = "%s, %s: %d %s (%s). Activate for details." % (
            city, state["abbr"], count, "program" if count == 1 else "programs", names_preview
        )
        cls = "map-dot multi" if count > 1 else "map-dot"
        label_svg = ('<text class="map-dot-count" x="%s" y="%s" text-anchor="middle" dominant-baseline="central" aria-hidden="true">%d</text>' % (x, y, count)) if count > 1 else ""
        dots_svg.append(
            '<g class="%s" tabindex="0" role="button" aria-label="%s" data-idx="%d" data-x="%s" data-y="%s">'
            '<circle class="map-dot-hit" cx="%s" cy="%s" r="14"/>'
            '<circle class="map-dot-circle" cx="%s" cy="%s" r="%s"/>%s</g>'
            % (cls, e(aria), idx, x, y, x, y, x, y, r, label_svg)
        )
        clusters.append({
            "city": city,
            "state": state["abbr"],
            "x": x,
            "y": y,
            "programs": [
                {
                    "name": p["name"],
                    "levels": ", ".join(p.get("levels") or []),
                    "href": "%s#%s" % (base_href, p["slug"]),
                    "website": p.get("website") or "",
                }
                for p in plist
            ],
        })

    map_id = "state-map-%s" % state["slug"]
    data_json = json.dumps(clusters, ensure_ascii=False).replace("</", "<\\/")
    unmapped = len(programs) - plotted
    note_extra = (" (%d without a fixed city %s listed in the directory)" % (unmapped, "is" if unmapped == 1 else "are")) if unmapped else ""
    if same_page:
        fallback = 'Showing %d of %d %s programs on the map%s. Tap or click any dot to jump to its listing below.' % (plotted, len(programs), e(state["name"]), note_extra)
    else:
        fallback = 'Showing %d of %d %s programs on the map%s. Prefer a searchable list? <a href="/%s/programs/">Browse all %s programs</a>.' % (plotted, len(programs), e(state["name"]), note_extra, state["slug"], e(state["name"]))

    markup = f"""<section class="state-map" id="{map_id}" aria-labelledby="{map_id}-title">
<div class="state-map-head">
<h2 id="{map_id}-title">{e(state["name"])} EMT &amp; paramedic program map</h2>
<p class="map-hint">Hover over a dot on desktop to preview, or click/tap a dot to open program links.</p>
</div>
<div class="state-map-stage">
<svg class="state-map-svg" viewBox="0 0 {w} {h}" role="img" aria-label="Interactive map of {plotted} EMT and paramedic programs in {e(state["name"])}">
<path class="map-land" d="{m["path"]}"/>
{"".join(dots_svg)}
</svg>
<div class="map-tooltip" role="tooltip" hidden></div>
</div>
<div class="map-popup" role="region" aria-live="polite" hidden></div>
<div class="map-legend" aria-hidden="true">
<span><i class="leg-dot single"></i> 1 program</span>
<span><i class="leg-dot multi"></i> 2+ programs in same city</span>
</div>
<p class="map-fallback">{fallback}</p>
<script type="application/json" class="map-data">{data_json}</script>
</section>"""
    return markup, MAP_JS


MAP_JS = """<script>
(function(){
function esc(s){return String(s||'').replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
document.querySelectorAll('.state-map').forEach(function(root){
 var dataEl=root.querySelector('.map-data'),svg=root.querySelector('.state-map-svg'),tip=root.querySelector('.map-tooltip'),pop=root.querySelector('.map-popup');
 if(!dataEl||!svg||!tip||!pop)return;
 var clusters=JSON.parse(dataEl.textContent||'[]'),activeIdx=-1,vb=svg.viewBox.baseVal;
 function showTip(dot,idx){
  var c=clusters[idx]; if(!c)return;
  var n=c.programs.length;
  var preview=n===1?esc(c.programs[0].name):n+' programs: '+esc(c.programs[0].name)+(n>1?' + '+(n-1)+' more':'');
  tip.innerHTML='<strong>'+esc(c.city)+', '+esc(c.state)+'</strong><span>'+preview+'</span>';
  tip.hidden=false;
  var px=(c.x/vb.width)*100, py=(c.y/vb.height)*100;
  tip.style.left=Math.min(82,Math.max(18,px))+'%';
  tip.style.top=Math.max(8,py)+'%';
 }
 function hideTip(){tip.hidden=true;}
 function openPop(idx){
  var c=clusters[idx]; if(!c)return;
  activeIdx=idx;
  root.querySelectorAll('.map-dot.is-active').forEach(function(d){d.classList.remove('is-active');});
  var dot=root.querySelector('.map-dot[data-idx="'+idx+'"]');
  if(dot)dot.classList.add('is-active');
  var n=c.programs.length;
  var items=c.programs.map(function(p){
   var lv=p.levels?'<span class="map-pop-levels">'+esc(p.levels)+'</span>':'';
   var ext=p.website?' <a class="map-pop-ext" href="'+esc(p.website)+'" rel="noopener" target="_blank">Official site</a>':'';
   return '<li><a class="map-pop-link" href="'+esc(p.href)+'">'+esc(p.name)+'</a>'+lv+'<div class="map-pop-actions"><a href="'+esc(p.href)+'">View listing</a>'+ext+'</div></li>';
  }).join('');
  pop.innerHTML='<div class="map-popup-head"><h3>'+esc(c.city)+', '+esc(c.state)+' <span>('+n+' '+(n===1?'program':'programs')+')</span></h3><button type="button" class="map-popup-close" aria-label="Close program popup">&times;</button></div><ul class="map-popup-list">'+items+'</ul>';
  pop.hidden=false;
  hideTip();
  var closeBtn=pop.querySelector('.map-popup-close');
  if(closeBtn)closeBtn.addEventListener('click',function(){closePop(true);});
 }
 function closePop(refocus){
  var prev=activeIdx; activeIdx=-1;
  pop.hidden=true;
  root.querySelectorAll('.map-dot.is-active').forEach(function(d){d.classList.remove('is-active');});
  if(refocus&&prev>=0){var d=root.querySelector('.map-dot[data-idx="'+prev+'"]');if(d)d.focus();}
 }
 root.querySelectorAll('.map-dot').forEach(function(dot){
  var idx=parseInt(dot.getAttribute('data-idx'),10);
  dot.addEventListener('mouseenter',function(){showTip(dot,idx);});
  dot.addEventListener('mouseleave',hideTip);
  dot.addEventListener('focus',function(){showTip(dot,idx);});
  dot.addEventListener('blur',hideTip);
  dot.addEventListener('click',function(ev){ev.stopPropagation();openPop(idx);});
  dot.addEventListener('keydown',function(ev){if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();openPop(idx);}});
 });
 document.addEventListener('keydown',function(ev){if(ev.key==='Escape'&&activeIdx>=0)closePop(true);});
});
})();
</script>
"""

def fill_counts(body):
    if "{{GEAR_SECTION}}" in body:
        body = body.replace("{{GEAR_SECTION}}", gear_section())
    if "{{GEAR_CALLOUT}}" in body:
        body = body.replace("{{GEAR_CALLOUT}}", gear_callout(compact=False))
    if "{{GEAR_CALLOUT_COMPACT}}" in body:
        body = body.replace("{{GEAR_CALLOUT_COMPACT}}", gear_callout(compact=True))
    body = re.sub(r"\{\{HERO_PHOTO_INLINE:([a-z0-9-]+)\}\}", lambda m: hero_photo(m.group(1), eager=True, in_hero=True), body)
    body = re.sub(r"\{\{HERO_PHOTO_EAGER:([a-z0-9-]+)\}\}", lambda m: hero_photo(m.group(1), eager=True, in_hero=False), body)
    body = re.sub(r"\{\{HERO_PHOTO:([a-z0-9-]+)\}\}", lambda m: hero_photo(m.group(1), eager=False, in_hero=False), body)
    total = sum(len(v) for v in PROGRAMS.values())
    body = body.replace("{{TOTAL_COUNT}}", str(total))
    body = body.replace("{{STATE_PICKER}}", state_picker())
    for s in STATES:
        body = body.replace("{{COUNT:%s}}" % s["slug"], str(len(PROGRAMS[s["slug"]])))
    return body


def main():
    load_states()
    pages = load("data/pages.json")
    written = []
    for page in pages:
        state = state_by_slug(page.get("state", "texas"))
        programs = PROGRAMS[state["slug"]]
        central = [p for p in programs if p.get("region") == "Central Texas"]
        with open(os.path.join(ROOT, page["content"]), encoding="utf-8") as f:
            body = f.read()
        jsonld = []
        extra = ""
        if page.get("breadcrumb"):
            body = crumbs([tuple(x) for x in page["breadcrumb"]]) + body
            jsonld.append(breadcrumb_ld([tuple(x) for x in page["breadcrumb"]]))
        if page.get("programs") == "all":
            listing, extra = render_programs(programs, state)
            body = body.replace("{{PROGRAM_COUNT}}", str(len(programs))).replace("{{PROGRAM_LIST}}", listing)
            jsonld.append(itemlist_ld(programs, page["path"], state))
        if page.get("programs") == "central":
            cards = "".join(program_card(p, state_by_slug("texas")) for p in central)
            body = body.replace("{{CENTRAL_COUNT}}", str(len(central))).replace("{{CENTRAL_LIST}}", cards)
        if page.get("schema") == "website":
            jsonld.append({"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME, "url": SITE + "/"})
        body = body.replace("{{PROGRAM_COUNT}}", str(len(programs)))
        if "{{STATE_MAP}}" in body:
            same_page = (page.get("programs") == "all")
            map_html, map_js = render_state_map(state, programs, same_page=same_page)
            body = body.replace("{{STATE_MAP}}", map_html)
            if map_js and map_js not in extra:
                extra += map_js
        body = fill_counts(body)
        doc = layout(page, body, jsonld if len(jsonld) != 1 else jsonld[0], "", extra)
        dest = out_path(page["path"])
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8") as f:
            f.write(doc)
        written.append(page["path"])

    nf = layout(
        {"path": "/404.html", "title": "Page not found | EMTSchoolFinder", "description": "The page you requested could not be found.", "no_canonical": True},
        '<h1>Page not found</h1><p>Sorry, that page doesn\'t exist. Try the <a href="/">homepage</a> and pick your state.</p>',
    )
    with open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8") as f:
        f.write(nf)

    today = date.today().isoformat()
    urls = "".join(
        "  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (SITE + p["path"], p.get("lastmod", today))
        for p in pages if p.get("sitemap", True)
    )
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % urls)
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % SITE)
    print("Built %d pages: %s" % (len(written), ", ".join(written)))
    for s in STATES:
        print("  %s: %d programs" % (s["name"], len(PROGRAMS[s["slug"]])))


if __name__ == "__main__":
    main()
