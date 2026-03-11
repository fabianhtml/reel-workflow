"""Command-line interface for reel workflow tooling."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .manifest import (
    ManifestValidationError,
    load_manifest,
    manifest_to_words,
    normalize_whisper_file,
    write_manifest,
)
from .profiles import build_blueprint, list_profiles, load_profile


def _default_manifest_path(input_path: Path) -> Path:
    return input_path.with_name(f"{input_path.stem}_manifest.json")


def _default_words_path(input_path: Path) -> Path:
    return input_path.with_name(f"{input_path.stem}_words.json")


def _default_blueprint_path(profile_id: str) -> Path:
    return Path(f"{profile_id}_blueprint.json")


def _print_summary(manifest) -> None:
    print(f"Manifest: {manifest.source_path}")
    print(
        "Resumen: "
        f"{manifest.word_count} palabras, "
        f"{manifest.segment_count} segmentos, "
        f"{len(manifest.chunks)} bloques, "
        f"{manifest.duration:.2f}s"
    )
    if manifest.editorial_profile:
        print(f"Perfil editorial: {manifest.editorial_profile}")


def cmd_normalize(args: argparse.Namespace) -> int:
    input_path = Path(args.input)
    manifest_output = Path(args.output) if args.output else _default_manifest_path(input_path)

    try:
        if args.profile:
            load_profile(args.profile)
        manifest = normalize_whisper_file(input_path, editorial_profile=args.profile)
    except (ManifestValidationError, KeyError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    write_manifest(manifest_output, manifest)
    print(f"Guardado manifest: {manifest_output}")
    _print_summary(manifest)

    if args.words_output:
        words_output = Path(args.words_output)
        with words_output.open("w", encoding="utf-8") as handle:
            json.dump(manifest_to_words(manifest), handle, ensure_ascii=False, indent=2)
        print(f"Guardado words: {words_output}")

    return 0


def cmd_inspect(args: argparse.Namespace) -> int:
    manifest = load_manifest(args.input)
    limit = args.limit if args.limit and args.limit > 0 else None

    if args.view == "summary":
        _print_summary(manifest)
        return 0

    if args.view == "chunks":
        rows = manifest.chunks[:limit] if limit else manifest.chunks
        for chunk in rows:
            print(
                f"[{chunk.index:02d}] {chunk.start:7.2f}s -> {chunk.end:7.2f}s "
                f"[{chunk.boundary_reason}] {chunk.text}"
            )
        return 0

    if args.view == "segments":
        rows = manifest.segments[:limit] if limit else manifest.segments
        for segment in rows:
            print(
                f"[{segment.id:02d}] {segment.start:7.2f}s -> {segment.end:7.2f}s "
                f"({len(segment.words)} palabras) {segment.text}"
            )
        return 0

    rows = manifest.words[:limit] if limit else manifest.words
    for word in rows:
        print(
            f"[{word.index:04d}] seg={word.segment_id:02d} "
            f"{word.start:7.2f}s -> {word.end:7.2f}s {word.word}"
        )
    return 0


def cmd_profiles(args: argparse.Namespace) -> int:
    if args.profiles_command == "list":
        for profile in list_profiles():
            print(f"{profile.id}: {profile.name} ({profile.description})")
        return 0

    profile = load_profile(args.profile_id)
    print(json.dumps(profile.to_dict(), ensure_ascii=False, indent=2))
    return 0


def cmd_blueprint(args: argparse.Namespace) -> int:
    try:
        profile = load_profile(args.profile)
    except KeyError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    output_path = Path(args.output) if args.output else _default_blueprint_path(profile.id)
    blueprint = build_blueprint(profile, title=args.title)
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(blueprint, handle, ensure_ascii=False, indent=2)

    print(f"Guardado blueprint: {output_path}")
    print(f"Perfil: {profile.id} ({len(profile.sections)} secciones)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="reel-workflow",
        description="Normaliza transcripciones Whisper y genera assets editoriales reutilizables.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    normalize_parser = subparsers.add_parser(
        "normalize",
        help="Convierte un JSON Whisper en un manifest rico y validado.",
    )
    normalize_parser.add_argument("input", help="Ruta al JSON Whisper.")
    normalize_parser.add_argument(
        "-o",
        "--output",
        help="Ruta del manifest de salida. Default: <input>_manifest.json",
    )
    normalize_parser.add_argument(
        "--profile",
        help="Perfil editorial a adjuntar al manifest.",
    )
    normalize_parser.add_argument(
        "--words-output",
        help="Opcional: exporta además el JSON plano de palabras.",
    )
    normalize_parser.set_defaults(func=cmd_normalize)

    inspect_parser = subparsers.add_parser(
        "inspect",
        help="Inspecciona un manifest normalizado.",
    )
    inspect_parser.add_argument("input", help="Ruta al manifest JSON.")
    inspect_parser.add_argument(
        "--view",
        choices=("summary", "chunks", "segments", "words"),
        default="chunks",
    )
    inspect_parser.add_argument("--limit", type=int, help="Máximo de filas a mostrar.")
    inspect_parser.set_defaults(func=cmd_inspect)

    profiles_parser = subparsers.add_parser(
        "profiles",
        help="Lista o muestra perfiles editoriales.",
    )
    profiles_subparsers = profiles_parser.add_subparsers(
        dest="profiles_command",
        required=True,
    )

    profiles_list_parser = profiles_subparsers.add_parser("list", help="Lista perfiles.")
    profiles_list_parser.set_defaults(func=cmd_profiles)

    profiles_show_parser = profiles_subparsers.add_parser("show", help="Muestra un perfil.")
    profiles_show_parser.add_argument("profile_id", help="ID del perfil.")
    profiles_show_parser.set_defaults(func=cmd_profiles)

    blueprint_parser = subparsers.add_parser(
        "blueprint",
        help="Genera una plantilla de trabajo a partir de un perfil.",
    )
    blueprint_parser.add_argument("profile", help="ID del perfil editorial.")
    blueprint_parser.add_argument("--title", help="Título del blueprint.")
    blueprint_parser.add_argument(
        "-o",
        "--output",
        help="Ruta de salida. Default: <profile>_blueprint.json",
    )
    blueprint_parser.set_defaults(func=cmd_blueprint)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)
