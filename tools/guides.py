#!/usr/bin/env python3
"""
Guide pages of drivedrill.app (2026-12-05, owner: "1-2 high quality a day" SEO pages, written and
checked on the Mac mini by ~/seo-daily, see tools/seo/README.md).

Each guide is one JSON file in data/guides/<slug_en>.json with an English and a Spanish half:

  {"slug_en": "texas-permit-test-questions", "slug_es": "preguntas-examen-permiso-texas",
   "states": ["TX"],                      # state codes the guide is about; [] = every state
   "added": "2026-12-05",
   "en": {"title": "...<=60", "description": "...<=155", "h1": "...", "intro": "...",
          "sections": [{"h2": "...", "body": "<p>...</p><ul><li>...</li></ul>"}],
          "faq": [{"q": "...", "a": "..."}],
          "sources": [{"name": "Texas DPS: Driver License", "url": "https://www.dps.texas.gov/..."}]},
   "es": {same keys, in Spanish}}

This script renders
  guides/<slug_en>/index.html and es/guias/<slug_es>/index.html   (hreflang twins, FAQPage + BreadcrumbList)
  guides/index.html and es/guias/index.html                       (the list of every guide)
and puts a "Guides" block (between GUIDES:BEGIN/END markers) on the home pages, /practice/ and every
state page, so each guide is linked from the pages that already get search traffic. It then rewrites
the guide entries of sitemap.xml and every entry's lastmod. build_state_pages.py calls apply() after
regenerating the state pages, so the blocks survive a rebuild.

Body HTML is restricted to p, ul, ol, li, strong, em, h3, br and a; a link must be a page of this
site ("/...") or one of the guide's own sources. Anything else stops the build.

Usage:  python tools/guides.py            (render + inject + sitemap; then run tools/check_site.py)
"""
from __future__ import annotations

import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

SITE_ROOT = Path(__file__).resolve().parent.parent
SITE = "https://drivedrill.app"
DATA = SITE_ROOT / "data" / "guides"
BEGIN, END = "<!-- GUIDES:BEGIN -->", "<!-- GUIDES:END -->"
TITLE_MAX, DESC_MAX = 60, 155
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
STATE_CODES = set("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ "
                  "NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split())
ALLOWED_TAGS = {"p", "ul", "ol", "li", "strong", "em", "h3", "br", "a"}
esc = html.escape


# ------------------------------------------------------------------------------ load + validate

class _BodyCheck(HTMLParser):
    def __init__(self, allowed_urls: set[str], where: str):
        super().__init__(convert_charrefs=True)
        self.allowed_urls, self.where, self.errors = allowed_urls, where, []

    def handle_starttag(self, tag, attrs):
        if tag not in ALLOWED_TAGS:
            self.errors.append(f"{self.where}: tag <{tag}> not allowed")
        for k, v in attrs:
            if tag == "a" and k == "href":
                if not (v and (v.startswith("/") and not v.startswith("//") or v in self.allowed_urls)):
                    self.errors.append(f"{self.where}: link {v!r} is neither a site page nor one of the sources")
            else:
                self.errors.append(f"{self.where}: attribute {k!r} on <{tag}> not allowed")



def intro_html(text: str) -> str:
    """The intro, escaped, except links to this site's own pages (<a href="/...">...</a>), which the
    writer rule puts in the first sentence. 2026-12-08: they were printed as raw code."""
    out = esc(text)
    out = re.sub(r'&lt;a href=&quot;(/[A-Za-z0-9/_-]*)&quot;&gt;', lambda m: '<a href="' + m.group(1) + '">', out)
    return out.replace("&lt;/a&gt;", "</a>")


def load_guides() -> list[dict]:
    guides, errors, seen = [], [], set()
    for f in sorted(DATA.glob("*.json")) if DATA.is_dir() else []:
        g = json.loads(f.read_text(encoding="utf-8"))
        where = f.name
        for key in ("slug_en", "slug_es"):
            if not SLUG.fullmatch(str(g.get(key, ""))):
                errors.append(f"{where}: bad {key}")
        if f.stem != g.get("slug_en"):
            errors.append(f"{where}: file name must be slug_en.json")
        for key in ("slug_en", "slug_es"):
            if g.get(key) in seen:
                errors.append(f"{where}: slug {g.get(key)} used twice")
            seen.add(g.get(key))
        bad_states = set(g.get("states", [])) - STATE_CODES
        if bad_states:
            errors.append(f"{where}: unknown states {sorted(bad_states)}")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(g.get("added", ""))):
            errors.append(f"{where}: added must be YYYY-MM-DD")
        for lang in ("en", "es"):
            d = g.get(lang) or {}
            w = f"{where} [{lang}]"
            for key in ("title", "description", "h1", "intro"):
                if not str(d.get(key, "")).strip():
                    errors.append(f"{w}: no {key}")
            if len(d.get("title", "")) > TITLE_MAX:
                errors.append(f"{w}: title over {TITLE_MAX} characters")
            if len(d.get("description", "")) > DESC_MAX:
                errors.append(f"{w}: description over {DESC_MAX} characters")
            sources = d.get("sources") or []
            if not sources or not all(str(s.get("url", "")).startswith("https://") and s.get("name") for s in sources):
                errors.append(f"{w}: needs at least one https source with a name")
            urls = {s.get("url") for s in sources}
            if len(d.get("sections") or []) < 2:
                errors.append(f"{w}: needs at least 2 sections")
            for i, s in enumerate(d.get("sections") or [], 1):
                if not s.get("h2") or not s.get("body"):
                    errors.append(f"{w}: section {i} needs h2 and body")
                    continue
                chk = _BodyCheck(urls, f"{w} section {i}")
                chk.feed(s["body"])
                chk.close()
                errors += chk.errors
            for i, qa in enumerate(d.get("faq") or [], 1):
                if not qa.get("q") or not qa.get("a") or "<" in qa["q"] + qa["a"]:
                    errors.append(f"{w}: faq {i} needs plain-text q and a")
        guides.append(g)
    if errors:
        raise SystemExit("guides.py: invalid guide data:\n  - " + "\n  - ".join(errors))
    guides.sort(key=lambda g: (g["added"], g["slug_en"]), reverse=True)  # newest first
    return guides


