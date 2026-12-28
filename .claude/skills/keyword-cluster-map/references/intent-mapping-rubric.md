# Intent mapping rubric

## Intent types

| Intent | The searcher wants to | Typical wording | Page type |
|---|---|---|---|
| `navigational` | Reach a known business | Brand name, brand plus phone | `home`, `contact` |
| `transactional` | Hire, book or call now | service plus city, near me, emergency | `service`, `location` |
| `commercial` | Choose a provider | best, company, reviews, quote | `service`, `location`, `home` |
| `commercial-investigation` | Compare options or cost before choosing | cost, versus, worth it | `blog` |
| `informational` | Understand or fix something | why, how, what, signs of | `blog` |

Wording is only a clue. The search results show how the need is currently understood.

## Reading search results

Check from the target location when possible, and record date, device and place.

| Observation | Suggests |
|---|---|
| Map results and local business pages | Transactional |
| Directories and "best" lists | Commercial |
| Guides, videos and question boxes | Informational |
| Calculators and price guides | Commercial investigation |
| Even mix | Split intent: choose the segment the client can serve best |

If most leading results are a different page type from the one planned, change the plan or explain the reason.

## Intent score

Score each query from 0 to 2 per row.

| Test | 0 | 1 | 2 |
|---|---|---|---|
| Hiring language | None | Implied | Direct |
| Local need | None | Implied | City or near me |
| Urgency | None | Some | Problem happening now |
| Local results shown | None | Some | Map and local pages lead |

- 6 to 8: service or location page
- 3 to 5: check results by hand, often `commercial` or `commercial-investigation`
- 0 to 2: article

If the search results were not checked, the last row is `[MISSING_DATA]`, the highest possible total is 6, and confidence is `Low`.

## Clustering test

Two queries belong together when all are true:

1. The same person could ask both at the same moment.
2. One page can answer both without a detour.
3. The results share the same dominant page type.

As a practical check, three or more shared URLs in the first ten results supports one cluster. One or none supports two clusters. This is a working rule, not a search engine threshold.

## Business fit

Volume does not override fit.

| Fit | Meaning | Action |
|---|---|---|
| A | Core service, served area, good margin according to the client | Plan first |
| B | Real service, secondary value | Plan after A |
| C | Related education that supports A or B | Plan as an article |
| X | Not offered, not served or misleading | Exclude and list |

Ask the client for margin and capacity. Never assume them.

## Priority

```text
priority = fit (A=3, B=2, C=1) + evidence (0 to 3) + ease (0 to 2)
```

| Evidence points | Meaning |
|---|---|
| 3 | Own GSC impressions or conversions |
| 2 | Keyword tool export |
| 1 | Dated search result observation |
| 0 | Idea only |

Ease: 2 means improve an existing page, 1 means a new page with proof available, 0 means proof is missing.

## Worked example

Fictional client, no keyword tool export supplied.

| Query | Intent | Owner | Reason |
|---|---|---|---|
| drain cleaning austin | transactional | `/services/drain-cleaning/` | Wants to hire locally |
| clogged drain austin | transactional | `/services/drain-cleaning/` | Same need, same page |
| drain cleaning cost austin | commercial-investigation | `/blog/drain-cleaning-cost/` | Wants to understand price first |
| why does my drain smell | informational | `/blog/why-drains-smell/` | Wants a cause and a fix |

Volume and difficulty for every row: `[MISSING_DATA]`, because no export was provided.
