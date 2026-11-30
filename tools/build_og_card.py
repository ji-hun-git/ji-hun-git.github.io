"""Render the text-only public social card from the website's role and fonts."""
from pathlib import Path
from functools import partial
import http.server
import threading
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def main():
    source=BeautifulSoup((ROOT/'index.html').read_text(encoding='utf-8'),'html.parser')
    role=source.select_one('.role [lang="en"]').get_text(strip=True)
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    origin='http://127.0.0.1:'+str(server.server_port)
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            page=browser.new_page(viewport={'width':1200,'height':630},device_scale_factor=1)
            page.set_content('''<!doctype html><html lang="en"><head><meta charset="utf-8">
              <link rel="stylesheet" href="'''+origin+'''/assets/site.css">
              <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
              <style>body{width:1200px;height:630px;background:#121316;padding:76px 88px;font-family:var(--sans);color:#f5f5f7;display:flex;flex-direction:column;justify-content:center}
              .mark{font-size:24px;color:#c2c2c7;margin-bottom:38px}h1{font-size:64px;font-weight:600;line-height:1.2;text-transform:none}h1 span{font-size:48px;margin-left:20px}
              .role{font-size:34px;margin-top:24px}.affiliation{font-size:26px;color:#c2c2c7;margin-top:12px}.topics{font-size:22px;border-top:1px solid #505056;margin-top:38px;padding-top:22px;color:#c2c2c7}</style></head><body>
              <div class="mark">ji-hun-git.github.io</div><h1>Jihun Chae <span lang="ko-KR">채지훈</span></h1><p class="role">'''+role+'''</p>
              <p class="affiliation">Ph.D. Student, KAIST</p><p class="topics">Human-AI interaction / Adaptive AI / Play and accessibility</p></body></html>''',wait_until='networkidle')
            page.evaluate('document.fonts.ready')
            if not page.evaluate("document.fonts.check('600 64px Barlow') && document.fonts.check('48px \"Pretendard Variable\"', '채지훈')"):
                raise RuntimeError('Social-card fonts did not load')
            page.screenshot(path=str(ROOT/'assets/og-card.jpg'),type='jpeg',quality=94)
            browser.close()
    finally:
        server.shutdown()
    print('Built assets/og-card.jpg (1200 x 630).')

if __name__=='__main__': main()
