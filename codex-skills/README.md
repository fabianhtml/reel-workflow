# Codex Skills

This repository ships portable Codex skills that live in version control.

Install them into your local Codex environment with:

```bash
uv run python scripts/install_codex_skills.py
```

By default this copies the skills into:

- `$CODEX_HOME/skills` if `CODEX_HOME` is set
- `~/.codex/skills` otherwise

After installation, restart Codex so it can discover the new skills.
