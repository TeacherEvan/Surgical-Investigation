# Hermes Skill Authoring Standards — Reference

## Skill File Requirements

Every Hermes skill must have these components:

| Component | Required | Description |
| ----------- | ---------- | ------------- |
| `SKILL.md` | ✅ Yes | Skill definition with YAML frontmatter + Markdown body |
| `name` | ✅ Yes | Skill identifier (lowercase, hyphens, max 64 chars) |
| `description` | ✅ Yes | Strict ≤60 chars, starts with `"Use when ..."`, ends with a period (first 57 chars = self-contained trigger) |
| `version` | ✅ Yes | SemVer format (e.g., `1.1.0`) |
| `author` | ✅ Yes | Creator attribution |
| `license` | ✅ Yes | MIT or other open license |
| `platforms` | ✅ Yes | `[linux, macos, windows]` or subset |
| `tags` | ✅ Yes | At least one tag from Hermes taxonomy |
| `related_skills` | ✅ Yes | Bare portable names (`surgical-orchestration`, `surgical-implementation`) |

## Frontmatter Rules

```yaml
---
name: my-skill
description: "Use when ..."
version: 1.0.0
author: "Primary Author, Collaborator"
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    category: software-development
    tags: [tag1, tag2]
    related_skills: [surgical-orchestration, surgical-implementation]
---
```

## Body Structure (Standard Sections)

| Section | Purpose |
| --------- | --------- |
| `# Skill Name` | Title |
| `## Overview` | What the skill does (1-3 sentences) |
| `## When to Use` | Trigger conditions (bulleted) |
| `## When Not to Use` | Counter-indications |
| `## Procedure` | Step-by-step instructions |
| `## Related Skills` | References with explanation |
| `## Author` | Attribution |
| `## License` | License reference |

## Skill Size Limits

- `SKILL.md`: <= 300 lines and <= 20 KB (keep concise procedures in `SKILL.md`; offload bulky tables/examples to `references/`)
- Individual templates: <= 50 KB
- Total skill runtime assets: <= 300 KB

## Reference Files (Optional)

References in `references/` support the skill's procedures. They should be:

- Named clearly (`search-strategy-system.md`, `feature-recommendation-format.md`)
- Focused on a single topic
- Referenced by the skill's steps

## Template Files (Optional)

Templates in `templates/` generate reports or artifacts. They should:

- Be standalone (no external dependencies unless documented)
- Include clear variable placeholders
- Be tested by the skill's tests

## Test Requirements

Every skill should have:

- `tests/skills/test_<skill>_skill.py`
- Tests for frontmatter validity
- Tests for body structure
- Tests for template presence
- Tests for key procedure steps

## Mirrored Installs — the Repo Is the Source of Truth

A skill installed into an agent (Hermes, OpenCode, Antigravity CLI, Gemini CLI, `.gemini/surgical`, Cursor, Copilot CLI, Agents) is a **copy**. Copies drift, and the drift is invisible unless verified by checksum or byte comparison: after an update is merged, stale installs or orphan repo directories quietly remain behind when checks only validate the git checkout.

Rules:

- **Edit the repo, never an install.** A direct install edit is either clobbered by
  the next sync or never reaches the repo at all — and the next session inherits
  the confusion.
- **Give the repo canonical `scripts/sync-skill.sh`** with `check` (default) / `sync` /
  `verify` modes, parent + leaf symlink deduplication (`realpath`), and `AGENTS.md` / `LICENSE` parity. `check` and `verify` must be read-only and exit non-zero when stale.
- **Mirror only skill runtime assets** — `SKILL.md`, `README.md`, `LICENSE`,
  `AGENTS.md`, `references/`, `templates/`, `schemas/`, `SECURITY_MODEL.md` (and
  explicit `.sync-include-scripts` runtime code). Never mirror `.github/`,
  `tests/`, `docs/`, `conform.py`, `sync-skill.sh`, `run-ci-locally.py`, or `_archive*` paths.
- **Verify with a second mechanism** (`diff -r`, `cmp`, `md5sum`) rather than the
  sync script's own report. A tool's self-report is not evidence.
- **Back up the installs before the first sync** — `tar czf` every target, because
  the first mirror run both overwrites stale files and prunes the ones no longer
  in the repo.

## Validation (Pre-Commit)

Before pushing a skill:

- [ ] `SKILL.md` frontmatter loads as YAML
- [ ] `description` starts with `"Use when"`, is ≤60 chars, and ends with a period
- [ ] `version` is valid SemVer
- [ ] `tags` and `related_skills` are non-empty arrays
- [ ] Template file exists (if referenced)
- [ ] Tests pass (`pytest`)
- [ ] File sizes within limits
- [ ] Every install re-synced (`scripts/sync-skill.sh sync && scripts/sync-skill.sh verify`)
