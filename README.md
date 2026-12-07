# Tornex — Agentic Software Development Framework

Tornex is a technology and model independent framework for organizing AI assisted software development. It uses Markdown records to keep task authority, project context, technical decisions, evidence and review outcomes understandable to people and agents.

Tornex provides a documented working method and reusable project profile. It is not an agent runtime, autonomous orchestrator, or project specific software stack.

## What it provides

- **Context management:** one authoritative home for each kind of information, with role based and task relevant context loading.
- **Persistent technical memory:** stable task, phase, report, report section and architecture decision identifiers, with a report index that links work to evidence.
- **Role and authority boundaries:** the user's task prompt grants operational authority. A plan describes work but does not authorize it.
- **Architecture governance:** an active architecture catalog, version history, Architecture Decision Records (ADRs), and explicit user approval for decisions.
- **Independent technical review:** each task receives a separate technical review. User acceptance remains a separate decision made by the user or team.
- **Phase based Git workflow:** commits, pushes, pull requests and merges are managed at phase boundaries, with controlled parallel work.

## Choose a profile

| Profile | Good fit | Process detail |
| --- | --- | --- |
| [Tornex Heavy](tornex-heavy/) | Complex, multi component work with substantial research, contracts or architecture concerns | Detailed task and phase planning, comprehensive technical reports, broad architecture reviews |
| [Tornex Medium](tornex-medium/) | MVPs and standard software projects where a lighter process is useful | Work package phases, L1/L2/L3 reports, change focused architecture reviews |

The profiles retain the same authority model, task level independent review, phase based Git workflow and mechanical document checker. Heavy and Medium differ in process detail, not automation. Tornex Light is planned for a later v2.1 task and is not included in this release.

## Versioning

Tornex uses Semantic Versioning across the profiles. The original Lean v2.0 Heavy and Medium snapshot is preserved as [v2.0.0](https://github.com/FurkanTornado/tornex/releases/tag/v2.0.0). Tornex v2.1.0 is in development and has not been released.

Heavy and Medium are independently installable from this repository. Light will use the same single-repository and independent-package model when its separately authorized implementation and acceptance are complete.

## Repository layout

```text
tornex/
├── .github/workflows/framework-check.yml
├── tornex-heavy/
│   ├── AGENTS.md
│   ├── PROJECT_WORKFLOW.md
│   ├── project_context/
│   └── scripts/
└── tornex-medium/
    ├── AGENTS.md
    ├── PROJECT_WORKFLOW.md
    ├── project_context/
    └── scripts/
```

Each profile is self contained. Copy its contents into a new project repository, then adapt its project README, plans, architecture and actual checks to that project. Preserve its `AGENTS.md` entry point and centralized `project_context/AGENT_RULES.md` ownership model. Do not copy an empty plan as a real assignment, decision or approval.

## Mechanical document checks

Each profile includes a standard library Python checker and tests. From a profile directory, run:

```bash
python3 scripts/check_all.py
python3 scripts/check_all.py --require-active
python3 scripts/check_all.py --strict
python3 -m unittest discover -s scripts -p 'test_*.py'
```

The default check supports a fresh, empty planning skeleton. `--require-active` additionally requires exactly one ACTIVE architecture. `--strict` checks unresolved local references and phase dependencies that need resolution before integration; use both flags together when appropriate.

- **PASS:** the supported mechanical checks completed. It does not prove technical correctness or user acceptance.
- **WARNING:** a check could not establish a definite structural violation, such as an unresolved link that might refer to parallel work or a table with a recognized alternate layout. Warnings do not fail normal validation or CI.
- **FAIL:** a definite structural problem was found, or strict integration checks found unresolved references that need resolution. A checker runtime error or invalid option exits with code 2.

The checker is read only. It does not edit documents, update task or phase status, make architecture decisions, accept work, perform Git operations or merge branches. It supports a small documented Markdown subset rather than full CommonMark. Review the checker output and use an independent technical review for semantic correctness.

## GitHub Actions

The repository workflow validates Heavy and Medium independently on pushes and pull requests, runs each profile's regression suite, performs strict integration checks, and verifies byte equality of the shared checker and tests. Warnings remain visible without failing a job. Each profile also keeps a standalone workflow so a copied profile can validate its own project. Workflows do not commit, push or merge.

Branch protection and review requirements are repository settings and are not managed by Tornex.

## License

No license is included. Choose a license explicitly before redistributing the framework.
