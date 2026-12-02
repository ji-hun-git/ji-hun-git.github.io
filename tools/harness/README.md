# Regression checks

Use a full clone so the historical career reference is available. Install the
pinned Python dependencies and Chromium, then run the complete check sequence:

```sh
python -m pip install -r tools/harness/requirements.txt
python -m playwright install chromium
python tools/build_portfolio.py --check
python tools/build_ko_page.py --check
python tools/build_cv.py --check
python -m unittest discover -s tools/harness -p "test_*.py"
python tools/harness/static_checks.py
python tools/harness/run_browser.py
python tools/harness/library_interactions.py
python tools/harness/rebuild_checks.py
python tools/harness/book_motion_checks.py
python tools/harness/jet_copy_checks.py
python tools/harness/lab_checks.py
python -m playwright install firefox webkit
python tools/harness/web_cv_checks.py --browser firefox
python tools/harness/web_cv_checks.py --browser webkit
```

On Linux, install browser system dependencies with
`python -m playwright install --with-deps chromium`. GitHub Actions uses Python
3.11 and checks out full history. For a shallow clone, run `git fetch --unshallow`.

## Current content and routes

`index.html` is the bilingual career source. It contains 45 canonical records:
6 projects, 12 awards/activities, 4 education entries, 21 publications and
2 patents/certifications. The research overview contains the identity diagram;
selected publication and project previews have been removed. The bookshelf contains
39 of those records; education and patents/certifications remain in the CV.

The default English and Korean routes show the research overview diagram in
light mode, unless a reader has chosen another theme. There are no Full CV or
Research overview navigation controls; detailed records use section disclosures.
Methods and Tools always displays all six categories and 43 items per language;
it has no collapse control. The generated web CVs use the same method lists.
All five detailed sections start folded. `?view=cv` hides the overview and
opens all five sections. Without JavaScript, every canonical entry is visible.
Stable `#cv-work-*` and legacy `?work=<slug>` links open the containing section.
The language link preserves the query and fragment. Printing includes the full
career and contact URLs, then restores the reader's previous disclosure state.

The English source has Korean twins. `build_ko_page.py` removes the English twins
for server-rendered Korean; do not edit `ko.html` directly. `build_portfolio.py`
generates the bilingual research diagram. `build_cv.py`
derives the public academic CVs and research engineer resume and validates their
source fingerprints and the absence of public CV PDFs. To intentionally rebuild those outputs:

```sh
python tools/build_portfolio.py
python tools/build_ko_page.py
python tools/build_cv.py
python tools/build_og_card.py
```

## What each check establishes

- `static_checks.py`: local references, image alternatives, CSP hashes, cache
  stamps, translations, career integrity, disabled-feature routing, CSS tokens,
  metadata/visible-content agreement, canonical/hreflang and sitemap consistency.
  Font-face descriptors use literal weights; component declarations use tokens.
- Unit tests: intentionally damaged content and markup must fail the integrity
  checks; diagnostic output must keep private addresses out of reports.
- `run_browser.py`: layouts, typography, spacing, themes, language switching,
  keyboard disclosures, focus, deep links, print state, missing/late JavaScript,
  enlarged text and disabled public routes. The portfolio route matrix covers
  360, 390, 768, 1440 and 1920px, both languages/themes and portfolio/full CV modes;
  removed previews must stay absent and existing career links must still reach
  their complete records.
- `library_interactions.py`: all 39 development-preview book readers, filters,
  search, history, keyboard focus and navigation.
- `rebuild_checks.py`: responsive CV and bookshelf routes and printed text
  completeness for all 45 records in both languages.
- `book_motion_checks.py`: seven viewport sizes, moving WebGL pixels, framing,
  touch, rotation, interruption and reduced-motion/module/WebGL fallbacks.
  It compares the final opaque 3D pages to the HTML reader, including text.
- `jet_copy_checks.py`: factual consistency with the preserved reference commit,
  bilingual records, and KF-21 hover, touch, keyboard, cooldown and fallback paths.
- `lab_checks.py`: local simulation interactions and controls.

- `web_cv_checks.py`: Firefox and WebKit keyboard disclosures and existing CV URLs, both languages
  and themes, mobile/desktop centering, absence of CV navigation controls, PDF links or downloads, and
  complete records with JavaScript disabled.

The broad browser suites target Chromium; the public web CV is also checked in
Firefox and WebKit. Automated results do not establish complete
screen-reader compatibility or WCAG conformance. Inspect real rendered pages,
keyboard navigation, contrast, the social image and browser print output.

## Disabled development previews

Bookshelf and Simulations remain switched off publicly. On localhost,
`?view=library` and `laboratory.html` remain available for regression checks.
Under a non-local hostname, the test suites verify that no bookshelf assets load,
legacy book links land on CV entries, and Simulations redirects to the portfolio.
The simulation page remains `noindex` and absent from the sitemap.

`assets/project-library/work.js` has been reconciled with the current canonical
career facts. Future source changes must also update these public dormant records.
Their presence in an unlinked feature does not make the source private.

## Release and review artifacts

Keep screenshots, diagnostic JSON, PDF render images and evidence outside the
published repository. Browser suites that accept `--screenshots <directory>`
can write deterministic review captures there. Public web CV HTML alone belongs in `cv/`. Do not put PDF output in that directory.
The static guard rejects reintroduced CV PDF files and download links.

For changed assets, bump the referencing `?v=` strings and run
`python tools/harness/static_checks.py --update-stamps`. Commit the baseline.
Imported siblings have their own stamps: update those when the imported file
changes. An inline-script edit, including a stamp bump, needs a new SHA-256 value
in the page's Content-Security-Policy, followed by Korean regeneration.

The CSP does not permit unsafe evaluation. Browser `wait_for_function`
predicates must be functions, not bare expression strings. Do not loosen a
failing check to hide a behavioral defect; establish the cause, fix the source,
then repeat the affected check.

After all checks pass, publish through the existing main-branch Pages workflow,
confirm the Actions results and inspect the actual public English/Korean routes
and web CVs, including HTTP 404 responses at the removed PDF URLs. Record the commit and deployment evidence in the private
review report. Do not publish private evidence or test output.

The CI source job runs first; independent browser suites then run in parallel,
each with its own timeout, so the motion suite cannot consume the simulation suite's budget.
