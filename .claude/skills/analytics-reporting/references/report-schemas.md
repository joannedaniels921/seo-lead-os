# Report schemas

All CSV files use UTF-8, commas, one header row, ISO dates and `[MISSING_DATA]` for unknown values. Lists inside a cell use ` | `. Import them into Google Sheets with File, Import.

## Input: GSC export

`gsc_compare.py` accepts these headers in any case:

| Field | Accepted headers |
|---|---|
| Page | `Page`, `Top pages`, `URL`, `Landing page`, `Address` |
| Query | `Query`, `Top queries`, `Keyword` |
| Metrics | `Clicks`, `Impressions`, `Position`, with `CTR` optional |

Rows that differ only in scheme, `www`, letter case or trailing slash are merged, so a slash change is not reported as a lost page.

CTR in the input is ignored and calculated again from clicks and impressions.

## Output: period comparison

```text
key,status,clicks_before,clicks_after,clicks_delta,clicks_delta_pct,impressions_before,impressions_after,impressions_delta,ctr_before_pct,ctr_after_pct,position_before,position_after,position_change,likely_pattern
```

| Column | Meaning |
|---|---|
| `status` | `DROP_CRITICAL`, `DROP_MODERATE`, `STABLE`, `GAIN`, `NEW`, `LOST`, defined below |
| `position_change` | Positive means the average position got worse |
| `clicks_delta_pct` | Blank when the earlier value was zero |
| `likely_pattern` | Arithmetic description, not a cause |

| Status | Rule | First response |
|---|---|---|
| `DROP_CRITICAL` | At least 40 percent and 10 clicks lost | Run the drop diagnostic the same day |
| `DROP_MODERATE` | At least 10 percent lost, below critical | Check the queries, then watch one more period |
| `STABLE` | Under 10 percent change | None |
| `GAIN` | At least 10 percent more clicks | Record what changed, so it can be repeated |
| `NEW` | No row in the earlier export | Compare with the publishing date |
| `LOST` | No row in the later export | Confirm the page is live. The row may be hidden or below the export limit |

Small numbers create large percentages. Report the absolute change beside any percentage based on fewer than 20 clicks.

## Output: query overlaps

```text
query,page,clicks,impressions,position,review
```

One row per page for each query where two or more pages reach 50 impressions.

## Content map

```text
url,page_type,primary_keyword,secondary_keywords,intent,funnel_stage,parent_hub,internal_links_to,anchor_guidance,volume,difficulty,data_source,status,confidence
```

## Issue sheet

```text
url,issue,evidence,evidence_date,severity,affected_urls,recommended_fix,owner,effort,approval_needed,status
```

## Pruning approval

```text
url,action,reason,clicks,impressions,referring_domains,word_count,suggested_target,confidence,approval_status,approved_by,approved_date,notes
```

## Redirect map

Fill it only with approved 301 rows: `url` becomes `source_url`, `suggested_target` becomes `target_url`, `clicks` becomes `source_clicks` and `referring_domains` becomes `source_referring_domains`. The approval columns keep their names.

```text
source_url,target_url,reason,source_clicks,source_referring_domains,approval_status,approved_by,approved_date,implemented_date,test_status,rollback
```

## Change log

```text
date,url,change,reason,approved_by,baseline_period,clicks_before,impressions_before,position_before,rollback
```

## Executive summary for Google Docs

Use headings and short tables that keep their format when pasted.

```text
# <Client> SEO report: <period>
Compared with: <period>   Source: <source and filters>

## Summary
## Confirmed Data
## Diagnosed Issues
## Completed Fixes
## Next Sprint
## Needs Approval
## Missing Data
```

| Section | Belongs here | Does not belong here |
|---|---|---|
| Confirmed Data | Numbers with source and period | Reasons |
| Diagnosed Issues | Conclusion, evidence, confidence label | Certainty without evidence |
| Completed Fixes | Work applied and verified | Drafts and plans |
| Next Sprint | Agreed or proposed actions | Unapproved risky work shown as scheduled |
| Needs Approval | Exact URLs and consequences | General requests |

## Number rules

- Clicks and impressions: whole numbers, unless scaled.
- CTR: two decimals. Position: one decimal.
- CTR change is in percentage points. Click change is in percent. Name the unit.
- Totals come from the script output, not from adding rounded cells.
- Exported rows can total less than the GSC chart, because some queries are hidden. State which total is used.

## Plain-language pairs

| Avoid | Write |
|---|---|
| Visibility surged | Impressions rose from 13,659 to 15,087 |
| Significant drop | Clicks to one page fell from 83 to 40 |
| Google penalized us | No manual action was found. Two queries lost position |
| Optimizations are ongoing | Two titles changed on 3 March, review on 31 March |
