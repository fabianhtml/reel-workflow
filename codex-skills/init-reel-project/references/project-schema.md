# Project Schema

Use this schema for `project.md`.

## Frontmatter Fields

- `project_name`: Human-readable project or campaign name.
- `project_slug`: Stable short slug for folders and file names.
- `client`: Brand, company, or initiative.
- `topic`: What the video batch is about.
- `audience`: Main audience for the content.
- `editorial_line`: The user's own wording for tone, style, or narrative approach.
- `primary_profile`: One of `testimonial`, `tutorial`, `interview`, `promotional`.
- `language`: Spoken language for the final videos.
- `platforms`: Primary publishing platforms.
- `aspect_ratio`: Format such as `9:16`, `1:1`, or `16:9`.
- `video_count`: Total number of requested videos.
- `duration_seconds.min` and `duration_seconds.max`: Default target duration range.
- `cta`: Main call to action or intended viewer behavior.
- `desired_outcome`: What the batch should achieve overall.
- `source_videos`: List of source files, interviews, or footage paths.
- `deliverables`: One entry per requested video.

## Deliverable Fields

- `id`: Stable identifier such as `video-01`.
- `title`: Working title.
- `angle`: The topic or narrative angle of that specific video.
- `profile`: One of `testimonial`, `tutorial`, `interview`, `promotional`.
- `duration_seconds.min` and `duration_seconds.max`: Target range for that deliverable.
- `platforms`: Optional per-video override if it differs from the project default.
- `cta`: Optional per-video override if it differs from the project default.
- `status`: Use `planned` at initialization time.

## Body Sections

- `## Goal`: Business or communication objective.
- `## Audience Notes`: Details about the intended viewer.
- `## Constraints`: Tone, legal, platform, or brand constraints.
- `## Deliverable Notes`: Free-form notes that do not fit the frontmatter.
- `## Open Questions`: Unknowns that still need confirmation.
