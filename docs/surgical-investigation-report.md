# Surgical Investigation Report — Surgical-Investigation

> **Date:** 2026-11-15  
> **Mode:** Investigator  
> **Search Strategy:** `codebase-first + pattern-driven`  
> **Status:** Upgrade Complete (v1.5.0 Verified)  

---

## 🎯 Project Mission

- **Stated Mission:** Deep project investigation with strategy-driven search, multi-format output, and skill composition.
- **Success Criteria:**
  1. Accurately audit any codebase across mission, dependencies/SBOM, best practices (including WCAG 2.2 AA and observability), optimality, and agent configuration.
  2. Produce 4 deliverables (HTML, JSON Schema 2020-12, Markdown, SARIF 2.1.0) and 4 accessible Mermaid v11 diagrams (`architecture-beta` + `accTitle`/`accDescr`).
  3. Support Investigator, Project-Manager Plan-First (Step 8c), and Project-Manager YOLO execution modes.
- **Gap Analysis (Stated vs Actual):**
  - Upgraded from v1.4.0 to v1.5.0: closed HTML WCAG 2.2 AA contrast/target/focus/reduced-motion gaps, migrated to Mermaid v11 + `@mermaid-js/layout-elk`, repaired `agentFiles[].type` schema compliance and SARIF file URI validity, extracted scope/subagent tables out of `SKILL.md` (`<=300` lines), and standardized canonical `conform.py` (v2) + 8-mirror `sync-skill.sh` (v2).

---

## 📦 Dependencies Audit

> **SBOM Support:** CycloneDX / SPDX via `osv-scanner`, `trivy`, or `syft` · **Prioritization:** CVSS v4.0 + EPSS + CISA KEV + Reachability

| Dependency | Current Version | Latest Version | Status | Notes |
|------------|-----------------|----------------|--------|-------|
| `python` | `>=3.10` | `3.13` | `GOOD` | Host execution environment |
| `pytest` | `9.2.0` | `9.2.0` | `GOOD` | Zero-skip automated test execution |
| `pyyaml` | `6.0.3` | `6.0.3` | `GOOD` | YAML parser; dependency-free fallback retained |
| `jsonschema` | `4.26.0` | `4.26.0` | `GOOD` | Validates Draft 2020-12 report schema contract |
| `mermaid` + `layout-elk` | `11.x` | `11.x` | `GOOD` | CDN ESM delivery with ELK layout and light/dark sync |

---

## ⚙️ Engineering Best Practices Assessment

### Code Quality
- `GOOD` Procedural rules in `SKILL.md` fit within `<=300` lines and `<=20 KB` while scripts pass `ruff` and `mypy --strict`. — *Source: [Tier 1: Skill Authoring Standards & scripts/]*
- `GOOD` Frontmatter uses bare portable `related_skills`, quoted comma `author`, and `software-development` category. — *Source: [Tier 1: scripts/conform.py]*

### Architecture
- `GOOD` Orchestrator composes cleanly with all AgentSurgery family skills (`surgical-orchestration`, `surgical-implementation`, `surgical-hermesdothealth`, `surgical-audit`, `surgical-building`, `plastic-surgery`). — *Source: [Tier 1: AgentSurgery Family Architecture]*

### Testing
- `GOOD` Automated `pytest` suite covers skill frontmatter/structure, canonical scripts, Draft 2020-12 schema validation, and HTML WCAG rules with zero skips. — *Source: [Tier 1: tests/]*

### Security
- `GOOD` Zero hardcoded tokens, secrets, or machine-local file paths; schemas track CVSS v4.0 vectors, EPSS, KEV, reachability, and SBOM summaries. — *Source: [Tier 1: templates/report.schema.json]*

### Performance
- `GOOD` Single-pass validation and bounded markdown sizes prevent agent context exhaustion. — *Source: [Tier 1: CI Benchmarks]*

### Documentation
- `GOOD` `README.md`, `AGENTS.md`, `SKILL.md`, and `references/` are synchronized and verified against disk paths. — *Source: [Tier 1: scripts/conform.py]*

