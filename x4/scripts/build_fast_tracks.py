#!/usr/bin/env python3
"""Generate 20 per-question MP3 audio tracks (in Xiao-4 exam order: Paper 1-4 x Q34-Q38)
using Microsoft Edge Neural TTS + ffmpeg, and build an interactive HTML playlist player."""
from pathlib import Path
from urllib.parse import quote
import argparse
import asyncio
import hashlib
import html
import json
import re
import subprocess
import tempfile
import edge_tts

ROOT = Path(__file__).resolve().parents[2]
X4 = ROOT / 'x4'
FAST_DIR = X4 / 'analysis/fast'
AUDIO_DIR = FAST_DIR / 'audio/tracks'
PLAYER_HTML = X4 / 'html/fast-audio.html'
MANIFEST_PATH = AUDIO_DIR / 'manifest.json'

SLOT_SUBJECT = {34: '马原', 35: '新思想', 36: '史纲', 37: '思法', 38: '当代'}
PAPER_CN = {1: '一', 2: '二', 3: '三', 4: '四'}
CN2NUM = {'一': 1, '二': 2, '三': 3, '四': 4}

TRACK_TOPICS = {
    (1, 34): '义乌经验、系统观念与群众首创精神',
    (1, 35): '全面从严治党“三四三”与服务使命任务',
    (1, 36): '长征思想突围与四阶段社会主要矛盾',
    (1, 37): '孙中山爱国主义精神与面对挫折挑战',
    (1, 38): '三次APEC三级跳与深圳中俄美元首会晤',
    (2, 34): '需要与可能相统一、读有字书与无字书',
    (2, 35): '新质生产力与文化赋能经济社会发展',
    (2, 36): '孙中山现代化蓝图与习近平党建思想',
    (2, 37): '革命理想信念与长征红色基因革命道德',
    (2, 38): '防止无规则深渊与高水平对外开放机遇',
    (3, 34): '人与自然生态平衡与光伏羊创新思维',
    (3, 35): '全过程人民民主与坚持党的全面领导',
    (3, 36): '跳出历史周期率两个答案与三代伟大工程',
    (3, 37): '青年人生价值择业观与诚信奋斗友善',
    (3, 38): '中美关系新定位与元首外交民间外交',
    (4, 34): '人工智能两尺度监管与新旧相融辩证法',
    (4, 35): '东西部协作制度优势与经济民生政绩观',
    (4, 36): '长征开创革命新局面与建设世界一流军队',
    (4, 37): '公共空间权利边界与科学立法龙头作用',
    (4, 38): '人工智能开源赋能大国与全球文明对话',
}


def E(s: str) -> str:
    return html.escape(s, quote=True)


def parse_all_questions():
    """Load all 40 sub-questions from x4/analysis/fast/q34..q38-fast.md grouped by (paper, slot)."""
    grouped = {}
    for slot in range(34, 39):
        text = (FAST_DIR / f'q{slot}-fast.md').read_text(encoding='utf-8')
        sec_re = re.compile(
            r'(?ms)^## (卷（([一二三四])）第 (\d+) 题 · （([12])）([^\n]+))\n(.*?)(?=^## 卷（|\Z)'
        )
        for m in sec_re.finditer(text):
            paper = CN2NUM[m.group(2)]
            sq = int(m.group(4))
            short_title = m.group(5).strip()
            body = re.sub(r'\n---\s*$', '', m.group(6).strip())

            hook = re.search(r'(?m)^- \*\*一句话秒懂\*\*：(.+)$', body).group(1).strip()
            kw_raw = re.search(r'(?ms)^- \*\*附录一必背硬词\*\*：\n(.*?)(?=^- \*\*考场揉材料 1 招\*\*：)', body).group(1)
            voice_raw = re.search(r'(?ms)^### 🎧 语音口播稿\s*\n(.*)$', body).group(1)
            voice_paras = [re.sub(r'^>\s?', '', ln).strip() for ln in voice_raw.splitlines() if ln.strip()]
            assert voice_paras, (paper, slot, sq)

            grouped.setdefault((paper, slot), {})[sq] = {
                'short_title': short_title,
                'hook': hook,
                'kw_raw': kw_raw.strip(),
                'voice_paras': voice_paras,
            }
    assert len(grouped) == 20
    for key, val in grouped.items():
        assert sorted(val.keys()) == [1, 2], key
    return grouped


