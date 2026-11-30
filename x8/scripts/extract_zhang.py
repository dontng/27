#!/usr/bin/env python3
"""Extract plain text and manifest metadata from x8/zhang/*.doc[x] transcripts.

All 8 source files in x8/zhang/ are Word 2007+ OOXML zip archives (even sets 1-4
which carry a .doc extension). This script reads word/document.xml, computes
SHA256 checksums, writes x8/zhang/manifest.json, and optionally outputs plain
UTF-8 text files for downstream cleaning and note generation.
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

SET_MAP = {
    "第一套": "01",
    "第二套": "02",
    "第三套": "03",
    "第四套": "04",
    "第五套": "05",
    "第六套": "06",
    "第七套": "07",
    "第八套": "08",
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


def detect_set_id(filename: str) -> str:
    for cn, sid in SET_MAP.items():
        if cn in filename:
            return sid
    raise ValueError(f"Cannot determine set number from filename: {filename}")


def split_long_transcript(paras: list[str]) -> list[str]:
    """Sets 1-4 store the whole transcript in 1-2 giant paragraphs; split by sentences for readability."""
    if len(paras) > 20:
        return paras
    out: list[str] = []
    for p in paras:
        # Split on Chinese sentence-ending punctuation while keeping it attached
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
    parser = argparse.ArgumentParser(description="Extract x8/zhang Word transcripts.")
    parser.add_argument(
        "--zhang-dir",
        type=Path,
        default=Path("x8/zhang/sources"),
        help="Directory containing source Word files (default: x8/zhang/sources)",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("x8/zhang/_raw"),
        help="Directory to write extracted raw UTF-8 .txt files (default: x8/zhang/_raw)",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("x8/zhang/manifest.json"),
        help="Path to write manifest JSON (default: x8/zhang/manifest.json)",
    )
    args = parser.parse_args()

    sources = sorted(
        p for p in args.zhang_dir.iterdir()
        if p.is_file() and p.suffix.lower() in {".doc", ".docx"}
    )
    if not sources:
        raise SystemExit(f"No .doc/.docx files found in {args.zhang_dir}")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    for src in sources:
        sid = detect_set_id(src.name)
        raw_paras = extract_ooxml_paragraphs(src)
        lines = split_long_transcript(raw_paras)
        text = "\n".join(lines) + "\n"
        out_path = args.out_dir / f"x8-{sid}.txt"
        out_path.write_text(text, encoding="utf-8")
        entries.append(
            {
                "set": f"x8-{sid}",
                "source_file": src.name,
                "sha256": sha256_file(src),
                "bytes": src.stat().st_size,
                "raw_paragraphs": len(raw_paras),
                "extracted_lines": len(lines),
                "chars": sum(len(x) for x in raw_paras),
            }
        )

    entries.sort(key=lambda x: x["set"])
    manifest = {
        "schema_version": 1,
        "extractor": "x8/scripts/extract_zhang.py",
        "source_dir": str(args.zhang_dir),
        "count": len(entries),
        "files": entries,
    }
    args.manifest.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Extracted {len(entries)} files -> {args.out_dir} and wrote {args.manifest}")
    for e in entries:
        print(f"  {e['set']}: {e['chars']} chars ({e['extracted_lines']} lines) [{e['sha256'][:12]}]")


if __name__ == "__main__":
    main()
