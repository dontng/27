#!/usr/bin/env python3
"""Build fast-read analysis HTML & ChatGPT Plus voice scripts from x4/analysis/fast/*.md."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib
import html
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
X4 = ROOT / 'x4'
FAST_DIR = X4 / 'analysis/fast'
VOICE_DIR = FAST_DIR / 'voice'
OUT_HTML = X4 / 'html/fast-analysis.html'

BASE_CSS = (ROOT / 'x8/scripts/exam.css').read_text(encoding='utf-8')
EXTRA_CSS = '''
@media screen {
  html { scroll-padding-top: var(--x4-appbar-height, 0px); }
}

.section-nav {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 10px;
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
  gap: 4px 5px;
}
.section-nav .nav-group-label {
  font-weight: 700;
  color: #1f2328;
  margin-right: 2px;
}
.section-nav a {
  padding: 1px 6px;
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

.slot-header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 8px 16px;
  margin: 30px 0 12px;
  padding-bottom: 5px;
  border-bottom: 1.8px solid #111;
  break-after: avoid;
}
.slot-header h2 {
  margin: 0;
  font: bold 17px/1.45 var(--font-hei);
  letter-spacing: .04em;
}
.copy-btn {
  font: 500 12px/1.4 var(--font-hei);
  padding: 3px 9px;
  border: 1px solid #8c959f;
  border-radius: 4px;
  background: #f6f8fa;
  color: #1f2328;
  cursor: pointer;
}
.copy-btn:hover {
  background: #0969da;
  border-color: #0969da;
  color: #fff;
  filter: none;
}
.copy-btn.copied {
  background: #1a7f37;
  border-color: #1a7f37;
  color: #fff;
}

.fast-card {
  border: 1px solid #444;
  border-radius: 3px;
  margin: 0 0 20px;
  overflow: hidden;
  break-inside: auto;
}
.fast-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px 12px;
  padding: 8px 14px;
  background: #f6f8fa;
  border-bottom: 1px solid #444;
  break-after: avoid;
}
.fast-head h3 {
  margin: 0;
  font: bold 15px/1.5 var(--font-hei);
  color: #000;
}
.fast-body {
  padding: 10px 14px 12px;
}
.fast-prompt {
  font-size: 14.5px;
  line-height: 1.65;
  color: #24292f;
  margin: 0 0 8px;
  text-align: justify;
}
.fast-hook {
  padding: 7px 11px;
  margin: 0 0 10px;
  background: #f6f8fa;
  border-left: 3px solid #111;
  line-height: 1.68;
  text-align: justify;
  break-inside: avoid;
}
.fast-label {
  font-family: var(--font-hei);
  font-weight: 700;
  color: #000;
}
.fast-block {
  margin: 0 0 9px;
  break-inside: avoid;
}
.fast-block:last-child {
  margin-bottom: 0;
}
.fast-block p {
  margin: 0 0 5px;
  text-align: justify;
  line-height: 1.72;
}
.fast-block p:last-child {
  margin-bottom: 0;
}
.kw-list {
  margin: 4px 0 0;
  padding-left: 1.45em;
}
.kw-list > li {
  margin: 0 0 5px;
  line-height: 1.72;
  text-align: justify;
}
.kw-list > li:last-child {
  margin-bottom: 0;
}
.kw-sublist {
  margin: 3px 0 2px;
  padding-left: 1.3em;
  list-style: disc;
}
.kw-sublist li {
  margin: 0 0 3px;
  line-height: 1.68;
}
strong.kw {
  font-weight: 700;
  color: #000;
}
.fast-essay {
  padding: 8px 11px;
  border: 1px dashed #8c959f;
  border-radius: 2px;
  background: #fff;
}
.voice-box {
  margin-top: 10px;
  padding-top: 9px;
  border-top: 1px dashed #666;
  break-inside: avoid;
}
.voice-box p {
  margin: 4px 0 0;
  text-indent: 2em;
  text-align: justify;
  line-height: 1.72;
  color: #111;
}
body.hide-voice .voice-box {
  display: none !important;
}

@media screen {
  body.cloze-mode strong.kw {
    color: transparent;
    background: #e5e7eb;
    border-bottom: 1.5px solid #6b7280;
    border-radius: 2px;
    padding: 0 2px;
    cursor: pointer;
    transition: color .15s, background .15s;
  }
  body.cloze-mode strong.kw:hover,
  body.cloze-mode strong.kw.revealed {
    color: #000;
    background: #fef3c7;
    border-bottom-color: #d97706;
  }
}

@media print {
  .slot-header {
    margin: 5mm 0 2.5mm;
    padding-bottom: 1mm;
    border-bottom: 1.1pt solid #000;
  }
  .slot-header h2 {
    font-size: 12pt;
  }
  .fast-card {
    border: 0.75pt solid #000;
    margin: 0 0 4.5mm;
    overflow: visible;
    break-inside: avoid;
    -webkit-box-decoration-break: clone;
    box-decoration-break: clone;
  }
  .fast-head {
    padding: 1.8mm 3mm;
    background: #f3f4f6;
    border-bottom: 0.75pt solid #000;
  }
  .fast-head h3 {
    font-size: 10.5pt;
  }
  .fast-body {
    padding: 2mm 3mm 2.5mm;
  }
  .fast-prompt {
    font-size: 9.8pt;
    line-height: 1.55;
    margin: 0 0 1.8mm;
    color: #111;
  }
  .fast-hook {
    padding: 1.6mm 2.6mm;
    margin: 0 0 2mm;
    background: #f6f7f8;
    border-left: 2pt solid #000;
    line-height: 1.58;
  }
  .fast-block {
    margin: 0 0 2mm;
  }
  .fast-block p, .kw-list > li, .kw-sublist li, .voice-box p {
    line-height: 1.58;
  }
  .fast-essay {
    padding: 1.8mm 2.6mm;
    border: 0.6pt dashed #666;
  }
  .voice-box {
    margin-top: 2mm;
    padding-top: 1.8mm;
    border-top: 0.6pt dashed #555;
  }
}
'''

CSS = BASE_CSS + EXTRA_CSS

JS = '''
const x4Appbar = document.querySelector('.appbar');
if (x4Appbar) {
  const fitAnchorOffset = () => {
    const offset = x4Appbar.getBoundingClientRect().height + 8;
    document.documentElement.style.setProperty('--x4-appbar-height', offset + 'px');
  };
  fitAnchorOffset();
  new ResizeObserver(fitAnchorOffset).observe(x4Appbar);
}
document.addEventListener('click', (e) => {
  const kw = e.target.closest('strong.kw');
  if (kw && document.body.classList.contains('cloze-mode')) {
    kw.classList.toggle('revealed');
  }
  const btn = e.target.closest('button[data-copy-target]');
  if (btn) {
    const id = btn.getAttribute('data-copy-target');
    const el = document.getElementById(id);
    if (!el) return;
    const text = el.textContent.trim();
    const done = () => {
      const orig = btn.dataset.origLabel || btn.textContent;
      btn.dataset.origLabel = orig;
      btn.textContent = '已复制 ✓';
      btn.classList.add('copied');
      setTimeout(() => { btn.textContent = orig; btn.classList.remove('copied'); }, 1500);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(() => {
        const ta = document.createElement('textarea');
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        ta.remove();
        done();
      });
    } else {
      const ta = document.createElement('textarea');
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      ta.remove();
      done();
    }
  }
});
document.fonts.ready.then(() => { document.body.dataset.ready = 'true'; });
'''

SLOT_META = {
    34: ('马原', '第 34 题 · 马原'),
    35: ('新思想', '第 35 题 · 新思想'),
    36: ('史纲', '第 36 题 · 史纲'),
    37: ('思法', '第 37 题 · 思法'),
    38: ('当代', '第 38 题 · 当代'),
}
CN2NUM = {'一': 1, '二': 2, '三': 3, '四': 4}

VOICE_PROMPT_HEADER = (
    '请原样输出下面这份2027考研政治肖四分析题口播稿，不要增删改字，不要加任何开场白或总结，'
    '方便我直接点击朗读（Read Aloud）按钮按播客节奏听背：\n\n'
)


def E(s: str) -> str:
    return html.escape(s, quote=True)


def norm(s: str) -> str:
    return ' '.join(s.split())


def render_inline(text: str, use_kw_class: bool = True) -> str:
    """Render **bold** and `code` cleanly (including `code` inside **bold**)."""
    parts = re.split(r'(\*\*[^*]+\*\*)', text)
    out = []
    for p in parts:
        if p.startswith('**') and p.endswith('**') and len(p) > 4:
            inner = re.sub(r'`([^`]+)`', lambda m: f'<code>{E(m.group(1))}</code>', E(p[2:-2]))
            cls = ' class="kw"' if use_kw_class else ''
            out.append(f'<strong{cls}>{inner}</strong>')
        else:
            out.append(re.sub(r'`([^`]+)`', lambda m: f'<code>{E(m.group(1))}</code>', E(p)))
    return ''.join(out)


def strip_md(text: str) -> str:
    text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)
    text = re.sub(r'`([^`]+)`', r'\1', text)
    return text


def parse_fast_slot(slot: int):
    path = FAST_DIR / f'q{slot}-fast.md'
    text = path.read_text(encoding='utf-8')
    items = []
    sec_re = re.compile(
        r'(?ms)^## (卷（([一二三四])）第 (\d+) 题 · （([12])）([^\n]+))\n(.*?)(?=^## 卷（|\Z)'
    )
    for m in sec_re.finditer(text):
        full_title = m.group(1).strip()
        paper_cn = m.group(2)
        paper = CN2NUM[paper_cn]
        assert int(m.group(3)) == slot
        sq = int(m.group(4))
        short_title = m.group(5).strip()
        body = re.sub(r'\n---\s*$', '', m.group(6).strip())

        prompt_m = re.search(r'(?m)^- \*\*原卷设问\*\*：(.+)$', body)
        hook_m = re.search(r'(?m)^- \*\*一句话秒懂\*\*：(.+)$', body)
        kw_m = re.search(r'(?ms)^- \*\*附录一必背硬词\*\*：\n(.*?)(?=^- \*\*考场揉材料 1 招\*\*：)', body)
        mat_m = re.search(r'(?m)^- \*\*考场揉材料 1 招\*\*：(.+)$', body)
        essay_m = re.search(r'(?m)^- \*\*考场成品段\*\*：(.+)$', body)
        voice_m = re.search(r'(?ms)^### 🎧 语音口播稿\s*\n(.*)$', body)
        assert all([prompt_m, hook_m, kw_m, mat_m, essay_m, voice_m]), (slot, paper, sq)

        # Parse bullet list under 附录一必背硬词 (supports 1. ... and nested - ...)
        kw_items = []
        for ln in kw_m.group(1).splitlines():
            if not ln.strip():
                continue
            m_top = re.match(r'^\s{2}\d+\.\s+(.+)$', ln)
            m_sub = re.match(r'^\s{4,}-\s+(.+)$', ln)
            if m_top:
                kw_items.append({'text': m_top.group(1).strip(), 'subs': []})
            elif m_sub:
                assert kw_items, (slot, paper, sq, ln)
                kw_items[-1]['subs'].append(m_sub.group(1).strip())
            else:
                raise AssertionError(f'Unexpected keyword line: {ln}')

        voice_paras = []
        for ln in voice_m.group(1).splitlines():
            s = re.sub(r'^>\s?', '', ln).strip()
            if s:
                voice_paras.append(s)
        assert voice_paras, (slot, paper, sq)

        # Verify zero TTS symbol noise
        v_joined = '\n'.join(voice_paras)
        bad = re.findall(r'(\*\*|`|\[|\]|/|【|】|①|②|③|④|❶|❷|❸|❹|\(a\)|（a）)', v_joined)
        assert not bad, (slot, paper, sq, 'TTS symbol noise', bad)

        items.append({
            'id': f'q{slot}-{paper}-{sq}',
            'slot': slot,
            'paper': paper,
            'paper_cn': paper_cn,
            'sq': sq,
            'full_title': full_title,
            'short_title': short_title,
            'prompt': prompt_m.group(1).strip(),
            'hook': hook_m.group(1).strip(),
            'kw_items': kw_items,
            'mat_tip': mat_m.group(1).strip(),
            'essay': essay_m.group(1).strip(),
            'voice_paras': voice_paras,
        })
    assert len(items) == 8, (slot, len(items))
    return items, hashlib.sha256(path.read_bytes()).hexdigest()


def verify_appendix_coverage(all_items):
    """Verify 100% of Appendix I bold phrases (len > 2) appear verbatim in fast cards."""
    app_text = (X4 / 'md/appendix-1-outline.md').read_text(encoding='utf-8')
    by_key = {(it['slot'], it['paper'], it['sq']): it for it in all_items}
    checked = 0
    for m in re.finditer(r'(?ms)^## 卷（([一二三四])）第 (\d+) 题\s*\n(.*?)(?=^## 卷（|\Z)', app_text):
        p, slot = CN2NUM[m.group(1)], int(m.group(2))
        for sm in re.finditer(r'(?ms)^### （([12])）[^\n]+\n(.*?)(?=^### （|\Z)', m.group(3)):
            sq = int(sm.group(1))
            it = by_key[(slot, p, sq)]
            plain_parts = [it['hook'], it['mat_tip'], it['essay']] + it['voice_paras']
            for k in it['kw_items']:
                plain_parts.append(k['text'])
                plain_parts.extend(k['subs'])
            plain = re.sub(r'[（）“”"、，。：]', '', strip_md(' '.join(plain_parts)))
            for kw in re.findall(r'\*\*([^*]+)\*\*', sm.group(2)):
                clean_kw = re.sub(r'[（）“”"、，。：]', '', kw)
                if len(clean_kw) <= 2:
                    continue
                checked += 1
                assert clean_kw in plain, (slot, p, sq, 'Missing Appendix I bold term', kw)
    return checked


class FastHTMLInspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.hrefs = []
        self.external_assets = []
        self.cards = []
        self._stack = []
        self._active_card = None
        self._source_depth = 0
        self._buf = []

    def handle_starttag(self, tag, attrs):
        am = dict(attrs)
        classes = set(am.get('class', '').split())
        if 'id' in am:
            self.ids.add(am['id'])
        if tag == 'a' and 'href' in am:
            self.hrefs.append(am['href'])
        if tag == 'script' and 'src' in am:
            self.external_assets.append(am['src'])
        if tag == 'link' and am.get('rel') == 'stylesheet':
            self.external_assets.append(am.get('href', ''))
        pushed_card = False
        if tag == 'article' and 'fast-card' in classes:
            self._active_card = (am.get('id', ''), [])
            self.cards.append(self._active_card)
            pushed_card = True
        pushed_src = False
        if 'source-copy' in classes and self._active_card is not None:
            self._source_depth += 1
            if self._source_depth == 1:
                self._buf = []
            pushed_src = True
        if tag not in ('br', 'meta', 'img', 'hr', 'input', 'link'):
            self._stack.append((tag, pushed_card, pushed_src))

    def handle_endtag(self, tag):
        if not self._stack:
            return
        _, pushed_card, pushed_src = self._stack.pop()
        if pushed_src:
            self._source_depth -= 1
            if self._source_depth == 0 and self._active_card is not None:
                self._active_card[1].append(''.join(self._buf))
                self._buf = []
        if pushed_card:
            self._active_card = None

    def handle_data(self, data):
        if self._source_depth > 0:
            self._buf.append(data)


def main():
    check_pdf_links = '--check-pdf-links' in sys.argv
    base_css_ref = (ROOT / 'tools/papers/exam.css').read_text(encoding='utf-8')
    for token in ['--font-serif', '--font-hei']:
        assert re.search(token + r':[^;]+;', CSS)[0] == re.search(token + r':[^;]+;', base_css_ref)[0]
    assert '-webkit-text-stroke' not in CSS

    VOICE_DIR.mkdir(parents=True, exist_ok=True)
    all_items = []
    slot_data = {}
    source_hashes = {}
    voice_files = {}

    for slot in range(34, 39):
        items, md_sha = parse_fast_slot(slot)
        slot_data[slot] = items
        all_items.extend(items)
        source_hashes[f'x4/analysis/fast/q{slot}-fast.md'] = md_sha

        # Export pure ChatGPT Plus voice text file
        _, label = SLOT_META[slot]
        blocks = []
        for it in items:
            blocks.append('\n'.join(it['voice_paras']))
        voice_body = (
            VOICE_PROMPT_HEADER
            + f'【肖四分析题口播 · {label}（共 4 套 8 问）】\n\n'
            + '\n\n---\n\n'.join(blocks)
            + '\n'
        )
        vpath = VOICE_DIR / f'q{slot}-voice.txt'
        vpath.write_text(voice_body, encoding='utf-8')
        voice_files[f'x4/analysis/fast/voice/q{slot}-voice.txt'] = {
            'sha256': hashlib.sha256(vpath.read_bytes()).hexdigest(),
            'chars': len(voice_body),
            'questions': len(items),
        }

    checked_keywords = verify_appendix_coverage(all_items)

    nav_html = (
        '<nav>'
        '<a href="index.html">← 四套目录</a>'
        '<a href="fast-audio.html">🎧 随身听 20 首 MP3</a>'
        '<a href="appendix-1-outline.html">附录一原书提纲</a>'
        '<a href="appendix-2-shizheng.html">附录二时政加练</a>'
        '</nav>'
    )
    bar = (
        '<div class="appbar screen-only">'
        + nav_html
        + '<div class="toolbar">'
        + '<button type="button" onclick="window.print()">打印极速版</button>'
        + '<button type="button" aria-pressed="false" id="cloze-toggle" '
        + 'onclick="const on=document.body.classList.toggle(\'cloze-mode\');'
        + 'this.setAttribute(\'aria-pressed\',on);'
        + 'document.querySelectorAll(\'strong.kw.revealed\').forEach(el=>el.classList.remove(\'revealed\'))">'
        + '遮挡／显示采分词</button>'
        + '<button type="button" aria-pressed="false" id="voice-toggle" '
        + 'onclick="const on=document.body.classList.toggle(\'hide-voice\');'
        + 'this.setAttribute(\'aria-pressed\',on);'
        + 'this.textContent=on?\'显示口播稿\':\'隐藏口播稿\'">隐藏口播稿</button>'
        + '<a href="../analysis/fast/README.md">Markdown</a>'
        + '</div></div>'
    )

    body = (
        '<header><h1>2027考研政治终极预测4套卷 · 分析题极速过目版</h1>'
        '<p class="subtitle">基于附录一背诵提纲 × ChatGPT 语音口播稿</p>'
        '<div class="meta"><span>第 34—38 题 × 4 套（共 20 题 · 40 问）</span>'
        '<span>100% 覆盖附录一原书采分词</span><span>一键复制直喂 ChatGPT Plus 朗读</span></div></header>'
    )

    nav_groups = []
    for slot in range(34, 39):
        _, label = SLOT_META[slot]
        links = ''.join(
            f'<a href="#{it["id"]}">卷{it["paper_cn"]}({it["sq"]})</a>'
            for it in slot_data[slot]
        )
        nav_groups.append(
            f'<span class="nav-group"><a class="nav-group-label" href="#slot-{slot}">{label}</a>{links}</span>'
        )
    body += '<nav class="section-nav screen-only" aria-label="极速版题位导航">' + ''.join(nav_groups) + '</nav>'

    hidden_payloads = []
    for slot in range(34, 39):
        _, label = SLOT_META[slot]
        slot_voice_id = f'voice-slot-{slot}'
        slot_voice_txt = (VOICE_DIR / f'q{slot}-voice.txt').read_text(encoding='utf-8')
        hidden_payloads.append(f'<script type="text/plain" id="{slot_voice_id}">{E(slot_voice_txt)}</script>')

        body += (
            f'<div class="slot-header" id="slot-{slot}">'
            f'<h2>{E(label)}（4 套 8 问）</h2>'
            f'<button type="button" class="copy-btn screen-only" data-copy-target="{slot_voice_id}">'
            '复制本题位口播稿（喂 ChatGPT 朗读）</button>'
            '</div>'
        )

        for it in slot_data[slot]:
            q_voice_id = f'voice-{it["id"]}'
            q_voice_txt = VOICE_PROMPT_HEADER + '\n'.join(it['voice_paras'])
            hidden_payloads.append(f'<script type="text/plain" id="{q_voice_id}">{E(q_voice_txt)}</script>')

            kw_lis = []
            for k in it['kw_items']:
                li_html = f'<span class="source-copy">{render_inline(k["text"], True)}</span>'
                if k['subs']:
                    sub_html = ''.join(
                        f'<li class="source-copy">{render_inline(sub, True)}</li>'
                        for sub in k['subs']
                    )
                    li_html += f'<ul class="kw-sublist">{sub_html}</ul>'
                kw_lis.append(f'<li>{li_html}</li>')

            voice_ps = ''.join(f'<p class="source-copy">{E(vp)}</p>' for vp in it['voice_paras'])

            body += (
                f'<article class="fast-card" id="{it["id"]}">'
                f'<div class="fast-head">'
                f'<h3 class="source-copy">{E(it["full_title"])}</h3>'
                f'<button type="button" class="copy-btn screen-only" data-copy-target="{q_voice_id}">复制本问口播稿</button>'
                '</div>'
                '<div class="fast-body">'
                f'<p class="fast-prompt"><span class="fast-label">设问：</span><span class="source-copy">{E(it["prompt"])}</span></p>'
                f'<div class="fast-hook"><span class="fast-label">一句话秒懂：</span><span class="source-copy">{render_inline(it["hook"], False)}</span></div>'
                '<div class="fast-block"><span class="fast-label">附录一必背硬词：</span>'
                f'<ol class="kw-list">{"".join(kw_lis)}</ol></div>'
                f'<div class="fast-block"><p><span class="fast-label">考场揉材料 1 招：</span><span class="source-copy">{render_inline(it["mat_tip"], False)}</span></p></div>'
                f'<div class="fast-block fast-essay"><p><span class="fast-label">考场成品段：</span><span class="source-copy">{E(it["essay"])}</span></p></div>'
                f'<div class="voice-box"><span class="fast-label">🎧 语音口播稿（适合 ChatGPT Plus 朗读）：</span>{voice_ps}</div>'
                '</div></article>'
            )

    body += (
        '<footer><p>基于已完成双轮视觉校对的附录一背诵提纲编写，保留原有 x4/analysis/q34–q38.md 完整长手册不变。</p>'
        '<p><a href="../pdf/fast-analysis.pdf">排版 PDF</a> · '
        '<a href="../analysis/README.md">分析题总入口</a> · '
        '<a href="../analysis/fast/README.md">口播稿说明</a></p>'
        + nav_html
        + '</footer>'
        + ''.join(hidden_payloads)
    )

    html_text = (
        '<!doctype html>\n<html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>2027考研政治终极预测4套卷 · 分析题极速过目版与语音口播稿</title>'
        f'<style>{CSS}</style></head>'
        f'<body>{bar}<main>{body}</main><script>{JS}</script></body></html>\n'
    )
    OUT_HTML.write_text(html_text, encoding='utf-8')

    # Strict round-trip verification
    ins = FastHTMLInspector()
    ins.feed(html_text)
    assert len(ins.cards) == 40, len(ins.cards)
    for it, (cid, chunks) in zip(all_items, ins.cards):
        assert cid == it['id'], (cid, it['id'])
        exp = [it['full_title'], it['prompt'], strip_md(it['hook'])]
        for k in it['kw_items']:
            exp.append(strip_md(k['text']))
            for sub in k['subs']:
                exp.append(strip_md(sub))
        exp.extend([strip_md(it['mat_tip']), it['essay']] + it['voice_paras'])
        assert norm(' '.join(chunks)) == norm(' '.join(exp)), (it['id'], 'round-trip mismatch')
    assert not ins.external_assets, ins.external_assets
    for href in ins.hrefs:
        f, _, anchor = href.partition('#')
        if f:
            if f.startswith('../pdf/') and not check_pdf_links:
                continue
            assert (OUT_HTML.parent / f).exists(), ('fast-analysis', href)
        if not f and anchor:
            assert anchor in ins.ids, ('fast-analysis', href)

    report = {
        'template': 'x8/scripts/exam.css',
        'font_families_unchanged': True,
        'ink': '#000',
        'body_weight': 500,
        'screen_body_px': 16,
        'print_body_pt': 11,
        'artificial_stroke': False,
        'html': 'x4/html/fast-analysis.html',
        'html_sha256': hashlib.sha256(OUT_HTML.read_bytes()).hexdigest(),
        'subquestions': 40,
        'appendix_bold_phrases_verified': checked_keywords,
        'tts_symbol_noise_issues': 0,
        'text_round_trip_exact': True,
        'self_contained': True,
        'source_markdowns': source_hashes,
        'voice_scripts': voice_files,
    }
    (X4 / 'scripts/fast-analysis-verification.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    print(
        f'Built fast-analysis.html (40 subqs, {checked_keywords} Appendix I bold terms 100% covered, '
        '0 TTS symbol issues) + 5 ChatGPT Plus voice scripts. Exact text round-trip passed.'
    )


if __name__ == '__main__':
    main()
