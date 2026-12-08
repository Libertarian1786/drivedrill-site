"""More practice tests per state (2026-12-08, owner: "You goal is to get us to number one seo this goal is
entirely on you"; research: reports/drivedrill_marketing/SEO_RESEARCH_2026-12-08.md - every site ranking
above us has 4 to ~40 test pages per state, we had one).

For every state, in English and Spanish:
  /practice/<slug>/test-2/ .. test-4/     /es/<slug>/examen-2/ .. examen-4/      25 questions each
  /practice/<slug>/full-exam/             /es/<slug>/examen-completo/            the state's real test length
The full exam exists only where the test length and pass score are confirmed: the pack's examFormatVerified,
or a data/state_facts file (official source, separately verified) that states the pack's own two numbers.

No question repeats inside a state: test 1 is the state page's own quiz (build_state_pages.pick_quiz_questions,
untouched), and the others are drawn from what is left, seeded by the state code so every run gives the same
pages. Questions with a picture are left out, as on the state pages (no artwork on the site).

Also puts a "More practice tests" block on every state page (between TESTS:BEGIN/END markers) and the new
pages into sitemap.xml. build_state_pages.py calls apply() after it rewrites the state pages; it can also be
run alone:  python tools/extra_tests.py
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

import build_state_pages as en  # noqa: E402
import build_es_pages as es  # noqa: E402
import guides  # noqa: E402

SITE_ROOT = en.SITE_ROOT
SITE = en.SITE_URL
esc = en.esc

EXTRA_TESTS = (2, 3, 4)
PER_TEST = en.NUM_QUIZ_QUESTIONS          # 25
SPECIFIC_PER_TEST = en.NUM_STATE_SPECIFIC  # 10 of the 25 are the state's own rules
FULL_SPECIFIC_SHARE = 0.4                  # same mix in the full exam

BEGIN = "<!-- TESTS:BEGIN (tools/extra_tests.py) -->"
END = "<!-- TESTS:END -->"
OURS = re.compile(r"<loc>https://drivedrill\.app(/practice/[a-z-]+/(?:test-\d+|full-exam)/|/es/[a-z-]+/(?:examen-\d+|examen-completo)/)</loc>")


# ------------------------------------------------------------------------------ which questions

def format_confirmed(state: dict) -> bool:
    """The test length and pass score may be printed: the pack says so, or a verified state-fact file
    states the same two numbers."""
    if state.get("examFormatVerified"):
        return True
    f = SITE_ROOT / "data" / "state_facts" / f"{state['_slug']}.json"
    if not f.is_file():
        return False
    fact = json.loads(f.read_text(encoding="utf-8")).get("fact_en", "")
    nums = set(re.findall(r"(?<!\d)\d+(?!\d)", fact))
    return {str(state["examQuestionCount"]), str(state["passScore"])} <= nums


def pick(state: dict) -> dict[str, list[dict]]:
    """{"test-2": [...], "test-3": [...], "test-4": [...], "full-exam": [...]} (full-exam only when the
    format is confirmed). Nothing here is on the state page's own quiz, and nothing repeats."""
    code = state["stateCode"].lower()
    first = {q["id"] for q in en.pick_quiz_questions(state)}
    pool = [q for q in state["questions"]
            if "figure" not in q and "exam-format" not in q["id"] and q["id"] not in first]
    rng = random.Random("drivedrill-extra-tests-" + code)
    specific = sorted((q for q in pool if q["id"].startswith(code + "-")), key=lambda q: q["id"])
    general = sorted((q for q in pool if not q["id"].startswith(code + "-")), key=lambda q: q["id"])
    rng.shuffle(specific)
    rng.shuffle(general)

    def take(total: int, want_specific: int) -> list[dict]:
        s = min(want_specific, len(specific))
        g = total - s
        if g > len(general):
            raise SystemExit(f"{state['stateCode']}: not enough questions left for another test")
        chosen = [specific.pop() for _ in range(s)] + [general.pop() for _ in range(g)]
        rng.shuffle(chosen)
        return chosen

    out = {f"test-{n}": take(PER_TEST, SPECIFIC_PER_TEST) for n in EXTRA_TESTS}
    if format_confirmed(state):
        total = int(state["examQuestionCount"])
        out["full-exam"] = take(total, round(total * FULL_SPECIFIC_SHARE))
    return out


