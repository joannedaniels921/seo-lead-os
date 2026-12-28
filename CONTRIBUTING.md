# Contributing

Small, tested changes are the easiest to review.

## Ground rules

1. **No private data.** Use only the fictional `Apex Valley Plumbing` business in examples and tests. Its phone numbers use the reserved 555-01xx range.
2. **Original work only.** Do not paste text or code from another project, course or article.
3. **No packages.** Python code uses the standard library and supports Python 3.10 or newer.
4. **Both platforms.** A change to a `.ps1` script needs the same change in its `.sh` partner, and the reverse.
5. **Stay lean.** Limits: `SKILL.md` 160 lines, reference file 220 lines, subagent file 120 lines.
6. **One source of truth.** Banned phrases live only in `banned-ai-phrases.txt`. Character limits live in `qa_validator.py` and are explained in `docs/QA_STANDARDS.md`.
7. **No em-dash characters** and no unfinished-work markers in any file.

## Workflow

1. Create a branch.
2. Make the change, and add a test when behavior changes.
3. Run the checks:

```text
python tests/run_self_tests.py
python scripts/secret_scan.py
```

4. Read the full diff yourself before you commit.
5. Open a pull request that says what changed, why, and how you tested it.

`.gitattributes` keeps LF line endings on every platform, which the shell scripts need. Do not remove it.

## Adding a file

The self-tests compare the repository with an exact file manifest. Add new files to `MANIFEST` in `tests/run_self_tests.py`.

## Adding a skill

Extend an existing skill first. A new skill needs a job that no current skill covers, a row in `routing-matrix.md`, and the standard sections: Purpose, Required Inputs, Missing-Data Handling, Workflow Steps, Deliverable Format and Exit Criteria.

## Reporting a security or privacy problem

Do not post secrets or private client data in a public issue. Describe the type of problem and the file involved, and ask maintainers for a private channel.
