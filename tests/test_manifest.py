from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from reel_workflow.manifest import (
    ManifestValidationError,
    load_manifest,
    manifest_to_words,
    normalize_whisper_file,
    normalize_whisper_payload,
    write_manifest,
)


def sample_payload() -> dict:
    return {
        "language": "es",
        "segments": [
            {
                "id": 0,
                "start": 0.0,
                "end": 1.2,
                "text": "Hola mundo.",
                "words": [
                    {"word": " Hola", "start": 0.0, "end": 0.5},
                    {"word": " mundo.", "start": 0.5, "end": 1.2},
                ],
            },
            {
                "id": 1,
                "start": 1.2,
                "end": 2.3,
                "text": "Ultima frase",
                "words": [
                    {"word": " Ultima", "start": 1.2, "end": 1.7},
                    {"word": " frase", "start": 1.7, "end": 2.3},
                ],
            },
        ],
    }


class ManifestTests(unittest.TestCase):
    def test_normalize_payload_keeps_segments_and_builds_chunks(self) -> None:
        manifest = normalize_whisper_payload(
            sample_payload(),
            source_path="sample.json",
            editorial_profile="testimonial",
        )

        self.assertEqual(manifest.word_count, 4)
        self.assertEqual(manifest.segment_count, 2)
        self.assertEqual(manifest.editorial_profile, "testimonial")
        self.assertEqual(manifest.chunks[0].text, "Hola mundo.")
        self.assertEqual(manifest.chunks[0].boundary_reason, "punctuation")
        self.assertEqual(manifest.chunks[1].text, "Ultima frase")
        self.assertEqual(manifest.chunks[1].boundary_reason, "segment_end")

        words = manifest_to_words(manifest)
        self.assertEqual(words[-1]["word"], "frase")
        self.assertEqual(words[-1]["end"], 2.3)

    def test_missing_word_timestamps_raise_error(self) -> None:
        payload = {
            "segments": [
                {
                    "id": 0,
                    "start": 0.0,
                    "end": 1.0,
                    "text": "Hola mundo",
                }
            ]
        }

        with self.assertRaises(ManifestValidationError):
            normalize_whisper_payload(payload, source_path="broken.json")

    def test_roundtrip_manifest_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "sample.json"
            manifest_path = Path(temp_dir) / "sample_manifest.json"
            input_path.write_text(
                json.dumps(sample_payload(), ensure_ascii=False),
                encoding="utf-8",
            )

            manifest = normalize_whisper_file(input_path)
            write_manifest(manifest_path, manifest)
            loaded = load_manifest(manifest_path)

            self.assertEqual(loaded.transcript_text, "Hola mundo. Ultima frase")
            self.assertEqual(loaded.chunks[-1].text, "Ultima frase")


if __name__ == "__main__":
    unittest.main()