# ------------------------------------------------------------------------------ words

ES_KEY = {"test-2": "examen-2", "test-3": "examen-3", "test-4": "examen-4", "full-exam": "examen-completo"}


def en_path(slug: str, key: str) -> str:
    return f"/practice/{slug}/{key}/"


def es_path(slug: str, key: str) -> str:
    return f"/es/{slug}/{ES_KEY[key]}/"


def number(key: str) -> int:
    return int(key.split("-")[1])


def words_en(state: dict, key: str, count: int) -> dict:
    name, short, agency = state["stateName"], en.short_name(state), state["agency"]
    if key == "full-exam":
        q, p = state["examQuestionCount"], state["passScore"]
        parts = bool(state.get("sections"))  # scored in parts (GA, NY, VA): one pass number would mislead
        notes = (state.get("notes") or "").strip()
        intro = (esc(notes) if parts else en.format_intro(state) if notes and state.get("examFormatVerified") else
                 f"{esc(en.subj(state))}'s permit knowledge test is {q} questions, and you need {p} correct to pass.")
        passing = "" if parts else f", pass with {p}"
        verdict = "''" if parts else f"(c >= {p} ? 'That is a pass: you needed {p}.' : 'You need {p} to pass. Try it again.')"
        return dict(
            title=en.fit([f"{name} Full Permit Practice Exam: {q} Questions | DriveDrill",
                          f"{name} Full Permit Practice Exam | DriveDrill",
                          f"{short} Full Permit Practice Exam | DriveDrill",
                          f"{short} Full Permit Practice Exam"], en.TITLE_MAX, "title"),
            desc=en.fit([                         f"Full-length {name} permit practice exam: {q} questions{passing}. Every answer explained.",
                         f"Full-length {short} permit practice exam: {q} questions{passing}. Every answer explained."],
                        en.DESCRIPTION_MAX, "description"),
            h1=f"{esc(short)} full permit practice exam",
            crumb=f"{name} full practice exam",
            chip=f"Full exam: {q} questions",
            facts=(f"{q} questions", "scored in parts" if parts else f"pass with {p}"),
            sub=(f"{intro} " + ("This practice exam has the same number of questions, but it is not split into parts "
                                "and has no road-sign pictures. " if parts else "This practice exam is the same length. ")
                 + f"Pick an answer to see if you got it right, "
                 f"and why. None of these questions is in practice tests 1 to 4."),
            quiz_words=f"""  var T = {{
    progress: function (a, c, t) {{
      return a + ' of ' + t + ' answered' + (a > 0 ? ' \\u00b7 ' + c + ' correct so far' : '');
    }},
    done: function (c, t) {{
      return 'You got ' + c + ' of ' + t + ' correct. ' + {verdict};
    }},
    right: 'Correct.',
    wrong: 'Not quite.'
  }};""")
    n = number(key)
    return dict(
        title=en.fit([f"{name} Permit Practice Test {n}: {count} Questions | DriveDrill",
                      f"{name} Permit Practice Test {n} | DriveDrill",
                      f"{short} Permit Practice Test {n} | DriveDrill",
                      f"{short} Permit Practice Test {n}"], en.TITLE_MAX, "title"),
        desc=en.fit([f"{name} permit practice test {n} for 2026: {count} more questions, every answer explained. None repeats from the other tests. No sign-up.",
                     f"{short} permit practice test {n} for 2026: {count} more questions, every answer explained. No sign-up."],
                    en.DESCRIPTION_MAX, "description"),
        h1=f"{esc(short)} permit practice test {n}",
        crumb=f"{name} practice test {n}",
        chip=f"Practice test {n}",
        facts=(f"{count} questions", "every answer explained"),
        sub=(f"{count} more questions from DriveDrill's {len(state['questions'])}-question {esc(name)} bank. "
             f"Pick an answer to see if you got it right, and why. None of them is in the other {esc(name)} tests."),
        quiz_words=en.QUIZ_WORDS_EN)


