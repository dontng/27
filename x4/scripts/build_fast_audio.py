#!/usr/bin/env python3
"""Render the existing x4 oral scripts as chaptered MP3s with offline Kokoro."""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
import sherpa_onnx as sherpa

FAST = Path(__file__).resolve().parents[1] / "analysis" / "fast"
VOICE = "zf_001"
SPEAKER = 3
SPEED = 0.94
GAP_SECONDS = 1.8
TOPICS = {34: "马原", 35: "新思想", 36: "史纲", 37: "思法", 38: "当代"}


def read_questions(path):
    source = path.read_text(encoding="utf-8")
    _, header, body = source.split("\n\n", 2)
    if not header.startswith("【肖四分析题口播"):
        raise ValueError(f"Unexpected header: {path}")
    questions = re.split(r"\n\s*---\s*\n", body.strip())
    if len(questions) != 8:
        raise ValueError(f"Expected eight questions in {path}")
    # The older fast script conflated the two meetings. Match the reviewed q36.
    if path.name == "q36-voice.txt":
        old = "以十一届三中全会为标志开启改革开放，制定了“一个中心、两个基本点”的基本路线。"
        new = "十一届三中全会开启改革开放新时期，党的十三大完整概括了“一个中心、两个基本点”的基本路线。"
        questions[1] = questions[1].replace(old, new)
    if path.name == "q38-voice.txt":
        questions[0] = questions[0].replace("APEC", "亚太经合组织")
    return questions


def load_model(path, threads):
    def model_file(name):
        return str(path / name)

    kokoro = sherpa.OfflineTtsKokoroModelConfig(
        model=model_file("model.int8.onnx"),
        voices=model_file("voices.bin"),
        tokens=model_file("tokens.txt"),
        data_dir=model_file("espeak-ng-data"),
        lexicon=",".join(model_file(f"lexicon-{language}.txt") for language in ("us-en", "zh")),
        lang="zh",
    )
    return sherpa.OfflineTts(sherpa.OfflineTtsConfig(
        model=sherpa.OfflineTtsModelConfig(kokoro=kokoro, num_threads=threads),
        rule_fsts=",".join(model_file(f"{name}-zh.fst") for name in ("phone", "number", "date")),
    ))


def question_audio(tts, question):
    paragraphs = [line.strip() for line in question.splitlines() if line.strip()]
    clips = []
    for paragraph in paragraphs:
        audio = tts.generate(paragraph, sid=SPEAKER, speed=SPEED)
        samples = np.asarray(audio.samples, dtype=np.float32)
        if not samples.size or not np.isfinite(samples).all() or np.max(np.abs(samples)) < 0.001:
            raise RuntimeError(f"Empty or invalid synthesized paragraph: {paragraph[:30]}")
        clips.append(samples)
    return np.concatenate(clips)


def encode(output, samples, sample_rate, title, chapters):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        source, tags = tmp / "speech.wav", tmp / "chapters.txt"
        pcm = (np.clip(samples, -1, 1) * 32767).astype("<i2")
        with wave.open(str(source), "wb") as wav:
            wav.setparams((1, 2, sample_rate, len(pcm), "NONE", ""))
            wav.writeframes(pcm.tobytes())
        metadata = [";FFMETADATA1", f"title={title}", "artist=Kokoro"]
        for chapter in chapters:
            metadata.extend([
                "[CHAPTER]", "TIMEBASE=1/1000", f"START={chapter['start_ms']}",
                f"END={chapter['end_ms']}", f"title={chapter['title']}",
            ])
        tags.write_text("\n".join(metadata) + "\n", encoding="utf-8")
        subprocess.run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(source),
            "-f", "ffmetadata", "-i", str(tags), "-map_metadata", "1", "-map_chapters", "1",
            "-af", "loudnorm=I=-18:TP=-1.5:LRA=9", "-ar", str(sample_rate), "-ac", "1",
            "-c:a", "libmp3lame", "-b:a", "48k", "-id3v2_version", "3", str(output),
        ], check=True)


def build_topic(tts, number, output, qc_dir):
    path = FAST / "voice" / f"q{number}-voice.txt"
    rate = tts.sample_rate
    gap = np.zeros(round(GAP_SECONDS * rate), dtype=np.float32)
    chunks, chapters = [], []
    position = 0
    for index, question in enumerate(read_questions(path)):
        samples = question_audio(tts, question)
        title = f"第{index // 2 + 1}套 第{index % 2 + 1}问"
        start, end = round(position / rate * 1000), round((position + len(samples)) / rate * 1000)
        chapters.append({"title": title, "start_ms": start, "end_ms": end})
        chunks.extend((samples, gap))
        position += len(samples) + len(gap)
        if qc_dir:
            (qc_dir / f"q{number}-{index + 1}.txt").write_text(question, encoding="utf-8")
        if number == 35 and index == 0:
            preview = np.concatenate((samples, np.zeros(rate // 3, dtype=np.float32)))
            encode(output / "q35-preview.mp3", preview, rate, f"肖四35题试听 {title}", [])
        print(f"q{number} {title}: {(end - start) / 1000:.1f}s", flush=True)
    final = np.concatenate(chunks[:-1])
    encode(output / f"q{number}.mp3", final, rate, f"肖四{number}题 {TOPICS[number]}", chapters)
    return {
        "file": f"q{number}.mp3",
        "source": str(path.relative_to(FAST)),
        "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "chapters": chapters,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("--output", type=Path, default=FAST / "audio")
    parser.add_argument("--threads", type=int, default=3)
    parser.add_argument("--topic", type=int, choices=TOPICS, action="append")
    parser.add_argument("--qc-dir", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.qc_dir:
        args.qc_dir.mkdir(parents=True, exist_ok=True)
    tts = load_model(args.model_dir, args.threads)
    tracks = [build_topic(tts, number, args.output, args.qc_dir) for number in (args.topic or TOPICS)]
    manifest = {"model": "Kokoro v1.1-zh INT8", "voice": VOICE, "speaker_id": SPEAKER,
                "speed": SPEED, "gap_seconds": GAP_SECONDS, "tracks": tracks}
    (args.output / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
