# Quickstart: macOS and Linux

Run commands in a terminal, from the `seo-lead-os` folder.

## 1. Check the requirements

```bash
python3 --version
git --version
claude --version
```

Python must be 3.10 or newer. Another agent runner can replace Claude Code and should read `AGENTS.md`. Where this repository shows `python`, use `python3`.

## 2. Run the self-tests

```bash
python3 tests/run_self_tests.py
```

The last line should be `OK`. Windows PowerShell tests are skipped when PowerShell is not installed.

## 3. Install the privacy hooks

If you downloaded a ZIP, run `git init` first.

```bash
bash scripts/install_git_hooks.sh
cp .privacy-blocklist.example.txt .privacy-blocklist.local.txt
```

Edit `.privacy-blocklist.local.txt` and add client domains, client names and your agency name.

## 4. Use the safer project settings (optional)

```bash
cp .claude/settings.example.json .claude/settings.local.json
```

This affects only this project and is gitignored.

## 5. Create a client

```bash
bash scripts/init_client.sh apex-plumbing apexvalleyplumbing.example
```

The script creates `clients/apex-plumbing/` with draft files. It never overwrites an existing client.

## 6. Start

```bash
claude
```

Ask: `Run client-intake for apex-plumbing`. Review the table, correct it, then confirm the lock.

## 7. Add evidence

Put CSV exports in `clients/<slug>/evidence/`. In Search Console, open Performance, set the dates, then choose Export. The standard export separates pages and queries. Use an API or connector export when you need both in one file.

## Problems

| Message | Fix |
|---|---|
| `python: command not found` | Use `python3` |
| `Not a git repository` | Run `git init` in this folder |
| `core.hooksPath is set` | Your hooks are shared across repositories. The installer stops so it cannot change them |
| `bad interpreter` or `\r` error | Convert the script to LF line endings |
| Commit blocked | Read the file and line shown, remove the private value, stage again |
