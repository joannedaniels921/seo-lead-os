# URL pruning rules

Pruning can remove real value permanently. The script proposes, a human decides.

## Input columns

| File | Required | Improves the decision |
|---|---|---|
| Crawl CSV | `url`, `status_code` (or `Address`, `Status Code`) | `indexable`, `page_type`, `primary_topic`, `referring_domains`, `word_count`, `last_modified` |
| GSC CSV | `page`, `clicks`, `impressions` | Longest available period, ideally 12 months or more |

`primary_topic` is a short label you assign from the content map. Pages with the same label are treated as overlapping. Leave it blank when unsure.

`page_type` protects money pages. A weak page with a blank type returns `REFRESH`, never a redirect or delete review.

Use one property for both files. The script stops when the GSC export is empty or belongs to another hostname, because both would look like zero clicks on every page.

`referring_domains` must come from a link tool or the GSC links report. Leave it blank when unknown. Never enter 0 as a guess, because 0 permits a delete review.

## Decision order

The first matching rule wins.

| Order | Condition | Action |
|---|---|---|
| 1 | Status missing or 5xx | `KEEP`, fix availability or recrawl |
| 2 | Already a 3xx | `KEEP`, confirm one hop |
| 3 | 404 or 410 with links or clicks | `301_CONSOLIDATE_REVIEW` |
| 4 | 410 without links or clicks | `KEEP`, already removed |
| 5 | 404 with zero links and GSC supplied | `410_DELETE_REVIEW` |
| 6 | Home, service, location, contact, about, legal | `KEEP`, or `REFRESH` for a weak service or location page |
| 7 | No GSC data | `KEEP` |
| 8 | `indexable` is false | `KEEP`, GSC cannot show its value |
| 9 | Clicks at or above threshold (default 10) | `KEEP` |
| 10 | Impressions at or above threshold (default 100) | `REFRESH` |
| 11 | Weak, `page_type` missing | `REFRESH` |
| 12 | Weak, and a stronger page covers the same topic | `301_CONSOLIDATE_REVIEW` |
| 13 | Weak, link data missing | `REFRESH` |
| 14 | Weak, has links | `301_CONSOLIDATE_REVIEW` |
| 15 | Weak, modified date missing | `REFRESH` |
| 16 | Weak, changed within 180 days | `KEEP` |
| 17 | Weak, no links, no overlap, stale | `410_DELETE_REVIEW` |

A page chosen as a redirect target is then raised to `REFRESH`, so no redirect ends on a page that is itself being removed.

Thresholds are starting points, not search engine rules. Adjust them with `--min-clicks`, `--min-impressions` and `--min-age-days` for site size and period length, and record the values used.

## Human checks the script cannot make

Before approving any 301 or 410 row, confirm:

- [ ] The page earns no calls, forms, sales or assisted conversions in analytics.
- [ ] It is not used by ads, email, print, QR codes or a partner.
- [ ] It is not seasonal, legally required or needed by current customers.
- [ ] The GSC period covers a full season, and the page was not blocked during it.
- [ ] Useful paragraphs, photos or answers have been moved to the target.
- [ ] A redirect target answers the same need as the old page.

## Choosing between actions

- **Refresh** when the topic still matters and the URL has demand.
- **Consolidate** when two pages answer the same need. Merge the best content first, then redirect.
- **Delete** when nothing equivalent exists and the content has no future use. Search engines handle 404 and 410 similarly, so 410 is mainly a clear signal of intent.
- **Noindex** is a separate choice for pages people need but searchers do not. The script never proposes it. It needs approval too.

## Approval

The human edits these columns:

| Column | Allowed values |
|---|---|
| `approval_status` | `PENDING`, `APPROVED`, `REJECTED`, `NOT_REQUIRED` |
| `approved_by` | Name or role |
| `approved_date` | `YYYY-MM-DD` |
| `suggested_target` | Final 200 URL, required for a 301 |

An agent must never change `PENDING` to `APPROVED` unless the user approves that exact row in chat. "Looks good" about the summary is not approval of every row. Ask which rows.

## Applying approved rows

1. Copy approved 301 rows to `redirect-map.csv`: `url` to `source_url`, `suggested_target` to `target_url`.
2. Check the map. Fix every line it prints, then run it again:

   ```text
   python scripts/url_prune_matrix.py --check-redirects <redirect-map.csv> --crawl <crawl.csv>
   ```

   | Problem | Meaning | Fix |
   |---|---|---|
   | `SELF_REDIRECT` | A URL points to itself, which makes the page unreachable | Remove the row |
   | `LOOP` | A goes to B and B returns to A | Keep one live page and drop its row |
   | `CHAIN` | The target also redirects | Point the source at the final URL |
   | `CONFLICT` | One source has two targets | Choose one |
   | `BAD_TARGET` | The target is not a live, indexable page | Choose a 200 page |

   Redirects already on the server are not in this file. Test each source live as well.
3. Back up content and server rules.
4. Work in small batches, for example 20 URLs, and test every one.
5. Update internal links, navigation, canonicals and sitemap.
6. Record the date in the change log and review after four weeks and again after twelve.

## Rollback

Restore the page from backup at its original URL, remove the redirect, restore links and sitemap, then recheck status and canonical. Browsers can cache a 301, so test in a private window.
