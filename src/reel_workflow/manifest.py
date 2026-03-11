"""Normalization logic for Whisper JSON outputs."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .models import TranscriptChunk, TranscriptManifest, TranscriptSegment, WordTimestamp

SENTENCE_ENDINGS = (".", "?", "!")


class ManifestValidationError(ValueError):
    """Raised when the transcript payload cannot support precise editing."""


def _round_timestamp(value: Any) -> float:
    return round(float(value), 2)


def _clean_word(raw_word: Any) -> str:
    return str(raw_word).strip()


def _join_words(words: list[str]) -> str:
    text = " ".join(item for item in words if item)
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = re.sub(r"([¿¡(\[{])\s+", r"\1", text)
    return text.strip()


def _ends_sentence(word: str) -> bool:
    trimmed = word.rstrip("\"'”»)]}")
    return trimmed.endswith(SENTENCE_ENDINGS)


def _flush_chunk(
    chunks: list[TranscriptChunk],
    buffer: list[WordTimestamp],
    boundary_reason: str,
    segment_ids: list[int],
) -> None:
    if not buffer:
        return

    chunks.append(
        TranscriptChunk(
            index=len(chunks),
            start=buffer[0].start,
            end=buffer[-1].end,
            text=_join_words([word.word for word in buffer]),
            boundary_reason=boundary_reason,
            segment_ids=list(segment_ids),
            word_start_index=buffer[0].index,
            word_end_index=buffer[-1].index,
        )
    )
    buffer.clear()
    segment_ids.clear()


def build_chunks(segments: list[TranscriptSegment]) -> list[TranscriptChunk]:
    chunks: list[TranscriptChunk] = []
    buffer: list[WordTimestamp] = []
    segment_ids: list[int] = []

    for segment in segments:
        if not segment.words:
            continue

        for word in segment.words:
            if not buffer or segment_ids[-1] != segment.id:
                segment_ids.append(segment.id)
            buffer.append(word)
            if _ends_sentence(word.word):
                _flush_chunk(chunks, buffer, "punctuation", segment_ids)

        _flush_chunk(chunks, buffer, "segment_end", segment_ids)

    _flush_chunk(chunks, buffer, "eof", segment_ids)
    return chunks


def normalize_whisper_payload(
    payload: dict[str, Any],
    source_path: str,
    editorial_profile: str | None = None,
) -> TranscriptManifest:
    raw_segments = payload.get("segments")
    if not raw_segments:
        raise ManifestValidationError("Input JSON does not contain any segments.")

    segments: list[TranscriptSegment] = []
    words: list[WordTimestamp] = []
    missing_word_segments: list[int] = []

    for segment_index, raw_segment in enumerate(raw_segments):
        raw_words = raw_segment.get("words") or []
        segment_text = str(raw_segment.get("text", "")).strip()

        if not raw_words and segment_text:
            missing_word_segments.append(segment_index)

        segment_words: list[WordTimestamp] = []
        for raw_word in raw_words:
            if "start" not in raw_word or "end" not in raw_word or "word" not in raw_word:
                raise ManifestValidationError(
                    f"Segment {segment_index} has malformed word timestamps."
                )

            word_text = _clean_word(raw_word["word"])
            if not word_text:
                continue

            word = WordTimestamp(
                index=len(words),
                segment_id=segment_index,
                word=word_text,
                start=_round_timestamp(raw_word["start"]),
                end=_round_timestamp(raw_word["end"]),
            )
            segment_words.append(word)
            words.append(word)

        fallback_start = segment_words[0].start if segment_words else raw_segment.get("start", 0)
        fallback_end = segment_words[-1].end if segment_words else raw_segment.get("end", fallback_start)

        segments.append(
            TranscriptSegment(
                id=segment_index,
                start=_round_timestamp(fallback_start),
                end=_round_timestamp(fallback_end),
                text=segment_text or _join_words([word.word for word in segment_words]),
                words=segment_words,
            )
        )

    if missing_word_segments:
        joined = ", ".join(str(item) for item in missing_word_segments[:5])
        raise ManifestValidationError(
            "The transcript is missing word timestamps in segments "
            f"{joined}. Re-run Whisper with word timestamps enabled."
        )

    if not words:
        raise ManifestValidationError(
            "No word timestamps were found. Re-run Whisper with word timestamps enabled."
        )

    chunks = build_chunks(segments)
    transcript_text = _join_words([word.word for word in words])
    duration = max(segments[-1].end, words[-1].end)

    return TranscriptManifest(
        schema_version=1,
        source_path=source_path,
        transcript_text=transcript_text,
        language=payload.get("language"),
        duration=round(duration, 2),
        word_count=len(words),
        segment_count=len(segments),
        editorial_profile=editorial_profile,
        words=words,
        segments=segments,
        chunks=chunks,
    )


def normalize_whisper_file(
    input_path: str | Path,
    editorial_profile: str | None = None,
) -> TranscriptManifest:
    path = Path(input_path)
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    return normalize_whisper_payload(
        payload=payload,
        source_path=str(path),
        editorial_profile=editorial_profile,
    )


def write_manifest(output_path: str | Path, manifest: TranscriptManifest) -> Path:
    path = Path(output_path)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(manifest.to_dict(), handle, ensure_ascii=False, indent=2)
    return path


def load_manifest(input_path: str | Path) -> TranscriptManifest:
    path = Path(input_path)
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    return TranscriptManifest.from_dict(payload)


def manifest_to_words(manifest: TranscriptManifest) -> list[dict[str, Any]]:
    return [
        {
            "word": word.word,
            "start": round(word.start, 2),
            "end": round(word.end, 2),
        }
        for word in manifest.words
    ]
