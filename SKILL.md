---
name: surgical-investigation
description: "Use when investigating: strategy search, multi-output."
version: 1.6.0
author: "TeacherEvan, Fenrie (Lea's AI wolf), Hermes Agent"
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    category: software-development
    tags: [investigation, project-analysis, report-generation, mermaid, html-report, search-strategy, multi-format-output, skill-composition]
    related_skills: [surgical-orchestration, surgical-implementation, surgical-hermesdothealth, surgical-audit, surgical-building, plastic-surgery]
---

# Surgical-Investigation Skill

## Overview

Deep project investigation with three modes: **Investigator** (analyze and generate HTML/JSON/Markdown/SARIF reports with Mermaid diagrams and feature recommendations), **Project-Manager** (investigate, then YOLO-build directly with no report), and **Project-Manager Plan-First** (investigate, then write a phased plan for user approval before building). Same core investigation, proportional output.

## When to Use / When Not to Use

**Use when:** auditing a project deeply, mapping state before deciding next steps, generating feature recommendations, investigating and executing fixes directly (`Project-Manager`), or running a comparative decision analysis (`references/comparative-analysis-pattern.md`; OSINT benchmarks in `references/due-diligence-benchmarks.md`).
**When Not to Use:** quick status checks (use lighter skills) or tasks where an approved implementation plan already exists.

## Prerequisites & How to Run

- Access to workspace files, web search (external sources), parallel subagent capacity, and Mermaid rendering for Investigator reports.
- Read `references/modern-standards.md` before Step 3 so findings cite exact versions (CVSS v4.0, EPSS, KEV, CycloneDX 1.6+, SARIF 2.1.0, Mermaid 11, WCAG 2.2, MCP 2025-11-25, `AGENTS.md`). Note absence of optional local tools (`osv-scanner`, `syft`, `ast-grep`, `semgrep`) rather than guessing.
- Load this skill and activate with **Mode Selection** (prompt first) unless exempt below.

## Quick Reference

| Step | Action |
| ------ | -------- |
| 0 | Mode Selection — Prompt First: Investigator, Project-Manager (YOLO), or Plan-First |
| 0.5 | Search Strategy Selection — pick from 8 strategies or `+` combination |
| 0.7 | Incremental Investigation Cache — check `docs/external-research/.cache/` & RFC 9111 |
| 1 | Scope Definition — identity check first, infer Plan-First scope or confirm template |
| 2 | Mission Verification — stated purpose, success criteria, stated-vs-actual gap |
| 3 | Dependency Audit — lockfiles, SBOM, CVSS v4.0 + EPSS + KEV + reachability |
| 4 | Best Practices Assessment — code, architecture, tests, security, perf, docs, WCAG 2.2, OTel |
| 5 | Implementation Optimality — algorithm fit, complexity, resources, alternatives, 10x scale |
| 6 | Agent Files Audit — dual-agent check, skills, memory, configs, `AGENTS.md`, kanban |
| 7 | External Source Investigation — strategy-driven searches, Quick Search, Interactive Refinement |
| 7.5 | Output Formats — HTML (default), JSON (Schema 2020-12), Markdown, SARIF 2.1.0 |
| 8a / 8b / 8c | Investigator reports + Mermaid / Project-Manager YOLO build / Plan-First document |
| 9 | Verify, self-check, and close (exact phrase for PM execution) |

---

## Procedure

### Step 0: Mode Selection — Prompt First, Always

Present the mode choice before acting:

```text
🐺 Surgical-Investigation activated.
Choose mode:
  1. Investigator — Full analysis + HTML report with diagrams & recommendations.
  2. Project-Manager — Full analysis, then YOLO-build directly (NO report).
  (Say "plan first" for Project-Manager Plan-First: analyze, write plan, await approval.)
```

**Plan-first variants:** If the user says "plan first" or "investigate, then plan", select **Project-Manager Plan-First** directly — run Steps 2–7, then Step 8c without forcing a report-vs-YOLO dilemma.
**External surveys:** If the target is a tooling/vendor comparison with no codebase build path, skip the menu, state `Mode: Investigator (survey) · strategy: full-sweep`, and begin.

### Step 0.5: Search Strategy Selection & Budgets

