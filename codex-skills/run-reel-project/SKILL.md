---
name: run-reel-project
description: Execute a Markdown-first multi-video project using the reel-workflow repository and a project.md contract. Use when the user wants to plan, transcribe, normalize, inspect, blueprint, or prepare cut commands for one or more deliverables after the project brief exists.
---

# Run Reel Project

## Overview

Read `project.md`, treat it as the durable source of truth, and translate it into the actual commands and outputs supported by the current reel-workflow codebase. The current CLI does not consume `project.md` directly, so you must interpret the contract and run the existing steps yourself.

## Workflow

1. Find `project.md`.
If it does not exist, stop and ask to run `init-reel-project` first.

2. Confirm the workspace contains the reel-workflow repository.
Look for `pyproject.toml` and `src/reel_workflow/`.
If the current workspace is not the repo root, ask for the correct path before executing project commands.

3. Read the full contract.
Use `references/project-schema.md` if the fields are unclear.
Treat the deliverables list as the work queue.

4. Determine the requested stage.
- If the user wants planning only, create the execution plan without running media commands.
- If source videos exist but transcripts do not, prepare or run transcription commands.
- If transcripts exist, run normalization with the reel-workflow CLI.
- If manifests exist, inspect chunks and create blueprints per deliverable.
- If the user asks for cut instructions, produce explicit `ffmpeg` commands for the chosen chunks.

5. Map the project's editorial wording to a supported profile.
Use `references/profile-mapping.md`.
If a deliverable already sets its own `profile`, prefer that over the project default.

6. Work one deliverable at a time.
Keep outputs separate by deliverable id whenever possible.
Use stable file names such as:
- `transcripts/<deliverable-id>.json`
- `manifests/<deliverable-id>_manifest.json`
- `blueprints/<deliverable-id>_blueprint.json`
- `plans/<deliverable-id>_plan.md`

7. Prefer explicit commands over vague instructions.
Use the current repository commands documented in `references/run-checklist.md`.

8. Report:
- what was run
- what files were created
- what assumptions were made
- what input is still missing before the next stage

## Rules

- Do not rely on memory of the project brief; always re-read `project.md`.
- Do not claim that `project.md` is a first-class CLI input if the repository still requires individual commands.
- If source files or transcripts are missing, stop at the highest completed stage and explain the next concrete step.
- When the editorial line is ambiguous, choose the closest supported profile and state that inference.

## References

- Read `references/project-schema.md` to interpret `project.md`.
- Read `references/profile-mapping.md` to map editorial language to a supported profile.
- Read `references/run-checklist.md` for the concrete repo commands and staging order.
