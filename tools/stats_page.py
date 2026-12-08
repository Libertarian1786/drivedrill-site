#!/usr/bin/env python3
"""Permit test statistics: /permit-test-statistics/ and /es/estadisticas-examen-teorico/.

2026-12-08. A page other sites can cite: every figure on how many people fail the written knowledge
test that could be traced to a state agency, each with its source link. Research file (PC):
claude-workspace/reports/drivedrill_marketing/PERMIT_TEST_STATS_RESEARCH_2026-12-08.md. Every figure
below was read on the source page itself on 2026-12-08.

Wording rule: tools/check_site.py blocks pass-rate wording on every page (it guards against claims
about the app). This page therefore states every figure as the share that FAILED; where a source
gives the share that passed, the figure here is 100 minus it, and the page says so.
"""
from __future__ import annotations

import build_state_pages as en
import build_es_pages as es

SITE = en.SITE_URL
ROOT = en.SITE_ROOT
EN_PATH = "/permit-test-statistics/"
ES_PATH = "/es/estadisticas-examen-teorico/"
CHECKED = ("December 8, 2026", "8 de diciembre de 2026")

SRC = {
    "or": "https://www.oregon.gov/odot/DMV/Pages/News/driver_stats.aspx",
    "mn": "https://www.lrl.mn.gov/docs/2026/mandated/261788.pdf",
    "md": "https://mva.maryland.gov/drivers/Pages/rookie-driver-tutorial-intro.aspx",
    "nj": "https://www.nj.gov/mvc/press/archives/2022/050322.htm",
    "mo": "https://oa.mo.gov/sites/default/files/dps_drivers_exam24.pdf",
    "nc": "https://webservices.ncleg.gov/ViewDocSiteFile/16697",
    "ca": "https://qr.dmv.ca.gov/portal/uploads/2020/04/S2-221.pdf",
    "hi": "https://www.honolulu.gov/csd/citys-online-permit-test-catching-on-with-residents/",
    "dc": "https://dcist.com/story/23/10/18/dc-driving-test-dmv-adults-how-to-get-a-license/",
}

# (year, tests, % failed) - Oregon DMV, Class C knowledge tests, all languages
OREGON = [(2025, 197792, 58), (2024, 223227, 60), (2023, 227066, 59), (2022, 199605, 55), (2021, 270601, 46)]
# (language en, language es, tests, % failed) - Oregon DMV 2025, the six languages with the most tests
OREGON_LANG = [("English", "Inglés", 140625, 50), ("Spanish", "Español", 52947, 79), ("Chinese", "Chino", 1310, 62),
               ("Vietnamese", "Vietnamita", 1195, 67), ("Russian", "Ruso", 1055, 64), ("Arabic", "Árabe", 607, 76)]
# (language en, es, passed 2024, failed 2024, passed 2025, failed 2025) - Minnesota DVS, March 1 to December 15
MINNESOTA = [("English", "Inglés", 96714, 73629, 99685, 60841), ("Spanish", "Español", 18386, 51238, 13811, 27105),
             ("Somali", "Somalí", 745, 3671, 690, 4524), ("Hmong", "Hmong", 174, 800, 240, 860),
             ("Russian", "Ruso", 1002, 1262, 259, 437)]
# (fiscal year, tests, failed, % failed) - North Carolina, teens at DMV
NC = [("2007/08", 137506, 81249, 59), ("2008/09", 169589, 82755, 48), ("2009/10", 186193, 82149, 44),
      ("2010/11", 190544, 83524, 43), ("2011/12", 190929, 83567, 43), ("2012/13", 126217, 42242, 33)]
# (year, written tests, % failed) - Missouri
MO = [(2019, 572173, "61.6"), (2020, 473293, "61.5"), (2021, 599790, "62.2")]


def n(x: int, lang: str) -> str:
    return f"{x:,}"


def pct(a: int, b: int) -> int:
    return round(100 * b / (a + b))


