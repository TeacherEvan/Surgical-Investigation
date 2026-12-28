# Search Strategy System — Reference for Surgical-Investigation

Consolidated decision tables and rules for Step 0.5 (Strategy Selection), Step 0.7 (Cache), and Step 7 (External Research). Load this reference when the investigation requires strategy-driven search behavior.

---

## Strategy Definitions

| Strategy | Description | Primary Sources | Query Construction |
| ---------- | ------------- | ----------------- | ------------------- |
| `codebase-first` | Search local files only; external only if code points outward | Local (grep, AST, config, logs) | Derived from findings in Steps 3-6 |
| `targeted-docs` | Official docs, GitHub issues for specific library/feature | Official docs, GitHub repo/issues, migration guides | `library + feature + version` |
| `error-driven` | Exact error messages, stack traces, known issues | Stack Overflow, GitHub Issues, library issue tracker | Exact error text + framework + version |
| `rule-id-driven` | Specific linter/type-checker rule IDs and configs | Rule documentation, plugin source, config examples | `tool + plugin + rule-id` |
| `cve-driven` | Dependency vulnerability databases | OSV.dev, GitHub Advisory, NVD, vendor security pages | `package@version` (from Step 3) |
| `pattern-driven` | Architecture patterns, prior art, RFCs | Technical blogs, conference talks, RFCs, prior art | `pattern + domain + constraints` |
| `community-pulse` | Current consensus, community recommendations | Reddit, HN, dev.to, Discord | `"topic" + "<current-year>" + "recommended"` |
| `full-sweep` | All above (parallel subagents) | All sources | Broad per domain |

**Combine with `+`**: e.g., `codebase-first+error-driven`, `targeted-docs+cve-driven`
**Default**: `full-sweep` (comprehensive audits)

---

## Strategy Inference Rules

Infer strategy from user's natural language — confirm before proceeding.

| User Language Pattern | Inferred Strategy |
| ----------------------- | ------------------- |
| "ESLint/ruff/TS errors", "lint errors", "rule complaints" | `rule-id-driven` |
| "CVE", "vulnerable dependencies", "security audit deps" | `cve-driven` |
| "slow build", "performance", "bottleneck", "timeout" | `error-driven` + `pattern-driven` |
| "how to implement X with Y", "using library Z for X" | `targeted-docs` |
| "architecture for X", "design pattern for X", "best structure" | `pattern-driven` |
| "current best practice for X", "what's recommended now" | `community-pulse` |
| "find X in this codebase", "where is X used" | `codebase-first` |
| "audit everything", "full review", "comprehensive analysis" | `full-sweep` |

---

## Search Budgets (Per Strategy)

Prevent runaway subagent calls. Stop when budget exhausted — synthesize what you have.

| Strategy | Max Subagents | Max Sources | Time Budget |
| ---------- | --------------- | ------------- | ------------- |
| `codebase-first` | 2 | N/A (local) | 60s |
| `targeted-docs` | 3 | 5 | 90s |
| `error-driven` | 3 | 5 | 90s |
| `rule-id-driven` | 2 | 4 | 60s |
| `cve-driven` | 2 | 3 | 60s |
| `pattern-driven` | 3 | 6 | 120s |
| `community-pulse` | 3 | 5 | 90s |
| `full-sweep` | 6 | 15 | 300s |

---

## Source Credibility Tiers

Weight findings by tier. Surface tier in output: `"Finding: X [Tier 1: ESLint docs]"`

| Tier | Weight | Sources |
| ------ | -------- | --------- |
| 1 | 1.0 | Official docs, vendor advisories, RFCs, language specs |
| 2 | 0.8 | GitHub issues (official repo), Stack Overflow accepted answers, conference talks |
| 3 | 0.6 | Technical blogs (known authors), GitHub discussions, vendor blogs |
| 4 | 0.4 | Reddit, HN, dev.to, Discord, personal blogs |
| 5 | 0.2 | Unverified sources, marketing pages |

---

## Incremental Investigation Cache (Step 0.7)

| Parameter | Value |
| ----------- | ------- |
| Cache location | `docs/external-research/.cache/<strategy>/<query-hash>.json` |
| Cache key | strategy + normalized query + project fingerprint (package.json hash, etc.) |
| TTL Tier 1/2 | 7 days |
| TTL Tier 3 | 3 days |
| TTL Tier 4/5 | 1 day |
| On new investigation | Check cache first, only refresh stale entries |

---

## Strategy → Skill Mapping (Composition Principle)

Surgical-Investigation orchestrates; delegates to specialized skills.

