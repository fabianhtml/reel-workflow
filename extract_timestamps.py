#!/usr/bin/env python3
"""Backward-compatible wrapper for flat word timestamp export."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from reel_workflow.manifest import ManifestValidationError, manifest_to_words, normalize_whisper_file


def default_output_path(input_path: Path) -> Path:
    return input_path.with_name(f"{input_path.stem}_words.json")


def extract_words(input_file: str, output_file: str | None = None) -> list[dict]:
    """Extrae solo palabras con start/end de un JSON Whisper."""
    manifest = normalize_whisper_file(input_file)
    words = manifest_to_words(manifest)

    output_path = Path(output_file) if output_file else default_output_path(Path(input_file))
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(words, handle, ensure_ascii=False, indent=2)

    duration = words[-1]["end"] if words else 0
    print(f"Extraídas {len(words)} palabras ({duration:.1f}s) → {output_path}")
    return words


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="extract_timestamps.py",
        description="Genera un JSON plano de palabras y timestamps desde Whisper JSON.",
    )
    parser.add_argument("input", help="Ruta al JSON Whisper.")
    parser.add_argument("output", nargs="?", help="Ruta del JSON de salida.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        extract_words(args.input, args.output)
    except ManifestValidationError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
