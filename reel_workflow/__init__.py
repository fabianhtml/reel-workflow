"""Local import shim so the package works without installation."""

from __future__ import annotations

from pathlib import Path

_SRC_PACKAGE = Path(__file__).resolve().parent.parent / "src" / "reel_workflow"
__path__ = [str(_SRC_PACKAGE)]

from .manifest import (  # type: ignore[attr-defined]
    ManifestValidationError,
    load_manifest,
    manifest_to_words,
    normalize_whisper_file,
    normalize_whisper_payload,
    write_manifest,
)

__all__ = [
    "ManifestValidationError",
    "load_manifest",
    "manifest_to_words",
    "normalize_whisper_file",
    "normalize_whisper_payload",
    "write_manifest",
]
