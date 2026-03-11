# Run Checklist

Use this checklist to execute a project defined in `project.md`.

## Repository Assumption

Run commands from the reel-workflow repository root, where these files exist:

- `pyproject.toml`
- `src/reel_workflow/`

If the current workspace is not the repo root, ask the user for the correct path.

## Recommended Output Layout

If the workspace does not already define a structure, prefer:

- `source/`
- `transcripts/`
- `manifests/`
- `blueprints/`
- `plans/`
- `exports/`

## Stage 1: Transcription

Use MLX Whisper when available:

```bash
mlx_whisper source/VIDEO.mov \
  --model mlx-community/whisper-large-v3-turbo \
  --language es \
  --output-format json \
  --word-timestamps True
```

Or stable-ts:

```bash
uv run python -m stable_whisper source/VIDEO.mov \
  --model turbo \
  --language Spanish \
  --word_timestamps True \
  -o transcripts/video-01.json
```

## Stage 2: Normalization

```bash
uv run reel-workflow normalize transcripts/video-01.json \
  --profile testimonial \
  -o manifests/video-01_manifest.json \
  --words-output transcripts/video-01_words.json
```

## Stage 3: Chunk Inspection

```bash
uv run reel-workflow inspect manifests/video-01_manifest.json --view chunks
```

Use this output to choose the candidate blocks for each deliverable.

## Stage 4: Blueprint

```bash
uv run reel-workflow blueprint testimonial \
  --title "Video 01" \
  -o blueprints/video-01_blueprint.json
```

## Stage 5: Plan the Edit

Create `plans/<deliverable-id>_plan.md` with:

- chosen source file
- chosen chunks with timestamps
- intended narrative order
- target duration
- notes for subtitles or B-roll

## Stage 6: Cut Commands

Use explicit `ffmpeg` commands when the user asks to produce actual cut instructions:

```bash
ffmpeg -y \
  -ss [INICIO-0.3] \
  -i source/VIDEO.mov \
  -t [DURACION+0.8] \
  -c:v libx264 \
  -c:a aac \
  -preset fast \
  exports/seg1.mp4
```

Then concatenate:

```bash
ffmpeg -y -f concat -safe 0 -i concat.txt -c copy exports/VIDEO_FINAL.mp4
```

## Important Constraint

The current reel-workflow repository does not yet provide a single `run project.md` command.
Read the contract yourself and translate it into the existing repo commands and file layout.
