---
type: report
status: draft
fictional_sample: true
---
# SEO report: Apex Valley Plumbing (fictional sample)

Period: 2026-03-01 to 2026-03-28
Compared with: 2026-02-01 to 2026-02-28 (28 days each)
Source: `gsc-period-a.sample.csv` and `gsc-period-b.sample.csv`, web search, all devices

A weekly report normally compares shorter periods. This sample uses 28 days so the numbers are easy to follow.

## Summary

The main money page is in trouble: drain cleaning fell from 83 to 40 clicks and lost position on all five tracked queries. Total clicks fell only from 272 to 262, because water heater repair gained 18 and a new article added 10. Check the drain page for a technical fault first, and rewrite nothing until that is ruled out.

## Confirmed Data

| Metric | Earlier period | This period | Change |
|---|---|---|---|
| Clicks | 272 | 262 | -10 (-3.7%) |
| Impressions | 13,659 | 15,087 | +1,428 (+10.5%) |
| CTR | 1.99% | 1.74% | -0.25 percentage points |
| Average position | 10.6 | 11.4 | 0.8 worse |
| Non-brand clicks | 197 | 185 | -12 (-6.1%) |

| Page | Status | Clicks before | Clicks now | Position before | Position now |
|---|---|---|---|---|---|
| `/services/drain-cleaning/` | DROP_CRITICAL | 83 | 40 | 7.6 | 10.8 |
| `/blog/why-drains-smell/` | DROP_MODERATE | 47 | 38 | 9.7 | 10.3 |
| `/services/water-heater-repair/` | GAIN | 41 | 59 | 7.7 | 6.7 |
| `/blog/drain-cleaning-cost/` | GAIN | 17 | 29 | 13.5 | 12.8 |
| `/blog/water-heater-leaking/` | NEW | 0 | 10 | None | 13.6 |
| `/blog/old-coupon-2019/` | LOST | 0 | 0 | 64.0 | None |

`LOST` means the URL is absent from the later export. The old coupon page had 6 impressions and no clicks before, so nothing of value was lost.

## Diagnosed Issues

| Issue | Evidence | Confidence |
|---|---|---|
| Drain cleaning page lost ranking, not demand | All five queries moved down. Impressions fell only from 3,117 to 2,967 | Confirmed movement, cause open |
| Two own pages share the query | The cost article earned 690 impressions for "drain cleaning austin" and had no row for it before | Hypothesis for the cause |
| Weak proof on the service page | The draft has no job example and no verified rating | Confirmed gap, effect unknown |
| Orphan article | `/blog/garbage-disposal-jam/` has 0 inlinks in the crawl and is missing from the sitemap | Confirmed |

## Completed Fixes

| Date | URL | Change | Approved by |
|---|---|---|---|
| None | None | No existing page was changed in this period | Not applicable |

## Next Sprint

| Action | Owner | Success signal | Review date |
|---|---|---|---|
| Check indexing, canonical and mobile rendering of the drain page | SEO lead | Fault found or ruled out | 2026-04-03 |
| Correct anchors that point the service query to the cost article | SEO lead | One owner for the query | 2026-04-10 |
| Collect one drain job with photos and permission | Owner | Proof added to the draft | 2026-04-10 |
| Link the garbage disposal article from the drain page and add it to the sitemap | SEO lead | At least one inlink in the next crawl | 2026-04-10 |

## Needs Approval

| Item | Reason | Risk | Decision |
|---|---|---|---|
| Publish the revised drain cleaning page after the technical check | Plain price promise, scope and contact path | The page may gain or lose queries, so the old copy is saved first | PENDING |

## Missing Data

| Item | How to get it |
|---|---|
| [MISSING_DATA: calls and forms] | Phone log and form entries for both periods |
| [MISSING_DATA: security and index status] | Search Console reports for the drain cleaning URL |
