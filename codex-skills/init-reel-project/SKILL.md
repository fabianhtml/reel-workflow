---
name: init-reel-project
description: Create or refresh a Markdown project contract for a multi-video reel workflow. Use when the user wants to start a new video project, define the editorial line, decide how many videos to make, choose target durations, platforms, CTA, source footage, or generate or update a project.md file before transcript and editing work begins.
---

# Init Reel Project

## Overview

Create a `project.md` file that another Codex instance can use as the source of truth for a whole batch of videos. Ask only for the missing high-leverage decisions, then write a concrete contract with reusable fields and per-video deliverables.

## Workflow

1. Find the target workspace.
Prefer the current workspace if it already contains the reel-workflow files such as `pyproject.toml` and `src/reel_workflow/`.
If the current workspace does not look like the project root, ask the user for the target path before writing anything.

2. Check whether `project.md` already exists.
Read the existing file before asking questions.
If a file already exists, preserve confirmed information and only replace placeholders, stale assumptions, or sections the user explicitly wants changed.

3. Ask for the missing decisions in this order:
- what the videos are about
- who they are for
- editorial line or tone
- how many videos are needed
- target duration for each video or duration ranges
- platform and format requirements
- language
- CTA or intended outcome
- source material available

4. Keep the intake tight.
Ask only one or two short follow-ups at a time.
If the user does not know a field yet, write a clear placeholder instead of blocking the workflow.

5. Create or update `project.md` using `assets/project-template.md`.
Follow the field definitions in `references/project-schema.md`.
Fill `deliverables` with one item per requested video.
If only the count is known, create placeholder deliverables with stable ids such as `video-01`, `video-02`, and so on.

6. Map the editorial line to one primary production profile when possible.
Use one of: `testimonial`, `tutorial`, `interview`, `promotional`.
Keep the user's original wording in `editorial_line` even when you infer a `primary_profile`.

7. End by summarizing:
- where `project.md` was written
- which assumptions you made
- which open questions remain
- that `run-reel-project` is the next step once the project brief is approved

## Rules

- Treat `project.md` as the durable contract for the project, not as a scratch note.
- Keep stable machine-readable information in frontmatter and nuanced guidance in the body sections.
- Prefer exact counts and duration ranges over vague wording.
- If the user already knows the angle of each video, encode that in each deliverable entry.
- If the user only knows the total number of videos, create placeholders and leave the angle editable.
- Do not start transcription, normalization, or editing unless the user explicitly asks for execution.

## Output Contract

- Default output path: `project.md` in the project root.
- Use the schema in `references/project-schema.md`.
- Use `assets/project-template.md` as the starting document.
- Make the file understandable without relying on chat history.

## References

- Read `references/project-schema.md` before creating or editing the file.
- Copy the structure from `assets/project-template.md` instead of inventing a new shape.
