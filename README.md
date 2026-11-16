# Surgical-Investigation

**Deep project investigation with strategy-driven search, multi-format output, WCAG 2.2 AA HTML reports, and AgentSurgery skill composition.**

Part of the [AgentSurgery](https://github.com/TeacherEvan/AgentSurgery) surgical-skills family — alongside `surgical-orchestration`, `surgical-implementation`, `surgical-hermesdothealth`, `surgical-audit`, `surgical-building`, and `plastic-surgery`.

## What It Does

When activated, Surgical-Investigation supports three execution modes:

### 1. Investigator Mode

Performs a comprehensive investigation of your project and generates reports in **4 output formats**:

- **HTML** (default) — Interactive WCAG 2.2 AA report with 4 Mermaid v11 + `@mermaid-js/layout-elk` diagrams (Backend `architecture-beta`, Frontend, Research, Entire-Project), sticky navigation with `scroll-margin-top`, dark/light `prefers-color-scheme` sync, `prefers-reduced-motion` / `prefers-contrast` / `forced-colors` support, accessible follow-up modal, and `IMPLEMENT` trigger
- **JSON** — Structured Draft 2020-12 contract validated against `templates/report.schema.json` (`unevaluatedProperties: false`, optional `sbom`, `cvss_v4_vector`, `accessibility`, `observability`)
- **Markdown** — Human-readable summary for Git docs, PR descriptions, and wikis
- **SARIF** — Standard SARIF 2.1.0 + Errata 01 for GitHub Code Scanning, VS Code, and static analysis tooling

**Investigation includes:**

- **Search Strategy Selection (Step 0.5)** — 8 strategies: `codebase-first`, `targeted-docs`, `error-driven`, `rule-id-driven`, `cve-driven`, `pattern-driven`, `community-pulse`, `full-sweep` (auto-inferred from your request)
- **Search Budgets & Credibility Scoring** — Per-strategy subagent/source/time caps plus 5 credibility tiers (Tier 1 official specs = `1.0` -> Tier 5 unverified = `0.2`)
- **Incremental Cache (Step 0.7)** — Content-addressed cache under `docs/external-research/.cache/` with RFC 9111 conditional revalidation (`ETag` / `If-Modified-Since`)
- **Dependency & SBOM Audit (Step 3)** — Lockfile scanning (`osv-scanner`), CycloneDX 1.6+ / SPDX 3.0.1 SBOM generation, CVSS v4.0 + EPSS + CISA KEV + call-graph reachability ranking
- **Best Practices Assessment (Step 4)** — Code quality, architecture, testing, security, performance, documentation (including `AGENTS.md`), WCAG 2.2 AA interface accessibility, and OpenTelemetry observability
- **Implementation Optimality Check (Step 5)** — Algorithms, Big-O complexity, resources, alternatives, 10x scalability
- **Agent Files Audit (Step 6)** — Dual-agent conflict detection, skills, memory, config, `AGENTS.md`, docs, kanban, tools
- **External Research & Interactive Refinement (Step 7)** — Structured-first research (`MCP` -> `API` -> `llms.txt` -> browser), Quick Search mode, interactive post-search refinement, and proportionality gate

Report artifacts are written to `docs/surgical-investigation-report.{html,json,md,sarif}` plus `docs/adr/NNNN-*.md` stubs for high-priority recommendations.

### 2. Project-Manager Mode (YOLO Build)

Performs Steps 2–7, then **builds directly** based on findings — fixes issues, updates dependencies, refactors suboptimal code, and adds recommended features without generating an HTML report. Ends with:

> This was the best I can do!

### 3. Project-Manager Plan-First Mode (Step 8c)

Invoked when you ask to "plan first" or "investigate, then plan": completes Steps 2–7, writes a phased plan at `docs/plans/YYYY-MM-DD-<slug>-plan.md` with current measured state, tradeoffs, verification commands, and open questions, and waits for your approval before building.

## Search Strategies

| Strategy | Description | Best For | Budget (subagents/sources/time) |
| ---------- | ------------- | ---------- | -------------------------------- |
| `codebase-first` | Local files only; external only if code points outward | Finding usage, tracing logic | 2 / N/A / 60s |
| `targeted-docs` | Official docs, GitHub issues for specific library/feature | "How to implement X with Y" | 3 / 5 / 90s |
| `error-driven` | Exact error messages, stack traces, known issues | Debugging specific failures | 3 / 5 / 90s |
| `rule-id-driven` | Specific linter/type-checker rule IDs and configs | Ruff/ESLint/mypy/TS rule issues | 2 / 4 / 60s |
| `cve-driven` | Dependency vulnerability databases (OSV/NVD/KEV) | Security audit of dependencies | 2 / 3 / 60s |
| `pattern-driven` | Architecture patterns, prior art, RFCs | "Architecture for X", design patterns | 3 / 6 / 120s |
| `community-pulse` | Current consensus, community recommendations | "What's recommended now for X" | 3 / 5 / 90s |
| `full-sweep` | All above (parallel subagents) | Comprehensive audits | 6 / 15 / 300s |

**Combine with `+`**: e.g., `codebase-first+error-driven`, `targeted-docs+cve-driven`

## Skill Composition

Surgical-Investigation is the **orchestrator** — it composes with bare portable AgentSurgery family skills rather than duplicating their logic:

| Skill | Role in Investigation |
| --- | --- |
| `surgical-orchestration` | Parallel subagent dispatch & envelope merging (Steps 3, 7) |
| `surgical-implementation` | Dependency remediation & Project-Manager execution (Steps 3, 8b) |
| `surgical-hermesdothealth` | `.hermes` workspace & runtime health audit (Step 6) |
| `surgical-audit` | Deep verification, accessibility, & compliance checks (Steps 4, 9) |
| `surgical-building` | Spatial/3D scene & asset architecture review |
| `plastic-surgery` | 2D/3D UI polish & WCAG remediation follow-up |

## Installation

### As a Hermes / Multi-Agent Skill

```bash
git clone https://github.com/TeacherEvan/Surgical-Investigation.git ~/.hermes/skills/surgical-investigation
```

Then run `bash scripts/sync-skill.sh sync && bash scripts/sync-skill.sh verify` to mirror runtime assets cleanly across all supported agent homes.

## Keeping Installs in Sync

This repo is the **canonical source**. Installs are copies, and copies drift unless synced and byte-verified:

```bash
bash scripts/sync-skill.sh check    # read-only diff; exits 1 if missing or drifted
bash scripts/sync-skill.sh sync     # mirror runtime assets & prune orphan repo dirs
bash scripts/sync-skill.sh verify   # byte-compare each install; exits 1 on mismatch
```

Default targets (relative to `$HOME`, symlink-deduped via `realpath` on parent and leaf paths; override with `SKILL_TARGETS=a:b:c`):

| Target | Agent |
| --- | --- |
| `.hermes/skills/surgical-investigation` | Hermes (primary) |
| `.config/opencode/skills/surgical-investigation` | OpenCode |
| `.gemini/antigravity-cli/skills/surgical-investigation` | Antigravity CLI |
| `.gemini/skills/surgical-investigation` | Gemini CLI |
| `.gemini/surgical/surgical-investigation` | Gemini CLI (bundle) |
| `.cursor/skills/surgical-investigation` | Cursor |
| `.copilot/skills/surgical-investigation` | GitHub Copilot CLI |
| `.agents/skills/surgical-investigation` | Shared Agents Registry |

Mirrored runtime assets: `SKILL.md`, `README.md`, `LICENSE`, `AGENTS.md`, `references/`, `templates/` (plus `schemas/`, `SECURITY_MODEL.md`, or `.sync-include-scripts` dirs when present).
Never mirrored: `.git/`, `.github/`, `tests/`, `docs/`, `conform.py`, `sync-skill.sh`, `run-ci-locally.py`, `node_modules/`. Existing `_archive*` paths inside installs are preserved untouched.

### Verify Locally Before Pushing

```bash
python3 -B scripts/conform.py .
python3 -B scripts/run-ci-locally.py
```

## Skill Structure

See [`references/investigation-scope-and-subagents.md`](references/investigation-scope-and-subagents.md) for the complete file inventory. Top-level layout:

- `SKILL.md` — Concise procedure definition (`<=300` lines, `<=20 KB`)
- `AGENTS.md` — Repo conventions, verification commands, and mirror boundaries
- `templates/` — `report.html`, `report.json`, `report.schema.json`, `report.md`, `report.sarif`
- `references/` — Strategy system, modern standards, WCAG/Mermaid v11, SARIF 2.1.0, scope & subagents, authoring standards, comparative analysis, OSINT benchmarks, recommendation format, external service auth
- `scripts/` — `conform.py` (v2), `sync-skill.sh` (v2), `run-ci-locally.py`
- `tests/` — `skills/`, `scripts/`, and `fixtures/report.example.json`
- `docs/` — Self-investigation reports, `.mmd` sources, notes, and recommendations

## Author

**TeacherEvan** & **Fenrie** — Lea's AI wolf, built with Hermes Agent.

## License

MIT — see [LICENSE](LICENSE).

## Related

- [Hermes Agent](https://github.com/nousresearch/hermes-agent) — Agent runtime
- [AgentSurgery](https://github.com/TeacherEvan/AgentSurgery) — AgentSurgery surgical skill family