def words_es(state: dict, n_: "es.Names", key: str, count: int) -> dict:
    de = n_.de
    if key == "full-exam":
        q, p = state["examQuestionCount"], state["passScore"]
        parts = bool(state.get("sections"))
        notes = (state.get("notes") or "").strip()
        intro = (esc(es.spanish_note(state)) if parts else es.format_intro(state, n_) if notes and state.get("examFormatVerified") else
                 esc(f"El examen de conocimientos {de} tiene {q} preguntas y hay que contestar bien {p} para aprobar."))
        passing = "" if parts else f", apruebas con {p}"
        verdict = "''" if parts else f"(c >= {p} ? 'Aprobaste: necesitabas {p}.' : 'Necesitas {p} para aprobar. Inténtalo otra vez.')"
        return dict(
            title=en.fit([f"Examen completo de práctica {de}: {q} preguntas | DriveDrill",
                          f"Examen completo de práctica {de} | DriveDrill",
                          f"Examen completo de práctica {de}",
                          f"Examen completo {de}"], en.TITLE_MAX, "Spanish title"),
            desc=en.fit([f"Examen completo de práctica del permiso {de}, en español: {q} preguntas{passing}. Cada respuesta explicada.",
                         f"Examen completo de práctica del permiso {de}: {q} preguntas{passing}. Cada respuesta explicada.",
                         f"Examen completo de práctica {de}: {q} preguntas{passing}."],
                        en.DESCRIPTION_MAX, "Spanish description"),
            h1=f"Examen completo de práctica {esc(de)}",
            crumb=f"Examen completo de práctica {de}",
            chip=f"Examen completo: {q} preguntas",
            facts=(f"{q} preguntas", "se califica por partes" if parts else f"apruebas con {p}"),
            sub=(f"{intro} " + ("Este examen de práctica tiene el mismo número de preguntas, pero no está dividido en "
                                "partes y no tiene imágenes de señales. " if parts else "Este examen de práctica tiene la misma extensión. ")
                 + f"Elige una respuesta para ver si "
                 f"acertaste, con una explicación. Ninguna de estas preguntas está en los exámenes de práctica 1 a 4."),
            quiz_words=f"""  var T = {{
    progress: function (a, c, t) {{
      return a + ' de ' + t + ' respondidas' + (a > 0 ? ' \\u00b7 ' + c + (c === 1 ? ' correcta' : ' correctas') + ' hasta ahora' : '');
    }},
    done: function (c, t) {{
      return 'Acertaste ' + c + ' de ' + t + '. ' + {verdict};
    }},
    right: 'Correcto.',
    wrong: 'Esta vez no.'
  }};""")
    n = number(key)
    return dict(
        title=en.fit([f"Examen de práctica {n} del permiso {de} | DriveDrill",
                      f"Examen de práctica {n} {de} | DriveDrill",
                      f"Examen de práctica {n} {de}"], en.TITLE_MAX, "Spanish title"),
        desc=en.fit([f"Examen de práctica {n} del permiso {de}, en español: {count} preguntas más, con cada respuesta explicada. Ninguna se repite. Sin registrarte.",
                     f"Examen de práctica {n} del permiso {de}: {count} preguntas más, con cada respuesta explicada.",
                     f"Examen de práctica {n} {de}: {count} preguntas más, cada respuesta explicada."],
                    en.DESCRIPTION_MAX, "Spanish description"),
        h1=f"Examen de práctica {n} del permiso {esc(de)}",
        crumb=f"Examen de práctica {n} {de}",
        chip=f"Examen de práctica {n}",
        facts=(f"{count} preguntas", "cada respuesta explicada"),
        sub=(f"{count} preguntas más del banco de {len(state['questions'])} preguntas {esc(de)} en DriveDrill. "
             f"Elige una respuesta para ver si acertaste, con una explicación. Ninguna está en los otros exámenes "
             f"de práctica {esc(de)}."),
        quiz_words=es.QUIZ_WORDS_ES)