def en_path(g): return f"/guides/{g['slug_en']}/"
def es_path(g): return f"/es/guias/{g['slug_es']}/"


# ------------------------------------------------------------------------------ page shell

L = {
    "en": dict(lang="en", home="/", other="es", hub="/guides/", hub_name="Permit test guides",
               nav='''      <a class="d-only" href="/#states">States</a>
      <a href="/motorcycle/">Motorcycle</a>
      <a href="/parents/">Parents</a>''',
               lang_label=("Español", "ES"), main="Main", foot="Footer",
               foot_links='''        <a href="/practice/">Practice tests</a>
        <a href="/guides/">Guides</a>
        <a href="/parents/">Parents</a>
        <a href="/privacy.html">Privacy</a>
        <a href="/terms.html">Terms</a>
        <a href="/support.html">Support</a>''',
               disclaimer="DriveDrill is an independent study app and is not affiliated with any state agency.",
               badge=('car', '/img/app-store-badge.svg', 'Download on the App Store'),
               cta_h="Practice for the real test", cta_p="DriveDrill has your state's questions, full mock exams and every answer explained, in English or Spanish.",
               faq_h="Questions people ask", sources_h="Sources", back="&larr; All guides",
               hub_title="Permit test guides | DriveDrill",
               hub_desc="Plain answers about the permit and driver's license knowledge test: what's on it, how to study, and what to bring.",
               hub_intro="Plain answers about the knowledge test, checked against each state's official pages.",
               block_h="Permit test guides", all_guides="All guides", checked="Checked against the sources below on"),
    "es": dict(lang="es", home="/es/", other="en", hub="/es/guias/", hub_name="Guías del examen del permiso",
               nav='''      <a class="d-only" href="/es/#estados">Estados</a>
      <a href="/es/motocicleta/">Motocicleta</a>
      <a href="/es/padres/">Padres</a>''',
               lang_label=("English", "EN"), main="Principal", foot="Pie de página",
               foot_links='''        <a href="/es/#estados">Exámenes de práctica</a>
        <a href="/es/guias/">Guías</a>
        <a href="/es/padres/">Padres</a>
        <a href="/es/privacidad/">Privacidad</a>
        <a href="/es/terminos/">Términos</a>
        <a href="/es/soporte/">Soporte</a>''',
               disclaimer="DriveDrill es una app de estudio independiente y no está afiliada a ningún organismo estatal.",
               badge=('es-car', '/img/app-store-badge-es.svg', 'Descárgalo en el App Store'),
               cta_h="Practica para el examen real", cta_p="DriveDrill tiene las preguntas de tu estado, exámenes completos de práctica y cada respuesta explicada, en español o inglés.",
               faq_h="Preguntas frecuentes", sources_h="Fuentes", back="&larr; Todas las guías",
               hub_title="Guías del examen del permiso | DriveDrill",
               hub_desc="Respuestas claras sobre el examen teórico del permiso y la licencia: qué incluye, cómo estudiar y qué llevar.",
               hub_intro="Respuestas claras sobre el examen teórico, revisadas con las páginas oficiales de cada estado.",
               block_h="Guías del examen del permiso", all_guides="Todas las guías", checked="Revisado con las fuentes de abajo el"),
}


