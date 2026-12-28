---
name: analytics-reporting
description: Compares Search Console periods, diagnoses ranking and traffic drops in five steps, and writes client reports that separate facts from conclusions. Use for traffic drops, performance questions, change impact, and weekly or monthly reports.
triggers:
  - traffic dropped
  - rankings fell
  - compare gsc periods
  - monthly seo report
  - did the change work
---

# Analytics and Reporting

## Purpose

Explain what changed, how sure we are, and what to do next.

## Required Inputs

- Two GSC exports with equal period lengths, ideally with page and query columns
- Exact dates, search type, country and device filters
- Change log and known events
- Optional: GA4 landing pages, call or form records, crawl export

## Missing-Data Handling

- One period only: describe it and do not claim a trend.
- Unequal periods: use `--days-before` and `--days-after`, and state that volumes were scaled.
- Page and query exported separately: do not join them by guess. Ask for a combined export, or analyze them apart.
- No conversion data: write `[MISSING_DATA: calls and forms]`. Never turn clicks into estimated revenue.
- `LOST` means a URL or query is absent from the later export. It may be hidden, below the row limit or truly gone, so open the page before reporting a loss.

## Workflow Steps

1. **Validate exports:** dates, filters, row counts, property type, last complete day.
2. **Compare pages:**

   ```text
   python scripts/gsc_compare.py --before <a.csv> --after <b.csv> --by page --out <page-delta.csv>
   ```

3. **Compare queries** for every `DROP_CRITICAL` page first, with `--by query`, and add `--overlaps <file.csv>` when both columns exist.
4. **Split brand and non-brand** with the brand terms in the locked profile.
5. **For a drop,** complete all five steps of `references/ranking-drop-diagnostic.md` in order:
   1. Tracking and logging sanity
   2. Technical, indexing and deceptive-warning check
   3. Query and URL delta segmentation
   4. Search result, intent and competitor shift
   5. Prioritized recovery plan
6. **Match movement with the change log.** Timing alone is not proof. Label the conclusion `Confirmed`, `Diagnosed` or `Hypothesis`.
7. **Write the report** from `templates/client-workspace/weekly-report.template.md`, with schemas in `references/report-schemas.md`.
8. **Run QA:**

   ```text
   python scripts/qa_validator.py <report.md> --type report
   ```

The `likely_pattern` column describes arithmetic, such as "position worsened". It is a lead to investigate and not a cause.

## Deliverable Format

For a sheet: UTF-8 CSV with one header row, ISO dates, plain numbers, and percentages named with `_pct`.

For a document:

```text
Summary: the answer in three sentences
Confirmed Data: metric, period, source
Diagnosed Issues: issue, evidence, confidence
Completed Fixes: action, date, URL, approver
Next Sprint: action, owner, expected signal, review date
Needs Approval: exact item, reason, risk
Missing Data: item, how to get it
```

Lead with business outcomes when call and form data exist. Without them, lead with non-brand clicks and say that outcomes are missing.

## Exit Criteria

Pass only when:

- Totals in the report match the script output.
- Periods, filters and sources are stated.
- Confirmed and diagnosed items are in separate sections.
- Bad news is included and explained.
- Each action has an owner and a way to measure it.

Fail if a cause is stated as fact without evidence, averages were averaged, or a missing metric was estimated.