### Accessibility (WCAG 2.2)
- `GOOD` HTML templates and generated reports enforce >=4.5:1 composited contrast in dark and light themes, `scroll-margin-top: 76px`, `44x44` modal close targets, keyboard focus trapping, and reduced-motion/forced-colors media queries. — *Source: [Tier 1: W3C WCAG 2.2]*

### Observability
- `GOOD` `run-ci-locally.py` evaluates every CI check without short-circuiting, and SARIF results reference concrete file URIs. — *Source: [Tier 1: scripts/run-ci-locally.py & OASIS SARIF 2.1.0]*

---

## 📊 Implementation Optimality

- **Algorithm Fit:** Frontmatter extraction combines `yaml.safe_load` with a fast fallback; `sync-skill.sh` resolves `realpath` across parent directories and leaf symlinks.
- **Complexity:** O(N) single-pass scans over repository files and install roots.
- **Resource Usage:** Minimal runtime memory footprint; HTML reports use CDN ESM modules without a heavy Node build step.
- **Alternative Approaches:** Declarative markdown procedures plus Draft 2020-12 JSON Schema contracts balance LLM flexibility with deterministic validation.
- **Scalability (10x Load):** Search budgets, cache TTLs, and proportional output gates handle large multi-repo investigations cleanly.

---

## 📐 Architecture Diagrams

### Backend Architecture
```mermaid
architecture-beta
    accTitle: Surgical-Investigation Backend Architecture Pipeline
    accDescr: Pipeline connecting Step 0 mode selection through Steps 0.5 and 0.7 search strategy and cache lookup, Steps 1 through 7 core investigation, Steps 7.5 and 8a multi-format delivery, Steps 8b and 8c Project-Manager YOLO and Plan-First modes, and the 4-pillar Best You Can Do closeout.

    group input(cloud)[Trigger and Mode Gate]
    service user(server)[User Prompt] in input
    service mode(cloud)[Step 0 Mode Gate] in input

    group inv(server)[Investigator Pipeline]
    service strategy(disk)[Steps 0.5-0.7 Strategy and Cache] in inv
    service core(server)[Steps 1-7 Core Investigation] in inv
    service formats(database)[Steps 7.5-8a Multi-Format Reports] in inv

    group pm(disk)[Project-Manager Modes]
    service plan(disk)[Step 8c Plan-First Document] in pm
    service yolo(server)[Step 8b YOLO Direct Execution] in pm

    group esc(cloud)[Escalation and Verification]
    service pillars(cloud)[4-Pillar Best You Can Do] in esc
    service closeout(server)[Step 9 Verification and Closeout] in esc

    user:R --> L:mode
    mode:R --> L:strategy
    strategy:R --> L:core
    core:R --> L:formats
    core:B --> T:plan
    core:B --> T:yolo
    formats:R --> L:pillars
    pillars:R --> L:closeout
    yolo:R --> L:closeout
    plan:R --> L:closeout
```

### Frontend Architecture
```mermaid
flowchart LR
    accTitle: Surgical-Investigation Frontend Delivery Pipeline
    accDescr: Data flow from synthesized findings and recommendations into interactive HTML, JSON Schema 2020-12 export, Markdown summaries, and SARIF 2.1.0 alerts for browser interactivity and CI gates.

    subgraph DataPipeline["Investigation Data Synthesis"]
        CoreData["Synthesized Findings & Recommendations"]
    end

    subgraph OutputFormats["Multi-Format Delivery (Step 7.5 & 8a)"]
        CoreData --> HTMLOut["HTML Report (WCAG 2.2 AA)"]
        CoreData --> JSONOut["JSON Export (Schema 2020-12)"]
        CoreData --> MDOut["Markdown Document (PRs & Wikis)"]
        CoreData --> SARIFOut["SARIF 2.1.0 (Code Scanning)"]
    end

    subgraph HTMLInteraction["HTML Report Interactivity"]
        HTMLOut --> Nav["Sticky Top Navigation Bar"]
        HTMLOut --> MermaidRender["Mermaid v11 + ELK (Dark/Light Sync)"]
        HTMLOut --> ModalTrigger["Accessible Follow-up Modal"]
        HTMLOut --> ImplementBtn["IMPLEMENT Button Trigger"]

        ModalTrigger --> AgentBridge["Hermes Agent Bridge / Clipboard Fallback"]
        ImplementBtn --> AgentBridge
    end

    subgraph CIIntegration["CI / Static Analysis Consumption"]
        SARIFOut --> GHScan["GitHub Code Scanning Alerts"]
        JSONOut --> AutomatedGates["check-jsonschema & Quality Gates"]
        MDOut --> PRSummary["Pull Request Summary Comment"]
    end
```