def shell(lang: str, path: str, twin: str, title: str, desc: str, body: str, jsonld: list[dict]) -> str:
    c = L[lang]
    en_url, es_url = (path, twin) if lang == "en" else (twin, path)
    ld = "".join(f'<script type="application/ld+json">{json.dumps(b, ensure_ascii=False)}</script>\n' for b in jsonld)
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="apple-itunes-app" content="app-id=6813140105">
<meta name="color-scheme" content="light">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}{path}">
<link rel="alternate" hreflang="en" href="{SITE}{en_url}">
<link rel="alternate" hreflang="es" href="{SITE}{es_url}">
<link rel="alternate" hreflang="x-default" href="{SITE}{en_url}">
<link rel="icon" href="/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#DCEBFA">
<meta property="og:type" content="article">
<meta property="og:site_name" content="DriveDrill">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/style.css">
{ld}</head>
<body>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="{c['home']}"><img src="/img/icon-192.png" alt="" width="32" height="32">DriveDrill</a>
    <nav class="nav" aria-label="{c['main']}">
{c['nav']}
      <a class="lang" href="{twin}" hreflang="{c['other']}" lang="{c['other']}" aria-label="{c['lang_label'][0]}"><span class="d-only">{c['lang_label'][0]}</span><span class="m-only">{c['lang_label'][1]}</span></a>
    </nav>
  </div>
</header>

<main>
{body}
</main>

<footer class="foot">
  <div class="wrap">
    <div class="foot-top">
      <a class="brand" href="{c['home']}"><img src="/img/icon-192.png" alt="" width="32" height="32">DriveDrill</a>
      <nav class="foot-nav" aria-label="{c['foot']}">
{c['foot_links']}
        <a href="{twin}" hreflang="{c['other']}" lang="{c['other']}">{c['lang_label'][0]}</a>
      </nav>
    </div>
    <p class="disclaimer-line">{c['disclaimer']}</p>
    <p class="copy">&copy; 2026 DriveDrill</p>
  </div>
