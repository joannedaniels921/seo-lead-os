# seo-lead-os

**One SEO lead, eight focused skills, one private workspace per client.**

`seo-lead-os` is an open-source, project-scoped SEO workspace for Claude Code, with an `AGENTS.md` bridge for Codex CLI and other agent runners. It is built for people who manage several local-business sites and need output they can check, approve and defend.

What makes it different:

- **Lean orchestrator.** `seo-lead` routes each request to one specialist. References load only when needed.
- **Per-client isolation.** Every client lives in `clients/<slug>/`, which git ignores.
- **Discovery to lock intake.** Facts are researched, shown to a human, and saved only after confirmation.
- **Data-truth grounding.** A missing number is written as `[MISSING_DATA]`, never estimated.
- **Automated QA in Python.** Titles, metas, claims, anchors, schema and cannibalization are checked by code.
- **Pages built to convert.** Service pages need a call path above the fold, verified proof and clear scope.
- **Privacy firewall.** A secret and blocklist scanner runs before each commit once hooks are installed.

No `pip install`. No API key required. CSV exports work out of the box.

## How it works

```mermaid
flowchart LR
    A[User Request] --> B[seo-lead]
    B --> C{Client profile locked?}
    C -- No --> D[client-intake: discover, confirm, lock]
    D --> E
    C -- Yes --> E[Evidence Layer: MCP or CSV]
    E --> F[Specialist Skill]
    F --> G{qa-gatekeeper}
    G -- Fail --> F
    G -- Pass --> H{safety-reviewer}
    H -- Needs approval --> I[Human Decision]
    I --> J
    H -- Safe --> J[Sheets and Docs-Ready Output]
```

## Quickstart (about 3 minutes)

You need Python 3.10 or newer, git, and Claude Code or another agent runner. Open a terminal in this folder.

**Windows PowerShell**

```powershell
python tests\run_self_tests.py
powershell -ExecutionPolicy Bypass -File scripts\install_git_hooks.ps1
powershell -ExecutionPolicy Bypass -File scripts\init_client.ps1 -Slug apex-plumbing -Domain apexvalleyplumbing.example
claude
```

**macOS and Linux**

```bash
python3 tests/run_self_tests.py
bash scripts/install_git_hooks.sh
bash scripts/init_client.sh apex-plumbing apexvalleyplumbing.example
claude
```

Hook installation needs the folder to be a git repository, so run `git init` first if you downloaded a ZIP.

Then ask in plain language:

```text
Run client-intake for apex-plumbing
Why did our drain cleaning page lose clicks? Compare the two GSC exports in evidence/
Build the water heater repair service page
```

Full guides: [Windows](docs/QUICKSTART_WINDOWS.md) and [macOS or Linux](docs/QUICKSTART_MAC_LINUX.md).

## Try it without a client

Everything in `examples/sample-client-apex-plumbing/` is fictional.

```bash
cd examples/sample-client-apex-plumbing
python ../../scripts/qa_validator.py service-page-draft.sample.md --content-map content-map.sample.csv --entity entity-profile.json
python ../../scripts/gsc_compare.py --before gsc-period-a.sample.csv --after gsc-period-b.sample.csv --by page
python ../../scripts/url_prune_matrix.py --crawl crawl-export.sample.csv --gsc gsc-period-b.sample.csv
```

The sample page returns `PASS_WITH_WARNINGS`, because it still lists proof the client has to supply. Add `--final` and it fails until that proof exists.

## What is inside

### Skills

| Skill | Job |
|---|---|
| `seo-lead` | Routes requests, enforces the evidence, work, QA and delivery loop |
| `client-intake` | Researches facts, shows conflicts, locks the profile after confirmation |
| `technical-wp-audit` | Crawl, index, speed and WordPress fixes, URL pruning review |
| `local-geo-visibility` | Google Business Profile, citations, reviews, AI search citability |
| `keyword-cluster-map` | One intent per URL, hub and spoke links, anchor guidance |
| `service-page-architect` | Service and money pages that rank and generate leads |
| `seo-content-engine` | Briefs and supporting articles under a strict editorial contract |
| `analytics-reporting` | GSC deltas, ranking-drop diagnosis, client reports |

### Subagents

| Agent | Job |
|---|---|
| `crawler-auditor` | Read-only analysis of crawl, sitemap and status evidence |
| `serp-gap-analyst` | Compares a page with observed search results |
| `qa-gatekeeper` | Independent pass or fail review before delivery |
| `safety-reviewer` | Reviews risky, destructive or private-data actions |

### Scripts

| Script | Job |
|---|---|
| `qa_validator.py` | Checks drafts, reports and content maps |
| `url_prune_matrix.py` | Builds a pruning sheet where every 301 or 410 needs approval, and checks redirect maps for loops and chains |
| `sitemap_fetch.py` | Lists sitemap URLs with network and XML safety limits |
| `gsc_compare.py` | Compares two GSC exports with correct weighted averages |
| `secret_scan.py` | Finds keys, private names, emails, local paths and unknown links |
| `init_client.ps1` / `.sh` | Creates a client workspace |
| `install_git_hooks.ps1` / `.sh` | Installs the local pre-commit and pre-push checks |

## Two design approaches

This compares design choices, not measured results. Large packs can be the better fit when you need wide coverage or paid data integrations.

| Question | Lean, project-scoped (this repo) | Large global skill pack |
|---|---|---|
| Where does it install? | Inside this folder only | Often into a user-wide agent profile |
| How is work routed? | One lead, eight non-overlapping skills | Many skills or commands to choose from |
| Where do client facts live? | One locked, gitignored folder per client | Varies by pack |
| What if data is missing? | Tagged `[MISSING_DATA]`, checked by code | Varies by pack |
| Who approves risky changes? | A named human, recorded in a CSV | Varies by pack |
| Coverage | Local-business SEO in depth | Often broader: e-commerce, ads, international |

## Privacy and safety gates

- `clients/`, `.env`, `.mcp.json`, exports and image or document files are gitignored.
- Copy `.privacy-blocklist.example.txt` to `.privacy-blocklist.local.txt` and list private names. The scanner blocks them.
- Redirects, deletions, noindex, robots.txt, live edits and profile changes need explicit human approval.
- Nothing here pushes, publishes or edits a live site automatically.

A scanner lowers risk but cannot recognize every private detail. Review your diff before you publish. See [Privacy and publishing](docs/PRIVACY_AND_PUBLISHING.md) and [Safety gates](docs/SAFETY_GATES.md).

## Documentation

[Data truth policy](docs/DATA_TRUTH_POLICY.md) | [QA standards](docs/QA_STANDARDS.md) | [MCP setup](docs/MCP_SETUP.md) | [Design decisions](docs/DESIGN_DECISIONS.md) | [Contributing](CONTRIBUTING.md)

## Roadmap

These are plans, not promises.

- **v1.1:** continuous integration workflow, GA4 landing-page comparison, internal-link graph report from crawl exports.
- **v1.2:** multi-location workspaces, multilingual editorial rules, change log with before and after measurement.

## Limits

This project does not guarantee rankings, traffic, AI citations or leads. It publishes no benchmark figures, because none have been measured.

## License

[MIT](LICENSE)
