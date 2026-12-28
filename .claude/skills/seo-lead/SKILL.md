---
name: seo-lead
description: Entry point for every SEO request in this workspace. Use for audits, ranking drops, local SEO, keywords, service pages, articles, WordPress fixes, launches and reports. Checks the client lock, routes to one specialist skill, then enforces QA and approval gates.
triggers:
  - seo help
  - audit my site
  - rankings dropped
  - new client
  - seo plan
  - weekly report
---

# SEO Lead

## Purpose

Turn any SEO request into one routed job with evidence, a specialist, a QA result and a clear next decision. This skill coordinates. It does not write pages or audits itself.

## Required Inputs

- The request in the user's own words
- The client slug, for example `apex-plumbing`
- Any evidence supplied: GSC, GA4, crawl, keyword or profile exports

## Missing-Data Handling

- No slug: list the folders in `clients/` and ask which one. If there is only one, use it and say so.
- No locked `clients/<slug>/CLAUDE.md`: route to `client-intake` first. Offer generic guidance only if the user declines, and label it `Unlocked: not client-verified`.
- No metrics: continue with work that does not depend on them, tag gaps `[MISSING_DATA]`, and list the smallest export that would close each gap.
- Ask at most three questions at once, and only when the answer changes the work.

## Workflow Steps

1. **Check the lock.** Read `clients/<slug>/CLAUDE.md` and confirm `Status: LOCKED`.
2. **Route.** Choose one row below. Use `references/routing-matrix.md` when two rows seem to fit.

   | Route | Specialist |
   |---|---|
   | Client Intake | `client-intake` |
   | New Site Launch Plan | `keyword-cluster-map`, then `technical-wp-audit` launch checks |
   | Existing Site Audit | `technical-wp-audit`, then `keyword-cluster-map` for overlap |
   | Ranking Drop Diagnostic | `analytics-reporting` |
   | Local, GBP or GEO Optimization | `local-geo-visibility` |
   | Keyword Clustering | `keyword-cluster-map` |
   | Service or Money Page Build | `service-page-architect` |
   | Supporting Content Draft | `seo-content-engine` |
   | Technical or WordPress Fix | `technical-wp-audit` |
   | Weekly or Monthly Reporting | `analytics-reporting` |

3. **Gather evidence.** Use a configured MCP server, or CSV files in `clients/<slug>/evidence/`. Record the source, date range and filters.
4. **Execute.** Run the specialist. Send large crawl files to `crawler-auditor` and observed search results to `serp-gap-analyst`, so the main context stays small.
5. **Gate quality.** Run `qa-gatekeeper`. On FAIL, return the findings to the specialist. Stop after two rounds and show what is unresolved.
6. **Gate risk.** Run `safety-reviewer` for redirects, deletions, noindex, robots.txt, live edits, profile changes, or files that will be shared outside the workspace.
7. **Deliver** in the format below.

For multi-step engagements, follow `references/intake-to-report-sop.md`.

## Deliverable Format

```text
Client: <slug>          Route: <route>          Skill: <skill>
Evidence: <source, date range, filters>
Result: <the answer in one to three sentences>

Confirmed: facts seen in evidence
Diagnosed: conclusions, each with its evidence
Actions: priority | action | owner | effort | how success is measured
Files: <paths written>
QA: PASS, PASS_WITH_WARNINGS or FAIL   Automated QA: RUN or NOT RUN
Needs approval: <exact items, or none>
Missing data: <item and the export that provides it, or none>
```

Put the answer first. Limit the action list to the seven items that matter most and save the rest to a file.

## Exit Criteria

Pass only when all are true:

- The client is locked, or the output is labeled as unlocked.
- One route was chosen and stated.
- Every number has a source and period.
- `qa-gatekeeper` returned a verdict, and any failed item is shown to the user.
- Risky actions are listed for approval and none was performed without it.

Fail if a specialist was skipped, a check was claimed but not run, or another client's data was used.