### Research Findings
```mermaid
flowchart TD
    accTitle: Surgical-Investigation Research and Credibility Architecture
    accDescr: Eight search strategies in Step 0.5 feed the incremental fingerprint-keyed cache in Step 0.7 and Tier 1 through Tier 5 credibility weighting to rank verified findings and recommendations.

    subgraph Strategies["8 Search Strategies (Step 0.5)"]
        CF["codebase-first (Budget: 60s, 2 agents)"]
        TD["targeted-docs (Budget: 90s, 3 agents, 5 sources)"]
        ED["error-driven (Budget: 90s, 3 agents, 5 sources)"]
        RD["rule-id-driven (Budget: 60s, 2 agents, 4 sources)"]
        CD["cve-driven (Budget: 60s, 2 agents, 3 sources)"]
        PD["pattern-driven (Budget: 120s, 3 agents, 6 sources)"]
        CP["community-pulse (Budget: 90s, 3 agents, 5 sources)"]
        FS["full-sweep (Budget: 300s, 6 agents, 15 sources)"]
    end

    subgraph Caching["Incremental Cache Subsystem (Step 0.7)"]
        CachePath["docs/external-research/.cache/"]
        CacheKey["Key: strategy + query + fingerprint"]
        CacheTTL["TTL: Tier 1/2: 7d | Tier 3: 3d | Tier 4/5: 1d"]
        CachePath --- CacheKey --- CacheTTL
    end

    subgraph Credibility["Source Credibility Tiers"]
        T1["Tier 1 (Weight 1.0): Official Docs, Specs, RFCs"]
        T2["Tier 2 (Weight 0.8): Accepted GH Issues, SO Answers"]
        T3["Tier 3 (Weight 0.6): Technical Blogs, Vendor Discussions"]
        T4["Tier 4 (Weight 0.4): Reddit, HN, Dev.to, Discord"]
        T5["Tier 5 (Weight 0.2): Unverified Web, Marketing"]
    end

    Strategies --> Caching
    Caching --> Credibility
    Credibility --> Synthesis["Ranked Findings & Actionable Recommendations"]
```