| Strategy | Primary Skill(s) / Tools |
| ---------- | ----------------- |
| `codebase-first` | `surgical-audit` |
| `targeted-docs` | `surgical-audit`, official vendor documentation |
| `error-driven` | `surgical-audit`, `surgical-implementation` |
| `rule-id-driven` | `surgical-audit`, `plastic-surgery` |
| `cve-driven` | `surgical-implementation`, `osv-scanner` |
| `pattern-driven` | `surgical-orchestration`, `surgical-building` |
| `community-pulse` | Community triage across primary release notes and forums |
| `full-sweep` | All of the above (orchestrated) |

**AgentSurgery Family (portable bare `related_skills`):**

- `surgical-orchestration` — multi-agent orchestration (Steps 3, 7)
- `surgical-implementation` — plan-driven pipeline (Step 3 dep audit, Step 8b build)
- `surgical-hermesdothealth` — `.hermes` folder health (Step 6 agent files audit)
- `surgical-audit` — deep verification & compliance audits (Steps 4, 9)
- `surgical-building` — physical/3D/spatial implementation follow-up
- `plastic-surgery` — 2D/3D visual UI polish & WCAG follow-up

---

## Output Format Specifications (Step 7.5)

### JSON Schema (Draft 2020-12: `templates/report.schema.json`)

```json
{
  "project": "string",
  "timestamp": "ISO8601",
  "mode": "investigator|project-manager",
  "strategy": "string",
  "mission": { "stated": "", "actual": "", "gap": "" },
  "sbom": { "format": "CycloneDX|SPDX", "specVersion": "", "scanner": "", "path": "", "componentCount": 0, "vulnerabilityCount": 0 },
  "dependencies": [{ "name": "", "version": "", "latest": "", "status": "good|warn|bad", "tier": 1, "cvss_v4_vector": "CVSS:4.0/...", "epss": 0.0, "kev": false, "reachable": true }],
  "practices": {
    "codeQuality": [], "architecture": [], "testing": [], "security": [], "performance": [], "documentation": [],
    "accessibility": [], "observability": []
  },
  "optimality": { "algorithm": "", "complexity": "", "resources": "", "alternatives": [], "scalability": "" },
  "agentFiles": [{ "type": "skills|memory|config|docs|kanban|tools|agents-md", "path": "", "status": "current|stale|missing" }],
  "externalResearch": [{ "strategy": "", "query": "", "source": "", "tier": 1, "finding": "", "url": "" }],
  "recommendations": [{ "priority": "high|medium|low", "title": "", "why": "", "what": "", "effort": "", "source": "" }],
  "diagrams": { "backend": "", "frontend": "", "research": "", "entire": "" }
}
```

### SARIF

Follows standard SARIF 2.1.0 schema — compatible with GitHub Code Scanning, VS Code, and static analysis tooling.

### Markdown

Human-readable summary with same data structure as JSON, rendered as sections.

### HTML (Default)

Interactive report with Mermaid diagrams, sticky navigation, follow-up request modal, IMPLEMENT button.

All formats contain the same data; HTML adds interactivity.

---

## Quick Search Mode Decision

Trigger when user request is purely informational ("search for X").

```text
🐺 This looks like a search request, not a full investigation.
Want me to:
  1. Quick Search — Targeted search per strategy above, return findings only
  2. Full Investigation — Complete 7-step audit with report/build
```

Quick Search runs Step 0.5 → Step 7 only. Returns synthesized findings. No report, no build.

---

## Interactive Refinement Options

After Step 7 initial results, before committing to Steps 8a/8b:

```text
🐺 Initial search complete. Before proceeding:
  1. Continue → Full investigation (report or build)
  2. Deeper on finding #N — Re-search with expanded budget
  3. Skip source type — Exclude community-pulse / Reddit / etc.
  4. Change strategy — Switch to rule-id-driven / targeted-docs / etc.
  5. Export findings only — JSON / Markdown / SARIF
```

---

## Comparative Analysis Decomposition (for Country A vs Country B / Option X vs Option Y)

When comparing two or more distinct systems/options, decompose with mirrored subagents per option plus shared foundation:

| Subagent | Domain Focus | Sources |
| ---------- | -------------- | --------- |
| 1A. Option A Official | Authority sources for Option A | Gov A portals, statutes, official docs |
| 1B. Option B Official | Authority sources for Option B | Gov B portals, statutes, official docs |
| 2A. Option A Policy | Recent changes in Option A | Gov A announcements, legal blogs |
| 2B. Option B Policy | Recent changes in Option B | Gov B announcements, legal blogs |
| 3. Community Intelligence | Lived experience for both options | Reddit, forums, expat communities (both) |
| 4. Alternative & Fallback | Third options, eligibility, trade-offs | Comparison sites, specialist advisors |
| 5. Practical Logistics | Costs, housing, tax, daily ops (both) | Cost-of-living, relocation, tax advisers |
| 6. Risk & Cross-Border | Failure modes, appeals, cross-border tax, document pipelines | Legal resources, tax treaties, case law |

Key: Shared foundation (documents, profile) researched once. Option-specific tracks in parallel. Convergent settlement researched once.
