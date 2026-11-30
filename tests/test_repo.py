"""Repo-level checks that apply to every skill under skills/, so a new skill gets them for free."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS = sorted(p for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").is_file())
MARKETPLACE = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
NAME_RE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


def frontmatter(skill: Path) -> dict:
    m = re.match(r"^---\n(.*?)\n---", (skill / "SKILL.md").read_text(encoding="utf-8"), re.DOTALL)
    assert m, f"{skill.name}: SKILL.md has no frontmatter"
    return yaml.safe_load(m.group(1))


def marketplace_skills() -> set[str]:
    return {Path(s).name for p in MARKETPLACE["plugins"] for s in p["skills"]}


def test_marketplace_is_well_formed() -> None:
    assert NAME_RE.fullmatch(MARKETPLACE["name"])
    assert MARKETPLACE["owner"]["name"]
    names = [p["name"] for p in MARKETPLACE["plugins"]]
    assert len(names) == len(set(names)), "duplicate plugin names"
    for plugin in MARKETPLACE["plugins"]:
        assert NAME_RE.fullmatch(plugin["name"]) and plugin["description"].strip()
        for rel in plugin["skills"]:
            assert (ROOT / plugin["source"] / rel / "SKILL.md").is_file(), rel


@pytest.mark.parametrize("skill", SKILLS, ids=lambda p: p.name)
def test_every_skill_is_published_and_listed(skill: Path) -> None:
    assert skill.name in marketplace_skills(), f"{skill.name} missing from .claude-plugin/marketplace.json"
    assert f"skills/{skill.name}" in (ROOT / "README.md").read_text(), f"{skill.name} missing from README table"


@pytest.mark.parametrize("skill", SKILLS, ids=lambda p: p.name)
def test_spec_frontmatter(skill: Path) -> None:
    """The constraints in https://agentskills.io/specification (CI also runs the official skills-ref validator)."""
    fm = frontmatter(skill)
    assert set(fm) <= {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
    assert fm["name"] == skill.name and len(fm["name"]) <= 64 and NAME_RE.fullmatch(fm["name"])
    assert 0 < len(fm["description"]) <= 1024
    if "compatibility" in fm:
        assert 0 < len(fm["compatibility"]) <= 500
    assert all(isinstance(v, str) for v in fm.get("metadata", {}).values()), "metadata values must be strings"


@pytest.mark.parametrize("skill", SKILLS, ids=lambda p: p.name)
def test_trigger_eval_set(skill: Path) -> None:
    """Shape of triggers/<skill>.json, per https://agentskills.io/skill-creation/optimizing-descriptions."""
    path = ROOT / "triggers" / f"{skill.name}.json"
    assert path.is_file(), f"add {path.relative_to(ROOT)} (about 20 labelled queries)"
    data = json.loads(path.read_text())
    assert data["skill"] == skill.name
    qs = data["queries"]
    assert len(qs) >= 16
    assert len({q["query"] for q in qs}) == len(qs), "duplicate queries"
    for split in ("train", "validation"):
        part = [q for q in qs if q["split"] == split]
        pos = sum(q["should_trigger"] for q in part)
        assert pos and len(part) - pos, f"{split} needs both should- and should-not-trigger queries"
    assert {q["split"] for q in qs} == {"train", "validation"}