# ------------------------------------------------------------------------------ pages

def chips_en(state: dict, keys: list[str], current: str | None) -> str:
    slug, name = state["_slug"], state["stateName"]
    links = [] if current is None else [(f"/practice/{slug}/", f"{name} practice test 1")]
    for k in keys:
        if k == current:
            continue
        label = (f"{name} full exam: {state['examQuestionCount']} questions" if k == "full-exam"
                 else f"{name} practice test {number(k)}")
        links.append((en_path(slug, k), label))
    return en.chip_list(links)


def chips_es(state: dict, n_: "es.Names", keys: list[str], current: str | None) -> str:
    slug = state["_slug"]
    links = [] if current is None else [(f"/es/{slug}/", f"Examen de práctica 1 {n_.de}")]
    for k in keys:
        if k == current:
            continue
        label = (f"Examen completo {n_.de}: {state['examQuestionCount']} preguntas" if k == "full-exam"
                 else f"Examen de práctica {number(k)} {n_.de}")
        links.append((es_path(slug, k), label))
    return en.chip_list(links)


def hero(crumbs: str, pill: str, h1: str, facts: tuple[str, str], sub: str) -> str:
    return f"""  <section class="hero hero-doc hero-test" aria-labelledby="hero-title">
    <div class="wrap hero-grid">
      <div class="hero-copy">
        {crumbs}
        <span class="pill">{pill}</span>
        <h1 id="hero-title" class="h1-long">{h1}</h1>
        {en.facts_line(*facts)}
        <p class="sub">{sub}</p>
      </div>
    </div>
  </section>"""


def render_en(state: dict, key: str, questions: list[dict], keys: list[str]) -> str:
    name, slug, agency = state["stateName"], state["_slug"], state["agency"]
    w = words_en(state, key, len(questions))
    path, twin = en_path(slug, key), es_path(slug, key)
    head = en.render_head(w["title"], w["desc"], SITE + path, en.alternates(path, twin),
                          extra=en.breadcrumb_jsonld([("DriveDrill", "/"), ("Permit practice tests", "/practice/"),
                                                      (f"{name} permit practice test", f"/practice/{slug}/"),
                                                      (w["crumb"], path)]))
    blocks = "\n".join(en.render_question_block(q, i + 1) for i, q in enumerate(questions))
    n = len(state["questions"])
    top = hero(f'<p class="crumbs"><a href="/practice/{slug}/">&larr; {esc(name)} permit practice test</a>'
               f'<a href="{twin}" hreflang="es" lang="es">En español</a></p>', en.PILL_EN, w["h1"], w["facts"], w["sub"])
    return f"""<!DOCTYPE html>
<html lang="en">
{head}
<body>
{en.render_header(twin)}

<main>
{top}

  <section class="sec sec-test" id="sample" aria-labelledby="hero-title">
    <div class="wrap quiz-wrap">
      <p class="score-readout" id="score" aria-live="polite">0 of {len(questions)} answered</p>

      <div class="quiz" id="quiz">
{blocks}
      </div>

      <div class="endcard">
        <h2>Practice all {n} {esc(name)} questions in the app.</h2>
        <p class="cta">{en.store_button("car")}</p>
        <p class="trial-note">{en.CHECK_SVG}{en.trial_html(en.TRIAL_EN)}</p>
      </div>
    </div>
  </section>

  <section class="sec sec-alt" id="more" aria-labelledby="more-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="more-title">More {esc(name)} permit practice tests</h2>
{chips_en(state, keys, key)}
      <div class="after-quiz">
        <p>
          Official source: <a href="{esc(state['handbookURL'])}">{esc(en.agency_name(state))} driver handbook</a>
          &mdash; always the authoritative reference for current rules.
        </p>
        <p class="disclaimer">
          These practice questions are written in the style of {esc(en.poss(state))} knowledge test and
          are not official test questions. DriveDrill is an independent study app and is not
          affiliated with, endorsed by, or connected to {'' if agency in ('PennDOT', 'WYDOT') else 'the '}{esc(en.agency_name(state))} or any other
          state agency.
        </p>
      </div>
    </div>
  </section>
</main>

{en.render_footer(twin)}
{en.quiz_script(w["quiz_words"])}
</body>
</html>
"""


