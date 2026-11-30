#!/usr/bin/env python3
"""Build selected-work previews from the canonical bilingual CV records.

Edit the records in index.html, then run this before build_ko_page.py.
The previews share titles, links and summaries with the full record; no second
career dataset is maintained. Selection is an editorial choice, not a ranking.
"""
from pathlib import Path
import argparse
import html
import re
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'index.html'
PAPERS = [
    ('gaia-design-principles', 'IUI 2026 / Conference paper', 'IUI 2026 / 정규 학회논문'),
    ('press-start-to-continue', 'CHI EA 2025 / Extended Abstract', 'CHI EA 2025 / 확장 초록'),
    ('toward-ludic-ai', 'Digital Game Research 2026 / Journal article', 'Digital Game Research 2026 / 학술지 논문'),
    ('game-accessibility-preferences', 'Journal of Korea Multimedia Society 2026 / Journal article', '한국멀티미디어학회논문지 2026 / 학술지 논문'),
]
PROJECTS = [
    ('inclusive-game-ai', 'Adaptive assistance', '적응형 AI 지원'),
    ('haenyeo-legacy', 'Participatory design', '참여형 설계'),
    ('data-quality-engine', 'Research engineering', '연구 엔지니어링'),
]

def pair(en, ko):
    return '<span lang="en">%s</span><span lang="ko">%s</span>' % (html.escape(en),html.escape(ko))

def clean(node):
    return ' '.join(node.get_text(' ',strip=True).split())

def research_diagram():
    """A text-first, bilingual diagram; its icons and CSS lines are decorative."""
    pillars = [
        ('Human Understanding', '인간 이해',
         'Field research and human diversity', '현장 연구와 인간 다양성',
         '<circle cx="9" cy="7" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2M16 4a3 3 0 0 1 0 6m2 4a5 5 0 0 1 3 4v2"/>'),
        ('Intelligent Systems', '지능형 시스템',
         'Adaptive AI and interaction', '적응형 AI와 상호작용',
         '<path d="M12 5a3 3 0 0 0-5-2 4 4 0 0 0-3 6 4 4 0 0 0 0 7 4 4 0 0 0 8 2V5Zm0 3H9m3 8H8m4-4H6m10-7v4h4m-8 3h5m-1 7v-4h4"/><circle cx="16" cy="3" r="1"/><circle cx="21" cy="9" r="1"/><circle cx="18" cy="12" r="1"/><circle cx="21" cy="15" r="1"/><circle cx="16" cy="21" r="1"/>'),
        ('Human Experience', '인간 경험',
         'Play, accessibility and agency', '놀이, 접근성, 주도권',
         '<path d="M7 6h10a4 4 0 0 1 4 3l1 8a2 2 0 0 1-3 2l-4-3H9l-4 3a2 2 0 0 1-3-2l1-8a4 4 0 0 1 4-3Z"/><path d="M7 9v5m-2.5-2.5h5"/><circle cx="16" cy="10" r=".5"/><circle cx="18" cy="13" r=".5"/>'),
    ]
    parts = [
        '<section class="research-directions" id="research-directions" aria-labelledby="research-identity-title">',
        '<h2 id="research-identity-title">'+pair('Research identity', '연구 정체성')+'</h2>',
        '<div class="research-core"><h3 lang="en-US">Human-Centered AI</h3><p>'
        +pair('Understanding people and extending human capabilities and experiences through AI.',
              '인간을 이해하고 인간의 능력과 경험을 확장하는 AI')+'</p></div>',
        '<dl class="research-pillars">',
    ]
    for en, ko, desc_en, desc_ko, paths in pillars:
        parts.append('<div class="research-pillar"><dt><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
                     +paths+'</svg>'+pair(en, ko)+'</dt><dd>'+pair(desc_en, desc_ko)+'</dd></div>')
    parts.extend([
        '</dl>',
        '<div class="research-method"><h3 id="research-method-title">'
        +pair('Research methodology', '연구 방법')+'</h3><ol role="list" aria-labelledby="research-method-title">',
    ])
    for i, (en, ko) in enumerate([('Understand', '이해'), ('Design', '설계'), ('Build', '구현'), ('Evaluate', '평가')]):
        arrow = '<span class="method-arrow" aria-hidden="true">→</span>' if i else ''
        parts.append('<li>'+arrow+pair(en, ko)+'</li>')
    parts.append('</ol></div></section>')
    return '\n          '.join(parts)

def build(source):
    soup=BeautifulSoup(source,'html.parser')
    output=['<div class="portfolio-only">',
      research_diagram(),
      '<section class="selected-work" id="selected-publications"><h2>'+pair('Selected publications','대표 논문')+'</h2>']
    for slug,en,ko in PAPERS:
        record=soup.find(id='cv-work-'+slug)
        title=record.select_one('.paper-title')
        role=record.select_one('.pub-role')
        summary=record.select_one('.pub-value')
        output.append('<article class="selected-paper"><p class="selection-meta">'+pair(en,ko)+' '+(str(role) if role else '')+'</p><h3><a href="#cv-work-'+slug+'" lang="en-US">'+html.escape(clean(title))+'</a></h3>'+(str(summary) if summary else '')+'</article>')
    output.append('<a class="text-link" href="#publications">'+pair('All publications and full citations →','전체 논문과 서지 정보 →')+'</a></section>')
    output.append('<section class="selected-work" id="selected-projects"><h2>'+pair('Selected research and engineering','주요 연구와 개발')+'</h2>')
    for slug,en,ko in PROJECTS:
        record=soup.find(id='cv-work-'+slug)
        title=record.select_one('.item-title')
        summaries=[]
        for lang in ['en','ko']:
            text=clean(record.select_one('.item-desc[lang="'+lang+'"]'))
            summaries.append(re.split(r'(?<=[.!?])\s+(?=[A-Z가-힣])',text,maxsplit=1)[0])
        output.append('<article class="selected-project"><p class="selection-meta">'+pair(en,ko)+'</p><h3><a href="#cv-work-'+slug+'">'+title.decode_contents()+'</a></h3><p class="research-statement">'+pair(*summaries)+'</p></article>')
    output.append('<a class="text-link" href="#projects">'+pair('Project methods, contributions and evidence →','연구 방법과 기여, 성과 보기 →')+'</a></section></div>')
    fragment='\n          '.join(output)
    return re.sub(r'<!-- PORTFOLIO:START -->.*?<!-- PORTFOLIO:END -->','<!-- PORTFOLIO:START -->\n          '+fragment+'\n          <!-- PORTFOLIO:END -->',source,flags=re.S)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    original=SOURCE.read_text(encoding='utf-8')
    result=build(original)
    if args.check:
        if original!=result:
            raise SystemExit('Portfolio previews are stale: run python tools/build_portfolio.py')
        print('Portfolio previews are current.')
    else:
        SOURCE.write_text(result,encoding='utf-8')
        print('Updated portfolio previews from canonical records.')
