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

def build(source):
    soup=BeautifulSoup(source,'html.parser')
    output=['<div class="portfolio-only">',
      '<section class="research-directions" id="research-directions"><h2>'+pair('Research directions','연구 방향')+'</h2>',
      '<p>'+pair('I investigate when AI assistance is useful, how it should adapt, and which choices should remain with the person.','AI의 도움이 필요한 조건, 상황에 맞는 적응 방식, 사람에게 남겨야 할 선택을 탐구합니다.')+'</p>',
      '<dl><div><dt>'+pair('Human diversity','인간의 다양성')+'</dt><dd>'+pair('Understand abilities, needs and lived experience through field research.','현장 연구로 사람들의 능력과 요구, 경험을 이해합니다.')+'</dd></div>',
      '<div><dt>'+pair('Adaptive interaction','적응형 상호작용')+'</dt><dd>'+pair('Build and evaluate AI support that responds to the person and the activity.','사람과 활동에 맞춰 반응하는 AI 지원을 구현하고 평가합니다.')+'</dd></div>',
      '<div><dt>'+pair('Play and agency','놀이와 주도권')+'</dt><dd>'+pair('Study assistance that leaves room for challenge, choice and shared play.','도전과 선택, 함께하는 놀이를 지키는 지원을 연구합니다.')+'</dd></div></dl></section>',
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
