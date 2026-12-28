# Ranking drop diagnostic

Work in order. Early steps rule out false alarms and urgent faults. Do not change content until step 3 is complete.

## Step 1: tracking and logging sanity

| Check | Finding that explains the drop |
|---|---|
| Date range | Last days incomplete, holiday, unequal weekdays |
| Filters | Country, device, search type or property changed |
| Property | URL-prefix compared with domain property |
| Analytics tag | Missing, duplicated or blocked by a consent change |
| GSC versus GA4 | GSC steady while GA4 falls: likely measurement or attribution |
| Platform notes | Reported logging problem or reporting change |

GSC clicks and GA4 sessions measure different things. Compare their direction, not their totals.

**Decision:** if measurement explains the drop, fix tracking and stop.

## Step 2: technical, indexing and security

Check the affected URLs and one healthy page.

| Check | Urgent sign |
|---|---|
| Security issues and manual actions | Any active warning |
| Status and redirects | 4xx, 5xx, loop, wrong target |
| robots.txt and meta robots | New block or noindex |
| Canonical | Points to another page or host |
| Rendered copy | Main text, links or schema missing |
| Sitemap | URLs missing or changed |
| Host | Outage, firewall blocking crawlers, expired certificate |
| Template | Release, plugin or theme update near the drop date |

**Decision:** if a fault affects the dropped pages, fix it first and measure recovery before editing content.

## Step 3: query and URL segmentation

Run the page comparison, then the query comparison. Start with `DROP_CRITICAL` rows on money pages. Then split:

- Brand and non-brand
- Money pages and articles
- Device and country, when exported
- One page, one folder or the whole site

| Clicks | Impressions | Position | CTR | Read as |
|---|---|---|---|---|
| Down | Down | Stable | Stable | Lower demand, or fewer queries shown |
| Down | Stable | Worse | Down | Lost ranking for the same demand |
| Down | Stable | Stable | Down | Results layout, title, or a competing feature |
| Down | Down | Worse | Any | Lost relevance, indexing or stronger competitors |
| Up | Up | Worse | Down | New, lower-ranking queries were added |

Average position changes when the query mix changes. Confirm with individual queries.

**Decision:** name the smallest group that explains most of the loss, for example "one service page and two queries account for 80 percent of lost clicks". Calculate the share from exports.

## Step 4: results, intent and competitors

For the top lost queries, observe current results and record date, place and device.

1. Has the main page type changed, for example from service pages to directories or guides?
2. Are there new map, AI, video or question features above organic results?
3. Which pages moved above ours, and what do they show that ours does not?
4. Do two of our own URLs share the query?
5. Is there an announced search update in the period? Link the official notice. Timing alone does not prove it as the cause.

Without an older record of the results, describe the present. Do not claim that results changed.

## Step 5: prioritized recovery plan

| Priority | Fix |
|---|---|
| 1 | Security, access, indexing, broken contact path |
| 2 | Money page with confirmed lost queries |
| 3 | Overlap between own pages |
| 4 | Proof, clarity and missing answers |
| 5 | Supporting articles and links |

For each action:

```text
Action | Evidence | Confidence | Owner | Approval needed | Metric | Review date | Rollback
```

Change one major element per page at a time when possible. Do not rewrite healthy pages because the site total fell.

## Confidence labels

| Label | Requirement |
|---|---|
| Confirmed | Directly observed fault that fits the pages and date |
| Diagnosed | Two independent signals agree, and main alternatives were checked |
| Hypothesis | One signal, or alternatives remain open |

## Client message

> Clicks fell by <number> between <period A> and <period B>. Most of the loss comes from <group>. We confirmed <fact>. The most likely cause is <diagnosis>, with <label> confidence. Next we will <action>, and we will check <metric> on <date>.

Avoid promising a recovery date.
