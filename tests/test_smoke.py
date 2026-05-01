"""Smoke tests for plugin manifest and agents/skills inventory."""

from __future__ import annotations

import json
import re
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parent.parent


def test_plugin_manifest_parses_and_has_required_fields() -> None:
    """Assert .cortex-plugin/plugin.json exists, parses, and has required fields.

    Checks: name, version, description are present.
    Checks: name starts with 'spark-'.
    """
    manifest_path = PLUGIN_ROOT / ".cortex-plugin" / "plugin.json"
    assert manifest_path.exists(), f"Plugin manifest not found at {manifest_path}"

    with open(manifest_path) as f:
        manifest = json.load(f)

    assert "name" in manifest, "Plugin manifest missing 'name' field"
    assert "version" in manifest, "Plugin manifest missing 'version' field"
    assert "description" in manifest, "Plugin manifest missing 'description' field"

    assert manifest["name"].startswith(
        "spark-"
    ), f"Plugin name '{manifest['name']}' does not start with 'spark-'"


def test_agents_md_lists_all_agents_and_skills() -> None:
    """Assert AGENTS.md exists and lists all agents and skills.

    For every agents/*.md file, assert the name appears in AGENTS.md.
    For every skills/*/ directory, assert the name appears in AGENTS.md.
    """
    agents_md_path = PLUGIN_ROOT / "AGENTS.md"
    assert agents_md_path.exists(), f"AGENTS.md not found at {agents_md_path}"

    with open(agents_md_path) as f:
        agents_md_text = f.read()

    # Check all agents/*.md files are referenced in AGENTS.md
    agents_dir = PLUGIN_ROOT / "agents"
    if agents_dir.exists():
        agent_files = sorted(agents_dir.glob("*.md"))
        for agent_file in agent_files:
            agent_name = agent_file.stem
            pattern = rf"\b{re.escape(agent_name)}\b"
            assert re.search(
                pattern, agents_md_text
            ), f"Agent '{agent_name}' not referenced in AGENTS.md"

    # Check all skills/*/ directories are referenced in AGENTS.md
    skills_dir = PLUGIN_ROOT / "skills"
    if skills_dir.exists():
        skill_dirs = sorted(
            d for d in skills_dir.iterdir() if d.is_dir()
        )
        for skill_dir in skill_dirs:
            skill_name = skill_dir.name
            pattern = rf"\b{re.escape(skill_name)}\b"
            assert re.search(
                pattern, agents_md_text
            ), f"Skill '{skill_name}' not referenced in AGENTS.md"
