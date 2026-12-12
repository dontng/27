#!/usr/bin/env python3
"""Extract plain text and manifest metadata from ten-pages/sources/*.docx.

Reads Word 2007+ OOXML word/document.xml, computes SHA256 checksums, writes
ten-pages/manifest.json, and outputs plain UTF-8 .txt files into
ten-pages/_raw/ (gitignored) for downstream note generation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

ORIGINAL_NAMES = {
    "01": "01.【十页纸】分析题开班课-新增一面讲解(bed8)「公众号：猴子考研」免费分享.docx",
    "02": "02.马政经版块精讲「公众号：猴子考研」免费分享.docx",
    "03": "03.政经真题全解析「公众号：猴子考研」免费分享.docx",
    "04": "04.政经真题全解析-2「公众号：猴子考研」免费分享.docx",
    "05": "05.【十页纸】时政重点九面-1「公众号：猴子考研」免费分享.docx",
    "06": "06.【十页纸】分析题【前三页】「公众号：猴子考研」免费分享.docx",
    "07": "07.【十页纸】时政重点九面-2「公众号：猴子考研」免费分享.docx",
    "08": "08.【十页纸】分析题【中四页】「公众号：猴子考研」免费分享.docx",
    "09": "09-十页纸-分析题后三页.docx",
}

NOTE_SLUGS = {
    "01": "01-选择题-新增一面讲解.md",
    "02": "02-选择题-马政经版块精讲.md",
    "03": "03-选择题-政经真题全解析-1.md",
    "04": "04-选择题-政经真题全解析-2.md",
    "05": "05-选择题-时政重点九面-1.md",
    "06": "06-分析题-前三页-马原34题.md",
    "07": "07-选择题-时政重点九面-2.md",
    "08": "08-分析题-中四页-习概35与史纲36.md",
    "09": "09-分析题-后三页-思法37与当代38.md",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_ooxml_paragraphs(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as zf:
        root = ET.fromstring(zf.read("word/document.xml"))
    paras: list[str] = []
    for para in root.findall(".//w:p", NS):
        text = "".join(t.text for t in para.findall(".//w:t", NS) if t.text).strip()
        if text:
            paras.append(text)
    return paras


def split_long_transcript(paras: list[str]) -> list[str]:
    out: list[str] = []
    for p in paras:
        if len(p) <= 200:
            out.append(p)
            continue
        parts = re.split(r"(?<=[。？！])", p)
        buf = ""
        for part in parts:
            part = part.strip()
            if not part:
                continue
            buf += part
            if len(buf) >= 120:
                out.append(buf)
                buf = ""
        if buf:
            out.append(buf)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract ten-pages Word transcripts.")
    parser.add_argument(
        "--sources-dir",
        type=Path,
        default=Path("ten-pages/sources"),
        help="Directory containing source .docx files",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("ten-pages/_raw"),
        help="Directory to write extracted UTF-8 .txt files",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("ten-pages/manifest.json"),
        help="Path to write manifest JSON",
    )
    args = parser.parse_args()

    sources = sorted(
        p for p in args.sources_dir.iterdir()
        if p.is_file() and p.suffix.lower() in {".doc", ".docx"}
    )
    if not sources:
        raise SystemExit(f"No .doc/.docx files found in {args.sources_dir}")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    for src in sources:
        m = re.match(r"^(\d{2})-", src.name)
        if not m:
            raise ValueError(f"Expected NN- prefix in filename: {src.name}")
        lec_id = m.group(1)
        raw_paras = extract_ooxml_paragraphs(src)
        lines = split_long_transcript(raw_paras)
        text = "\n".join(lines) + "\n"
        out_path = args.out_dir / f"{lec_id}.txt"
        out_path.write_text(text, encoding="utf-8")
        note_name = NOTE_SLUGS.get(lec_id, f"{lec_id}.md")
        note = args.manifest.parent / "notes" / note_name
        entries.append(
            {
                "lecture": lec_id,
                "source_file": f"sources/{src.name}",
                "original_filename": ORIGINAL_NAMES.get(lec_id, src.name),
                "note_file": f"notes/{note_name}" if note.is_file() else None,
                "sha256": sha256_file(src),
                "bytes": src.stat().st_size,
                "raw_paragraphs": len(raw_paras),
                "extracted_lines": len(lines),
                "chars": sum(len(x) for x in raw_paras),
            }
        )

    entries.sort(key=lambda x: x["lecture"])
    manifest = {
        "schema_version": 1,
        "extractor": "ten-pages/scripts/extract_ten_pages.py",
        "source_dir": str(args.sources_dir),
        "count": len(entries),
        "files": entries,
    }
    args.manifest.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Extracted {len(entries)} files -> {args.out_dir} and wrote {args.manifest}")
    for e in entries:
        print(f"  {e['lecture']}: {e['chars']} chars ({e['extracted_lines']} lines) [{e['sha256'][:12]}]")


if __name__ == "__main__":
    main()
