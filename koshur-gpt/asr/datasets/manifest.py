
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import soundfile as sf


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)

    return digest.hexdigest()


def parse_transcript(path: Path) -> list[dict]:
    segments = []

    with path.open("r", encoding="utf-8-sig") as file:
        reader = csv.reader(file, delimiter="\t")

        for line_number, row in enumerate(reader, start=1):
            if not row or not any(cell.strip() for cell in row):
                continue

            if len(row) < 3:
                continue

            try:
                start = float(row[0].strip())
                end = float(row[1].strip())
            except ValueError:
                continue

            text = "\t".join(row[2:]).strip()

            if not text or not 0 <= start < end:
                continue

            segments.append({
                "line_number": line_number,
                "start": start,
                "end": end,
                "text": text,
            })

    return segments


def build_candidate_manifest(
    source_dir: Path,
    output_path: Path,
    min_duration: float = 1.0,
    max_duration: float = 20.0,
) -> dict:
    source_dir = source_dir.resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    records = []
    rejected = []
    unmatched = []

    wav_paths = sorted(source_dir.glob("*.wav"))

    for wav_path in wav_paths:
        txt_path = wav_path.with_suffix(".txt")

        if not txt_path.exists():
            unmatched.append(wav_path.name)
            continue

        info = sf.info(wav_path)
        audio_duration = info.duration
        audio_hash = sha256_file(wav_path)

        segments = parse_transcript(txt_path)

        for segment in segments:
            duration = segment["end"] - segment["start"]
            reason = None

            if duration < min_duration:
                reason = "too_short"
            elif duration > max_duration:
                reason = "too_long"
            elif segment["end"] > audio_duration:
                reason = "outside_audio"
            elif "<Garbage>" in segment["text"]:
                reason = "garbage_label"

            identity = (
                f"{wav_path.name}:"
                f"{segment['line_number']}:"
                f"{segment['start']}:"
                f"{segment['end']}"
            )

            clip_id = hashlib.sha256(
                identity.encode("utf-8")
            ).hexdigest()[:16]

            record = {
                "id": f"slr122_{clip_id}",
                "source_dataset": "OpenSLR-122",
                "source_audio": str(wav_path),
                "source_audio_sha256": audio_hash,
                "source_transcript": str(txt_path),
                "speaker_id": wav_path.stem.split("_")[0],
                "start_seconds": segment["start"],
                "end_seconds": segment["end"],
                "duration_seconds": round(duration, 6),
                "text_raw": segment["text"],
                "sample_rate": info.samplerate,
                "channels": info.channels,
                "subtype": info.subtype,
                "split": "unassigned",
                "transcript_verified": False,
            }

            if reason:
                rejected.append({
                    "id": record["id"],
                    "source_audio": str(wav_path),
                    "line_number": segment["line_number"],
                    "reason": reason,
                })
            else:
                records.append(record)

    with output_path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(
                record, ensure_ascii=False
            ) + "\n")

    report = {
        "source_audio_files": len(wav_paths),
        "candidate_segments": len(records),
        "rejected_segments": len(rejected),
        "unmatched_audio_files": unmatched,
        "rejections": rejected,
    }

    report_path = output_path.with_suffix(".report.json")
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return report
