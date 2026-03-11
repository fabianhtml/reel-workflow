# Project Schema

Interpret `project.md` using these fields.

- `editorial_line`: The user's own narrative wording. Keep it for context.
- `primary_profile`: The closest supported execution profile: `testimonial`, `tutorial`, `interview`, or `promotional`.
- `video_count`: Total number of requested videos.
- `source_videos`: Available footage or interview files.
- `deliverables`: Per-video work queue. Each item should have at least `id`, `angle`, `profile`, and target duration.

Treat each deliverable as a separate execution unit even when they share source footage.