def render_es(state: dict, pack: dict, key: str, questions: list[dict], keys: list[str]) -> str:
    code, slug, agency = state["stateCode"], state["_slug"], state["agency"]
    n_ = es.names_for(code, pack)
    w = words_es(state, n_, key, len(questions))
    path, twin = es_path(slug, key), en_path(slug, key)
    head = en.render_head(w["title"], w["desc"], SITE + path, en.alternates(twin, path),
                          extra=en.breadcrumb_jsonld([("DriveDrill en español", "/es/"),
                                                      (f"Examen de práctica del permiso {n_.de}", f"/es/{slug}/"),
                                                      (w["crumb"], path)]))
    blocks = "\n".join(en.render_question_block(q, i + 1, qprefix="P") for i, q in enumerate(questions))
    count = len(state["questions"])
    top = hero(f'<p class="crumbs"><a href="/es/{slug}/">&larr; Examen de práctica del permiso {esc(n_.de)}</a>'
               f'<a href="{twin}" hreflang="en" lang="en">In English</a></p>', es.PILL_ES, w["h1"], w["facts"], w["sub"])
    return f"""<!DOCTYPE html>
<html lang="es">
{head}
<body>
{es.render_header(twin)}

<main>
{top}

  <section class="sec sec-test" id="muestra" aria-labelledby="hero-title">
    <div class="wrap quiz-wrap">
      <p class="score-readout" id="score" aria-live="polite">0 de {len(questions)} respondidas</p>

      <div class="quiz" id="quiz">
{blocks}
      </div>

      <div class="endcard">
        <p>Practica las {count} preguntas {esc(n_.de)} y toma simulacros de examen completos en la app, en español.</p>
        <p class="cta">{en.store_button("es-car", "es")}</p>
        <p class="cta-note">Si tu iPhone está en español, DriveDrill se abre en español. Si no, en la app toca Ajustes › Idioma: se abre DriveDrill en la app Configuración, donde puedes elegir Español.</p>
      </div>
    </div>
  </section>

  <section class="sec sec-alt" id="mas" aria-labelledby="more-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="more-title">Más exámenes de práctica {esc(n_.de)}</h2>
{chips_es(state, n_, keys, key)}
      <div class="after-quiz">
        <p>
          Fuente oficial: <a href="{esc(state['handbookURL'])}">manual del conductor {esc(n_.de)} ({esc(agency)})</a>
          &mdash; siempre la referencia autorizada para las reglas vigentes.
        </p>
        <p class="disclaimer">
          DriveDrill es una app de estudio independiente. No está afiliada a, respaldada por, ni
          conectada con ningún organismo estatal de vehículos motorizados. Estas preguntas de práctica
          están escritas al estilo del examen de conocimientos {esc(n_.de)} y no son preguntas
          oficiales del examen.
        </p>
      </div>
    </div>
  </section>
</main>

{es.render_footer(twin)}
{en.quiz_script(w["quiz_words"])}
</body>
</html>
"""


# ------------------------------------------------------------------------------ the block on state pages

def block_en(state: dict, keys: list[str]) -> str:
    name = esc(state["stateName"])
    extra = len([k for k in keys if k != "full-exam"])
    full = (f" and a full-length exam of {state['examQuestionCount']}" if "full-exam" in keys else "")
    return f"""{BEGIN}
  <section class="sec sec-tight" id="more-tests" aria-labelledby="more-tests-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="more-tests-title">More {name} permit practice tests</h2>
      <p>The test above is practice test 1. There are {extra} more with {PER_TEST} new questions each{full}. No question repeats.</p>
{chips_en(state, keys, None)}
    </div>
  </section>
{END}"""