Infer strategy from user phrasing or choose (`references/search-strategy-system.md` for menu, inference table, and full rules): `codebase-first` (2 agents, 60s), `targeted-docs` (3/5/90s), `error-driven` (3/5/90s), `rule-id-driven` (2/4/60s), `cve-driven` (2/3/60s), `pattern-driven` (3/6/120s), `community-pulse` (3/5/90s, `"topic" + "<current-year>" + "recommended"`), `full-sweep` (6/15/300s). Combine with `+`. Respect budgets strictly and weight sources by credibility **Tier 1** (official specs/docs, 1.0) through **Tier 5** (unverified, 0.2), citing `[Tier N: Source]` on findings.

### Step 0.7: Incremental Investigation Cache

Check `docs/external-research/.cache/<strategy>/<query-hash>.json` keyed by `sha256(strategy + normalized_query + project_fingerprint)`. TTLs: 7d (Tier 1/2), 3d (Tier 3), 1d (Tier 4/5). On expiry, revalidate via RFC 9111 conditional headers (`ETag`/`If-None-Match`, `Last-Modified`), storing `retrieved_at` and `content_sha256`.

### Step 1: Scope Definition

**Identity check first:** Read current session metadata (`Source`, `User`) and any `"THIS IS X"` override immediately before presenting scope — never carry stale prior-session affiliations forward.
**Scope inference for Plan-First:** If mode is Project-Manager Plan-First and target + mission + constraints are clear, print the scope line and proceed directly to Steps 2–7 without waiting. Otherwise present the **Investigation Scope** template (`references/investigation-scope-and-subagents.md`) and ask for confirmation.
**Stop and ask if:** target is missing/ambiguous, scope has no boundaries, intent conflicts with mode, or selected strategy mismatches the mission.

### Steps 2–6: Core Investigation

- **Step 2: Mission Verification** — Document stated mission, concrete success criteria, and specific stated-vs-actual gaps (no vague claims).
- **Step 3: Dependency Audit** — Inspect manifests, external services (`references/external-service-auth.md`), native/build deps. Scan lockfiles (`osv-scanner -L`), attach/generate CycloneDX 1.6+ or SPDX 3.0.1 SBOM, check call-graph reachability and licenses, and rank strictly: KEV -> reachable & EPSS >= 0.1 -> high CVSS v4.0 unreachable -> rest. Use parallel subagents per ecosystem.
- **Step 4: Engineering Best Practices Assessment** — Rate findings `good`/`warn`/`bad` across Code Quality, Architecture, Testing, Security, Performance, Documentation (incl. root/nested `AGENTS.md`), Interface Accessibility (`WCAG 2.2` AA: SC 2.5.8 target size, 2.4.11 sticky focus, composited contrast, reduced-motion/contrast/forced-colors), and Observability (OpenTelemetry semconv). Full checklists in `references/investigation-scope-and-subagents.md`.
- **Step 5: Implementation Optimality Check** — Evaluate algorithm fit, Big-O complexity hotspots, memory/CPU/I/O footprint, stronger alternatives, and 10x scalability with Tier 1–2 citations.
- **Step 6: Agent Files and Documentation Audit** — Run a **dual-agent conflict check** (`ps aux | grep -E 'opencode|antigravity|agy|cursor'`) and surface branch/server/MCP collisions in Step 2; verify skills (`version:` bumps, paths), `~/.hermes/memories/`, configs, `README.md`, `AGENTS.md` accuracy, kanban state, and device notes.

### Step 7: External Source Investigation & Step 7.5: Output Formats

Execute searches in priority order: MCP server -> JSON/REST API (`OSV`, `deps.dev`, GitHub) -> `llms.txt` / official extract -> headless browser fallback. Cite URLs/paths and stop on diminishing returns. For price-performance or investment-analysis comparisons, pair with `references/comparative-analysis-pattern.md`.

- **Quick Search Mode:** For purely informational queries ("search for X"), offer `1. Quick Search` (Step 0.5 -> Step 7 only, findings without report/build) vs `2. Full Investigation`.
- **Interactive Refinement:** After Step 7, let the user continue, deepen finding `#N`, exclude a source type, switch strategy, or export findings only.
- **Step 7.5 Output Formats:** HTML (`templates/report.html`, default), JSON (`templates/report.json` validated against Draft 2020-12 `templates/report.schema.json`), Markdown (`templates/report.md`), and SARIF 2.1.0 (`templates/report.sarif`, `references/sarif-schema.md`; do not emit SARIF 2.2 CSD01 yet).

### Step 8a: Investigator Mode — Generate Reports and Diagrams