def make_silence(out_wav: Path, seconds: float):
    subprocess.run(
        [
            'ffmpeg', '-y', '-loglevel', 'error',
            '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono',
            '-t', f'{seconds:.2f}',
            '-c:a', 'pcm_s16le', str(out_wav),
        ],
        check=True,
    )


async def synth_segment(text: str, out_mp3: Path, voice: str, rate: str):
    for attempt in range(4):
        try:
            comm = edge_tts.Communicate(text, voice=voice, rate=rate)
            await comm.save(str(out_mp3))
            if out_mp3.exists() and out_mp3.stat().st_size > 500:
                return
        except Exception:
            if attempt == 3:
                raise
            await asyncio.sleep(1.5 * (attempt + 1))


def to_wav(src_mp3: Path, dst_wav: Path):
    subprocess.run(
        [
            'ffmpeg', '-y', '-loglevel', 'error',
            '-i', str(src_mp3),
            '-ar', '24000', '-ac', '1',
            '-c:a', 'pcm_s16le', str(dst_wav),
        ],
        check=True,
    )


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            'ffprobe', '-v', 'error',
            '-show_entries', 'format=duration',
            '-of', 'default=noprint_wrappers=1:nokey=1',
            str(path),
        ],
        text=True,
    ).strip()
    return round(float(out), 2)


async def build_track(track_no: int, paper: int, slot: int, subqs: dict, voice: str, rate: str, force: bool, prev_shas: dict):
    pcn = PAPER_CN[paper]
    subj = SLOT_SUBJECT[slot]
    topic = TRACK_TOPICS[(paper, slot)]
    filename = f'{track_no:02d}-卷{pcn}-第{slot}题-{subj}.mp3'
    out_mp3 = AUDIO_DIR / filename

    # Compute content digest so unchanged tracks can be reused if not --force
    intro_text = f'肖四卷{pcn}，第{slot}题，{subj}：{topic}。'
    script_payload = json.dumps(
        {'intro': intro_text, 'q1': subqs[1]['voice_paras'], 'q2': subqs[2]['voice_paras'], 'voice': voice, 'rate': rate},
        ensure_ascii=False,
    )
    script_sha = hashlib.sha256(script_payload.encode('utf-8')).hexdigest()

    if out_mp3.exists() and not force and prev_shas.get(filename) == script_sha:
        dur = ffprobe_duration(out_mp3)
        return {
            'track': track_no,
            'paper': paper,
            'paper_cn': pcn,
            'slot': slot,
            'subject': subj,
            'topic': topic,
            'filename': filename,
            'rel_path': f'x4/analysis/fast/audio/tracks/{filename}',
            'duration_sec': dur,
            'bytes': out_mp3.stat().st_size,
            'sha256': hashlib.sha256(out_mp3.read_bytes()).hexdigest(),
            'script_sha256': script_sha,
            'q1_title': subqs[1]['short_title'],
            'q2_title': subqs[2]['short_title'],
        }

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        sil_para = tmp / 'sil_para.wav'
        sil_intro = tmp / 'sil_intro.wav'
        sil_subq = tmp / 'sil_subq.wav'
        sil_tail = tmp / 'sil_tail.wav'
        make_silence(sil_para, 0.45)
        make_silence(sil_intro, 0.85)
        make_silence(sil_subq, 1.50)
        make_silence(sil_tail, 1.00)

        segments = [
            ('intro', intro_text, sil_intro),
        ]
        for sq_idx in (1, 2):
            paras = subqs[sq_idx]['voice_paras']
            for pi, ptxt in enumerate(paras):
                is_last_para = (pi == len(paras) - 1)
                if is_last_para:
                    pause = sil_subq if sq_idx == 1 else sil_tail
                else:
                    pause = sil_para
                segments.append((f'q{sq_idx}_p{pi}', ptxt, pause))

        wav_list = []
        for idx, (tag, ptxt, pause_wav) in enumerate(segments):
            seg_mp3 = tmp / f'{idx:02d}_{tag}.mp3'
            seg_wav = tmp / f'{idx:02d}_{tag}.wav'
            await synth_segment(ptxt, seg_mp3, voice=voice, rate=rate)
            to_wav(seg_mp3, seg_wav)
            wav_list.append(seg_wav)
            wav_list.append(pause_wav)

        concat_file = tmp / 'concat.txt'
        concat_file.write_text(
            '\n'.join(f"file '{w.as_posix()}'" for w in wav_list) + '\n',
            encoding='utf-8',
        )

        title_meta = f'{track_no:02d} 卷{pcn}第{slot}题·{subj}（{topic}）'
        subprocess.run(
            [
                'ffmpeg', '-y', '-loglevel', 'error',
                '-f', 'concat', '-safe', '0', '-i', str(concat_file),
                '-c:a', 'libmp3lame', '-b:a', '64k', '-ar', '24000', '-ac', '1',
                '-id3v2_version', '3',
                '-metadata', f'title={title_meta}',
                '-metadata', 'artist=2027肖四分析题随身听',
                '-metadata', f'album=2027肖四分析题·卷{pcn}',
                '-metadata', f'track={track_no}/20',
                str(out_mp3),
            ],
            check=True,
        )

    dur = ffprobe_duration(out_mp3)
    print(f'[{track_no:02d}/20] {filename} ({dur:.1f}s, {out_mp3.stat().st_size // 1024} KB)', flush=True)
    return {
        'track': track_no,
        'paper': paper,
        'paper_cn': pcn,
        'slot': slot,
        'subject': subj,
        'topic': topic,
        'filename': filename,
        'rel_path': f'x4/analysis/fast/audio/tracks/{filename}',
        'duration_sec': dur,
        'bytes': out_mp3.stat().st_size,
        'sha256': hashlib.sha256(out_mp3.read_bytes()).hexdigest(),
        'script_sha256': script_sha,
        'q1_title': subqs[1]['short_title'],
        'q2_title': subqs[2]['short_title'],
    }