def block_es(state: dict, n_: "es.Names", keys: list[str]) -> str:
    extra = len([k for k in keys if k != "full-exam"])
    full = (f" y un examen completo de {state['examQuestionCount']}" if "full-exam" in keys else "")
    return f"""{BEGIN}
  <section class="sec sec-tight" id="mas-examenes" aria-labelledby="more-tests-title">
    <div class="wrap prose">
      <h2 class="sec-title" id="more-tests-title">Más exámenes de práctica {esc(n_.de)}</h2>
      <p>El examen de arriba es el examen de práctica 1. Hay {extra} más con {PER_TEST} preguntas nuevas cada uno{full}. Ninguna pregunta se repite.</p>
{chips_es(state, n_, keys, None)}
    </div>
  </section>
{END}"""


def put_block(file: Path, new_block: str, before: str) -> None:
    text = file.read_text(encoding="utf-8")
    stripped = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n\n?", "", text, flags=re.S)
    if before not in stripped:
        raise SystemExit(f"{file}: cannot find where the tests block goes ({before!r})")
    out = stripped.replace(before, new_block + "\n\n" + before, 1)
    if out != text:
        file.write_text(out, encoding="utf-8")


# ------------------------------------------------------------------------------ sitemap

def add_to_sitemap(paths: list[tuple[str, str]]) -> None:
    sm = SITE_ROOT / "sitemap.xml"
    text = sm.read_text(encoding="utf-8")
    blocks = [b for b in re.findall(r"  <url>\n.*?  </url>", text, re.S) if not OURS.search(b)]
    for a, b in paths:
        alts = "".join(f'    <xhtml:link rel="alternate" hreflang="{k}" href="{esc(v)}"/>\n'
                       for k, v in en.alternates(a, b).items())
        for p in (a, b):
            blocks.append(f"  <url>\n    <loc>{esc(SITE + p)}</loc>\n    <lastmod>X</lastmod>\n"
                          f"    <priority>0.6</priority>\n{alts}  </url>")
    head = text[: text.index("  <url>")]
    sm.write_text(head + "\n".join(blocks) + "\n</urlset>\n", encoding="utf-8")
    guides.rewrite_sitemap(guides.load_guides())  # sets every entry's lastmod by the site's one rule


# ------------------------------------------------------------------------------ apply

def apply(all_states: list[dict] | None = None, es_packs: dict[str, dict] | None = None, quiet: bool = False) -> int:
    if all_states is None:
        content = en.extract_content(en.APP_REF)
        all_states = en.load_states(content)
        es_packs = en.load_spanish_packs(content, all_states)
    written, pairs, fulls = 0, [], 0
    for state in all_states:
        slug, pack = state["_slug"], es_packs[state["stateCode"]]
        by_id = {q["id"]: q for q in pack["questions"]}
        tests = pick(state)
        keys = list(tests)
        fulls += "full-exam" in tests
        for key, questions in tests.items():
            for file, page in ((SITE_ROOT / en_path(slug, key).lstrip("/") / "index.html",
                                render_en(state, key, questions, keys)),
                               (SITE_ROOT / es_path(slug, key).lstrip("/") / "index.html",
                                render_es(state, pack, key, [by_id[q["id"]] for q in questions], keys))):
                file.parent.mkdir(parents=True, exist_ok=True)
                if not file.is_file() or file.read_text(encoding="utf-8") != page:
                    file.write_text(page, encoding="utf-8")
                    written += 1
            pairs.append((en_path(slug, key), es_path(slug, key)))
        put_block(SITE_ROOT / "practice" / slug / "index.html", block_en(state, keys),
                  '  <section class="sec sec-alt" id="about"')
        put_block(SITE_ROOT / "es" / slug / "index.html", block_es(state, es.names_for(state["stateCode"], pack), keys),
                  '  <section class="sec sec-alt" id="sobre"')
    add_to_sitemap(pairs)
    if not quiet:
        print(f"extra_tests.py: {len(pairs)} test pages per language ({fulls} states with a full exam), "
              f"{written} file(s) written")
    return len(pairs)


if __name__ == "__main__":
    apply()
    import check_site
    sys.exit(check_site.main([]))
