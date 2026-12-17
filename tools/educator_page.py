#!/usr/bin/env python3
"""The page for libraries, schools and driver education classes: /libraries/ and /es/bibliotecas/.

2026-12-08. A plain page a librarian or teacher can link to: what the free practice tests on this
site are, a link for every state in English and Spanish, and wording they can copy. It is built by
tools/build_state_pages.py after tools/extra_tests.py, so its counts are read from the pages on disk.
"""
from __future__ import annotations

from pathlib import Path

import build_state_pages as en
import build_es_pages as es

SITE = en.SITE_URL
ROOT = en.SITE_ROOT
EN_PATH = "/libraries/"
ES_PATH = "/es/bibliotecas/"


def counts(all_states: list[dict]) -> tuple[int, int]:
    """(tests per state, states with a full-length exam), read from the generated pages."""
    per_state = set()
    full = 0
    for s in all_states:
        d = ROOT / "practice" / s["_slug"]
        n = 1 + sum(1 for k in ("test-2", "test-3", "test-4") if (d / k / "index.html").is_file())
        per_state.add(n)
        full += (d / "full-exam" / "index.html").is_file()
    if per_state != {4}:
        raise SystemExit(f"educator_page: states do not all have 4 practice tests: {sorted(per_state)}")
    return 4, full


def state_links(all_states: list[dict], lang: str) -> str:
    if lang == "en":
        links = [(f"/practice/{s['_slug']}/", s["stateName"]) for s in sorted(all_states, key=lambda s: s["stateName"])]
        return en.chip_list(links)
    links = [(f"/es/{s['_slug']}/", s["_es_name"]) for s in sorted(all_states, key=lambda s: es.sort_key(s["_es_name"]))]
    return en.chip_list(links)


def render_en(all_states: list[dict]) -> str:
    tests, full = counts(all_states)
    title = "Free Permit Practice Tests for Libraries and Schools"
    desc = ("Free permit practice tests for all 50 states and DC, in English and Spanish, for libraries, "
            "schools and driver education classes. No account, no download.")
    head = en.render_head(title, desc, SITE + EN_PATH, en.alternates(EN_PATH, ES_PATH),
                          en.breadcrumb_jsonld([("DriveDrill", "/"), ("For libraries and schools", EN_PATH)]))
    faq = [
        ("Does it cost anything?",
         "No. The practice tests on this website are free to use, for patrons, students and staff."),
        ("Do people need an account or a download?",
         "No. Each test opens in a web browser on a computer, tablet or phone. There is nothing to install "
         "and nothing to sign up for."),
        ("Are there ads?",
         "No. The practice pages carry no advertising and no analytics scripts."),
        ("Are these the real test questions?",
         "No. They are practice questions written in the style of each state's knowledge test. The state's "
         "own driver handbook is the authority, and every state page links to the state's official site."),
        ("Is DriveDrill part of the DMV?",
         "No. DriveDrill is an independent study app and is not affiliated with any state agency."),
        ("What does DriveDrill sell?",
         "An iPhone app with the full question bank for each state. The practice pages have a button for it. "
         "Nobody needs the app to use the tests on this website."),
        ("Can we print the link or put it in a newsletter?",
         "Yes. Link to any page on this site from a website, a resource guide, a class page, a newsletter "
         "or a printed handout. You do not need to ask."),
    ]
    return f"""<!DOCTYPE html>
<html lang="en">
{head}
<body>
{en.render_header(ES_PATH)}

<main>
  <section class="hero hero-doc" aria-labelledby="hero-title">
    <div class="wrap">
      <div class="hero-copy">
        <p class="crumbs"><a href="/">&larr; DriveDrill home</a><a href="{ES_PATH}" hreflang="es" lang="es">En español</a></p>
        <span class="pill">FOR LIBRARIES AND SCHOOLS</span>
        <h1 id="hero-title">Free permit practice tests for libraries, schools and driver education classes.</h1>
        <p class="sub">Every state and DC, in English and Spanish. They open in a web browser, with no account and no download.</p>
      </div>
    </div>
  </section>

  <section class="sec" id="what" aria-labelledby="what-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="what-title">What is on this site</h2>
      <ul>
        <li>{tests} practice tests of 25 questions for every state and DC.</li>
        <li>A full-length practice exam for {full} states, with the same number of questions as the state's knowledge test.</li>
        <li>Every answer explained as soon as it is picked.</li>
        <li>Every test in English and in Spanish.</li>
        <li>A link to each state's official licensing agency or driver handbook.</li>
      </ul>
    </div>
  </section>

  <section class="sec sec-alt" id="how" aria-labelledby="how-title">
    <div class="wrap">
      <h2 class="sec-title" id="how-title">How to use it</h2>
      <ol class="steps3">
        <li><span class="n">1</span><h3>Pick your state</h3><p>Open your state's page from the list below.</p></li>
        <li><span class="n">2</span><h3>Link to it</h3><p>Add the page's address to your website, resource guide or class page.</p></li>
        <li><span class="n">3</span><h3>That is all</h3><p>Patrons and students open the link and start a test.</p></li>
      </ol>
      <div class="prose">
        <h3>Printable partner activity in Spanish</h3>
        <p>One student reads a question. The other explains their answer. They switch roles after each question. Each worksheet has space for five answers and a QR code that opens the practice questions in a browser.</p>
        <p><a href="/es/bibliotecas/Practica-en-parejas.pdf" hreflang="es">All-state worksheet in Spanish (PDF, 1 page)</a></p>
        <p><a href="/es/bibliotecas/Practica-por-estado.pdf" hreflang="es">Spanish worksheets by state and DC (PDF, 51 pages)</a>. Print just the page for your state.</p>
        <h3>Wording you can copy</h3>
        <p>Free permit practice tests for every state, in English and Spanish, from DriveDrill: https://drivedrill.app/practice/</p>
        <p lang="es">Exámenes de práctica gratis para el permiso de conducir de cada estado, en español y en inglés, de DriveDrill: https://drivedrill.app/es/</p>
      </div>
    </div>
  </section>

  <section class="sec" id="states" aria-labelledby="states-title">
    <div class="wrap">
      <h2 class="sec-title" id="states-title">Practice tests by state</h2>
      <p class="sec-sub">Each link opens that state's first test. The other tests are linked from it.</p>
      {state_links(all_states, "en")}
      <p class="more-line">In Spanish: <a href="{ES_PATH}#estados" hreflang="es">the same list, state by state</a>.</p>
    </div>
  </section>

  <section class="sec sec-alt" id="faq" aria-labelledby="faq-title">
    <div class="wrap prose faq">
      <h2 class="sec-title" id="faq-title">Questions librarians and teachers ask</h2>
      {en.faq_html(faq)}
      <p>Something missing or wrong on a page? Tell us through <a href="/support.html">Support</a>.</p>
      <p class="cta">{en.store_button("car")}</p>
    </div>
  </section>
</main>

{en.render_footer(ES_PATH)}
</body>
</html>
"""