</footer>
</body>
</html>
'''


def crumbs_ld(lang: str, items: list[tuple[str, str]]) -> dict:
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": SITE + p}
                                for i, (n, p) in enumerate(items, 1)]}


def _store_href(slot: str) -> str:
    """The slot's App Store URL from tools/store_links.py, the one place store URLs live (2026-12-13: the Spanish
    slots moved to the Spanish custom product page on 12-12 and a fixed URL here undid that on every rebuild)."""
    tools = str(SITE_ROOT / "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import store_links
    return store_links.STORE_LINKS[slot]


def cta(lang: str) -> str:
    c = L[lang]
    slot, img, alt = c["badge"]
    return f'''  <section class="sec sec-alt" aria-labelledby="cta-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="cta-title">{c['cta_h']}</h2>
      <p>{c['cta_p']}</p>
      <p><a class="store-link appstore" data-store="{slot}" href="{html.escape(_store_href(slot), quote=True)}"><img src="{img}" alt="{alt}" width="162" height="54"></a></p>
    </div>
  </section>'''


def render_guide(g: dict, lang: str) -> str:
    c, d = L[lang], g[lang]
    path, twin = (en_path(g), es_path(g)) if lang == "en" else (es_path(g), en_path(g))
    secs = "\n".join(f'      <h2>{esc(s["h2"])}</h2>\n      {s["body"]}' for s in d["sections"])
    faq = ""
    if d.get("faq"):
        faq = f'\n      <h2 id="faq">{c["faq_h"]}</h2>\n' + "\n".join(
            f'      <h3>{esc(q["q"])}</h3>\n      <p>{esc(q["a"])}</p>' for q in d["faq"])
    src = "\n".join(f'        <li><a href="{esc(s["url"])}">{esc(s["name"])}</a></li>' for s in d["sources"])
    body = f'''  <section class="hero hero-doc guide" aria-labelledby="hero-title">
    <div>
      <div class="wrap hero-copy">
        <p class="crumbs"><a href="{c['hub']}">{c['back']}</a></p>
        <h1 id="hero-title">{esc(d['h1'])}</h1>
        <p class="sub">{intro_html(d['intro'])}</p>
      </div>
    </div>
  </section>

  <section class="sec">
    <div class="wrap prose">
{secs}{faq}
      <h2>{c['sources_h']}</h2>
      <p>{c['checked']} {g.get('checked', g['added'])}.</p>
      <ul>
{src}
      </ul>
    </div>
  </section>

{cta(lang)}'''
    ld = [crumbs_ld(lang, [("DriveDrill", c["home"]), (c["hub_name"], c["hub"]), (d["h1"], path)])]
    if d.get("faq"):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}}
            for q in d["faq"]]})
    return shell(lang, path, twin, d["title"], d["description"], body, ld)


def render_hub(guides: list[dict], lang: str) -> str:
    c = L[lang]
    twin = L[c["other"]]["hub"]
    items = "\n".join(
        f'        <li><a href="{en_path(g) if lang == "en" else es_path(g)}">{esc(g[lang]["h1"])}</a> &mdash; {esc(g[lang]["description"])}</li>'
        for g in guides)
    body = f'''  <section class="hero hero-doc guide" aria-labelledby="hero-title">
    <div>
      <div class="wrap hero-copy">
        <p class="crumbs"><a href="{c['home']}">&larr; DriveDrill</a></p>
        <h1 id="hero-title">{c['hub_name']}</h1>
        <p class="sub">{c['hub_intro']}</p>
      </div>
    </div>
  </section>

  <section class="sec">
    <div class="wrap prose">
      <ul>
{items}
      </ul>
    </div>
  </section>