**Proportionality gate:** Use the full artifact bundle (HTML + JSON + MD + SARIF + 4 diagrams) for standing repository audits. If the user asked a focused improvement question ("what would make X easier?") or pushed back on volume, deliver **one** concise Markdown report plus a working, verified artifact rather than unsolicited boilerplate files.
Otherwise create `docs/` and write `docs/surgical-investigation-report.html` (plus `.json`, `.md`, `.sarif` on request, for CI, or during escalation) and four Mermaid v11 diagrams (`docs/backend-architecture.mmd`, `docs/frontend-architecture.mmd`, `docs/research-findings.mmd`, `docs/entire-project.mmd`). Every Mermaid diagram MUST declare `accTitle:` and `accDescr:`; use `architecture-beta` for `backend-architecture.mmd` and `@mermaid-js/layout-elk` for dense flowcharts (`references/mermaid-best-practices.md`).
Include mission, dependencies, best practices, optimality, 4 diagrams, findings summary, interactive controls, and **recommendations for features the project should add** (request endpoints, interactive controls, acceptance criteria, success metric, and high-priority `docs/adr/NNNN-*.md` stubs per `references/feature-recommendation-format.md`).

### Step 8b: Project-Manager Mode — YOLO Build

**Do NOT generate the HTML report.** Prioritize findings from Steps 2–7, implement fixes/upgrades/refactors/recommended features directly, verify tests and linters pass, and finish with the exact line:
`This was the best I can do!`

### Step 8c: Project-Manager Plan-First Mode — Plan Document

When asked to "plan first", skip the HTML report and do NOT YOLO-build yet: write `docs/plans/YYYY-MM-DD-<slug>-plan.md` with current measured state, target state, gap analysis + tradeoffs, ordered phases (goal, files, acceptance criteria, verify command), risks/rejected alternatives, and open questions. Summarize phases + key tradeoffs in chat and stop for approval. Once approved, execute per Step 8b.

### Step 9: Verify and Close + Self-Check + Edge Cases

Confirm every claim traces to verified files/command outputs, report unknowns/gaps honestly, then run this **Self-Check**: (1) concrete feature recommendations with endpoints/controls? (2) source tiers cited? (3) actionable, not vibes? (4) unchecked gaps noted? (5) Investigator: 4 diagrams + recommendations? (6) PM: built & verified? (7) Plan-First: plan saved and stopped for approval? (8) challenged with "Is this the best you can do?" -> executed escalation below? (9) mid-session identity override applied at Step 0/1?

**Edge Cases:** Empty workspace -> report and ask for target. Missing `docs/` -> create it. Mermaid failure -> keep `.mmd` files and note standalone availability. Unreachable external sources -> note attempt, continue local audit. User picks PM but wants review -> offer Investigator or Plan-First (Step 8c). Project unsalvageable -> say so plainly.

---

## Recording Findings & Using Subagents

Save notes/reports/diagrams/cache under `docs/` and dispatch parallel subagents with uniform `{finding, file_or_url, tier, evidence, confidence}` envelopes — full tables, prompt templates, and directory tree live in `references/investigation-scope-and-subagents.md`.

## "Best You Can Do" Escalation Protocol

When challenged ("Is this the best you can do?", "Can you do better?"), execute all four pillars without defensiveness:

1. **Subagent Depth** — Spawn parallel multi-strategy retrievals with uniform envelopes, exhaust Tier budgets, and include a **revision log** (changed / confirmed / withdrawn).
2. **Multi-Format Output Expansion** — Emit and schema-validate all 4 deliverables (`.html`, `.json`, `.md`, `.sarif`) plus all 4 accessible Mermaid diagrams.
3. **External Verification (Tier 1-2)** — Ground every standard with its pinned version from `references/modern-standards.md` (e.g., WCAG 2.2 SC 2.5.8, CVSS v4.0, SARIF 2.1.0, Mermaid 11).
4. **Actionable Recommendations with Concrete Endpoints & Controls** — Ensure every recommendation names exact endpoints/CLIs, payloads/events, acceptance criteria, and metrics (`references/feature-recommendation-format.md`).

## Investigation Pitfalls

