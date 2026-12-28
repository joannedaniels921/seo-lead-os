# Privacy and publishing

## Where private data goes

| Data | Location | In git? |
|---|---|---|
| Client facts, drafts, exports, reports | `clients/<slug>/` | No |
| Credentials | Outside the repository, referenced by environment variables | No |
| MCP configuration | `.mcp.json` | No |
| Private names to block | `.privacy-blocklist.local.txt` | No |
| Fictional example | `examples/` | Yes |

Gitignored does not mean encrypted. Protect your computer and backups. Text you give an AI agent is processed by its provider, so check client agreements and your account's data settings.

## What the scanner checks

`scripts/secret_scan.py` looks for common key formats, credentials assigned in text, private keys, real email addresses, local user paths, blocked file types, links to hosts outside a short allowlist, em-dash characters and every term in your local blocklist. To link to a new public reference, add its host to `ALLOWED_HOSTS` in that script.

```text
python scripts/secret_scan.py            scan the working tree
python scripts/secret_scan.py --staged   scan exactly what will be committed
```

The pre-commit hook runs the staged scan and blocks the commit on any finding or scan error. Values are masked in the output.

## What it can miss

- A private name that is not in your blocklist
- Secrets in an unusual format or split across lines
- Private details inside commit messages or branch names
- Data already in git history
- Commits made with hooks turned off

## Before the first public push

A human does these steps. No script here pushes or creates a remote repository.

1. Fill in `.privacy-blocklist.local.txt`.
2. Run `python tests/run_self_tests.py` and `python scripts/secret_scan.py`.
3. Run `git status --ignored` and confirm that `clients/` is ignored.
4. Read the output of `git diff --cached` in full.
5. Check the commit author. Git stores your configured name and email in every commit. Use a public-safe identity for this repository:

```text
git config --local user.name "seo-lead-os contributors"
git config --local user.email "contributors@apexvalleyplumbing.example"
```

Replace these with your chosen public name and your host's no-reply address if you want commits linked to your account.

6. Commit, review `git log --stat`, then push yourself.

## If something private was committed

1. Do not push. If it was pushed, treat keys as exposed and revoke them first.
2. Remove the data from history, not only from the latest version. Deleting a file in a new commit leaves the old copy available.
3. Ask the hosting provider about cached copies and forks.
4. Tell the affected client when your agreement or the law requires it.
5. Add the term to the blocklist and add a test when the pattern was missed.
