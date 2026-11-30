#!/usr/bin/env python3
"""Build printable CV editions from the bilingual records in index.html.

    python tools/build_cv.py             # write the three editable HTML files
    python tools/build_cv.py --check     # fail if an HTML edition is stale
    python tools/build_cv.py --pdf       # also print PDF editions with Chromium

HTML generation uses only the standard library and the site's existing parser.
PDF output uses the Playwright dependency already pinned by the browser harness.
The full editions retain every record from the five CV sections. The resume
selects records by stable source ID and links to the full record. Neither local
application documents nor private evidence are build inputs.
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import html
import http.server
import json
import re
import sys
import threading
from pathlib import Path
from urllib.parse import urljoin

from build_ko_page import _Elements, attr_escape, clean, get_attr

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "cv"
ORIGIN = "https://ji-hun-git.github.io/"
SECTIONS = ("education", "projects", "publications", "awards", "patents")
EDITIONS = ("academic-en", "academic-ko", "research-engineer-en")
RESUME_PROJECTS = (
    "cv-work-inclusive-game-ai", "cv-work-data-quality-engine",
    "cv-work-adaptive-xr",
)
RESUME_PUBLICATIONS = (
    "cv-work-gaia-design-principles", "cv-work-press-start-to-continue",
)
RESUME_AWARDS = (
    "cv-work-pre-skala-ai-hackathon-2026", "cv-work-krafton-fde-challenge",
    "cv-work-edu40-ta-excellence",
)
LABELS = {
    "en": {
        "academic": "Academic curriculum vitae",
        "research-engineer": "Research engineer resume",
        "education": "Education", "projects": "Research and engineering experience",
        "publications": "Publications and presentations", "awards": "Honors, awards and activities",
        "patents": "Patent and certification", "methods": "Research methods and technical expertise",
        "download": "Download PDF", "website": "Research website", "full": "Full academic CV",
        "selected": "Selected", "scope": "Selected research and engineering experience. The full academic CV includes all publications, projects, honors, and qualifications.",
        "profile": "Human-Centered AI Researcher",
    },
    "ko": {
        "academic": "학술 이력서", "research-engineer": "연구 엔지니어 이력서",
        "education": "학력", "projects": "연구 및 개발 경력", "publications": "논문 및 학술 발표",
        "awards": "수상과 대외 활동", "patents": "특허 및 자격증", "methods": "연구 방법 및 기술 역량",
        "download": "PDF 다운로드", "website": "연구 웹사이트", "full": "전체 학술 이력서",
        "selected": "주요", "scope": "주요 연구 및 개발 경력을 선별한 이력서입니다. 전체 논문, 프로젝트, 수상 및 자격은 학술 이력서에서 확인할 수 있습니다.",
        "profile": "인간 중심 AI 연구자",
    },
}


class Elements(_Elements):
    """The existing lossless parser with a small selector interface."""

    def _open(self, tag, attrs, void):
        super()._open(tag, attrs, void)
        self.elements[-1]["attrs"] = dict(attrs)

    def find(self, *, tag=None, cls=None, id=None, within=None):
        for node in self.elements:
            attrs = node["attrs"]
            if within and not (within["start"] < node["start"] < within["end"]):
                continue
            if tag and node["tag"] != tag:
                continue
            if cls and cls not in attrs.get("class", "").split():
                continue
            if id and attrs.get("id") != id:
                continue
            yield node

    def first(self, **kwargs):
        return next(self.find(**kwargs), None)

    def raw(self, node):
        return self.text[node["start"]:node["end"]] if node else ""

    def inner(self, node):
        fragment = self.raw(node)
        return re.sub(r"</[^>]+>\s*$", "", fragment[fragment.find(">") + 1:]) if fragment else ""


def remove_nodes(text, nodes):
    """Remove disjoint ranges, with descendants covered by their parent."""
    ranges = []
    for node in sorted(nodes, key=lambda n: (n["start"], -n["end"])):
        if ranges and node["start"] < ranges[-1][1]:
            continue
        ranges.append((node["start"], node["end"]))
    for start, end in reversed(ranges):
        text = text[:start] + text[end:]
    return text


def language_source(source, lang):
    parsed = Elements(source)
    other = "ko" if lang == "en" else "en"
    return remove_nodes(source, [n for n in parsed.elements if n["lang"] == other and n["tag"] != "html"])


def sanitise(fragment):
    """Preserve citation markup and links without source UI or event handlers."""
    fragment = re.sub(r"<!--.*?-->", "", fragment, flags=re.S)
    fragment = re.sub(r"<\s*(?:img|svg)\b[^>]*(?:/>|>.*?</svg>)", "", fragment, flags=re.S)

    def tag(match):
        raw = match.group(0)
        if raw.startswith("</"):
            return re.sub(r"\s+>", ">", raw)
        name = re.match(r"<([\w-]+)", raw).group(1)
        attrs = []
        for key in ("class", "lang", "href"):
            value = get_attr(raw, key)
            if value is not None:
                if key == "href":
                    value = urljoin(ORIGIN, value)
                attrs.append(f' {key}="{attr_escape(value)}"')
        return "<" + name + "".join(attrs) + (" />" if raw.endswith("/>") else ">")

    fragment = re.sub(r"<[^>]+>", tag, fragment)
    return re.sub(r"\s+", " ", fragment).strip()


def record(parsed, node, section, *, compact=False):
    """Keep authored prose, authors, dates and status, excluding decorative logos."""
    record_id = node["attrs"].get("id", "")
    body = []
    title = parsed.first(cls="item-title", within=node)
    meta = parsed.first(cls="item-meta", within=node)
    if title:
        body.append("<h3>" + sanitise(parsed.inner(title)) + "</h3>")
    if meta:
        body.append('<p class="entry-meta">' + sanitise(parsed.inner(meta)) + "</p>")
    for paragraph in parsed.find(cls="item-desc", within=node):
        body.append('<p class="entry-description">' + sanitise(parsed.inner(paragraph)) + "</p>")
    # The citation already identifies the contribution. The website's explanatory
    # publication summaries are intentionally not repeated in a citation list.
    if not compact and section != "publications":
        institutional_role = parsed.first(cls="institutional-role", within=node)
        role_text = clean(parsed.raw(institutional_role))
        partners = parsed.first(cls="partners", within=node)
        if section == "awards" and role_text:
            body.append('<p class="relationships">' + html.escape(role_text) + "</p>")
        elif partners:
            label = parsed.first(cls="p-label", within=partners)
            chips = [clean(parsed.raw(n)) for n in parsed.find(cls="p-chip", within=partners)]
            if chips:
                if role_text and all(chip in role_text or re.sub(r"\s*\([^)]*\)", "", chip).strip() in role_text for chip in chips):
                    text = role_text
                else:
                    text = (role_text.rstrip(".") if role_text else clean(parsed.raw(label))) + ": " + "; ".join(chips)
                body.append('<p class="relationships">' + html.escape(text) + "</p>")
    identity = f' id="{attr_escape(record_id)}"' if record_id else ""
    classes = "cv-entry citation" if section == "publications" else "cv-entry"
    return f'<article class="{classes}"{identity}>\n' + "\n".join(body) + "\n</article>"


def section_records(parsed, section_id, lang, *, selected=None, compact=False):
    section = parsed.first(tag="section", id=section_id)
    if not section:
        raise ValueError(f"Missing source section: {section_id}")
    nodes = list(parsed.find(cls="item", within=section))
    if selected:
        by_id = {n["attrs"].get("id"): n for n in nodes}
        missing = set(selected) - by_id.keys()
        if missing:
            raise ValueError(f"Missing selected records: {sorted(missing)}")
        nodes = [by_id[item] for item in selected]
    heading = LABELS[lang][section_id]
    if selected:
        heading = ("Selected " + heading[0].lower() + heading[1:]) if lang == "en" else "주요 " + heading
        if section_id == "awards":
            heading = "Selected honors and awards" if lang == "en" else "주요 수상 및 선정"
    content = []
    prior_year = None
    activity = parsed.first(cls="activity-label", within=section)
    activity_note = parsed.first(cls="activity-note", within=section)
    activity_started = False
    for record_number, node in enumerate(nodes, 1):
        if not selected and activity and node["start"] > activity["start"] and not activity_started:
            content.append('<h3 class="activity-heading">' + sanitise(parsed.inner(activity)) + "</h3>")
            if activity_note:
                content.append('<p class="activity-note">' + sanitise(parsed.inner(activity_note)) + "</p>")
            activity_started = True
        year = node["attrs"].get("data-year")
        if section_id == "publications" and not selected and year and year != prior_year:
            content.append(f'<h3 class="year-heading">{html.escape(year)}</h3>')
            prior_year = year
        rendered = record(parsed, node, section_id, compact=compact)
        if selected and section_id == "publications":
            rendered = re.sub(r'(<span class="pub-n">)\s*\d+\s*(</span>)',
                              lambda m: m.group(1) + str(record_number) + m.group(2), rendered)
        content.append(rendered)
    return (f'<section class="cv-section section-{section_id}" aria-labelledby="{section_id}-heading">\n'
            f'<h2 id="{section_id}-heading">{html.escape(heading)}</h2>\n' + "\n".join(content) + "\n</section>")


def methods(parsed, lang, *, compact=False):
    rows = []
    for row in parsed.find(cls="caps-row"):
        label = clean(parsed.raw(parsed.first(cls="k", within=row)))
        values = [clean(parsed.raw(n)) for n in parsed.find(tag="li", within=row)]
        if compact and label.lower() in ("platforms and devices", "플랫폼 및 장비", "플랫폼·장비"):
            continue
        if values:
            rows.append("<p><strong>" + html.escape(label) + ":</strong> " + html.escape("; ".join(values)) + "</p>")
    return ('<section class="cv-section methods" aria-labelledby="methods-heading">'
            '<h2 id="methods-heading">' + LABELS[lang]["methods"] + "</h2>\n" + "\n".join(rows) + "</section>")


def build(source, edition):
    lang = edition.rsplit("-", 1)[1]
    short = edition.startswith("research-engineer")
    labels = LABELS[lang]
    parsed = Elements(language_source(source, lang))
    name = clean(parsed.raw(parsed.first(cls="name")))
    profile = clean(parsed.raw(parsed.first(cls="role"))) or labels["profile"]
    education = parsed.first(tag="section", id="education")
    current_study = parsed.first(cls="item", within=education)
    study_meta = clean(parsed.raw(parsed.first(cls="item-meta", within=current_study)))
    # The current degree and institution are authored once, in Education.
    status = study_meta.split("|", 1)[-1].strip()
    institution = clean(parsed.raw(parsed.first(cls="item-title", within=current_study)))
    introduction = clean(parsed.raw(parsed.first(cls="cv-introduction")))
    doc_label = labels["research-engineer" if short else "academic"]
    basename = "jihun-chae-" + edition
    title = f"{name} | {doc_label}"
    css_hash = hashlib.sha256((ROOT / "assets/print-cv.css").read_bytes()).hexdigest()[:12]
    og_match = re.search(r'<meta\b[^>]*property="og:image"[^>]*>', source)
    og_image = get_attr(og_match.group(0), "content") if og_match else ORIGIN + "assets/og-card.jpg"
    contact = parsed.first(cls="contact-list")
    links = []
    if contact:
        for link in parsed.find(tag="a", within=contact):
            href = link["attrs"].get("href", "")
            label = clean(parsed.raw(link)).replace("↗", "").strip()
            links.append(f'<a href="{attr_escape(href)}">{html.escape(label)}</a>')
    links.insert(1, '<a href="https://ji-hun-git.github.io/">ji-hun-git.github.io</a>')
    body = [section_records(parsed, "education", lang)]
    if short:
        body.extend([
            section_records(parsed, "projects", lang, selected=RESUME_PROJECTS, compact=True),
            section_records(parsed, "publications", lang, selected=RESUME_PUBLICATIONS, compact=True),
            section_records(parsed, "awards", lang, selected=RESUME_AWARDS, compact=True),
            section_records(parsed, "patents", lang, compact=True),
            methods(parsed, lang, compact=True),
        ])
    else:
        body.extend(section_records(parsed, section, lang) for section in SECTIONS[1:])
        body.append(methods(parsed, lang))
    scope = '<p class="edition-scope">' + labels["scope"] + "</p>" if short else ""
    home = "../ko.html" if lang == "ko" else "../"
    if lang == "ko":
        ko_head = re.search(r'<script id="ko-head" type="application/json">(.*?)</script>', source, re.S)
        description = json.loads(ko_head.group(1))["description"]
    else:
        description_tag = re.search(r'<meta\b[^>]*name="description"[^>]*>', source)
        description = get_attr(description_tag.group(0), "content")
    # Navigation, portfolio-only previews and website script stamps do not
    # invalidate a PDF. Its fingerprint follows the public content it prints.
    content_hash = hashlib.sha256("\n".join([
        name, profile, status, institution, introduction, description, og_image,
        *links, *body,
    ]).encode("utf-8")).hexdigest()
    return f'''<!doctype html>
<!-- Generated by tools/build_cv.py from index.html. Edit the source records, then rebuild. -->
<html lang="{lang}">
<head>
<meta charset="utf-8" />
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'none'; style-src 'self'; font-src 'self'; img-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<meta name="robots" content="noindex,follow" />
<meta name="description" content="{attr_escape(description)}" />
<meta name="author" content="Jihun Chae" />
<meta name="content-sha256" content="{content_hash}" />
<meta property="og:title" content="{attr_escape(title)}" />
<meta property="og:description" content="{attr_escape(description)}" />
<meta property="og:image" content="{attr_escape(og_image)}" />
<link rel="canonical" href="{ORIGIN}cv/{basename}.html" />
<link rel="stylesheet" href="../assets/print-cv.css?v={css_hash}" />
<link rel="icon" href="../favicon.ico" />
<title>{html.escape(title)}</title>
</head>
<body class="{'resume' if short else 'academic'}">
<nav class="document-nav" aria-label="{'Document links' if lang == 'en' else '문서 링크'}">
<a href="{home}">{labels['website']}</a>
<a href="{basename}.pdf" download>{labels['download']}</a>
<a href="jihun-chae-academic-{'ko' if lang == 'en' else 'en'}.html">{'한국어 학술 이력서' if lang == 'en' else 'Academic CV in English'}</a>
</nav>
<main>
<header class="document-header">
<p class="document-type">{doc_label}</p>
<h1>{html.escape(name)}</h1>
<p class="profile">{html.escape(profile)}</p>
<p class="academic-status">{html.escape(status)} | {html.escape(institution)}</p>
<div class="contacts">{'<span aria-hidden="true"> | </span>'.join(links)}</div>
<p class="research-statement">{html.escape(introduction)}</p>
{scope}
</header>
{''.join(body)}
<footer class="document-footer"><a href="{ORIGIN}?view=cv">{labels['full']}</a> | ji-hun-git.github.io</footer>
</main>
</body>
</html>
'''


def print_pdfs(paths):
    from playwright.sync_api import sync_playwright

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *_args):
            pass

    handler = functools.partial(QuietHandler, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            for path in paths:
                response = page.goto(f"http://127.0.0.1:{server.server_port}/cv/{path.name}", wait_until="networkidle")
                if not response or not response.ok:
                    raise RuntimeError(f"Could not load {path.name}")
                page.emulate_media(media="print")
                page.evaluate("document.fonts.ready")
                label = "채지훈 | 학술 이력서" if path.stem.endswith("-ko") else "Jihun Chae | " + ("Research engineer resume" if "engineer" in path.stem else "Academic curriculum vitae")
                page.pdf(
                    path=str(path.with_suffix(".pdf")), format="A4", print_background=True,
                    prefer_css_page_size=True, display_header_footer=True,
                    header_template='<span></span>',
                    footer_template='<div style="font-family:Arial,sans-serif;font-size:8px;color:#666;width:100%;margin:0 16mm;display:flex;justify-content:space-between"><span>'
                                    + label + '</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>',
                )
                print("Wrote", path.with_suffix(".pdf").relative_to(ROOT))
            browser.close()
        manifest = {
            "generator": "tools/build_cv.py",
            "source": "index.html",
            "print_stylesheet": "assets/print-cv.css",
            "editions": {
                path.stem: {
                    "html_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "pdf_sha256": hashlib.sha256(path.with_suffix(".pdf").read_bytes()).hexdigest(),
                } for path in paths
            },
        }
        (OUTPUT / "build-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    finally:
        server.shutdown()
        server.server_close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--pdf", action="store_true")
    args = parser.parse_args()
    if args.check and args.pdf:
        parser.error("--check and --pdf are mutually exclusive")
    source = (ROOT / "index.html").read_text(encoding="utf-8")
    stale = []
    paths = []
    for edition in EDITIONS:
        path = OUTPUT / ("jihun-chae-" + edition + ".html")
        result = build(source, edition)
        paths.append(path)
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != result:
                stale.append(str(path.relative_to(ROOT)))
        else:
            OUTPUT.mkdir(exist_ok=True)
            path.write_text(result, encoding="utf-8", newline="\n")
            print("Wrote", path.relative_to(ROOT))
    if stale:
        print("Stale CV editions: " + ", ".join(stale), file=sys.stderr)
        return 1
    if args.pdf:
        print_pdfs(paths)
    if args.check:
        manifest_path = OUTPUT / "build-manifest.json"
        if not manifest_path.exists():
            print("Missing PDF build manifest. Run python tools/build_cv.py --pdf.", file=sys.stderr)
            return 1
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for path in paths:
            hashes = manifest.get("editions", {}).get(path.stem, {})
            for suffix, key in ((".html", "html_sha256"), (".pdf", "pdf_sha256")):
                artifact = path.with_suffix(suffix)
                if not artifact.exists() or hashlib.sha256(artifact.read_bytes()).hexdigest() != hashes.get(key):
                    print(f"Stale or missing PDF edition: {path.stem}. Run python tools/build_cv.py --pdf.", file=sys.stderr)
                    return 1
        print("CV HTML editions match index.html and print-cv.css; PDF hashes match their HTML build.")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass
    raise SystemExit(main())