{cta(lang)}'''
    ld = [crumbs_ld(lang, [("DriveDrill", c["home"]), (c["hub_name"], c["hub"])])]
    return shell(lang, c["hub"], twin, c["hub_title"], c["hub_desc"], body, ld)


# ------------------------------------------------------------------------------ blocks on existing pages

def block(guides: list[dict], lang: str) -> str:
    c = L[lang]
    items = "\n".join(
        f'        <li><a href="{en_path(g) if lang == "en" else es_path(g)}">{esc(g[lang]["h1"])}</a></li>'
        for g in guides)
    return f'''{BEGIN}
  <section class="sec sec-tight" id="guides" aria-labelledby="guides-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="guides-title">{c['block_h']}</h2>
      <ul>
{items}
      </ul>
      <p><a href="{c['hub']}">{c['all_guides']} &rarr;</a></p>
    </div>
  </section>
{END}'''


def put_block(file: Path, new_block: str | None) -> bool:
    if not file.is_file():
        return False
    text = file.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", re.S)
    stripped = pattern.sub("", text)
    out = stripped if new_block is None else stripped.replace("</main>", new_block + "\n</main>", 1)
    if out != text:
        file.write_text(out, encoding="utf-8")
        return True
    return False


NAMES = {"alabama": "AL", "alaska": "AK", "arizona": "AZ", "arkansas": "AR", "california": "CA", "colorado": "CO",
         "connecticut": "CT", "delaware": "DE", "district-of-columbia": "DC", "florida": "FL", "georgia": "GA",
         "hawaii": "HI", "idaho": "ID", "illinois": "IL", "indiana": "IN", "iowa": "IA", "kansas": "KS",
         "kentucky": "KY", "louisiana": "LA", "maine": "ME", "maryland": "MD", "massachusetts": "MA",
         "michigan": "MI", "minnesota": "MN", "mississippi": "MS", "missouri": "MO", "montana": "MT",
         "nebraska": "NE", "nevada": "NV", "new-hampshire": "NH", "new-jersey": "NJ", "new-mexico": "NM",
         "new-york": "NY", "north-carolina": "NC", "north-dakota": "ND", "ohio": "OH", "oklahoma": "OK",
         "oregon": "OR", "pennsylvania": "PA", "rhode-island": "RI", "south-carolina": "SC", "south-dakota": "SD",
         "tennessee": "TN", "texas": "TX", "utah": "UT", "vermont": "VT", "virginia": "VA", "washington": "WA",
         "west-virginia": "WV", "wisconsin": "WI", "wyoming": "WY"}


def for_state(guides: list[dict], code: str, n: int = 6) -> list[dict]:
    own = [g for g in guides if code in g.get("states", [])]
    general = [g for g in guides if not g.get("states")]
    return (own + general)[:n]


# ------------------------------------------------------------------------------ sitemap

def sitemap_entries(guides: list[dict]) -> list[tuple[str, str, dict]]:
    if not guides:
        return []
    alts = lambda en, es: {"en": SITE + en, "es": SITE + es, "x-default": SITE + en}
    out = [("/guides/", "0.7", alts("/guides/", "/es/guias/")), ("/es/guias/", "0.7", alts("/guides/", "/es/guias/"))]
    for g in guides:
        a = alts(en_path(g), es_path(g))
        out += [(en_path(g), "0.7", a), (es_path(g), "0.7", a)]
    return out


def rewrite_sitemap(guides: list[dict]) -> None:
    sys.path.insert(0, str(SITE_ROOT / "tools"))
    from build_state_pages import lastmod  # same lastmod rule as the generator and check_site
    sm = SITE_ROOT / "sitemap.xml"
    text = sm.read_text(encoding="utf-8")
    blocks = re.findall(r"  <url>\n.*?  </url>", text, re.S)
    keep = [b for b in blocks if not re.search(r"<loc>https://drivedrill\.app(/guides/|/es/guias/)", b)]
    for path, prio, alt in sitemap_entries(guides):
        links = "".join(f'    <xhtml:link rel="alternate" hreflang="{k}" href="{esc(v)}"/>\n' for k, v in alt.items())
        keep.append(f"  <url>\n    <loc>{esc(SITE + path)}</loc>\n    <lastmod>X</lastmod>\n"
                    f"    <priority>{prio}</priority>\n{links}  </url>")
    fixed = []
    for b in keep:
        path = re.search(r"<loc>https://drivedrill\.app([^<]*)</loc>", b).group(1)
        fixed.append(re.sub(r"<lastmod>[^<]*</lastmod>", f"<lastmod>{lastmod(html.unescape(path))}</lastmod>", b))
    head = text[: text.index("  <url>")] if "  <url>" in text else text[: text.index("</urlset>")]
    sm.write_text(head + "\n".join(fixed) + "\n</urlset>\n", encoding="utf-8")


# ------------------------------------------------------------------------------ verified state test facts

# 2026-12-05 owner ("Yes, all 5": fill in the missing test facts). data/state_facts/<slug>.json, written from an
# official state page and verified by a separate checker:
#   {"slug", "fact_en", "fact_es", "source_name", "source_name_es", "source_url" (https), "checked"}
# Spanish pages get only Spanish words: fact_es + source_name_es (e.g. "Manual del conductor de Iowa (en inglés)").
# The "we couldn't confirm" sentence on /practice/<slug>/ and /es/<slug>/ (visible text and FAQ JSON-LD) becomes
# "<fact>, according to <source>." The app's own question packs are not touched.
FACTS = SITE_ROOT / "data" / "state_facts"
EN_GAP = re.compile(r"We couldn't confirm [^.<\"]+?(?:&#x27;|')s test length and pass score on an official page, so we don't give numbers here\.")
ES_GAP = re.compile(r"No pudimos confirmar en una página oficial cuántas preguntas tiene el examen de conocimientos de [^.<\"]+? ni cuántas hay que contestar bien, así que aquí no damos cifras\.")
LD_BLOCK = re.compile(r"(<script type=\"application/ld\+json\">.*?</script>)", re.S)


def apply_state_facts() -> int:
    done = 0
    for f in sorted(FACTS.glob("*.json")) if FACTS.is_dir() else []:
        d = json.loads(f.read_text(encoding="utf-8"))
        bad = [k for k in ("slug", "fact_en", "fact_es", "source_name", "source_name_es", "source_url", "checked") if not str(d.get(k, "")).strip()]
        if bad or not d["source_url"].startswith("https://") or d["slug"] not in NAMES or any(c in d["fact_en"] + d["fact_es"] + d["source_name_es"] for c in '<>"'):
            raise SystemExit(f"guides.py: bad state fact file {f.name}: {bad or 'url/slug/characters'}")
        for page, gap, fact, word, src in ((SITE_ROOT / "practice" / d["slug"] / "index.html", EN_GAP, d["fact_en"], "according to", d["source_name"]),
                                           (SITE_ROOT / "es" / d["slug"] / "index.html", ES_GAP, d["fact_es"], "según", d["source_name_es"])):
            text = page.read_text(encoding="utf-8")
            fact = fact.rstrip(". ")
            plain = f"{fact}, {word} {src}."
            linked = f'{esc(fact)}, {word} <a href="{esc(d["source_url"])}">{esc(src)}</a>.'
            out = []
            for part in LD_BLOCK.split(text):
                if part.startswith('<script type="application/ld+json">'):
                    out.append(gap.sub(lambda m: json.dumps(plain, ensure_ascii=False)[1:-1], part))
                else:
                    out.append(gap.sub(lambda m: linked, part))
            new = "".join(out)
            if new != text:
                page.write_text(new, encoding="utf-8")
                done += 1
    return done


# ------------------------------------------------------------------------------ apply

def apply(quiet: bool = False) -> int:
    guides = load_guides()
    written = 0
    for g in guides:
        for lang, path in (("en", en_path(g)), ("es", es_path(g))):
            f = SITE_ROOT / path.lstrip("/") / "index.html"
            f.parent.mkdir(parents=True, exist_ok=True)
            page = render_guide(g, lang)
            if not f.is_file() or f.read_text(encoding="utf-8") != page:
                f.write_text(page, encoding="utf-8")
                written += 1
    # remove pages of guides that no longer have data
    live = {en_path(g) for g in guides} | {es_path(g) for g in guides}
    for base in ("guides", "es/guias"):
        root = SITE_ROOT / base
        if root.is_dir():
            for d in root.iterdir():
                if d.is_dir() and f"/{base}/{d.name}/" not in live:
                    for x in d.iterdir():
                        x.unlink()
                    d.rmdir()
    for lang in ("en", "es"):
        hub = SITE_ROOT / L[lang]["hub"].lstrip("/") / "index.html"
        if guides:
            hub.parent.mkdir(parents=True, exist_ok=True)
            hub.write_text(render_hub(guides, lang), encoding="utf-8")
        elif hub.is_file():
            hub.unlink()
    # blocks: home pages and /practice/ show the newest guides; state pages show their own + general
    newest = guides[:6]
    put_block(SITE_ROOT / "index.html", block(newest, "en") if guides else None)
    put_block(SITE_ROOT / "es" / "index.html", block(newest, "es") if guides else None)
    put_block(SITE_ROOT / "practice" / "index.html", block(newest, "en") if guides else None)
    for slug, code in NAMES.items():
        mine = for_state(guides, code)
        put_block(SITE_ROOT / "practice" / slug / "index.html", block(mine, "en") if mine else None)
        put_block(SITE_ROOT / "es" / slug / "index.html", block(mine, "es") if mine else None)
    facts = apply_state_facts()
    rewrite_sitemap(guides)
    if not quiet and facts:
        print(f"guides.py: verified test facts written into {facts} state page(s)")
    if not quiet:
        print(f"guides.py: {len(guides)} guide(s), {written} page(s) written")
    return len(guides)


if __name__ == "__main__":
    apply()
