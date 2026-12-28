# AGENTS.md — Surgical-Investigation

## Purpose & Contract

`Surgical-Investigation` (`surgical-investigation` v1.6.0) is an orchestrator skill for deep codebase and technical system audits across three modes: **Investigator** (interactive HTML + JSON + Markdown + SARIF 2.1.0 reports + 4 Mermaid v11 diagrams), **Project-Manager YOLO** (direct build + verification), and **Project-Manager Plan-First** (phased plan awaiting approval).

This git repository is the **canonical source of truth**. Installed agent homes are synced copies; never edit files inside `~/.hermes/skills/...` or any other mirror directory directly.

## Verification Commands

Run all checks from the repository root (`Surgical-Investigation/`) after any edit:

```bash
export PATH="$HOME/.local/bin:$HOME/.npm-global/bin:$PATH"
python3 -B scripts/conform.py .
pytest -o cache_dir=/tmp/pytest_cache -v tests/
ruff check --no-cache --select E,W,F,I,B,UP,SIM,C901 scripts/ tests/
ruff format --check --no-cache scripts/ tests/
mypy --strict --cache-dir /tmp/mypy_cache scripts/ tests/
shellcheck -x scripts/sync-skill.sh
yamllint --strict .github/workflows/skill-ci.yml
check-jsonschema --check-metaschema templates/report.schema.json
check-jsonschema --schemafile templates/report.schema.json \
  templates/report.json tests/fixtures/report.example.json docs/surgical-investigation-report.json
bash scripts/sync-skill.sh check
```

When changing `templates/report.html` or `docs/surgical-investigation-report.html`, also verify rendered Mermaid v11 + `@mermaid-js/layout-elk` SVG output, zero console errors, WCAG 2.2 AA contrast (`>= 4.5:1`), `scroll-margin-top`, `44x44` modal close target, and light/dark themes in `/usr/bin/brave-browser`.

## Mirrored vs Repo-Only Boundaries

| Asset | Mirrored to 8 Agent Homes | Repo-Only | Notes |
| --- | --- | --- | --- |
| `SKILL.md`, `README.md`, `LICENSE`, `AGENTS.md` | Yes | — | Core runtime contract & docs |
| `references/`, `templates/` | Yes | — | Guides, HTML/JSON/MD/SARIF templates & schema |
| `scripts/{conform.py,run-ci-locally.py,sync-skill.sh}` | — | Yes | Validation, local CI, and mirror tooling |
| `tests/`, `.github/`, `docs/` | — | Yes | Tests, CI workflow, self-investigation artifacts |
| `_archive*` (inside installs) | Preserved in place | — | Past outputs untouched by sync |

Sync and verify across all 8 agent targets (`~/.hermes/skills`, `~/.config/opencode/skills`, `~/.gemini/antigravity-cli/skills`, `~/.gemini/skills`, `~/.gemini/surgical`, `~/.cursor/skills`, `~/.copilot/skills`, `~/.agents/skills`) after final edits:

```bash
bash scripts/sync-skill.sh sync && bash scripts/sync-skill.sh verify
```

## Security & Naming Conventions

- Keep `SKILL.md` frontmatter `description` `<= 60` chars starting with `"Use when "` and ending with `.`, body `<= 300` lines and `<= 20 KB`.
- `metadata.hermes.category` must be `software-development`; `metadata.hermes.related_skills` must use bare portable lowercase-hyphenated identifiers (`^[a-z0-9-]+$`) — never `:` plugin prefixes or paths.
- Never hardcode machine-local user paths (such as `/home/<user>/`), secrets, or tokens in skill files, templates, or tests.
- Every `references/*.md`, `templates/*`, and `scripts/*` path referenced in `SKILL.md` must exist on disk.
- Do not modify `../Surgical-Pruning/`. Do not run `git push` without explicit user instruction.
