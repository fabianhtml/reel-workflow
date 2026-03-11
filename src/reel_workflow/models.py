"""Shared models for normalized transcripts and editorial profiles."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class DurationRange:
    min_seconds: float
    max_seconds: float

    def to_dict(self) -> dict[str, float]:
        return {
            "min_seconds": round(self.min_seconds, 2),
            "max_seconds": round(self.max_seconds, 2),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DurationRange":
        return cls(
            min_seconds=float(data["min_seconds"]),
            max_seconds=float(data["max_seconds"]),
        )


@dataclass(slots=True)
class WordTimestamp:
    index: int
    segment_id: int
    word: str
    start: float
    end: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "segment_id": self.segment_id,
            "word": self.word,
            "start": round(self.start, 2),
            "end": round(self.end, 2),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "WordTimestamp":
        return cls(
            index=int(data["index"]),
            segment_id=int(data["segment_id"]),
            word=str(data["word"]),
            start=float(data["start"]),
            end=float(data["end"]),
        )


@dataclass(slots=True)
class TranscriptSegment:
    id: int
    start: float
    end: float
    text: str
    words: list[WordTimestamp] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "start": round(self.start, 2),
            "end": round(self.end, 2),
            "text": self.text,
            "words": [word.to_dict() for word in self.words],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TranscriptSegment":
        return cls(
            id=int(data["id"]),
            start=float(data["start"]),
            end=float(data["end"]),
            text=str(data["text"]),
            words=[WordTimestamp.from_dict(word) for word in data.get("words", [])],
        )


@dataclass(slots=True)
class TranscriptChunk:
    index: int
    start: float
    end: float
    text: str
    boundary_reason: str
    segment_ids: list[int]
    word_start_index: int
    word_end_index: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "start": round(self.start, 2),
            "end": round(self.end, 2),
            "text": self.text,
            "boundary_reason": self.boundary_reason,
            "segment_ids": self.segment_ids,
            "word_start_index": self.word_start_index,
            "word_end_index": self.word_end_index,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TranscriptChunk":
        return cls(
            index=int(data["index"]),
            start=float(data["start"]),
            end=float(data["end"]),
            text=str(data["text"]),
            boundary_reason=str(data["boundary_reason"]),
            segment_ids=[int(item) for item in data.get("segment_ids", [])],
            word_start_index=int(data["word_start_index"]),
            word_end_index=int(data["word_end_index"]),
        )


@dataclass(slots=True)
class TranscriptManifest:
    schema_version: int
    source_path: str
    transcript_text: str
    language: str | None
    duration: float
    word_count: int
    segment_count: int
    editorial_profile: str | None
    words: list[WordTimestamp]
    segments: list[TranscriptSegment]
    chunks: list[TranscriptChunk]

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "source_path": self.source_path,
            "transcript_text": self.transcript_text,
            "language": self.language,
            "duration": round(self.duration, 2),
            "word_count": self.word_count,
            "segment_count": self.segment_count,
            "editorial_profile": self.editorial_profile,
            "words": [word.to_dict() for word in self.words],
            "segments": [segment.to_dict() for segment in self.segments],
            "chunks": [chunk.to_dict() for chunk in self.chunks],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TranscriptManifest":
        return cls(
            schema_version=int(data["schema_version"]),
            source_path=str(data["source_path"]),
            transcript_text=str(data.get("transcript_text", "")),
            language=data.get("language"),
            duration=float(data["duration"]),
            word_count=int(data["word_count"]),
            segment_count=int(data["segment_count"]),
            editorial_profile=data.get("editorial_profile"),
            words=[WordTimestamp.from_dict(word) for word in data.get("words", [])],
            segments=[
                TranscriptSegment.from_dict(segment)
                for segment in data.get("segments", [])
            ],
            chunks=[TranscriptChunk.from_dict(chunk) for chunk in data.get("chunks", [])],
        )


@dataclass(slots=True)
class ProfileSection:
    id: str
    label: str
    goal: str
    target_duration: DurationRange
    selection_hints: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "label": self.label,
            "goal": self.goal,
            "target_duration": self.target_duration.to_dict(),
            "selection_hints": self.selection_hints,
        }


@dataclass(slots=True)
class EditorialProfile:
    id: str
    name: str
    description: str
    target_duration: DurationRange
    style_notes: list[str]
    sections: list[ProfileSection]

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "target_duration": self.target_duration.to_dict(),
            "style_notes": self.style_notes,
            "sections": [section.to_dict() for section in self.sections],
        }
