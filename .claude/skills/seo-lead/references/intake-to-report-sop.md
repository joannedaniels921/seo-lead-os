# Intake to report procedure

Use this for an ongoing engagement. A one-off request can enter at the stage it needs, once the client is locked.

## Stage map

| Stage | Entry condition | Work | Exit condition |
|---|---|---|---|
| 1. Intake | Slug created with `init_client` | Discover, confirm, lock | Human confirmed, `Status: LOCKED` |
| 2. Baseline | Client locked | Save GSC, crawl and profile evidence | Files named with source and dates |
| 3. Diagnose | Baseline saved | Technical audit, content map, local audit | Issues ranked, map passes validation |
| 4. Plan | Diagnosis reviewed | Choose the next sprint | Human agrees on scope |
| 5. Produce | Sprint agreed | Fix plans, pages, articles, profile work | QA verdict on every item |
| 6. Approve and apply | QA passed | Human approves, then applies or delegates | Change log updated |
| 7. Measure | Changes live | Compare equal periods | Result labeled, next action set |
| 8. Report | Period closed | Client report | Report passes QA |

## File conventions

```text
clients/<slug>/
  CLAUDE.md                  locked rules and facts
  entity-profile.json        locked facts for validators
  content-map.csv            keyword to URL ownership
  evidence/                  raw exports, never edited
  drafts/                    pages and articles in progress
  approvals/                 pruning and redirect sheets
  reports/                   client reports and change log
```

Name evidence `YYYY-MM-DD_source_scope_period.csv`, for example `2026-03-31_gsc_page-query_2026-03-01_2026-03-28.csv`. Keep raw exports unchanged and write calculations to a new file.

## Prioritizing a sprint

Score each candidate from 1 to 3, then sort by `(impact x confidence) / effort`.

| Score | Impact | Confidence | Effort |
|---|---|---|---|
| 3 | Affects a money page, indexing or calls | Confirmed in first-party data | More than one day |
| 2 | Affects a supporting page or template | Diagnosed from evidence | Half a day to a day |
| 1 | Cosmetic or isolated | Hypothesis | Under two hours |

Always place these first, whatever the score: security warnings, accidental noindex, site or form outages, wrong phone number.

## Change log row

Record every applied change in `reports/change-log.csv`, so later movement can be explained.

```text
date,url,change,reason,approved_by,baseline_period,clicks_before,impressions_before,position_before,rollback
```

## Measuring a change

1. Compare equal-length periods with the same weekdays, for example 28 days against 28 days.
2. End at the last complete day. Recent GSC days can still change.
3. Compare the changed page with similar unchanged pages, so seasonality is not mistaken for impact.
4. List anything else that happened: other edits, promotions, outages, known search updates.
5. Label the result `Improved`, `Declined`, `No clear change` or `Confounded`.

Do not judge a content change after a few days. Set a review date when the change goes live.

## Report rhythm

| Rhythm | Focus | Length |
|---|---|---|
| Weekly | Work done, blockers, urgent movement, approvals needed | One page |
| Monthly | Business outcomes, trend, what was learned, next sprint | Two to three pages |
| Quarterly | Content map review, pruning review, profile revalidation | Working session |

## Stop conditions

Pause and ask the human when:

- A locked fact is contradicted by new evidence.
- A recommendation would remove or redirect a page with clicks, links or conversions.
- Two QA rounds have failed on the same item.
- The next step needs access, payment, publishing or credentials.
- The evidence supports two causes that lead to different fixes.