### Entire Project — Full System View
```mermaid
flowchart TB
    accTitle: Surgical-Investigation Full System Architecture
    accDescr: End-to-end overview from user prompt and Step 0 mode selection through the 7-step core investigation, composed AgentSurgery family skills, Investigator multi-format outputs, Project-Manager Plan-First and YOLO modes, and Step 9 verification.

    subgraph ClientLayer["User Interaction & Activation"]
        UserPrompt["User Prompt: 'Investigate project'"] --> S0["Step 0: Mode Selection Prompt"]
        S0 --> S05["Step 0.5: Search Strategy Inferred/Selected"]
    end

    subgraph OrchestrationCore["Surgical-Investigation Core"]
        S05 --> AuditLoop["7-Step Surgical Investigation Core"]
        AuditLoop --> Step1["1. Scope Definition & Identity Check"]
        AuditLoop --> Step2["2. Mission Verification"]
        AuditLoop --> Step3["3. Dependency & SBOM Audit"]
        AuditLoop --> Step4["4. Best Practices & WCAG Assessment"]
        AuditLoop --> Step5["5. Optimality Check"]
        AuditLoop --> Step6["6. Agent Files Audit"]
        AuditLoop --> Step7["7. External Research"]
    end

    subgraph SkillComposition["Composed AgentSurgery Family Skills"]
        Step1 -.-> SO["surgical-orchestration (Parallel Dispatch)"]
        Step3 -.-> SIMPL["surgical-implementation (Execution)"]
        Step4 -.-> SA["surgical-audit (Verification & Audits)"]
        Step6 -.-> SHH["surgical-hermesdothealth (.hermes Health)"]
        Step4 -.-> SB["surgical-building & plastic-surgery"]
    end

    subgraph Deliverables["Outputs & Verification"]
        InvestigatorMode["Investigator Mode"] --> Formats["4 Deliverables (HTML, JSON, MD, SARIF)"]
        PlanFirstMode["Project-Manager Plan-First"] --> PlanDoc["Step 8c: Implementation Plan Document"]
        ProjectManagerMode["Project-Manager YOLO"] --> DirectBuild["Step 8b: Direct Build & Verify"]
        Formats --> EscalationGate["Best You Can Do Protocol"]
        PlanDoc --> Verification["Step 9: Verification & Closeout"]
        DirectBuild --> Verification
        EscalationGate --> Verification
    end

    AuditLoop --> InvestigatorMode
    AuditLoop --> PlanFirstMode
    AuditLoop --> ProjectManagerMode
```

---

## 📋 Findings Summary

- `GOOD` **Mission Alignment**: Stated purpose and v1.5.0 workflow implementation match across skills, references, templates, and tests.
- `GOOD` **Multi-Format Parity & Schema**: HTML, JSON Schema 2020-12, Markdown, and SARIF 2.1.0 deliverables validate cleanly.
- `GOOD` **WCAG 2.2 AA & Mermaid v11**: Reports support ELK layouts, >=4.5:1 composited contrast across dark/light themes, keyboard modal focus trapping, and reduced-motion rules.
- `GOOD` **Canonical Conformance & Sync**: `conform.py` (v2) and `sync-skill.sh` (v2) standardize validation and 8-target installation across the AgentSurgery family.

---

## 💡 Prioritized Recommendations

### High: Automated SARIF Report Upload via GitHub Action
- **Why:** Delivers immediate value by showing automated code scanning alerts directly in GitHub PRs.
- **What:** Add reusable GitHub Action workflow calling surgical-investigation in SARIF mode.
- **Endpoint / CLI:** `surgical-investigation run --mode investigator --format sarif --out docs/`
- **Interactive Control / UI:** GitHub Security tab alerts and inline PR checks.
- **Estimated Effort:** 1 day
- **Source:** [Tier 1: OASIS SARIF 2.1.0 Standard & GitHub Docs]

### Medium: CLI Diagnostic Pre-flight Subcommand
- **Why:** Enables terminal-first developer usage without invoking chat models.
- **What:** Add `scripts/investigate.py` CLI runner supporting mode and strategy flags.
- **Endpoint / CLI:** `python3 -m surgical_investigation --target . --mode investigator`
- **Interactive Control / UI:** Terminal progress bar with interactive strategy selection menu.
- **Estimated Effort:** 2 days
- **Source:** [Tier 2: Agent CLI Architecture Standards]

### Medium: External Research Cache Invalidation Manager
- **Why:** Avoids redundant network calls while guaranteeing stale cache eviction.
- **What:** Implement git commit tree hash check to invalidate expired query caches.
- **Endpoint / CLI:** `surgical-investigation cache prune --max-age 7d`
- **Interactive Control / UI:** Force-refresh toggle switch in HTML report header.
- **Estimated Effort:** 1-2 days
- **Source:** [Tier 1: SKILL.md Step 0.7 Cache Specification]

---

*Generated by Fenrie · Surgical-Investigation Skill · Stand back. I've got this. 🐺*
