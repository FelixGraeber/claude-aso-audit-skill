"""Portable skill-frontmatter and plugin-manifest checks."""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
ALLOWED_KEYS = {"name", "description", "license", "allowed-tools", "metadata"}


def _skill_files() -> list[Path]:
    paths = [REPO_ROOT / "aso" / "SKILL.md"]
    paths.extend(sorted((REPO_ROOT / "skills").glob("*/SKILL.md")))
    paths.extend(sorted((REPO_ROOT / "extensions").glob("*/skills/*/SKILL.md")))
    return paths


def _frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
    assert match, f"{path} has no YAML frontmatter"
    data: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if line.startswith((" ", "\t")) or ":" not in line:
            continue
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip()
    return data


def test_all_skill_frontmatter_is_portable() -> None:
    for path in _skill_files():
        data = _frontmatter(path)
        assert data.get("name"), f"{path} has no name"
        assert data.get("description"), f"{path} has no description"
        assert set(data) <= ALLOWED_KEYS, (
            f"{path} has unsupported keys: {sorted(set(data) - ALLOWED_KEYS)}"
        )


def test_plugin_manifest_lists_every_core_skill_once() -> None:
    manifest = json.loads(
        (REPO_ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    expected = {"aso/SKILL.md"}
    expected.update(
        str(path.relative_to(REPO_ROOT))
        for path in (REPO_ROOT / "skills").glob("*/SKILL.md")
    )
    assert len(manifest["skills"]) == len(set(manifest["skills"]))
    assert set(manifest["skills"]) == expected
