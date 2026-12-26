#!/usr/bin/env python3
"""Build EMTSchoolFinder.com static pages from data files.

Usage:  python3 build.py
Output: HTML pages, sitemap.xml and robots.txt in the repo root (served by GitHub Pages).

Adding a page: see README.md. Pages are listed in data/pages.json; program
listings come from data/texas_programs.json.
"""
import html
import json
import os
import re
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://emtschoolfinder.com"
SITE_NAME = "EMTSchoolFinder"

NAV = [
    ("/", "Home"),
    ("/texas/", "Texas EMS Guide"),
    ("/texas/programs/", "Texas Programs"),
    ("/about/", "About"),
]


def e(s):
    return html.escape(str(s or ""), quote=True)


def load(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return json.load(f)


def layout(page, body, jsonld=None, extra_head="", extra_body=""):
    url = SITE + page["path"]
    nav = "".join(
        '<li><a href="%s"%s>%s</a></li>' % (href, ' aria-current="page"' if href == page["path"] else "", e(label))
        for href, label in NAV
    )
    ld = ""
    if jsonld:
        ld = '<script type="application/ld+json">%s</script>' % json.dumps(jsonld, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(page["title"])}</title>
<meta name="description" content="{e(page["description"])}">
<link rel="canonical" href="{e(url)}">
<meta property="og:title" content="{e(page["title"])}">
<meta property="og:description" content="{e(page["description"])}">
<meta property="og:url" content="{e(url)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE_NAME}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
{extra_head}{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap">
<a class="brand" href="/"><span class="mark" aria-hidden="true">+</span>EMTSchoolFinder</a>
<nav class="main" aria-label="Main"><ul>{nav}</ul></nav>
</div></header>
<main id="main"><div class="wrap">
{body}
</div></main>
<footer class="site"><div class="wrap">
<p><strong>EMTSchoolFinder.com</strong> is an independent directory of EMT and paramedic training programs. It is not affiliated with the Texas Department of State Health Services, the National Registry of EMTs, or any school.</p>
<p>Program details change. Always confirm costs, schedules, admission requirements and approval status directly with the program before you enroll.</p>
<p><a href="/about/">About</a> · <a href="/disclaimer/">Disclaimer</a> · <a href="/affiliate-disclosure/">Affiliate disclosure</a> · <a href="/texas/">Texas EMS guide</a> · <a href="/texas/programs/">Texas programs</a></p>
</div></footer>
{extra_body}</body>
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


def program_card(p):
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
    counties = p.get("county", "")
    search = " ".join([p["name"], p["city"], counties, p.get("region", ""), " ".join(levels)]).lower()
    level_attr = " ".join(l.lower().replace("/", "-") for l in levels)
    src = (
        '<p class="src">Source: <a href="%s" rel="noopener">program page</a>. '
        'Listed by Texas DSHS as an EMS Initial Education Program in its August 2022 program map data (license %s). '
        'Last checked: %s.</p>' % (e(p["source_url"]), e(p.get("dshs_license", "")), e(p.get("last_checked", "")))
    )
    return f"""<article class="program" id="{e(p["slug"])}" data-search="{e(search)}" data-levels="{e(level_attr)}" data-region="{e(p.get("region",""))}">
<h3>{e(p["name"])}</h3>
<p class="meta">{e(p["city"])} · {e(counties)} {"Counties" if "/" in counties else "County"} · {e(p.get("region",""))}</p>
<ul class="tags" aria-label="Levels offered">{tags}</ul>
<dl class="details">{dl}</dl>
{src}
</article>"""


def render_programs(programs):
    regions = []
    for p in programs:
        if p["region"] not in regions:
            regions.append(p["region"])
    # Central Texas first, then alphabetical
    regions = sorted(regions, key=lambda r: (r != "Central Texas", r))
    opts_region = "".join('<option value="%s">%s</option>' % (e(r), e(r)) for r in regions)
    filters = f"""<form class="filters" role="search" aria-label="Filter programs" onsubmit="return false">
<label>Search<input type="search" id="q" placeholder="School, city or county"></label>
<label>Level<select id="level"><option value="">All levels</option><option value="emr-eca">EMR/ECA</option><option value="emt">EMT</option><option value="aemt">AEMT</option><option value="paramedic">Paramedic</option></select></label>
<label>Region<select id="region"><option value="">All regions</option>{opts_region}</select></label>
</form>
<p id="count" class="meta" aria-live="polite"></p>"""
    sections = []
    for r in regions:
        cards = "".join(program_card(p) for p in programs if p["region"] == r)
        sections.append('<section class="region" data-region="%s"><h2>%s</h2>%s</section>' % (e(r), e(r), cards))
    script = """<script>
(function(){
var q=document.getElementById('q'),lv=document.getElementById('level'),rg=document.getElementById('region'),cnt=document.getElementById('count');
function apply(){
 var t=(q.value||'').toLowerCase().trim(),l=lv.value,r=rg.value,n=0,total=0;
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
[q,lv,rg].forEach(function(el){el.addEventListener('input',apply);el.addEventListener('change',apply);});
apply();
})();
</script>"""
    return filters + "\n".join(sections), script


def itemlist_ld(programs, path):
    return {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "Texas EMT and paramedic training programs",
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
                    "address": {"@type": "PostalAddress", "addressLocality": p["city"], "addressRegion": "TX", "addressCountry": "US"},
                },
            }
            for i, p in enumerate(programs)
        ],
    }


def out_path(path):
    rel = path.strip("/")
    return os.path.join(ROOT, rel, "index.html") if rel else os.path.join(ROOT, "index.html")


def main():
    pages = load("data/pages.json")
    programs = load("data/texas_programs.json")
    central = [p for p in programs if p["region"] == "Central Texas"]
    written = []
    for page in pages:
        with open(os.path.join(ROOT, page["content"]), encoding="utf-8") as f:
            body = f.read()
        jsonld = []
        extra = ""
        if page.get("breadcrumb"):
            body = crumbs([tuple(x) for x in page["breadcrumb"]]) + body
            jsonld.append(breadcrumb_ld([tuple(x) for x in page["breadcrumb"]]))
        if page.get("programs") == "all":
            listing, extra = render_programs(programs)
            body = body.replace("{{PROGRAM_COUNT}}", str(len(programs))).replace("{{PROGRAM_LIST}}", listing)
            jsonld.append(itemlist_ld(programs, page["path"]))
        if page.get("programs") == "central":
            cards = "".join(program_card(p) for p in central)
            body = body.replace("{{CENTRAL_COUNT}}", str(len(central))).replace("{{CENTRAL_LIST}}", cards)
        if page.get("schema") == "website":
            jsonld.append({"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME, "url": SITE + "/"})
        body = body.replace("{{PROGRAM_COUNT}}", str(len(programs)))
        doc = layout(page, body, jsonld if len(jsonld) != 1 else jsonld[0], "", extra)
        dest = out_path(page["path"])
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8") as f:
            f.write(doc)
        written.append(page["path"])

    # 404
    nf = layout(
        {"path": "/404.html", "title": "Page not found | EMTSchoolFinder", "description": "The page you requested could not be found."},
        '<h1>Page not found</h1><p>Sorry, that page doesn\'t exist. Try the <a href="/texas/programs/">Texas programs list</a> or the <a href="/">homepage</a>.</p>',
    )
    nf = nf.replace('<link rel="canonical" href="https://emtschoolfinder.com/404.html">', '<meta name="robots" content="noindex">')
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


if __name__ == "__main__":
    main()