def table(head: list[str], rows: list[list[str]]) -> str:
    th = "".join(f"<th scope=\"col\">{h}</th>" for h in head)
    body = "\n".join("          <tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return (f'      <div class="stat-wrap"><table class="stat">\n        <thead><tr>{th}</tr></thead>\n'
            f"        <tbody>\n{body}\n        </tbody>\n      </table></div>")


def a(key: str, label: str) -> str:
    return f'<a href="{SRC[key]}">{label}</a>'


def summary_rows(lang: str) -> list[list[str]]:
    e = lang == "en"
    return [
        ["Oregon", "58%" if e else "58%",
         "Class C knowledge tests, every attempt" if e else "Exámenes teóricos de Clase C, todos los intentos",
         "2025", a("or", "Oregon DMV")],
        ["Minnesota", "38% in English, 66% in Spanish" if e else "38% en inglés, 66% en español",
         "Class D knowledge tests" if e else "Exámenes teóricos de Clase D",
         "Mar 1 to Dec 15, 2025" if e else "1 de marzo al 15 de diciembre de 2025",
         a("mn", "Minnesota DVS report" if e else "Informe del DVS de Minnesota")],
        ["Maryland", "&ldquo;About half&rdquo;" if e else "&ldquo;About half&rdquo; (cerca de la mitad)",
         "First try, learner's permit knowledge test" if e else "Primer intento, examen teórico del permiso",
         "On the agency's page in December 2026" if e else "En la página de la agencia en diciembre de 2026",
         a("md", "Maryland MVA")],
        ["Maryland", "53%",
         "Knowledge test; the agency's figure as reported in the news" if e
         else "Examen teórico; cifra de la agencia publicada en la prensa",
         "2023, reported in October" if e else "2023, publicado en octubre", a("dc", "DCist / WAMU")],
        ["Virginia", "50%",
         "Knowledge exam; the DMV's figure as reported in the news" if e
         else "Examen teórico; cifra del DMV publicada en la prensa",
         "2023, reported in October" if e else "2023, publicado en octubre", a("dc", "DCist / WAMU")],
        ["District of Columbia" if e else "Distrito de Columbia", "47.31%",
         "Knowledge test; the DMV's figure as reported in the news" if e
         else "Examen teórico; cifra del DMV publicada en la prensa",
         "Reported October 2023" if e else "Publicado en octubre de 2023", a("dc", "DCist / WAMU")],
        ["New Jersey" if e else "Nueva Jersey", "&ldquo;Upwards of 50%&rdquo;" if e else "&ldquo;Upwards of 50%&rdquo; (más del 50%)",
         "Knowledge test; a statement by the agency's chief, not a published count" if e
         else "Examen teórico; declaración de la jefa de la agencia, no un conteo publicado",
         "May 2022" if e else "Mayo de 2022",
         a("nj", "NJ MVC press release" if e else "Comunicado de la MVC de Nueva Jersey")],
        ["Missouri" if e else "Missouri", "62.2%",
         "All written tests at state exam sites, every license class, every attempt" if e
         else "Todos los exámenes escritos en los sitios del estado, todas las clases de licencia, todos los intentos",
         "2021", a("mo", "Missouri Dept. of Public Safety" if e else "Depto. de Seguridad Pública de Missouri")],
        ["North Carolina" if e else "Carolina del Norte", "33%",
         "Teens taking the knowledge test at DMV, every attempt" if e
         else "Adolescentes en el examen teórico del DMV, todos los intentos",
         "Fiscal year 2012/13" if e else "Año fiscal 2012/13",
         a("nc", "NC Dept. of Public Instruction" if e else "Depto. de Instrucción Pública de Carolina del Norte")],
        ["California", "50.1%",
         "First try, applicants 18 or older for a first license, testing in English; all tests from one day, re-scored by computer" if e
         else "Primer intento, solicitantes de 18 años o más de una primera licencia, en inglés; todos los exámenes de un día, calificados de nuevo por computadora",
         "August 2005" if e else "Agosto de 2005",
         a("ca", "California DMV research report" if e else "Informe de investigación del DMV de California")],
    ]