def render_inline(text: str) -> str:
    parts = re.split(r'(\*\*[^*]+\*\*)', text)
    out = []
    for p in parts:
        if p.startswith('**') and p.endswith('**') and len(p) > 4:
            inner = re.sub(r'`([^`]+)`', lambda m: f'<code>{E(m.group(1))}</code>', E(p[2:-2]))
            out.append(f'<strong>{inner}</strong>')
        else:
            out.append(re.sub(r'`([^`]+)`', lambda m: f'<code>{E(m.group(1))}</code>', E(p)))
    return ''.join(out)


def fmt_dur(sec: float) -> str:
    s = int(round(sec))
    return f'{s // 60}:{s % 60:02d}'


def build_player_html(tracks: list, grouped: dict, voice: str, rate: str):
    base_css = (ROOT / 'x8/scripts/exam.css').read_text(encoding='utf-8')
    extra_css = '''
.player-dock {
  position: sticky;
  top: var(--x4-appbar-height, 44px);
  z-index: 90;
  background: #f6f8fa;
  border: 1px solid #8c959f;
  border-radius: 6px;
  padding: 12px 16px;
  margin: 0 0 18px;
  box-shadow: 0 2px 8px #00000012;
}
.now-playing {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 6px 12px;
  margin-bottom: 8px;
  font-family: var(--font-hei);
}
.now-title { font-weight: 700; font-size: 15.5px; color: #000; }
.now-meta { font-size: 13px; color: #57606a; }
.player-dock audio { width: 100%; height: 40px; display: block; margin-bottom: 8px; }
.player-controls {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 10px;
  align-items: center;
  font: 13px/1.5 var(--font-hei);
}
.ctrl-btn {
  padding: 4px 10px;
  border: 1px solid #8c959f;
  border-radius: 4px;
  background: #fff;
  color: #1f2328;
  cursor: pointer;
}
.ctrl-btn:hover { background: #e5e7eb; filter: none; }
.ctrl-btn.active { background: #1f2328; border-color: #1f2328; color: #fff; }
.filter-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin: 0 0 14px;
  font: 13px/1.5 var(--font-hei);
}
.track-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.track-row {
  border: 1px solid #d0d7de;
  border-radius: 5px;
  background: #fff;
  overflow: hidden;
}
.track-row.playing {
  border-color: #0969da;
  box-shadow: 0 0 0 1px #0969da inset;
}
.track-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 9px 12px;
  cursor: pointer;
  font-family: var(--font-hei);
}
.track-head:hover { background: #f6f8fa; }
.track-left { display: flex; align-items: baseline; gap: 8px; flex-wrap: wrap; min-width: 0; }
.track-no {
  font-weight: 700;
  font-size: 13px;
  padding: 1px 6px;
  border-radius: 3px;
  background: #eaeef2;
  color: #1f2328;
}
.track-row.playing .track-no { background: #0969da; color: #fff; }
.track-name { font-weight: 700; font-size: 14.5px; color: #000; }
.track-topic { font-size: 13.5px; color: #4b5563; }
.track-right { display: flex; align-items: center; gap: 8px; flex-shrink: 0; font-size: 13px; color: #57606a; }
.track-detail {
  display: none;
  padding: 10px 14px 12px;
  border-top: 1px dashed #d0d7de;
  background: #fafbfc;
  font-size: 14.5px;
}
.track-row.open .track-detail { display: block; }
.subq-mini { margin: 0 0 10px; }
.subq-mini:last-child { margin-bottom: 0; }
.subq-mini h4 { margin: 0 0 4px; font: bold 14px/1.5 var(--font-hei); color: #000; }
.subq-hook {
  padding: 5px 9px;
  margin: 0 0 6px;
  background: #fff;
  border-left: 3px solid #111;
  line-height: 1.65;
}
.subq-script p { margin: 3px 0; text-indent: 2em; line-height: 1.68; color: #24292f; }
.dl-link { font-size: 12.5px; text-decoration: none; padding: 2px 7px; border: 1px solid #d0d7de; border-radius: 3px; background: #fff; }
.dl-link:hover { background: #0969da; color: #fff; border-color: #0969da; }
'''

    total_sec = sum(t['duration_sec'] for t in tracks)
    rows_html = []
    tracks_json = []

    for t in tracks:
        subqs = grouped[(t['paper'], t['slot'])]
        src_rel = '../analysis/fast/audio/tracks/' + quote(t['filename'])
        tracks_json.append({
            'track': t['track'],
            'paper': t['paper'],
            'label': f"{t['track']:02d} · 卷{t['paper_cn']} 第{t['slot']}题（{t['subject']}）",
            'topic': t['topic'],
            'dur': fmt_dur(t['duration_sec']),
            'src': src_rel,
        })

        detail_parts = []
        for sq in (1, 2):
            sdata = subqs[sq]
            ps = ''.join(f'<p>{E(vp)}</p>' for vp in sdata['voice_paras'])
            detail_parts.append(
                f'<div class="subq-mini">'
                f'<h4>（{sq}）{E(sdata["short_title"])}</h4>'
                f'<div class="subq-hook"><strong>一句话秒懂：</strong>{render_inline(sdata["hook"])}</div>'
                f'<div class="subq-script">{ps}</div>'
                '</div>'
            )

        rows_html.append(
            f'<div class="track-row" data-track="{t["track"]}" data-paper="{t["paper"]}">'
            f'<div class="track-head" onclick="playTrack({t["track"]}, true)">'
            f'<div class="track-left">'
            f'<span class="track-no">{t["track"]:02d}</span>'
            f'<span class="track-name">卷{t["paper_cn"]} · 第{t["slot"]}题（{t["subject"]}）</span>'
            f'<span class="track-topic">{E(t["topic"])}</span>'
            '</div>'
            '<div class="track-right">'
            f'<span>{fmt_dur(t["duration_sec"])}</span>'
            f'<button type="button" class="ctrl-btn" onclick="event.stopPropagation();toggleDetail({t["track"]})">看稿</button>'
            f'<a class="dl-link" href="{src_rel}" download="{E(t["filename"])}" onclick="event.stopPropagation()">下载MP3</a>'
            '</div></div>'
            f'<div class="track-detail">{"".join(detail_parts)}</div>'
            '</div>'
        )

    nav_html = (
        '<nav>'
        '<a href="index.html">← 四套目录</a>'
        '<a href="fast-analysis.html">极速过目版 HTML</a>'
        '<a href="appendix-1-outline.html">附录一原书提纲</a>'
        '</nav>'
    )
    bar = (
        '<div class="appbar screen-only">'
        + nav_html
        + '<div class="toolbar">'
        + '<a href="../analysis/fast/README.md">说明与口播稿</a>'
        + '</div></div>'
    )

    body = (
        '<header><h1>2027考研政治肖四分析题 · 随身听（20 首）</h1>'
        '<p class="subtitle">按卷一至卷四顺序 · 一道大题一首 MP3</p>'
        f'<div class="meta"><span>共 20 首 · 总时长 {fmt_dur(total_sec)}</span>'
        f'<span>单首约 1.5~2.5 分钟 · 适合工作时单曲循环磨耳朵</span>'
        f'<span>语音引擎：{E(voice)}</span></div></header>'
        '<section class="player-dock">'
        '<div class="now-playing"><span class="now-title" id="now-title">点击下方任意一题开始播放</span>'
        '<span class="now-meta" id="now-meta">支持单曲循环 / 整卷连播 / 语速调节</span></div>'
        '<audio id="audio" controls preload="none"></audio>'
        '<div class="player-controls">'
        '<button type="button" class="ctrl-btn" onclick="stepTrack(-1)">上一题</button>'
        '<button type="button" class="ctrl-btn" onclick="stepTrack(1)">下一题</button>'
        '<button type="button" class="ctrl-btn active" id="mode-btn" onclick="cycleMode()">模式：单曲循环 🔁</button>'
        '<button type="button" class="ctrl-btn" id="speed-btn" onclick="cycleSpeed()">语速：1.0x</button>'
        '<button type="button" class="ctrl-btn" onclick="openCurrentDetail()">展开当前口播稿</button>'
        '</div></section>'
        '<div class="filter-bar">'
        '<button type="button" class="ctrl-btn active" data-filter="0" onclick="filterPaper(0)">全部 20 首</button>'
        '<button type="button" class="ctrl-btn" data-filter="1" onclick="filterPaper(1)">仅卷一（01–05）</button>'
        '<button type="button" class="ctrl-btn" data-filter="2" onclick="filterPaper(2)">仅卷二（06–10）</button>'
        '<button type="button" class="ctrl-btn" data-filter="3" onclick="filterPaper(3)">仅卷三（11–15）</button>'
        '<button type="button" class="ctrl-btn" data-filter="4" onclick="filterPaper(4)">仅卷四（16–20）</button>'
        '</div>'
        '<section class="track-list" id="track-list">' + ''.join(rows_html) + '</section>'
        '<footer><p>全部 20 首单题 MP3 存放在 x4/analysis/fast/audio/tracks/，已写入标准 ID3 标题与曲目号（01/20–20/20），可直接拷贝至手机音乐播放器或车机单曲循环。</p>'
        + nav_html + '</footer>'
    )

    js = f'''
const TRACKS = {json.dumps(tracks_json, ensure_ascii=False)};
const audio = document.getElementById('audio');
const nowTitle = document.getElementById('now-title');
const nowMeta = document.getElementById('now-meta');
const modeBtn = document.getElementById('mode-btn');
const speedBtn = document.getElementById('speed-btn');

const MODES = [
  {{ key: 'single', label: '模式：单曲循环 🔁' }},
  {{ key: 'paper', label: '模式：本卷循环 💿' }},
  {{ key: 'all', label: '模式：顺序连播 ⏭️' }},
];
const SPEEDS = [1.0, 1.15, 1.3, 0.9];
let modeIdx = 0;
let speedIdx = 0;
let currentTrack = 1;
let activeFilter = 0;

function visibleTracks() {{
  return activeFilter === 0 ? TRACKS : TRACKS.filter(t => t.paper === activeFilter);
}}

function playTrack(num, autoplay) {{
  const t = TRACKS.find(x => x.track === num);
  if (!t) return;
  currentTrack = num;
  audio.src = t.src;
  audio.playbackRate = SPEEDS[speedIdx];
  nowTitle.textContent = t.label + ' — ' + t.topic;
  nowMeta.textContent = '时长 ' + t.dur + ' · 语速 ' + SPEEDS[speedIdx] + 'x';
  document.querySelectorAll('.track-row').forEach(el => {{
    el.classList.toggle('playing', Number(el.dataset.track) === num);
  }});
  if (autoplay) audio.play().catch(() => {{}});
}}

function stepTrack(delta) {{
  const list = visibleTracks();
  const idx = Math.max(0, list.findIndex(t => t.track === currentTrack));
  const next = list[(idx + delta + list.length) % list.length];
  playTrack(next.track, true);
}}

function cycleMode() {{
  modeIdx = (modeIdx + 1) % MODES.length;
  modeBtn.textContent = MODES[modeIdx].label;
  modeBtn.classList.toggle('active', true);
}}

function cycleSpeed() {{
  speedIdx = (speedIdx + 1) % SPEEDS.length;
  audio.playbackRate = SPEEDS[speedIdx];
  speedBtn.textContent = '语速：' + SPEEDS[speedIdx] + 'x';
}}

function toggleDetail(num) {{
  const row = document.querySelector(`.track-row[data-track="${{num}}"]`);
  if (row) row.classList.toggle('open');
}}

function openCurrentDetail() {{
  const row = document.querySelector(`.track-row[data-track="${{currentTrack}}"]`);
  if (row) {{
    row.classList.add('open');
    row.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
  }}
}}

function filterPaper(p) {{
  activeFilter = p;
  document.querySelectorAll('.filter-bar button').forEach(b => {{
    b.classList.toggle('active', Number(b.dataset.filter) === p);
  }});
  document.querySelectorAll('.track-row').forEach(el => {{
    el.style.display = (p === 0 || Number(el.dataset.paper) === p) ? '' : 'none';
  }});
}}

audio.addEventListener('ended', () => {{
  const mode = MODES[modeIdx].key;
  if (mode === 'single') {{
    audio.currentTime = 0;
    audio.play().catch(() => {{}});
  }} else if (mode === 'paper') {{
    const cur = TRACKS.find(t => t.track === currentTrack);
    const group = TRACKS.filter(t => t.paper === cur.paper);
    const idx = group.findIndex(t => t.track === currentTrack);
    playTrack(group[(idx + 1) % group.length].track, true);
  }} else {{
    stepTrack(1);
  }}
}});

const x4Appbar = document.querySelector('.appbar');
if (x4Appbar) {{
  const fit = () => document.documentElement.style.setProperty('--x4-appbar-height', (x4Appbar.getBoundingClientRect().height + 8) + 'px');
  fit();
  new ResizeObserver(fit).observe(x4Appbar);
}}
playTrack(1, false);
document.fonts.ready.then(() => {{ document.body.dataset.ready = 'true'; }});
'''

    html_doc = (
        '<!doctype html>\n<html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>2027考研政治肖四分析题 · 随身听（20 首）</title>'
        f'<style>{base_css}\n{extra_css}</style></head>'
        f'<body>{bar}<main>{body}</main><script>{js}</script></body></html>\n'
    )
    PLAYER_HTML.write_text(html_doc, encoding='utf-8')


