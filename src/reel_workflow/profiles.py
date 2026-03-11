"""Editorial profile loading and blueprint generation."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

from .models import DurationRange, EditorialProfile, ProfileSection

PROFILE_DIR = Path(__file__).resolve().parent / "profiles"


def _parse_profile(data: dict[str, Any]) -> EditorialProfile:
    sections = [
        ProfileSection(
            id=section["id"],
            label=section["label"],
            goal=section["goal"],
            target_duration=DurationRange(
                min_seconds=float(section["target_seconds_min"]),
                max_seconds=float(section["target_seconds_max"]),
            ),
            selection_hints=list(section.get("selection_hints", [])),
        )
        for section in data.get("sections", [])
    ]

    return EditorialProfile(
        id=data["id"],
        name=data["name"],
        description=data["description"],
        target_duration=DurationRange(
            min_seconds=float(data["target_seconds_min"]),
            max_seconds=float(data["target_seconds_max"]),
        ),
        style_notes=list(data.get("style_notes", [])),
        sections=sections,
    )


def list_profiles() -> list[EditorialProfile]:
    profiles = []
    for profile_file in sorted(PROFILE_DIR.iterdir(), key=lambda item: item.name):
        if profile_file.name.endswith(".toml"):
            profiles.append(_parse_profile(tomllib.loads(profile_file.read_text("utf-8"))))
    return profiles


def load_profile(profile_id: str) -> EditorialProfile:
    for profile in list_profiles():
        if profile.id == profile_id:
            return profile
    available = ", ".join(profile.id for profile in list_profiles())
    raise KeyError(f"Unknown profile '{profile_id}'. Available profiles: {available}")


def build_blueprint(profile: EditorialProfile, title: str | None = None) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "title": title or f"{profile.name} reel",
        "profile": profile.to_dict(),
        "sections": [
            {
                "id": section.id,
                "label": section.label,
                "goal": section.goal,
                "target_duration": section.target_duration.to_dict(),
                "selection_hints": section.selection_hints,
                "status": "pending",
                "selected_chunks": [],
                "notes": "",
            }
            for section in profile.sections
        ],
    }
