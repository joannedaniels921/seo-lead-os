# Design decisions

This records what was studied, what was not, and why the repository is built this way.

## Reference review: scope and limits

The plan was to make temporary shallow clones of four public repositories. Git was not available on the build machine, and the file listing service had reached its request limit. The public README of each repository was read over HTTPS instead, without saving a copy.

| Repository | README | File tree, skills and code |
|---|---|---|
| `AgriciDaniel/claude-seo` | First part read | `[NOT_REVIEWED]` |
| `seranking/seo-skills` | First part read | `[NOT_REVIEWED]` |
| `ninryt/seo-analysis-skill` | Read in full | `[NOT_REVIEWED]` |
| `coreyhaines31/marketingskills` | First part read | `[NOT_REVIEWED]` |

All four were reachable, so none is marked `[UNREACHABLE_DURING_BUILD]`. Because their internal files were not read, this document makes no claim about their code quality, prompt size, validators, safety controls or client isolation. "Not described in the part read" does not mean "missing".

No text or code was copied. The review was used for feature comparison only.

## What the READMEs showed

| Theme | Observation | Decision here |
|---|---|---|
| Breadth | One project presents about 30 sub-skills and 20 agents. Another lists 32 skills | Eight skills with one owner per decision, for local-business work |
| Compactness | One project uses a single skill with one workflow reference | Keep short skill files, but split references so only the needed file loads |
| Shared context | The marketing project has its skills read one shared product context first | Require a locked client profile before client work |
| Data source | One pack builds most skills around its own data service | Make CSV the default and every connection optional |
| Installation | One project gives instructions for a user-wide skills folder | Install inside the project folder only |
| Conversion | One SEO project puts usability and funnel analysis outside its scope. The marketing project has separate conversion skills | Build proof, offer clarity and contact path into the service page skill |

## Gap matrix

These risks were identified from first principles and the project brief. They are not findings about the projects above.

| Risk | Response |
|---|---|
| Client facts mix between projects | One gitignored folder and one locked profile per client |
| Prompt bloat | Line limits enforced by tests, references loaded on demand |
| Overlapping advice | Ownership table in `routing-matrix.md` |
| Invented metrics or claims | `[MISSING_DATA]` tags and a claim check against confirmed records |
| Quality rules that exist only as prompts | Python validators with exit codes |
| Unsafe pruning | Conservative rules, missing evidence blocks deletion, human approval |
| Pages that rank but do not convert | Contact path is an automated check, proof and scope are required |
| Private data in public commits | Ignore rules, scanner, local blocklist and hooks |
| Platform friction | Matching PowerShell and bash scripts, Python standard library only |

## Key decisions

**A profile must be confirmed by a person.** Research can find conflicting facts. The setup script therefore creates `CLAUDE.draft.md`, and only the intake skill writes `CLAUDE.md` after confirmation.

**Missing evidence is treated as risk.** A blank link count is not zero. The pruning script returns `KEEP` or `REFRESH` when it cannot judge safely.

**Averages are recalculated.** Average position is weighted by impressions and CTR is computed from totals, because averaging exported rows gives wrong results.

**Warnings and errors differ.** A draft with tagged gaps can move forward for review. The same gaps fail a final check.

**Hooks fail closed.** If Python is missing or the scan cannot finish, the commit is blocked.

**Shared hooks are left alone.** If `core.hooksPath` is set, the installer stops, because changing that folder could affect other repositories.

**One phrase list.** The skill and validator read the same text file, so they cannot drift apart.

**Self-contained scripts.** A few small helper functions repeat between scripts. This keeps every script usable alone and avoids a package layout.

## Trade-offs

- Narrower coverage than large packs: no e-commerce, paid media, app store or international workflow.
- CSV work takes more manual steps than a paid data integration.
- Strict claim checks sometimes flag harmless wording.
- Agent rules depend on the model following them. Scripts, permission prompts and human review provide the stronger controls.
