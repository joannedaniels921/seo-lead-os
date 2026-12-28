# Quickstart: Windows

Commands use PowerShell, from the `seo-lead-os` folder.

## 1. Check the requirements

```powershell
python --version
git --version
claude --version
```

- Python must be 3.10 or newer. If Windows opens the Microsoft Store or says Python was not found, install Python from python.org, select "Add python.exe to PATH", and open a new terminal.
- Git for Windows is needed for hooks and version control.
- Another agent runner can replace Claude Code. It should read `AGENTS.md`.

## 2. Run the self-tests

```powershell
python tests\run_self_tests.py
```

The last line should be `OK`. Tests that need a missing tool, such as bash, are reported as skipped.

## 3. Install the privacy hooks

If you downloaded a ZIP, create a repository first:

```powershell
git init
```

Then install the hooks:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\install_git_hooks.ps1
```

`Bypass` applies to this one command and does not change your system policy.

Create your private blocklist and add client domains, client names and your agency name:

```powershell
Copy-Item .privacy-blocklist.example.txt .privacy-blocklist.local.txt
notepad .privacy-blocklist.local.txt
```

## 4. Use the safer project settings (optional)

```powershell
Copy-Item .claude\settings.example.json .claude\settings.local.json
```

This affects only this project and is gitignored.

## 5. Create a client

```powershell
powershell -ExecutionPolicy Bypass -File scripts\init_client.ps1 -Slug apex-plumbing -Domain apexvalleyplumbing.example
```

The script creates `clients\apex-plumbing\` with draft files. It never overwrites an existing client.

## 6. Start

```powershell
claude
```

Ask: `Run client-intake for apex-plumbing`. Review the table, correct it, then confirm the lock.

## 7. Add evidence

Put CSV exports in `clients\<slug>\evidence\`. In Search Console, open Performance, set the dates, then choose Export. The standard export separates pages and queries. Use an API or connector export when you need both in one file.

## Problems

| Message | Fix |
|---|---|
| `Python was not found` | Install Python, or disable the Store alias in Settings, Apps, Advanced app settings, App execution aliases |
| `running scripts is disabled` | Use the full `powershell -ExecutionPolicy Bypass -File` command |
| `Not a git repository` | Run `git init` in this folder |
| `core.hooksPath is set` | Your hooks are shared across repositories. The installer stops so it cannot change them |
| `No such file or directory` for a file that exists | The folder path is too long for Windows. Move the repository to a short path such as `C:\Projects\seo-lead-os` |
| Commit blocked | Read the file and line shown, remove the private value, stage again |
