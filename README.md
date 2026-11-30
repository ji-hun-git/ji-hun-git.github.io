# Jihun Chae

[Research portfolio](https://ji-hun-git.github.io/) | [한국어](https://ji-hun-git.github.io/ko.html) | [Full CV](https://ji-hun-git.github.io/?view=cv)

A bilingual research portfolio for Human-Centered AI and human-AI interaction.
The overview introduces the research questions, four selected publications and
three research and engineering projects. The Full CV opens the complete record.

## Run and edit

Static HTML, CSS and JavaScript, without an application framework. Serve with
`python -m http.server 8000`, then open `http://localhost:8000`.

`index.html` is the canonical bilingual career source. Stable `cv-work-*` IDs
preserve direct links to every project, publication and award/activity.

After editing the source:

```sh
python tools/build_portfolio.py
python tools/build_ko_page.py
python tools/build_cv.py --pdf
python tools/build_og_card.py
```

The portfolio generator selects records by ID and reuses their titles and
summaries. The Korean generator removes English twins for server-rendered Korean
content. The CV generator creates English/Korean full academic CVs and a selected
English research engineer resume from the same source. Final public HTML/PDFs and
their synchronization manifest live in `cv/`; old private application documents
are not build inputs. `AGENTS.md` contains the ongoing editorial requirements.

- `/` and `/ko.html`: research overview with complete records available below.
- `?view=cv`: all five detailed sections open, without the overview previews.
- `#publications`: full year-filterable publication list.
- `#cv-work-<slug>`: an individual record; opens its containing section.
- `?work=<slug>`: legacy link, mapped to the matching record on the public site.
- `cv/jihun-chae-academic-en.pdf` and `cv/jihun-chae-academic-ko.pdf`: full CVs.
- `cv/jihun-chae-research-engineer-en.pdf`: selected research engineer resume.

## Design and accessibility

`assets/site.css` owns the type, color and spacing tokens. `assets/cv.css` uses
one text font stack, Barlow with Pretendard for Korean, six sizes and two weights.
The portfolio and CV retain keyboard disclosure controls, visible focus, reduced
motion, a real language link, local theme preference and a complete print view.
All detailed sections ship open for readers without JavaScript. On mobile, the
sidebar focus list is omitted from presentation because the overview explains
these directions in context. No career record is removed.

The text-only social card contains no portrait. Its generator reads the role
from the source; inspect the resulting image for both English and Korean glyphs.

## Disabled features

Bookshelf and Simulations remain disabled on the public site. Their source files
are still public and must meet the same factual and privacy standards.
`BOOKSHELF_ENABLED` in `index.html` controls the bookshelf. A localhost-only
`?view=library` preview is available for development and regression tests.
Simulations (`laboratory.html`, `lab/`) redirects public visitors to the portfolio,
retains `noindex`, and is not linked or listed in the sitemap.

The KF-21 flyby loads lazily on intentional pointer movement over its record.
Reduced-motion users do not load or see it. No decorative keyboard stop is added.

## Verify and publish

See `tools/harness/README.md` for the complete test commands. Generated files are
checked in CI. Review the English/Korean mobile and desktop views, both themes,
keyboard navigation, old links, print output and every final PDF page.

```sh
python tools/build_portfolio.py --check
python tools/build_ko_page.py --check
python tools/build_cv.py --check
python -m unittest discover -s tools/harness -p "test_*.py"
python tools/harness/static_checks.py
```

Changed site assets require a new `?v=` cache version and an updated stamp
baseline (`static_checks.py --update-stamps`). Editing the inline boot script also
requires its new SHA-256 hash in the Content-Security-Policy, then regenerating
`ko.html`. The policy restricts scripts to this site and fonts/styles to this site
and jsDelivr; it does not permit unsafe evaluation.

GitHub Pages publishes the repository root from `main`, with HTTPS enabled.
Run all checks before committing, fast-forward `main`, push, then confirm both
Site checks and Pages deployment and inspect the live URLs. Use a GitHub noreply
commit identity. Do not rewrite history or change repository visibility.

Keep screenshots, private evidence, audit notes, backups and drafts outside this
repository. Only explicitly public final CV files belong in `cv/`.

## Search and licensing

The two public language pages have canonical/hreflang links, Person/ProfilePage
structured data, a sitemap and a shared social image. CV print editions use
`noindex` and canonical links to the relevant portfolio language. Keep the visible
role, structured data, descriptions, footer date and sitemap dates consistent.
An existing Google verification tag is retained; account verification and index
status require separate Search Console access.

CC0 1.0 Universal. See `LICENSE` and `assets/NOTICE.md` for asset and trademark
exceptions. This update does not change the repository license or third-party rights.
