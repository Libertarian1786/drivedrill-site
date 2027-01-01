# drivedrill.app

Public marketing and legal pages for **DriveDrill** (DMV permit practice test, iOS).

Served by GitHub Pages at <https://drivedrill.app>. This repo is the source of truth for the site. The app repo's `site/` folder (privacy and
terms copies) must be kept in step with privacy.html and terms.html here, so the app and the
site never disagree about the terms they both reference.

- `/` landing
- `/privacy.html` — linked from the app and from App Store Connect
- `/terms.html` — linked from the paywall
- `/support.html` — the support URL on the app record
- `/cdl/`, `/motorcycle/` — CDL and motorcycle prep (hand-written)
- `/es/`, `/es/cdl/`, `/es/motocicleta/` — the Spanish twins (hand-written; the state list on
  `/es/` is generated)
- `/guarantee/`, `/es/garantia/` — the Pass Guarantee and its Spanish twin (hand-written). The
  same terms are a section of terms.html; support.html says what to send for a claim; each
  selling page carries one line about it under its first App Store button
- `/practice/<state>/` and `/es/<state>/` — 51 English and 51 Spanish sample-quiz pages
  (generated)

No analytics, no trackers, no external requests. That is deliberate: the privacy policy
says the app collects nothing, and this site has to be able to say the same.

## Generated pages

    python tools/build_state_pages.py

reads the question packs from the app repo at the commit in `APP_REF` (the version live on
the App Store; bump it when a version with new questions ships), rewrites `practice/`,
`es/<state>/` (25 sample questions, a guide to the state's test, a FAQ, links to nearby states,
FAQPage + BreadcrumbList JSON-LD; every number from the pack, and only where its format is
verified), the state list on `es/index.html`, the app's MobileApplication JSON-LD between the
`app-jsonld` markers of the home, CDL and motorcycle pages (EN + ES), and `sitemap.xml` (each
page's lastmod is the day its file last changed in git, or today if it has uncommitted changes;
noindex pages are left out), then runs
`tools/check_site.py`, which fails on any parse error, broken internal link, missing title,
description or canonical, hreflang pair without its return link, stray App Store link, price,
currency word or trial length in the copy, pass-rate claim, page that cannot be reached from
the home page, selling page without its Pass Guarantee line, sitemap gap or wrong lastmod, or JSON-LD that does not parse, an FAQ that differs from the
visible one, or app markup with a price or rating. Run the checker on
its own after editing any page.

## App Store links: one place

Every App Store button is `<a class="button store-link" data-store="SLOT" href="...">`, and
every slot's address lives in `tools/store_links.py`. To point a set of buttons at a custom
product page, change that slot's ONE line there, run `python tools/store_links.py` (it
rewrites every page), check, commit, push.

## Store art and video (2026-10-17)

`img/store/` holds the approved 1.8.7 store screenshots (EN + ES, webp + jpg, 540 px wide) and
`video/` the web versions (480 px, no audio, under 1 MB each, posters beside them) of the store
videos. Source: `reports/drivedrill_marketing/store_shots_v2/final`. The hero of the home pages
autoplays the muted knowledge-test loop; the other videos load on scroll.

2026-11-19: the pictures on every page are the CURRENT store design (the light-blue 1.8.19 / 2.0 sets: main page EN + ES, CDL and motorcycle custom product pages), in `img/store/2-0/` (540x1173, jpg q86 + webp q82, LANCZOS from the 1320x2868 App Store files). The old 1.8.17 set (`img/store/1817/`) was removed. `og.png` (1200x630) is rebuilt in the same design. Script: claude-workspace/scripts/dd_site_current_design_pictures.py.

2026-11-20 (branch site-2-0-marketing, for the DriveDrill 2.0 release): the site carries the 2.0 store pictures and counts (6,250+ practice questions, trial pill on picture 1, moto man rider + trike), and CDL is gone from DriveDrill: `/cdl/` and `/es/cdl/` are noindex redirect stubs to the home pages (linked from nowhere; the full CDL pages are on branch `cdl-pages-archive` and in git history; `img/store/2-0/cdl-en-*` and `img/store/08-cdl-*` are kept for the CDL app). The legal pages (terms, guarantee terms, privacy, support) still name CDL purchases already made. Scripts: claude-workspace/scripts/dd20_site_m20_*.py.

2026-12-08 (owner: "Fix the website to be accurate to the product we currently offer"): the app is paid again (hard price screen, 3-day trial, no ads) and its price screen links to the Pass Guarantee, so `/guarantee/` and `/es/garantia/` are real pages again (the two CDL Prep guarantee addresses stay redirect stubs). Privacy pages: no ads, Meta ad measurement since 2.2. Weekly plans carry NO dollar amount anywhere on the site (the price is in tests and differs between car, motorcycle and the parent web link); Full Access $44.99 stays. Home step 1 is the app's setup (vehicle, state, test date), not the old 6-question check. The full builder (`tools/build_state_pages.py`) was NOT run: it stops on a missing sample-count line in `es/index.html` and strips the guide blocks; state pages got the guarantee note back by reverting commit 5480204.

2027-01-01 (owner: "update the DriveDrill website to show our current pricing ($29.99 weekly and $99.99 one-time) and current rating and review numbers"): the car weekly price is printed again (home FAQ, parents, support, terms; English and Spanish), replacing the 2026-12-08 no-amount rule for car; motorcycle weekly still has no amount. Rating 4.9 from 28 ratings, US App Store, read 2027-01-01 7:46 AM Central; the 5.0 drawn in `og.png` and `img/store/2-0/{en,es,moto-en}-01` is now 4.9.