async def async_main(args):
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    prev_shas = {}
    if MANIFEST_PATH.exists():
        try:
            prev = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
            prev_shas = {t['filename']: t.get('script_sha256') for t in prev.get('tracks', [])}
        except Exception:
            prev_shas = {}
    grouped = parse_all_questions()
    tracks = []
    track_no = 0
    for paper in range(1, 5):
        for slot in range(34, 39):
            track_no += 1
            info = await build_track(
                track_no, paper, slot, grouped[(paper, slot)],
                voice=args.voice, rate=args.rate, force=args.force, prev_shas=prev_shas,
            )
            tracks.append(info)

    total_sec = round(sum(t['duration_sec'] for t in tracks), 2)
    total_bytes = sum(t['bytes'] for t in tracks)
    MANIFEST_PATH.write_text(
        json.dumps(
            {
                'generator': 'x4/scripts/build_fast_tracks.py',
                'engine': 'edge-tts + ffmpeg (64kbps mono 24kHz MP3 with ID3v2 tags)',
                'voice': args.voice,
                'rate': args.rate,
                'pauses_sec': {'after_intro': 0.85, 'between_paragraphs': 0.45, 'between_subquestions': 1.50, 'tail_for_loop': 1.00},
                'track_count': len(tracks),
                'total_duration_sec': total_sec,
                'total_bytes': total_bytes,
                'tracks': tracks,
            },
            ensure_ascii=False,
            indent=2,
        )
        + '\n',
        encoding='utf-8',
    )
    build_player_html(tracks, grouped, args.voice, args.rate)
    print(f'Done: {len(tracks)} MP3 tracks ({total_sec:.1f}s total, {total_bytes / 1024 / 1024:.2f} MB) + x4/html/fast-audio.html', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--voice', default='zh-CN-XiaoxiaoNeural')
    ap.add_argument('--rate', default='+0%')
    ap.add_argument('--force', action='store_true')
    args = ap.parse_args()
    asyncio.run(async_main(args))


if __name__ == '__main__':
    main()