- **Compare agent platforms by their execution traces, not their model names.** When asked why one agent/tool's output beats another's, read both session stores before theorising about models: OpenCode `~/.local/share/opencode/opencode.db` (`session_v2.directory`, `.parent_id`, `.model`; `session_part.type='tool'` → `data` JSON with tool `name` + `state.input`; tool names `shell`, `execute`, `subagent`, `question`), Hermes `~/.hermes/state.db` (`sessions.message_count` / `tool_call_count` / `started_at`, `messages.tool_calls` JSON). Count tool calls, gate runs, subagent fan-out and session span; check what the skill loader actually read (`~/.local/share/opencode/log/opencode.log` → `skill path not found`, `duplicate skill name`; Hermes `agent.log` → `prepared compaction … window=… turns=…`). A better project built on a free small model refutes the model-class theory outright — the difference lives in process (repeated gates, delegation, multi-format passes) and context hygiene (compaction drops loaded skill text into `[SKILL_PRUNED]`, so re-load the skill with `skill_view`).
- **A rejected diagnosis is a retraction, not a patch.** When the user says the explanation is wrong ("it has nothing to do with the LLM"), withdraw it outright, re-open the primary records under the corrected hypothesis, and report only what they show — do not defend the earlier finding or restate it with softer wording.
- **Verify recommended tools aren't sunset.** Confirm active status from Tier 1 vendor changelogs/status pages before recommending.
- **Merge parallel sweeps cleanly.** Combine peer findings into one canonical document with corrections verified by re-measurement — never trust unverified claims.
- **Prove feasibility requests with code.** For "can we do X?" or "what makes Y easier?", build a minimal exercised proof (tested on a failing case too) alongside findings.
- **Render Mermaid offline with mmdc, not a browser screenshot.** `npx -y @mermaid-js/mermaid-cli@11 -p <config.json> -i diagram.mmd -o diagram.svg` with a puppeteer config that sets a unique `userDataDir` plus the local Chromium `executablePath`; headless `--screenshot` of a report that loads Mermaid from a CDN can hang indefinitely. Validate HTML structure with `html.parser` and render both standalone `.mmd` files and inline `<pre class="mermaid">` blocks.
- **Snap-confined Chromium cannot read mmdc's hidden npx path.** If mmdc fails with `net::ERR_ACCESS_DENIED at file:///.../.npm/_npx/.../mermaid-cli/dist/index.html`, copy that npx `node_modules` tree to a non-hidden directory, run its `src/cli.js` directly with `node`, and keep the puppeteer `userDataDir` outside hidden dirs. Adding `--allow-file-access-from-files` does not fix snap confinement.
- **Adapt survey mode instead of emitting empty code sections.** For news/OSINT surveys with no codebase, keep the HTML/JSON/MD + 4 accessible diagrams, drop SBOM/dependency/SARIF fields, and convert feature recommendations into concrete next checks with source URLs, acceptance criteria and a metric. State the omitted formats explicitly rather than inventing code findings.
- **Watch nested f-string interpolation when generating HTML.** Building a report with an outer f-string plus `"".join(...)` concatenations silently emits literal text where cards/diagrams should be. Assert on generated counts (cards, diagram blocks, nav anchors) after writing — an `html.parser` pass alone will not catch it.

## Skill Structure & Related Skills

Compact summary (`references/investigation-scope-and-subagents.md` holds the full tree; authoring rules in `references/skill-authoring-standards.md`): root `SKILL.md`, `README.md`, `AGENTS.md`, `LICENSE`; `templates/` (`report.html`, `report.json`, `report.schema.json`, `report.md`, `report.sarif`); `references/` (10 guides); `scripts/` (`conform.py`, `run-ci-locally.py`, `sync-skill.sh`); `tests/` + `tests/fixtures/report.example.json`; `docs/`.

Surgical-Investigation acts as **orchestrator** across bare portable **AgentSurgery family skills**: `surgical-orchestration` (parallel dispatch), `surgical-implementation` (dependency & YOLO execution), `surgical-hermesdothealth` (`.hermes` audit), `surgical-audit` (deep verification & best practices), `surgical-building` (spatial/3D systems), and `plastic-surgery` (2D/3D UI & WCAG follow-up).

## Author & License & Meta-Investigation Note

**Author:** **TeacherEvan** & **Fenrie** — Lea's AI wolf, built with Hermes Agent. **License:** MIT — see [LICENSE](LICENSE).
**Meta-Investigation Note:** Run this skill against itself (`codebase-first+pattern-driven`) to verify frontmatter, links, templates, and tests match reality; when answering a depth challenge, triangulate with 3 parallel subagents and explicitly revise pass 1.