def render_es(all_states: list[dict]) -> str:
    tests, full = counts(all_states)
    title = "Exámenes de práctica para bibliotecas y escuelas"  # no "gratis" in a Spanish head: tools/check_site.py
    desc = ("Exámenes de práctica para el permiso de conducir de los 50 estados y DC, en español y en "
            "inglés, para bibliotecas y escuelas. Sin cuenta.")
    head = en.render_head(title, desc, SITE + ES_PATH, en.alternates(EN_PATH, ES_PATH),
                          en.breadcrumb_jsonld([("DriveDrill", "/es/"), ("Para bibliotecas y escuelas", ES_PATH)]))
    faq = [
        ("¿Cuesta algo?",
         "No. Los exámenes de práctica de este sitio web son gratis para usuarios, estudiantes y personal."),
        ("¿Hace falta una cuenta o una descarga?",
         "No. Cada examen se abre en el navegador de una computadora, una tableta o un teléfono. No hay que "
         "instalar nada ni registrarse."),
        ("¿Hay anuncios?",
         "No. Las páginas de práctica no tienen publicidad ni herramientas de análisis."),
        ("¿Son las preguntas del examen real?",
         "No. Son preguntas de práctica escritas al estilo del examen teórico de cada estado. El manual oficial "
         "del conductor del estado es la referencia, y la página de cada estado enlaza al sitio oficial del estado."),
        ("¿DriveDrill es parte del DMV?",
         "No. DriveDrill es una app de estudio independiente y no está afiliada a ningún organismo estatal."),
        ("¿Qué vende DriveDrill?",
         "Una app para iPhone con el banco completo de preguntas de cada estado. Las páginas de práctica tienen "
         "un botón para verla. Nadie necesita la app para usar los exámenes de este sitio web."),
        ("¿Podemos imprimir el enlace o ponerlo en un boletín?",
         "Sí. Puede enlazar cualquier página de este sitio desde un sitio web, una guía de recursos, la página "
         "de una clase, un boletín o una hoja impresa. No hace falta pedir permiso."),
    ]
    return f"""<!DOCTYPE html>
<html lang="es">
{head}
<body>
{es.render_header(EN_PATH)}

<main>
  <section class="hero hero-doc" aria-labelledby="hero-title">
    <div class="wrap">
      <div class="hero-copy">
        <p class="crumbs"><a href="/es/">&larr; Inicio de DriveDrill</a><a href="{EN_PATH}" hreflang="en" lang="en">In English</a></p>
        <span class="pill">PARA BIBLIOTECAS Y ESCUELAS</span>
        <h1 id="hero-title">Exámenes de práctica gratis para bibliotecas, escuelas y clases de educación vial.</h1>
        <p class="sub">Todos los estados y DC, en español y en inglés. Se abren en el navegador, sin cuenta y sin descargas.</p>
      </div>
    </div>
  </section>

  <section class="sec" id="que" aria-labelledby="que-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="que-title">Qué hay en este sitio</h2>
      <ul>
        <li>{tests} exámenes de práctica de 25 preguntas para cada estado y DC.</li>
        <li>Un examen de práctica completo para {full} estados, con el mismo número de preguntas que el examen teórico del estado.</li>
        <li>Cada respuesta se explica en cuanto se elige.</li>
        <li>Todos los exámenes en español y en inglés.</li>
        <li>El enlace a la agencia oficial de licencias o al manual del conductor de cada estado.</li>
      </ul>
    </div>
  </section>

  <section class="sec sec-alt" id="como" aria-labelledby="como-title">
    <div class="wrap">
      <h2 class="sec-title" id="como-title">Cómo usarlo</h2>
      <ol class="steps3">
        <li><span class="n">1</span><h3>Elija su estado</h3><p>Abra la página de su estado en la lista de abajo.</p></li>
        <li><span class="n">2</span><h3>Ponga el enlace</h3><p>Agregue la dirección de la página a su sitio web, guía de recursos o página de la clase.</p></li>
        <li><span class="n">3</span><h3>Eso es todo</h3><p>Los usuarios y estudiantes abren el enlace y empiezan un examen.</p></li>
      </ol>
      <div class="prose">
        <h3>Práctica en parejas para imprimir</h3>
        <p>Una persona lee la pregunta y la otra explica su respuesta. Cambien de papel en cada turno. La hoja incluye espacio para cinco respuestas y un código QR para abrir la práctica en el navegador.</p>
        <p><a href="/es/bibliotecas/Practica-en-parejas.pdf">Hoja para cualquier estado (PDF, 1 página)</a></p>
        <p><a href="/es/bibliotecas/Practica-por-estado.pdf">Hojas por estado y DC (PDF, 51 páginas)</a>. Imprima solo la página de su estado.</p>
        <h3>Texto que puede copiar</h3>
        <p>Exámenes de práctica gratis para el permiso de conducir de cada estado, en español y en inglés, de DriveDrill: https://drivedrill.app/es/</p>
        <p lang="en">Free permit practice tests for every state, in English and Spanish, from DriveDrill: https://drivedrill.app/practice/</p>
      </div>
    </div>
  </section>

  <section class="sec" id="estados" aria-labelledby="estados-title">
    <div class="wrap">
      <h2 class="sec-title" id="estados-title">Exámenes de práctica por estado</h2>
      <p class="sec-sub">Cada enlace abre el primer examen de ese estado. Los demás exámenes están enlazados desde ahí.</p>
      {state_links(all_states, "es")}
      <p class="more-line">En inglés: <a href="{EN_PATH}#states" hreflang="en">la misma lista, estado por estado</a>.</p>
    </div>
  </section>

  <section class="sec sec-alt" id="preguntas" aria-labelledby="preguntas-title">
    <div class="wrap prose faq">
      <h2 class="sec-title" id="preguntas-title">Preguntas de bibliotecarios y maestros</h2>
      {en.faq_html(faq)}
      <p>¿Falta algo o hay un error en una página? Avísenos en <a href="/es/soporte/">Soporte</a>.</p>
      <p class="cta">{en.store_button("es-car", "es")}</p>
    </div>
  </section>
</main>

{es.render_footer(EN_PATH)}
</body>
</html>
"""


def apply(all_states: list[dict], quiet: bool = False) -> None:
    for path, html in ((EN_PATH, render_en(all_states)), (ES_PATH, render_es(all_states))):
        f = ROOT / path.strip("/") / "index.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(html, encoding="utf-8")
        if not quiet:
            print(f"wrote {path}")
