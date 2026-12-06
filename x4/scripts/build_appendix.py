#!/usr/bin/env python3
"""Typeset audited x4 appendix Markdown files with x8/x4's exact exam HTML style & fonts."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib
import html
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
X4 = ROOT / 'x4'
OUT = X4 / 'html'

BASE_CSS = (ROOT / 'x8/scripts/exam.css').read_text(encoding='utf-8')
EXTRA_CSS = '''
@media screen {
  html { scroll-padding-top: var(--x4-appbar-height, 0px); }
}

/* Appendix shared refinements (preserving exact x8/papers font families & ink) */
.section-nav {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 8px;
  margin: 0 0 22px;
  padding: 10px 12px;
  background: #f6f8fa;
  border: 1px solid #d0d7de;
  border-radius: 4px;
  font: 13px/1.6 var(--font-hei);
}
.section-nav .nav-group {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px 6px;
  margin-right: 10px;
}
.section-nav .nav-group-label {
  font-weight: 700;
  color: #1f2328;
  margin-right: 2px;
}
.section-nav a {
  padding: 1px 7px;
  border-radius: 3px;
  text-decoration: none;
  background: #fff;
  border: 1px solid #d0d7de;
  color: #0969da;
}
.section-nav a:hover {
  background: #0969da;
  border-color: #0969da;
  color: #fff;
}

/* Appendix I: Analysis Outline cards */
.outline-group-title {
  font: bold 16px/1.55 var(--font-hei);
  margin: 28px 0 10px;
  padding-bottom: 4px;
  border-bottom: 1.5px solid #222;
  letter-spacing: .04em;
}
.outline-card {
  margin: 0 0 22px;
}
.outline-banner {
  font: bold 15.5px/1.5 var(--font-hei);
  text-align: center;
  margin: 0 0 8px;
  letter-spacing: .08em;
  break-after: avoid;
}
.outline-box {
  border: 1px solid #444;
  border-radius: 2px;
  overflow: hidden;
}
.outline-subq {
  font: bold 15px/1.6 var(--font-hei);
  padding: 8px 14px;
  background: #f6f8fa;
  border-bottom: 1px solid #444;
  text-align: justify;
  break-after: avoid;
}
.outline-subq + .outline-row {
  border-top: none;
}
.outline-row + .outline-subq {
  border-top: 1px solid #444;
}
.outline-row {
  display: grid;
  grid-template-columns: 2.5em minmax(0, 1fr);
  border-top: 1px dashed #8c959f;
  break-inside: avoid;
}
.point-num {
  display: flex;
  align-items: center;
  justify-content: center;
  font: 700 15px/1 var(--font-hei);
  border-right: 1px dashed #8c959f;
  padding: 8px 0;
  user-select: none;
}
.point-body {
  padding: 8px 14px;
}
.point-body p {
  margin: 0 0 6px;
  text-align: justify;
  line-height: 1.75;
  color: #000;
}
.point-body p:last-child {
  margin-bottom: 0;
}
.point-body strong.kw {
  font-weight: 700;
  color: #000;
}
@media screen {
  body.cloze-mode .point-body strong.kw {
    color: transparent;
    background: #e5e7eb;
    border-bottom: 1.5px solid #6b7280;
    border-radius: 2px;
    padding: 0 2px;
    cursor: pointer;
    transition: color .15s, background .15s;
  }
  body.cloze-mode .point-body strong.kw:hover,
  body.cloze-mode .point-body strong.kw.revealed {
    color: #000;
    background: #fef3c7;
    border-bottom-color: #d97706;
  }
}

/* Appendix II: Current Affairs Practice */
.qtype-badge {
  display: inline-block;
  font: 600 12px/1.35 var(--font-hei);
  border: 1px solid #222;
  border-radius: 999px;
  padding: 0 6px;
  margin: 0 5px 0 1px;
  vertical-align: 1px;
}
.callout-box {
  margin: 18px 0 20px;
  padding: 12px 16px;
  background: #f6f8fa;
  border: 1px solid #666;
  border-left: 3.5px solid #222;
  border-radius: 3px;
  break-inside: avoid;
}
.callout-title {
  font: bold 15px/1.55 var(--font-hei);
  margin: 0 0 8px;
  color: #000;
}
.callout-box p {
  margin: 0 0 7px;
  text-indent: 2em;
  text-align: justify;
  line-height: 1.72;
  color: #000;
}
.callout-box p:last-child {
  margin-bottom: 0;
}
.callout-idx {
  font-family: var(--font-hei);
  font-weight: 700;
}
.answers-section {
  margin-top: 30px;
  padding-top: 18px;
  border-top: 1.5px solid #222;
}
.answers-section h2 {
  text-align: center;
  font-size: 16.5px;
  margin: 0 0 14px;
  letter-spacing: .06em;
}
.answer-list {
  list-style: none;
  padding: 0;
  margin: 0;
}
.answer-item {
  margin: 0 0 8px;
  line-height: 1.72;
  text-align: justify;
  break-inside: avoid;
}
.answer-head {
  font-family: var(--font-serif);
}
.answer-tag {
  display: inline-block;
  font: 600 12px/1.35 var(--font-hei);
  border: 1px solid #222;
  border-radius: 3px;
  padding: 0 5px;
  margin: 0 6px 0 2px;
}
.answer-key {
  font: 700 15px/1.5 var(--font-hei);
  letter-spacing: .04em;
}
.answer-analysis {
  margin: 4px 0 4px 1.6em;
  text-align: justify;
}
body.hide-answers .answers-section {
  display: none !important;
}

@media print {
  .question { break-inside: avoid; }
  .outline-group-title {
    font-size: 11.5pt;
    margin: 5mm 0 2.5mm;
    break-after: avoid;
  }
  .outline-card {
    margin: 0 0 4.5mm;
  }
  .outline-banner {
    font-size: 11pt;
    margin: 0 0 1.8mm;
  }
  .outline-box {
    border: 0.75pt solid #000;
    overflow: visible;
    -webkit-box-decoration-break: clone;
    box-decoration-break: clone;
  }
  .outline-subq {
    font-size: 10.5pt;
    padding: 1.8mm 3mm;
    background: #f3f4f6;
    border-bottom: 0.75pt solid #000;
  }
  .outline-row + .outline-subq {
    border-top: 0.75pt solid #000;
  }
  .outline-row {
    grid-template-columns: 2.2em minmax(0, 1fr);
    border-top: 0.6pt dashed #666;
  }
  .point-num {
    font-size: 10.5pt;
    border-right: 0.6pt dashed #666;
    padding: 1.8mm 0;
  }
  .point-body {
    padding: 1.8mm 3mm;
  }
  .point-body p {
    margin: 0 0 1.4mm;
    line-height: 1.58;
  }
  .qtype-badge {
    font-size: 8.5pt;
    padding: 0 4px;
    border: 0.7pt solid #000;
  }
  .callout-box {
    margin: 3.5mm 0 4mm;
    padding: 2.8mm 3.8mm;
    background: #f6f7f8;
    border: 0.7pt solid #333;
    border-left: 2.2pt solid #000;
  }
  .callout-title {
    font-size: 10.5pt;
    margin: 0 0 1.5mm;
  }
  .callout-box p {
    margin: 0 0 1.4mm;
    line-height: 1.58;
  }
  .answers-section {
    break-before: page;
    margin-top: 0;
    padding-top: 0;
    border-top: none;
  }
  .answers-section h2 {
    font-size: 12.5pt;
    margin: 0 0 4mm;
  }
  .answer-item {
    margin: 0 0 2mm;
    line-height: 1.58;
  }
  .answer-tag {
    font-size: 8.5pt;
    border: 0.7pt solid #000;
    padding: 0 4px;
  }
  .answer-key {
    font-size: 10.5pt;
  }
  .answer-analysis {
    margin: 1mm 0 1.5mm 1.5em;
  }
}
'''

CSS = BASE_CSS + EXTRA_CSS
EXAM_JS = (ROOT / 'tools/papers/exam.js').read_text(encoding='utf-8')
APPBAR_JS = '''
const x4Appbar = document.querySelector('.appbar');
if (x4Appbar) {
  const fitAnchorOffset = () => {
    const offset = x4Appbar.getBoundingClientRect().height + 8;
    document.documentElement.style.setProperty('--x4-appbar-height', offset + 'px');
  };
  fitAnchorOffset();
  new ResizeObserver(fitAnchorOffset).observe(x4Appbar);
}
'''
OUTLINE_JS = APPBAR_JS + '''
document.addEventListener('click', (e) => {
  const kw = e.target.closest('strong.kw');
  if (kw && document.body.classList.contains('cloze-mode')) {
    kw.classList.toggle('revealed');
  }
});
document.fonts.ready.then(() => { document.body.dataset.ready = 'true'; });
'''
SHIZHENG_JS = EXAM_JS + APPBAR_JS


def E(s: str) -> str:
    return html.escape(s, quote=True)


def norm(s: str) -> str:
    return ' '.join(s.split())


def render_inline_bold(text: str) -> str:
    """Convert **bold** markers to <strong class="kw">...</strong> safely."""
    parts = re.split(r'(\*\*[^*]+\*\*)', text)
    out = []
    for p in parts:
        if p.startswith('**') and p.endswith('**') and len(p) > 4:
            out.append(f'<strong class="kw">{E(p[2:-2])}</strong>')
        else:
            out.append(E(p))
    return ''.join(out)


def strip_bold_markers(text: str) -> str:
    return re.sub(r'\*\*([^*]+)\*\*', r'\1', text)


def shell(title: str, body: str, bar: str, js: str) -> str:
    return (
        '<!doctype html>\n<html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{E(title)}</title><style>{CSS}</style></head>'
        f'<body>{bar}<main>{body}</main><script>{js}</script></body></html>\n'
    )


def parse_outline(md_path: Path):
    text = md_path.read_text(encoding='utf-8')
    cards = []
    card_pattern = re.compile(r'(?ms)^## (卷（[一二三四]）第 (\d+) 题)\s*\n(.*?)(?=^## 卷（|\Z)')
    for m in card_pattern.finditer(text):
        title = m.group(1).strip()
        slot = int(m.group(2))
        paper_cn = re.search(r'卷（([一二三四])）', title).group(1)
        paper_num = {'一': 1, '二': 2, '三': 3, '四': 4}[paper_cn]
        body = re.sub(r'\n---\s*$', '', m.group(3).strip())
        subqs = []
        subq_pattern = re.compile(r'(?ms)^### (（\d+）[^\n]+)\s*\n(.*?)(?=^### （|\Z)')
        for sm in subq_pattern.finditer(body):
            sub_title = sm.group(1).strip()
            sub_body = sm.group(2).strip()
            points = []
            pt_pattern = re.compile(r'(?ms)^#### ([❶❷❸❹❺])\s*\n(.*?)(?=^#### [❶❷❸❹❺]|\Z)')
            for pm in pt_pattern.finditer(sub_body):
                pnum = pm.group(1).strip()
                pbody = pm.group(2).strip()
                paras = [p.strip() for p in re.split(r'\n\s*\n', pbody) if p.strip()]
                points.append({'num': pnum, 'paras': paras})
            assert points, (title, sub_title)
            subqs.append({'title': sub_title, 'points': points})
        assert len(subqs) == 2, (title, len(subqs))
        cards.append({
            'id': f'q{slot}-{paper_num}',
            'title': title,
            'slot': slot,
            'paper': paper_num,
            'paper_cn': paper_cn,
            'subqs': subqs,
        })
    assert len(cards) == 20, f'Expected 20 outline cards, got {len(cards)}'
    return cards


class HTMLInspector(HTMLParser):
    """Zero-dependency HTML verifier for ids, links, external assets, and .source-copy text."""

    def __init__(self, container_classes):
        super().__init__()
        self.container_classes = set(container_classes)
        self.ids = set()
        self.hrefs = []
        self.external_assets = []
        self.option_li_count = 0
        self.containers = []  # list of (class, id, [source_copy_strings])
        self._stack = []
        self._active_container = None
        self._in_options = 0
        self._source_copy_depth = 0
        self._current_buf = []

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)
        classes = set(attr_map.get('class', '').split())
        if 'id' in attr_map:
            self.ids.add(attr_map['id'])
        if tag == 'a' and 'href' in attr_map:
            self.hrefs.append(attr_map['href'])
        if tag == 'script' and 'src' in attr_map:
            self.external_assets.append(attr_map['src'])
        if tag == 'link' and attr_map.get('rel') == 'stylesheet':
            self.external_assets.append(attr_map.get('href', ''))
        if tag == 'ol' and 'options' in classes:
            self._in_options += 1
        if tag == 'li' and self._in_options > 0:
            self.option_li_count += 1

        matched_container = classes & self.container_classes
        pushed_container = False
        if matched_container and self._active_container is None:
            cname = next(iter(matched_container))
            self._active_container = (cname, attr_map.get('id', ''), [])
            self.containers.append(self._active_container)
            pushed_container = True

        pushed_source = False
        if 'source-copy' in classes and self._active_container is not None:
            self._source_copy_depth += 1
            if self._source_copy_depth == 1:
                self._current_buf = []
            pushed_source = True

        if tag not in ('br', 'meta', 'img', 'hr', 'input', 'link'):
            self._stack.append((tag, pushed_container, pushed_source, tag == 'ol' and 'options' in classes))
        elif tag == 'br' and self._source_copy_depth > 0:
            self._current_buf.append(' ')

    def handle_endtag(self, tag):
        if not self._stack:
            return
        t, pushed_container, pushed_source, pushed_options = self._stack.pop()
        if pushed_source:
            self._source_copy_depth -= 1
            if self._source_copy_depth == 0 and self._active_container is not None:
                self._active_container[2].append(''.join(self._current_buf))
                self._current_buf = []
        if pushed_container:
            self._active_container = None
        if pushed_options:
            self._in_options -= 1

    def handle_data(self, data):
        if self._source_copy_depth > 0:
            self._current_buf.append(data)


def inspect_html(html_text: str, container_classes):
    p = HTMLInspector(container_classes)
    p.feed(html_text)
    return p


def verify_links(inspector: HTMLInspector, doc_name: str, check_pdf_links: bool):
    assert not inspector.external_assets, (doc_name, inspector.external_assets)
    for href in inspector.hrefs:
        f, _, anchor = href.partition('#')
        if f:
            if f.startswith('../pdf/') and not check_pdf_links:
                continue
            if f.endswith('appendix-2-shizheng.html') or f.endswith('appendix-audit.md'):
                continue
            assert (OUT / f).exists(), (doc_name, href)
        if not f and anchor:
            assert anchor in inspector.ids, (doc_name, href)


def build_outline(check_pdf_links=False):
    md_path = X4 / 'md/appendix-1-outline.md'
    cards = parse_outline(md_path)
    slot_names = {
        34: '第 34 题 · 马原',
        35: '第 35 题 · 新思想',
        36: '第 36 题 · 史纲',
        37: '第 37 题 · 思法',
        38: '第 38 题 · 当代',
    }
    nav_html = (
        '<nav>'
        '<a href="index.html">← 四套目录</a>'
        '<a href="appendix-2-shizheng.html">附录二：时政补漏 →</a>'
        '</nav>'
    )
    bar = (
        '<div class="appbar screen-only">'
        + nav_html
        + '<div class="toolbar">'
        + '<button type="button" onclick="window.print()">打印提纲</button>'
        + '<button type="button" aria-pressed="false" id="cloze-toggle" '
        + 'onclick="const on=document.body.classList.toggle(\'cloze-mode\');'
        + 'this.setAttribute(\'aria-pressed\',on);'
        + 'document.querySelectorAll(\'strong.kw.revealed\').forEach(el=>el.classList.remove(\'revealed\'))">'
        + '遮挡／显示重点词</button>'
        + '<a href="../md/appendix-1-outline.md">Markdown</a>'
        + '</div></div>'
    )

    body = (
        '<header><h1>2027考研政治终极预测4套卷 · 附录一</h1>'
        '<p class="subtitle">分析题背诵提纲</p>'
        '<div class="meta"><span>第 34—38 题 × 卷（一）至卷（四）</span>'
        '<span>共 20 题 · 40 问</span><span>原书第 87—103 页</span></div></header>'
    )

    nav_groups = []
    for slot in [34, 35, 36, 37, 38]:
        slot_cards = [c for c in cards if c['slot'] == slot]
        links = ''.join(f'<a href="#{c["id"]}">卷{c["paper_cn"]}</a>' for c in slot_cards)
        nav_groups.append(
            f'<span class="nav-group"><a class="nav-group-label" href="#slot-{slot}">{slot_names[slot]}</a>{links}</span>'
        )
    body += '<nav class="section-nav screen-only" aria-label="题位导航">' + ''.join(nav_groups) + '</nav>'

    cur_slot = None
    total_points = 0
    total_bolds = 0
    for c in cards:
        if c['slot'] != cur_slot:
            cur_slot = c['slot']
            body += f'<h2 class="outline-group-title" id="slot-{cur_slot}">{E(slot_names[cur_slot])}（卷一至卷四）</h2>'
        box_parts = []
        for sq in c['subqs']:
            box_parts.append(f'<div class="outline-subq source-copy">{E(sq["title"])}</div>')
            for pt in sq['points']:
                total_points += 1
                ps = []
                for p in pt['paras']:
                    total_bolds += len(re.findall(r'\*\*[^*]+\*\*', p))
                    rendered = '<br>'.join(render_inline_bold(line.rstrip()) for line in p.splitlines())
                    ps.append(f'<p class="source-copy">{rendered}</p>')
                box_parts.append(
                    f'<div class="outline-row"><div class="point-num">{E(pt["num"])}</div>'
                    f'<div class="point-body">{"".join(ps)}</div></div>'
                )
        body += (
            f'<article class="outline-card" id="{c["id"]}">'
            f'<h3 class="outline-banner source-copy">{E(c["title"])}</h3>'
            f'<div class="outline-box">{"".join(box_parts)}</div>'
            '</article>'
        )

    body += (
        '<footer><p>根据已完成逐页双轮视觉校对的附录原卷 Markdown 排版。正文、标点与加粗重点词与 Markdown 逐字核验一致。</p>'
        '<p><a href="../pdf/appendix-1-outline.pdf">排版 PDF</a> · '
        '<a href="../scripts/audit/appendix-audit.md">校对记录</a></p>'
        + nav_html
        + '</footer>'
    )

    out_path = OUT / 'appendix-1-outline.html'
    html_text = shell('2027考研政治终极预测4套卷 · 附录一 分析题背诵提纲', body, bar, OUTLINE_JS)
    out_path.write_text(html_text, encoding='utf-8')

    ins = inspect_html(html_text, ['outline-card'])
    assert len(ins.containers) == 20, len(ins.containers)
    for c, (_, cid, chunks) in zip(cards, ins.containers):
        assert cid == c['id'], (cid, c['id'])
        expected_parts = [c['title']]
        for sq in c['subqs']:
            expected_parts.append(sq['title'])
            for pt in sq['points']:
                for p in pt['paras']:
                    expected_parts.append(strip_bold_markers(p))
        actual = norm(' '.join(chunks))
        expected = norm(' '.join(expected_parts))
        assert actual == expected, (c['id'], '\nACTUAL:\n', actual, '\nEXPECTED:\n', expected)
    verify_links(ins, 'outline', check_pdf_links)

    return {
        'name': 'appendix-1-outline',
        'source_markdown': 'x4/md/appendix-1-outline.md',
        'source_markdown_sha256': hashlib.sha256(md_path.read_bytes()).hexdigest(),
        'html': 'x4/html/appendix-1-outline.html',
        'html_sha256': hashlib.sha256(out_path.read_bytes()).hexdigest(),
        'cards': 20,
        'subquestions': 40,
        'points': total_points,
        'bold_keywords': total_bolds,
        'text_round_trip_exact': True,
        'self_contained': True,
    }


def parse_shizheng(md_path: Path):
    text = md_path.read_text(encoding='utf-8')
    parts = re.split(r'(?m)^## 二、时政补漏加练包 · 答案及简析\s*$', text)
    assert len(parts) == 2, 'Missing answers section in appendix-2-shizheng.md'
    q_part, ans_part = parts[0], parts[1].strip()

    # Extract items (questions and callout boxes) in exact document order
    body_start = re.search(r'(?m)^## 一、时政补漏加练题[^\n]*\n', q_part)
    assert body_start
    stream = q_part[body_start.end():].strip()
    stream = re.sub(r'\n---\s*$', '', stream).strip()

    # Tokenize by ### 第 N 题（单选|多选） or blockquote (> **时政补漏...)
    items = []
    token_re = re.compile(
        r'(?ms)(^### 第 (\d+) 题（(单选|多选)）\s*\n.*?(?=^### 第 \d+ 题|^> \*\*时政补漏|\Z)'
        r'|^> \*\*时政补漏[：:][^\n]+\*\*.*?(?=^### 第 \d+ 题|\Z))'
    )
    callout_idx = 0
    for m in token_re.finditer(stream):
        chunk = m.group(1).strip()
        if chunk.startswith('### '):
            hm = re.match(r'^### 第 (\d+) 题（(单选|多选)）\s*\n(.*)$', chunk, re.S)
            num = int(hm.group(1))
            qtype = hm.group(2)
            raw_body = hm.group(3).strip()
            opt_matches = list(re.finditer(r'(?m)^\*\*([ABCD])\.\*\*\s+', raw_body))
            assert [o.group(1) for o in opt_matches] == list('ABCD'), (num, [o.group(1) for o in opt_matches])
            stem = re.sub(r'(?m)  +$', '', raw_body[:opt_matches[0].start()].strip())
            options = [
                f"{o.group(1)}. {raw_body[o.end():opt_matches[i + 1].start() if i < 3 else len(raw_body)].strip()}"
                for i, o in enumerate(opt_matches)
            ]
            items.append({
                'kind': 'question',
                'number': num,
                'qtype': qtype,
                'stem': stem,
                'options': options,
            })
        else:
            callout_idx += 1
            lines = [re.sub(r'^>\s?', '', ln).rstrip() for ln in chunk.splitlines()]
            title_m = re.match(r'^\*\*(.+)\*\*$', lines[0].strip())
            assert title_m, lines[0]
            title = title_m.group(1).strip()
            rest = '\n'.join(lines[1:]).strip()
            paras = [p.strip() for p in re.split(r'\n\s*\n', rest) if p.strip()]
            items.append({
                'kind': 'callout',
                'index': callout_idx,
                'title': title,
                'paras': paras,
            })

    q_nums = [it['number'] for it in items if it['kind'] == 'question']
    assert q_nums == list(range(1, 18)), q_nums
    assert callout_idx == 2, callout_idx

    # Parse answers
    answers = []
    ans_re = re.compile(r'(?ms)^(\d+)\.\s+\*\*答案\*\*[：:]\s*([ABCD]+)(.*?)(?=^\d+\.\s+\*\*答案\*\*|\Z)')
    for am in ans_re.finditer(ans_part):
        num = int(am.group(1))
        key = am.group(2).strip()
        tail = am.group(3).strip()
        analysis = ''
        if tail:
            an_m = re.match(r'^\*\*简析\*\*[：:]\s*(.+)$', tail, re.S)
            assert an_m, (num, tail)
            analysis = norm(an_m.group(1))
        answers.append({'number': num, 'key': key, 'analysis': analysis})
    assert [a['number'] for a in answers] == list(range(1, 18)), [a['number'] for a in answers]
    return items, answers


def build_shizheng(check_pdf_links=False):
    md_path = X4 / 'md/appendix-2-shizheng.md'
    items, answers = parse_shizheng(md_path)

    nav_html = (
        '<nav>'
        '<a href="appendix-1-outline.html">← 附录一：背诵提纲</a>'
        '<a href="index.html">四套目录</a>'
        '</nav>'
    )
    bar = (
        '<div class="appbar screen-only">'
        + nav_html
        + '<div class="toolbar">'
        + '<button type="button" onclick="window.print()">打印练习卷</button>'
        + '<button type="button" aria-pressed="false" id="answer-toggle" '
        + 'onclick="const on=document.body.classList.toggle(\'hide-answers\');'
        + 'this.setAttribute(\'aria-pressed\',on);'
        + 'this.textContent=on?\'显示答案及简析\':\'隐藏答案及简析\'">隐藏答案及简析</button>'
        + '<a href="../md/appendix-2-shizheng.md">Markdown</a>'
        + '</div></div>'
    )

    body = (
        '<header><h1>2027考研政治终极预测4套卷 · 附录二</h1>'
        '<p class="subtitle">时政补漏加练包</p>'
        '<div class="meta"><span>单选 7 题 · 多选 10 题（共 17 题）</span>'
        '<span>时政补漏 2 篇</span><span>附答案及简析</span></div></header>'
    )

    qnav_links = []
    for i in range(1, 18):
        qnav_links.append(f'<a href="#q{i}">{i}</a>')
        if i == 4:
            qnav_links.append('<a href="#callout-1">补1</a>')
        if i == 11:
            qnav_links.append('<a href="#callout-2">补2</a>')
    qnav_links.append('<a href="#answers">答</a>')
    body += '<nav class="qnav screen-only" aria-label="题号导航">' + ''.join(qnav_links) + '</nav>'

    body += '<h2 id="part-1">一、时政补漏加练题</h2><p class="instruction">共17小题（单选7题、多选10题），穿插2篇「时政补漏」知识卡。答案及简析附于卷末，可按需在顶部栏隐藏后打印纯题卷。</p>'

    for it in items:
        if it['kind'] == 'question':
            n = it['number']
            body += (
                f'<article class="question" id="q{n}">'
                f'<p class="stem"><strong class="question-number">{n}. </strong>'
                f'<span class="qtype-badge">{E(it["qtype"])}</span>'
                f'<span class="source-copy">{E(it["stem"])}</span></p>'
                '<ol class="options">'
                + ''.join(f'<li class="source-copy">{E(o)}</li>' for o in it['options'])
                + '</ol></article>'
            )
        else:
            ps = []
            for p in it['paras']:
                m_idx = re.match(r'^\*\*(【\d+】)\*\*\s*(.+)$', p, re.S)
                if m_idx:
                    ps.append(
                        f'<p class="source-copy"><span class="callout-idx">{E(m_idx.group(1))}</span> '
                        f'{render_inline_bold(m_idx.group(2))}</p>'
                    )
                else:
                    ps.append(f'<p class="source-copy">{render_inline_bold(p)}</p>')
            body += (
                f'<aside class="callout-box" id="callout-{it["index"]}">'
                f'<h3 class="callout-title source-copy">{E(it["title"])}</h3>'
                + ''.join(ps)
                + '</aside>'
            )

    # Answers section
    ans_rows = []
    for a in answers:
        row = (
            f'<li class="answer-item" id="ans-{a["number"]}">'
            f'<div class="answer-head"><strong class="question-number">{a["number"]}. </strong>'
            f'<span class="answer-tag">答案</span>'
            f'<span class="answer-key source-copy">{E(a["key"])}</span></div>'
        )
        if a['analysis']:
            row += (
                '<div class="answer-analysis">'
                '<span class="answer-tag">简析</span>'
                f'<span class="source-copy">{E(a["analysis"])}</span></div>'
            )
        row += '</li>'
        ans_rows.append(row)

    body += (
        '<section class="answers-section" id="answers">'
        '<h2>时政补漏加练包 · 答案及简析</h2>'
        '<ol class="answer-list">' + ''.join(ans_rows) + '</ol>'
        '</section>'
    )

    body += (
        '<footer><p>根据已完成逐页双轮视觉校对的附录原卷 Markdown 排版。题干、选项、补漏文本、答案与简析与 Markdown 逐字核验一致。</p>'
        '<p><a href="../pdf/appendix-2-shizheng.pdf">排版 PDF</a> · '
        '<a href="../scripts/audit/appendix-audit.md">校对记录</a></p>'
        + nav_html
        + '</footer>'
    )

    out_path = OUT / 'appendix-2-shizheng.html'
    html_text = shell('2027考研政治终极预测4套卷 · 附录二 时政补漏加练包', body, bar, SHIZHENG_JS)
    out_path.write_text(html_text, encoding='utf-8')

    # Strict round-trip verification
    ins = inspect_html(html_text, ['question', 'callout-box', 'answer-item'])
    q_containers = [c for c in ins.containers if c[0] == 'question']
    c_containers = [c for c in ins.containers if c[0] == 'callout-box']
    a_containers = [c for c in ins.containers if c[0] == 'answer-item']

    q_items = [it for it in items if it['kind'] == 'question']
    assert len(q_containers) == 17 and ins.option_li_count == 68
    for it, (_, cid, chunks) in zip(q_items, q_containers):
        assert cid == f'q{it["number"]}'
        actual = norm(' '.join(chunks))
        expected = norm(it['stem'] + ' ' + ' '.join(it['options']))
        assert actual == expected, (it['number'], actual, expected)

    c_items = [it for it in items if it['kind'] == 'callout']
    assert len(c_containers) == 2
    for it, (_, cid, chunks) in zip(c_items, c_containers):
        assert cid == f'callout-{it["index"]}'
        actual = norm(' '.join(chunks))
        expected = norm(it['title'] + ' ' + ' '.join(strip_bold_markers(p) for p in it['paras']))
        assert actual == expected, (it['index'], actual, expected)

    assert len(a_containers) == 17
    for a, (_, cid, chunks) in zip(answers, a_containers):
        assert cid == f'ans-{a["number"]}'
        actual = norm(' '.join(chunks))
        expected = norm(a['key'] + (' ' + a['analysis'] if a['analysis'] else ''))
        assert actual == expected, (a['number'], actual, expected)

    verify_links(ins, 'shizheng', check_pdf_links)

    return {
        'name': 'appendix-2-shizheng',
        'source_markdown': 'x4/md/appendix-2-shizheng.md',
        'source_markdown_sha256': hashlib.sha256(md_path.read_bytes()).hexdigest(),
        'html': 'x4/html/appendix-2-shizheng.html',
        'html_sha256': hashlib.sha256(out_path.read_bytes()).hexdigest(),
        'questions': 17,
        'single_choice': sum(1 for it in q_items if it['qtype'] == '单选'),
        'multi_choice': sum(1 for it in q_items if it['qtype'] == '多选'),
        'option_labels': 68,
        'callout_boxes': 2,
        'answers': 17,
        'brief_analyses': sum(1 for a in answers if a['analysis']),
        'text_round_trip_exact': True,
        'self_contained': True,
    }


def main():
    check_pdf_links = '--check-pdf-links' in sys.argv
    base_css_ref = (ROOT / 'tools/papers/exam.css').read_text(encoding='utf-8')
    for token in ['--font-serif', '--font-hei']:
        assert re.search(token + r':[^;]+;', CSS)[0] == re.search(token + r':[^;]+;', base_css_ref)[0]
    assert '-webkit-text-stroke' not in CSS

    OUT.mkdir(parents=True, exist_ok=True)
    r1 = build_outline(check_pdf_links=check_pdf_links)
    r2 = build_shizheng(check_pdf_links=check_pdf_links)
    report = {
        'source_pdf': 'x4/pdf/附录.pdf',
        'source_pdf_sha256': hashlib.sha256((X4 / 'pdf/附录.pdf').read_bytes()).hexdigest(),
        'template': 'x8/scripts/exam.css + tools/papers/exam.js',
        'font_families_unchanged': True,
        'ink': '#000',
        'body_weight': 500,
        'screen_body_px': 16,
        'print_body_pt': 11,
        'artificial_stroke': False,
        'documents': [r1, r2],
    }
    (X4 / 'scripts/appendix-verification.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    print(
        f"Built 2 appendix HTML docs: outline ({r1['cards']} cards, {r1['subquestions']} subqs, "
        f"{r1['points']} points, {r1['bold_keywords']} bolds); "
        f"shizheng ({r2['questions']} questions, {r2['callout_boxes']} callouts, {r2['answers']} answers). "
        "Exact text round-trip passed."
    )


if __name__ == '__main__':
    main()
