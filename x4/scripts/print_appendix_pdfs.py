#!/usr/bin/env python3
"""Export x4 appendix HTML documents to A4 PDFs via Chromium (Playwright) and verify."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HTML_DIR = ROOT / 'x4/html'
PDF_DIR = ROOT / 'x4/pdf'
MANIFEST = ROOT / 'x4/scripts/appendix-pdf-export.json'

TARGETS = [
    {
        'name': 'appendix-1-outline',
        'html': HTML_DIR / 'appendix-1-outline.html',
        'pdf': PDF_DIR / 'appendix-1-outline.pdf',
        'expected_selector': 'article.outline-card',
        'expected_count': 20,
    },
    {
        'name': 'appendix-2-shizheng',
        'html': HTML_DIR / 'appendix-2-shizheng.html',
        'pdf': PDF_DIR / 'appendix-2-shizheng.pdf',
        'expected_selector': 'article.question',
        'expected_count': 17,
    },
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pdf_page_count(path: Path) -> int:
    out = subprocess.check_output(['pdfinfo', str(path)], text=True)
    for line in out.splitlines():
        if line.startswith('Pages:'):
            return int(line.split(':', 1)[1].strip())
    raise RuntimeError(f'Could not determine page count for {path}')


def main():
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    chrome = os.environ.get('PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH', '/usr/bin/google-chrome')
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            executable_path=chrome,
            args=['--no-sandbox', '--disable-gpu'],
        )
        browser_version = browser.version
        try:
            for t in TARGETS:
                before = sha256(t['html'])
                errors = []
                # Verify responsive layout at 390px and 1280px (zero horizontal overflow)
                overflow_checks = {}
                for width in (390, 1280):
                    page = browser.new_page(viewport={'width': width, 'height': 900})
                    page.on('pageerror', lambda err: errors.append(str(err)))
                    page.goto(t['html'].as_uri())
                    page.wait_for_function("() => document.body.dataset.ready === 'true'")
                    count = page.locator(t['expected_selector']).count()
                    assert count == t['expected_count'], (t['name'], width, count)
                    overflow = page.evaluate('document.documentElement.scrollWidth > window.innerWidth')
                    overflow_checks[str(width)] = {'horizontal_overflow': overflow}
                    assert not overflow, (t['name'], width, 'horizontal overflow detected')
                    if width == 1280:
                        page.emulate_media(media='print')
                        page.pdf(
                            path=str(t['pdf']),
                            prefer_css_page_size=True,
                            print_background=True,
                            display_header_footer=False,
                            scale=1,
                        )
                    page.close()

                assert not errors, (t['name'], errors)
                assert sha256(t['html']) == before, (t['name'], 'HTML modified during print')

                pages = pdf_page_count(t['pdf'])
                extracted = subprocess.check_output(['pdftotext', str(t['pdf']), '-'], text=True)
                assert len(extracted.strip()) > 500, (t['name'], 'PDF text extraction too short')

                entry = {
                    'name': t['name'],
                    'html': str(t['html'].relative_to(ROOT)),
                    'html_sha256': before,
                    'pdf': str(t['pdf'].relative_to(ROOT)),
                    'pdf_sha256': sha256(t['pdf']),
                    'pdf_bytes': t['pdf'].stat().st_size,
                    'pdf_pages': pages,
                    'responsive_checks': overflow_checks,
                    'page_errors': 0,
                }
                results.append(entry)
                print(f"{t['name']}: printed {pages} pages ({entry['pdf_bytes']} bytes)")
        finally:
            browser.close()

    MANIFEST.write_text(
        json.dumps(
            {
                'generator': 'x4/scripts/print_appendix_pdfs.py',
                'browser': browser_version,
                'settings': {
                    'preferCSSPageSize': True,
                    'printBackground': True,
                    'displayHeaderFooter': False,
                    'scale': 1,
                },
                'documents': results,
            },
            ensure_ascii=False,
            indent=2,
        )
        + '\n',
        encoding='utf-8',
    )


if __name__ == '__main__':
    main()
