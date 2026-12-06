#!/usr/bin/env python3
"""Export x4/html/fast-analysis.html to A4 PDF via Chromium Playwright and verify."""
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HTML_PATH = ROOT / 'x4/html/fast-analysis.html'
PDF_PATH = ROOT / 'x4/pdf/fast-analysis.pdf'
MANIFEST = ROOT / 'x4/scripts/fast-analysis-pdf-export.json'


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pdf_page_count(path: Path) -> int:
    out = subprocess.check_output(['pdfinfo', str(path)], text=True)
    for line in out.splitlines():
        if line.startswith('Pages:'):
            return int(line.split(':', 1)[1].strip())
    raise RuntimeError(f'Could not determine page count for {path}')


def main():
    PDF_PATH.parent.mkdir(parents=True, exist_ok=True)
    chrome = os.environ.get('PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH', '/usr/bin/google-chrome')
    before = sha256(HTML_PATH)
    errors = []
    overflow_checks = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            executable_path=chrome,
            args=['--no-sandbox', '--disable-gpu'],
        )
        browser_version = browser.version
        try:
            for width in (390, 1280):
                page = browser.new_page(viewport={'width': width, 'height': 900})
                page.on('pageerror', lambda err: errors.append(str(err)))
                page.goto(HTML_PATH.as_uri())
                page.wait_for_function("() => document.body.dataset.ready === 'true'")
                assert page.locator('article.fast-card').count() == 40
                overflow = page.evaluate('document.documentElement.scrollWidth > window.innerWidth')
                overflow_checks[str(width)] = {'horizontal_overflow': overflow}
                assert not overflow, (width, 'horizontal overflow detected')
                if width == 1280:
                    page.emulate_media(media='print')
                    page.pdf(
                        path=str(PDF_PATH),
                        prefer_css_page_size=True,
                        print_background=True,
                        display_header_footer=False,
                        scale=1,
                    )
                page.close()
        finally:
            browser.close()

    assert not errors, errors
    assert sha256(HTML_PATH) == before

    pages = pdf_page_count(PDF_PATH)
    raw_txt = re.sub(r'\s+', '', subprocess.check_output(['pdftotext', '-raw', str(PDF_PATH), '-'], text=True))
    # Verify all 40 sub-question titles and essays appear in PDF text
    checked = 0
    for slot in range(34, 39):
        md = (ROOT / f'x4/analysis/fast/q{slot}-fast.md').read_text(encoding='utf-8')
        for m in re.finditer(r'(?m)^- \*\*考场成品段\*\*：(.+)$', md):
            seg = re.sub(r'\s+', '', m.group(1).strip())
            checked += 1
            assert seg in raw_txt, (slot, seg[:40])
    assert checked == 40

    MANIFEST.write_text(
        json.dumps(
            {
                'generator': 'x4/scripts/print_fast_pdf.py',
                'browser': browser_version,
                'settings': {
                    'preferCSSPageSize': True,
                    'printBackground': True,
                    'displayHeaderFooter': False,
                    'scale': 1,
                },
                'html': 'x4/html/fast-analysis.html',
                'html_sha256': before,
                'pdf': 'x4/pdf/fast-analysis.pdf',
                'pdf_sha256': sha256(PDF_PATH),
                'pdf_bytes': PDF_PATH.stat().st_size,
                'pdf_pages': pages,
                'essays_verified_in_pdf': checked,
                'responsive_checks': overflow_checks,
                'page_errors': 0,
            },
            ensure_ascii=False,
            indent=2,
        )
        + '\n',
        encoding='utf-8',
    )
    print(f'fast-analysis: printed {pages} pages ({PDF_PATH.stat().st_size} bytes), {checked}/40 essays verified in PDF.')


if __name__ == '__main__':
    main()
