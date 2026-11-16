# Investigation Scope, Subagents, and Directory Layout — Reference

Loaded on demand from `SKILL.md` for detailed templates, prompt examples, recording paths, and directory structure.

---

## Step 0.5 Strategy Menu & Budgets

Present only when user intent is ambiguous across multiple strategies:

```text
🐺 Search Strategy (choose one or combine with +):
  1. codebase-first      — Local files only; external only if code points outward
  2. targeted-docs       — Official docs, GitHub issues for specific library/feature
  3. error-driven        — Exact error messages, stack traces, known issues
  4. rule-id-driven      — Specific linter/type-checker rule IDs and configs
  5. cve-driven          — Dependency vulnerability databases (OSV, GH Advisory)
  6. pattern-driven      — Architecture patterns, prior art, RFCs
  7. community-pulse     — Reddit, HN, dev.to, Discord — current consensus
  8. full-sweep          — All of the above (comprehensive audit default)
```

For inference rules, search budgets (max subagents/sources/time), Tier 1–5 source credibility weights, and Step 0.7 cache configuration, see `references/search-strategy-system.md`.

---

## Step 1 Investigation Scope Template

Present this scope block before Steps 2–7 (unless implicitly confirmed by Project-Manager Plan-First with clear target + mission + constraints):

```text
## Investigation Scope

Target:      [path or "current workspace"]
Mission:     [what the project is supposed to do]
Output:      [HTML report / Plan-First document / direct YOLO build / search findings]
Strategy:    [codebase-first / targeted-docs / error-driven / rule-id-driven / cve-driven / pattern-driven / community-pulse / full-sweep / combo]
Sources:     [Auto-populated from strategy — override if needed]
Criteria:    [what makes a source worth examining — e.g., "last 12 months", "official sources only", "min 10 upvotes"]
```

---

## Step 4 Best Practices Checklist

Label each finding as `good`, `warn`, or `bad` with file/line evidence:

- **Code Quality:** Consistent formatting/linting, meaningful names, appropriate abstraction, explicit error handling (no silent swallows), DRY helpers, single-responsibility modules.
- **Architecture:** Clear separation of concerns, explicit dependency boundaries, loose coupling, traceable data flow.
- **Testing:** Critical paths covered, meaningful behavioral assertions (not happy-path theater), edge-case tests, maintainable fixtures, zero silent skips when tools exist.
- **Security:** External input validation, authn/authz checks, zero committed secrets or machine-local paths, SBOM + lockfile vulnerability audit (`CVSS v4.0` + `EPSS` + `KEV` + reachability).
- **Performance:** No obvious N+1 or quadratic bottlenecks, appropriate data structures, bounded caches, resource cleanup (handles, connections, temp dirs).
- **Documentation:** Accurate `README.md`, non-obvious *why* comments, current API docs, reproducible setup, accurate root/nested `AGENTS.md`.
- **Interface & Accessibility (WCAG 2.2 AA):** Target size `>= 24x24` CSS px (SC 2.5.8), keyboard focus never obscured by sticky headers (SC 2.4.11), composited contrast `>= 4.5:1` (SC 1.4.3), `:focus-visible` indicator (SC 2.4.7), modal `role="dialog"` focus trap/restore, plus `prefers-reduced-motion`, `prefers-contrast`, and `forced-colors` media queries.
- **Observability:** Contextualized errors, structured telemetry naming OpenTelemetry signal (trace/metric/log) and semconv attribute where instrumentation is proposed.

---

## Recording Findings

| Finding Type | Location |
| --- | --- |
| Investigation notes | `docs/investigation-notes/` |
| Mermaid diagrams | `docs/backend-architecture.mmd`, `docs/frontend-architecture.mmd`, `docs/research-findings.mmd`, `docs/entire-project.mmd` |
| Reports | `docs/surgical-investigation-report.{html,json,md,sarif}` |
| Plan-First plans | `docs/plans/YYYY-MM-DD-<slug>-plan.md` |
| External research & cache | `docs/external-research/` (one note per source + `.cache/`) |
| ADR stubs (high priority) | `docs/adr/NNNN-<slug>.md` |
| Recommendations log | `docs/recommendations.md` |

---

## Using Subagents

Dispatch parallel subagents for independent retrievals (respecting concurrent slot capacity and strategy budgets):

```text
Subagent 1: "Inspect lockfiles with osv-scanner/manifests and gather CVSS v4.0 + EPSS + KEV status"
Subagent 2: "Audit codebase security, WCAG 2.2 UI rules, and observability gaps with ast-grep/linters"
Subagent 3: "Verify Tier 1-2 external specs and deprecations for recommended dependencies or patterns"
```

Give every subagent the same output envelope (`{finding, file_or_url, tier, evidence, confidence}` matching `externalResearch` in `templates/report.schema.json`) so the parent synthesizes cleanly without re-reading raw prose.

---

## Full Skill Directory Structure

```text
Surgical-Investigation/
├── SKILL.md                                      # Core skill definition & procedure
├── README.md                                     # User-facing documentation & badges
├── AGENTS.md                                     # Repo conventions, checks & sync contract
├── LICENSE                                       # MIT license
├── templates/
│   ├── report.html                               # Interactive WCAG 2.2 HTML + Mermaid 11 ELK
│   ├── report.json                               # Structured JSON report template
│   ├── report.schema.json                        # JSON Schema 2020-12 contract
│   ├── report.md                                 # Markdown report template
│   └── report.sarif                              # SARIF 2.1.0 report template
├── references/
│   ├── comparative-analysis-pattern.md           # Multi-option comparison decomposition
│   ├── due-diligence-benchmarks.md               # Non-codebase OSINT benchmarks
│   ├── external-service-auth.md                  # Multi-layer service auth debug rules
│   ├── feature-recommendation-format.md          # Endpoint/control recommendation spec
│   ├── investigation-scope-and-subagents.md      # Scope template, checklists & layout
│   ├── mermaid-best-practices.md                 # Mermaid 11 + accTitle/accDescr rules
│   ├── modern-standards.md                       # Version-pinned baseline (WCAG/CVSS/SARIF)
│   ├── sarif-schema.md                           # SARIF 2.1.0 field & priority mapping
│   ├── search-strategy-system.md                 # Strategies, budgets, cache & tiers
│   └── skill-authoring-standards.md              # Skill authoring & mirror sync rules
├── scripts/
│   ├── conform.py                                # Canonical AgentSurgery conformance gate
│   ├── run-ci-locally.py                         # Workflow-driven local CI runner
│   └── sync-skill.sh                             # 8-mirror sync & verification script
├── docs/                                         # Self-investigation artifacts & Mermaid specs
└── tests/
    ├── fixtures/report.example.json              # Validated schema fixture
    ├── scripts/                                  # Script conformance & sync behavior tests
    └── skills/test_surgical_investigation_skill.py
```
