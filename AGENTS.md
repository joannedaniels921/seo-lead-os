# Agent runner bridge

This file lets Codex CLI and other agent runners use `seo-lead-os`. The rules live in one place, so nothing is duplicated here.

1. Read `CLAUDE.md` first. Its isolation, data-truth and approval rules apply to every runner.
2. For any SEO request, read `.claude/skills/seo-lead/SKILL.md` and follow its routing.
3. Open the one specialist file it selects: `.claude/skills/<name>/SKILL.md`. Read files under `references/` only when that skill points to them.
4. Run checks with `scripts/*.py`. They need Python 3.10 or newer and no packages.

## If your runner has no subagents

Read the matching file in `.claude/agents/` and perform that role as a separate pass after the work is finished. Label the result `Self-review`, because it is not independent.

| Role | File |
|---|---|
| Crawl evidence review | `.claude/agents/crawler-auditor.md` |
| Search result comparison | `.claude/agents/serp-gap-analyst.md` |
| Final QA | `.claude/agents/qa-gatekeeper.md` |
| Risk review | `.claude/agents/safety-reviewer.md` |

## If your runner has no permission prompts

`.claude/settings.example.json` applies to Claude Code only. Set your own runner to ask before writing files, using the network or running git. The approval gates in `CLAUDE.md` still apply.

## Before finishing repository changes

```text
python tests/run_self_tests.py
python scripts/secret_scan.py
```

Never push, publish or create a remote repository. A human does that.
