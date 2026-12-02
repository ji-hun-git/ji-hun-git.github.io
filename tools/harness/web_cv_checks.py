"""Cross-engine checks for the public research overview and web-only CV."""
import argparse
import json

from playwright.sync_api import expect, sync_playwright
from run_browser import CV_ITEMS, ROOT, serve, switch_language


def check_layout(page):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "horizontal overflow"
    assert page.locator('a[download], .cv-download, a[href$=".pdf"]').count() == 0
    assert page.locator('#selected-publications, #selected-projects').count() == 0
    assert page.locator('.profile-actions, .full-cv-action, .portfolio-return').count() == 0
    assert page.locator('details.caps, .caps summary, .caps button').count() == 0
    assert page.locator('.caps-row:visible').count() == 6
    assert page.locator('.caps li:visible').count() == 43
    assert page.evaluate("""() => {
      const box = document.querySelector('.cv-overview').getBoundingClientRect();
      return [...document.querySelectorAll('.cv-overview h2, .cv-introduction, .research-statement')]
        .every(el => {
          const r = el.getBoundingClientRect();
          return getComputedStyle(el).textAlign === 'center' &&
            Math.abs((r.left + r.right - box.left - box.right) / 2) < 1;
        });
    }"""), "introduction is not centered"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', choices=['chromium', 'firefox', 'webkit'], default='chromium')
    args = parser.parse_args()
    port, shutdown = serve(ROOT)
    base = f'http://127.0.0.1:{port}'
    results = []
    try:
        with sync_playwright() as p:
            browser = getattr(p, args.browser).launch()
            for lang, path in [('en', '/'), ('ko', '/ko.html')]:
                for width in [390, 1440]:
                    for theme in ['light', 'dark']:
                        context = browser.new_context(viewport={'width': width, 'height': 900}, reduced_motion='reduce')
                        page = context.new_page()
                        page.set_default_timeout(10000)
                        errors, downloads = [], []
                        page.on('pageerror', lambda error: errors.append(str(error)))
                        page.on('download', lambda download: downloads.append(download.suggested_filename))
                        page.goto(base + path + '?theme=' + theme, wait_until='load')
                        page.evaluate('() => document.fonts.ready')
                        expect(page.locator('html')).to_have_attribute('lang', lang)
                        expect(page.locator('html')).to_have_attribute('data-theme', theme)
                        expect(page.locator('#research-directions')).to_be_visible()
                        check_layout(page)
                        palette = page.locator('html').evaluate("el => getComputedStyle(el).getPropertyValue('--paper').trim()")
                        assert palette == ('#151515' if theme == 'dark' else '#ffffff'), palette
                        # The career stays accessible through keyboard-operated disclosures.
                        page.locator('.section-toggle').first.focus()
                        page.keyboard.press('Enter')
                        expect(page.locator('#projects .item:visible')).to_have_count(6)
                        # Previously shared full-CV URLs still reveal every record.
                        page.goto(base + path + '?view=cv&theme=' + theme, wait_until='load')
                        expect(page.locator('html')).to_have_attribute('data-mode', 'full')
                        expect(page.locator('#cv-content .item:visible')).to_have_count(CV_ITEMS)
                        expect(page.locator('#research-directions')).not_to_be_visible()
                        check_layout(page)
                        page.locator('#themeToggle').click()
                        expect(page.locator('html')).to_have_attribute('data-theme', 'light' if theme == 'dark' else 'dark')
                        switch_language(page)
                        expect(page.locator('html')).to_have_attribute('lang', 'ko' if lang == 'en' else 'en')
                        expect(page.locator('#cv-content .item:visible')).to_have_count(CV_ITEMS)
                        check_layout(page)
                        assert not errors, errors
                        assert not downloads, downloads
                        results.append({'language': lang, 'width': width, 'theme': theme, 'status': 'pass'})
                        context.close()
            # Script-free pages must retain the entire career record on mobile.
            context = browser.new_context(viewport={'width': 320, 'height': 900}, java_script_enabled=False)
            page = context.new_page()
            for path in ['/', '/ko.html']:
                page.goto(base + path, wait_until='load')
                expect(page.locator('html')).to_have_attribute('data-theme', 'light')
                expect(page.locator('#cv-content .item:visible')).to_have_count(CV_ITEMS)
                check_layout(page)
            context.close()
            # Privacy settings can deny storage; URL themes must still work.
            context = browser.new_context(viewport={'width': 320, 'height': 900})
            context.add_init_script("""Object.defineProperty(window, 'localStorage', {
              get() { throw new DOMException('Blocked', 'SecurityError'); }
            });""")
            page = context.new_page()
            for theme in ['light', 'dark']:
                page.goto(base + '/?view=cv&theme=' + theme, wait_until='load')
                expect(page.locator('html')).to_have_attribute('data-theme', theme)
                expect(page.locator('#cv-content .item:visible')).to_have_count(CV_ITEMS)
                check_layout(page)
            context.close()
            browser.close()
        print(json.dumps({'browser': args.browser, 'routes': results, 'noJavaScript': 'pass', 'blockedStorage': 'pass'}, indent=2))
    finally:
        shutdown()


if __name__ == '__main__':
    main()
