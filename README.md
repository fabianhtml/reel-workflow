# Reel Workflow

Open source toolkit for turning Whisper transcripts into a reusable multi-video workflow, with optional Codex skills versioned inside the repository.

## License

This project is released under the MIT license. See [LICENSE](LICENSE).

## What is in the repo

- Python package and CLI for transcript normalization
- editorial profiles for different reel shapes
- versioned Codex skills under `codex-skills/`
- setup script for first-time local installation
- tests and example `project.md`

## Quickstart

Clone the repository and run:

```bash
./scripts/setup.sh
```

That setup does this:

- creates `.venv`
- syncs the local environment with `uv sync`
- installs the versioned Codex skills into your local Codex home

By default the local skill destination is:

- `$CODEX_HOME/skills` if `CODEX_HOME` is set
- `~/.codex/skills` otherwise

After setup, restart Codex so it detects the installed skills.

## Optional setup flags

```bash
./scripts/setup.sh --transcriber stable-ts
./scripts/setup.sh --transcriber mlx-whisper --install-ffmpeg
./scripts/setup.sh --python 3.12
./scripts/setup.sh --skip-skills
```

Notes:

- `stable-ts` is installed inside the uv-managed `.venv`
- `mlx-whisper` is installed with `uv` when available
- `ffmpeg` is required for final cuts and can be auto-installed on macOS when Homebrew is available

## Portable Codex skills

The repository includes these portable skills:

- `init-reel-project`
- `run-reel-project`

They are versioned in [codex-skills](codex-skills/README.md) and can be installed manually with:

```bash
uv run python scripts/install_codex_skills.py
```

So yes: with this repository layout and setup flow, the skills can be installed locally for each user from the repo itself.

## Core CLI

Normalize a transcript:

```bash
uv run reel-workflow normalize VIDEO.json --profile testimonial
```

Inspect blocks:

```bash
uv run reel-workflow inspect VIDEO_manifest.json --view chunks
```

Generate a blueprint:

```bash
uv run reel-workflow blueprint testimonial --title "Video 01"
```

Legacy flat word export still works:

```bash
uv run python extract_timestamps.py VIDEO.json
```

## Project contract

The recommended workflow is to keep project intent in Markdown and execution in the CLI.

See:

- example project contract: [examples/project.example.md](examples/project.example.md)
- detailed workflow: [workflow.md](workflow.md)

## Repository layout

```text
codex-skills/
examples/
scripts/
src/reel_workflow/
tests/
extract_timestamps.py
workflow.md
```

## Development

```bash
uv run python -m unittest discover -s tests
```