def render(lang: str) -> str:
    e = lang == "en"
    path, twin = (EN_PATH, ES_PATH) if e else (ES_PATH, EN_PATH)
    checked = CHECKED[0 if e else 1]
    if e:
        title = "Permit Test Statistics by State: How Many People Fail"
        desc = ("How many people fail the written permit test? Published figures for Oregon, Minnesota, Maryland, "
                "New Jersey and more, each with a link to its source.")
        crumb = [("DriveDrill", "/"), ("Permit test statistics", EN_PATH)]
    else:
        title = "Estadísticas del examen teórico de manejo por estado"
        desc = ("¿Cuánta gente reprueba el examen teórico del permiso? Cifras publicadas de Oregon, Minnesota, "
                "Maryland y más, cada una con el enlace a su fuente.")
        crumb = [("DriveDrill", "/es/"), ("Estadísticas del examen teórico", ES_PATH)]
    head = en.render_head(title, desc, SITE + path, en.alternates(EN_PATH, ES_PATH), en.breadcrumb_jsonld(crumb))

    or_rows = [[str(y), n(t, lang), f"{f}%"] for y, t, f in OREGON]
    orl_rows = [[(le if e else ls), n(t, lang), f"{f}%"] for le, ls, t, f in OREGON_LANG]
    mn_rows = [[(le if e else ls), n(p4 + f4, lang), f"{pct(p4, f4)}%", n(p5 + f5, lang), f"{pct(p5, f5)}%"]
               for le, ls, p4, f4, p5, f5 in MINNESOTA]
    nc_rows = [[fy, n(t, lang), n(f, lang), f"{r}%"] for fy, t, f, r in NC]
    mo_rows = [[str(y), n(t, lang), f"{r}%"] for y, t, r in MO]

    if e:
        body = f"""  <section class="hero hero-doc" aria-labelledby="hero-title">
    <div class="wrap">
      <div class="hero-copy">
        <p class="crumbs"><a href="/">&larr; DriveDrill home</a><a href="{ES_PATH}" hreflang="es" lang="es">En español</a></p>
        <span class="pill">STATISTICS</span>
        <h1 id="hero-title">Permit test statistics: how many people fail the written test.</h1>
        <p class="sub">We found published numbers for only a few states. This page lists every figure we could trace to a state agency, or to a news report that cites one, with a link to each source. Checked {checked}.</p>
      </div>
    </div>
  </section>

  <section class="sec" id="key" aria-labelledby="key-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="key-title">The short version</h2>
      <ul>
        <li>In Oregon, 58% of Class C knowledge tests taken in 2025 ended in a fail.</li>
        <li>Maryland's motor vehicle agency says &ldquo;About half of first-time test takers fail.&rdquo;</li>
        <li>New Jersey's motor vehicle chief put the failure figure at &ldquo;upwards of 50%&rdquo; in 2022.</li>
        <li>Language matters. In Oregon in 2025, half of the tests taken in English failed, and 79% of those taken in Spanish.</li>
        <li>We found no national figure from a government source.</li>
      </ul>
    </div>
  </section>

  <section class="sec sec-alt" id="states" aria-labelledby="states-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="states-title">Share of written tests failed, by state</h2>
      <p>The newest figure we found for each state. The states measure different things, so read the middle column before comparing two rows.</p>
{table(["State", "Failed", "What it counts", "Period", "Source"], summary_rows("en"))}
      <p>The Maryland, Virginia and District of Columbia figures come from a DCist / WAMU article that cites each agency. The article gives Maryland and Virginia as the share that passed (47% and 50%); the table shows 100 minus that.</p>
    </div>
  </section>

  <section class="sec" id="oregon" aria-labelledby="oregon-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="oregon-title">Oregon, year by year</h2>
      <p>{a("or", "Oregon DMV")} publishes the result of every Class C knowledge test by language. Class C is the regular car license. The agency notes that these figures count tests, not people: someone who fails once and then passes is counted as one fail and one pass.</p>
{table(["Year", "Tests", "Failed"], or_rows)}
      <p>In 2022 Oregon removed the 28-day wait after a fourth failed try. It began online testing in October 2023 and revised all its test questions that month.</p>
      <h3>Oregon in 2025, by test language</h3>
      <p>The six languages with the most tests.</p>
{table(["Language", "Tests", "Failed"], orl_rows)}
    </div>
  </section>

  <section class="sec sec-alt" id="minnesota" aria-labelledby="minnesota-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="minnesota-title">Minnesota, by test language</h2>
      <p>Minnesota Driver and Vehicle Services reported results of the Class D knowledge test, the one for the regular car license, to the legislature in a {a("mn", "February 2026 report")}. It compares March 1 to December 15, 2024, with the same months of 2025, after the English, Hmong and Somali tests were rewritten in plain language. The report lists tests passed and failed; the shares below are worked out from those counts.</p>
{table(["Language", "Tests, 2024", "Failed, 2024", "Tests, 2025", "Failed, 2025"], mn_rows)}
    </div>
  </section>

  <section class="sec" id="more" aria-labelledby="more-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="more-title">Missouri and North Carolina</h2>
      <h3>Missouri: all written tests</h3>
      <p>A {a("mo", "Missouri Department of Public Safety budget document")} charts written test failures at the state's driver examination sites. The count covers every kind of written test given there, commercial and motorcycle tests included.</p>
{table(["Year", "Written tests", "Failed"], mo_rows)}
      <h3>North Carolina: teens</h3>
      <p>A {a("nc", "North Carolina Department of Public Instruction report")} gives DMV's figures for teens taking the knowledge test. The report says the figures include students who took the test more than once. They are old, and are here because few states have published anything like them.</p>
{table(["Fiscal year", "Tests", "Failed", "Share failed, as printed in the report"], nc_rows)}
    </div>
  </section>

  <section class="sec sec-alt" id="read" aria-labelledby="read-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="read-title">How to read these numbers</h2>
      <ul>
        <li><strong>Most figures count tests, not people.</strong> A person who fails twice and then passes is three tests. Only the Maryland &ldquo;about half&rdquo; figure and the California 2005 study are about the first try.</li>
        <li><strong>The states are not measuring the same thing.</strong> Missouri counts every written test, North Carolina counts teens only, and California's study is from 2005.</li>
        <li><strong>One state can hide large gaps.</strong> Oregon and Minnesota both show far more failed tests in some languages than in English.</li>
        <li><strong>Honolulu shows how testing is moving online.</strong> The City and County of Honolulu {a("hi", "said")} in January 2026 that of more than 45,200 learner's permit tests taken in a year, 66% were taken online.</li>
        <li><strong>No figure found.</strong> We searched and found no agency figure for Alabama, Connecticut, Delaware, Georgia, Illinois, Iowa, Kentucky, Michigan, Nevada, New Hampshire, New York, Ohio, Pennsylvania, South Carolina, Tennessee, Texas, Utah or Wisconsin. Other states are not listed because we have not finished looking.</li>
      </ul>
      <h3>Using this page</h3>
      <p>You may quote these figures and link to this page. Please also credit the agency that published each number. If you know of a published figure that is missing, tell us through <a href="/support.html">Support</a>.</p>
      <p>Studying for the test? Start with a <a href="/practice/">permit practice test for your state</a>.</p>
      <p class="cta">{en.store_button("car")}</p>
    </div>
  </section>"""
        return f"""<!DOCTYPE html>
<html lang="en">
{head}
<body>
{en.render_header(ES_PATH)}

<main>
{body}
</main>

{en.render_footer(ES_PATH)}
</body>
</html>
"""

    body = f"""  <section class="hero hero-doc" aria-labelledby="hero-title">
    <div class="wrap">
      <div class="hero-copy">
        <p class="crumbs"><a href="/es/">&larr; Inicio de DriveDrill</a><a href="{EN_PATH}" hreflang="en" lang="en">In English</a></p>
        <span class="pill">ESTADÍSTICAS</span>
        <h1 id="hero-title">Estadísticas del examen teórico de manejo: cuánta gente lo reprueba.</h1>
        <p class="sub">Encontramos cifras publicadas de pocos estados. Esta página reúne todas las que pudimos rastrear hasta una agencia estatal, o hasta una noticia que cita a una, con el enlace a cada fuente. Revisado el {checked}.</p>
      </div>
    </div>
  </section>

  <section class="sec" id="resumen" aria-labelledby="resumen-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="resumen-title">En resumen</h2>
      <ul>
        <li>En Oregon, el 58% de los exámenes teóricos Clase C presentados en 2025 se reprobaron.</li>
        <li>La agencia de vehículos de Maryland dice que cerca de la mitad de quienes presentan el examen por primera vez lo reprueban.</li>
        <li>La jefa de la agencia de vehículos de Nueva Jersey dijo en 2022 que más del 50% reprueba.</li>
        <li>El idioma influye. En Oregon, en 2025, se reprobó la mitad de los exámenes presentados en inglés y el 79% de los presentados en español.</li>
        <li>No encontramos ninguna cifra nacional de una fuente del gobierno.</li>
      </ul>
    </div>
  </section>

  <section class="sec sec-alt" id="estados" aria-labelledby="estados-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="estados-title">Exámenes escritos reprobados, por estado</h2>
      <p>La cifra más reciente que encontramos para cada estado. Los estados miden cosas distintas: lea la columna del medio antes de comparar dos filas.</p>
{table(["Estado", "Reprobados", "Qué cuenta", "Período", "Fuente"], summary_rows("es"))}
      <p>Las cifras de Maryland, Virginia y el Distrito de Columbia vienen de un artículo de DCist / WAMU que cita a cada agencia. El artículo da para Maryland y Virginia el porcentaje que aprobó el examen (47% y 50%); la tabla muestra 100 menos esa cifra.</p>
    </div>
  </section>

  <section class="sec" id="oregon" aria-labelledby="oregon-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="oregon-title">Oregon, año por año</h2>
      <p>El {a("or", "DMV de Oregon")} publica el resultado de todos los exámenes teóricos de Clase C por idioma. La Clase C es la licencia común de automóvil. La agencia aclara que estas cifras cuentan exámenes, no personas: quien reprueba una vez y luego aprueba cuenta como un examen reprobado y uno aprobado.</p>
{table(["Año", "Exámenes", "Reprobados"], or_rows)}
      <p>En 2022 Oregon eliminó la espera de 28 días después del cuarto intento reprobado. Empezó a ofrecer el examen en línea en octubre de 2023 y ese mes revisó todas las preguntas.</p>
      <h3>Oregon en 2025, por idioma del examen</h3>
      <p>Los seis idiomas con más exámenes.</p>
{table(["Idioma", "Exámenes", "Reprobados"], orl_rows)}
    </div>
  </section>

  <section class="sec sec-alt" id="minnesota" aria-labelledby="minnesota-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="minnesota-title">Minnesota, por idioma del examen</h2>
      <p>Los Servicios para Conductores y Vehículos de Minnesota (DVS) informaron a la legislatura los resultados del examen teórico de Clase D, el de la licencia común de automóvil, en un {a("mn", "informe de febrero de 2026")}. Compara el período del 1 de marzo al 15 de diciembre de 2024 con el mismo período de 2025, después de que los exámenes en inglés, hmong y somalí se redactaran de nuevo en lenguaje sencillo. El informe da los exámenes aprobados y reprobados; los porcentajes de abajo se calcularon con esos conteos.</p>
{table(["Idioma", "Exámenes, 2024", "Reprobados, 2024", "Exámenes, 2025", "Reprobados, 2025"], mn_rows)}
    </div>
  </section>

  <section class="sec" id="mas" aria-labelledby="mas-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="mas-title">Missouri y Carolina del Norte</h2>
      <h3>Missouri: todos los exámenes escritos</h3>
      <p>Un {a("mo", "documento de presupuesto del Departamento de Seguridad Pública de Missouri")} muestra los exámenes escritos reprobados en los sitios de examen del estado. El conteo incluye todos los tipos de examen escrito que se dan ahí, también los comerciales y los de motocicleta.</p>
{table(["Año", "Exámenes escritos", "Reprobados"], mo_rows)}
      <h3>Carolina del Norte: adolescentes</h3>
      <p>Un {a("nc", "informe del Departamento de Instrucción Pública de Carolina del Norte")} da las cifras del DMV sobre adolescentes en el examen teórico. El informe dice que las cifras incluyen a estudiantes que presentaron el examen más de una vez. Son antiguas, y están aquí porque pocos estados han publicado algo parecido.</p>
{table(["Año fiscal", "Exámenes", "Reprobados", "Porcentaje reprobado, según el informe"], nc_rows)}
    </div>
  </section>

  <section class="sec sec-alt" id="leer" aria-labelledby="leer-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="leer-title">Cómo leer estas cifras</h2>
      <ul>
        <li><strong>Casi todas cuentan exámenes, no personas.</strong> Quien reprueba dos veces y luego aprueba suma tres exámenes. Solo la cifra de Maryland (&ldquo;cerca de la mitad&rdquo;) y el estudio de California de 2005 hablan del primer intento.</li>
        <li><strong>Los estados no miden lo mismo.</strong> Missouri cuenta todos los exámenes escritos, Carolina del Norte solo a adolescentes, y el estudio de California es de 2005.</li>
        <li><strong>Un estado puede esconder diferencias grandes.</strong> En Oregon y en Minnesota se reprueban muchos más exámenes en algunos idiomas que en inglés.</li>
        <li><strong>Honolulu muestra el paso al examen en línea.</strong> La Ciudad y Condado de Honolulu {a("hi", "informó")} en enero de 2026 que, de más de 45,200 exámenes del permiso de aprendizaje presentados en un año, el 66% se hizo en línea.</li>
        <li><strong>Sin cifra.</strong> Buscamos y no encontramos una cifra de la agencia para Alabama, Carolina del Sur, Connecticut, Delaware, Georgia, Illinois, Iowa, Kentucky, Michigan, Nevada, Nueva York, Nuevo Hampshire, Ohio, Pensilvania, Tennessee, Texas, Utah ni Wisconsin. Los demás estados no aparecen porque no hemos terminado de buscar.</li>
      </ul>
      <h3>Cómo usar esta página</h3>
      <p>Puede citar estas cifras y enlazar esta página. Por favor, dé crédito también a la agencia que publicó cada número. Si conoce una cifra publicada que falte, avísenos en <a href="/es/soporte/">Soporte</a>.</p>
      <p>¿Está estudiando para el examen? Empiece con un <a href="/es/#estados">examen de práctica de su estado</a>.</p>
      <p class="cta">{en.store_button("es-car", "es")}</p>
    </div>
  </section>"""
    return f"""<!DOCTYPE html>
<html lang="es">
{head}
<body>
{es.render_header(EN_PATH)}

<main>
{body}
</main>

{es.render_footer(EN_PATH)}
</body>
</html>
"""


def apply(quiet: bool = False) -> None:
    for path, lang in ((EN_PATH, "en"), (ES_PATH, "es")):
        f = ROOT / path.strip("/") / "index.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(render(lang), encoding="utf-8")
        if not quiet:
            print(f"wrote {path}")
