---
name: technical-wp-audit
description: Audits crawling, indexing, redirects, sitemaps, Core Web Vitals, schema and WordPress health, and builds approval sheets for URL pruning. Use for slow pages, indexing problems, site audits, security warnings, redirect work and launch checks.
triggers:
  - technical audit
  - page not indexed
  - slow wordpress site
  - redirect chain
  - prune old pages
  - deceptive site warning
---

# Technical and WordPress Audit

## Purpose

Find what stops pages from being crawled, indexed, trusted or used, then recommend the lightest safe fix. This skill plans changes. A human approves and applies them.

## Required Inputs

- Client slug with a locked profile
- Site URL and, when available, a crawl export and a GSC page export
- For a fix: the exact URL, symptom, and when it started
- For WordPress work: theme, builder, cache, host and active SEO plugin

## Missing-Data Handling

- No crawl: read the sitemap and up to 25 key URLs. Label the result `Limited sample`.
- No GSC: do not claim a page is or is not indexed. A `site:` search is not proof.
- No field data for Core Web Vitals: label lab results `Lab only`.
- No GSC export, or an empty one: the pruning script returns no delete or redirect decision for live pages. Do not override it.

## Workflow Steps

1. **Check urgent issues first:** security warnings, site down, accidental noindex, blocked robots.txt, broken contact path.
2. **Crawl and index:** status codes, robots.txt, meta robots, canonicals, redirect chains and loops, sitemap entries that redirect, fail or are noindexed, orphan pages, parameter duplicates.
3. **Rendering:** confirm main copy, links, canonical and schema exist in the rendered page on mobile.
4. **Core Web Vitals:** judge real-user data at the 75th percentile.

   | Metric | Good | Poor |
   |---|---|---|
   | LCP | 2.5 s or less | More than 4.0 s |
   | INP | 200 ms or less | More than 500 ms |
   | CLS | 0.1 or less | More than 0.25 |

5. **Structured data:** valid JSON-LD, correct type, matches visible copy, no unverified ratings.
6. **Find the shared cause.** One template problem on 40 URLs is one issue, not 40.
7. **Choose the lightest fix** with `references/lightweight-wp-playbook.md`: snippet before plugin, server rule before redirect plugin, correct hero image before another optimizer.
8. **Pruning, only when requested or routed:**

   ```text
   python scripts/url_prune_matrix.py --crawl <crawl.csv> --gsc <gsc.csv> --out clients/<slug>/approvals/url-prune-approval.csv
   ```

   A raw crawler export with `Address` and `Status Code` headers works. Add `page_type` and `primary_topic` first, because a page without a type is never proposed for removal. The script refuses to overwrite a sheet that has rows. Save a new dated file instead of using `--force` on a sheet that holds approvals. Follow `references/url-pruning-rules.md`.
9. **Request approval** for every redirect, deletion, noindex, canonical, robots.txt or live change, and run `safety-reviewer`.
10. **Verify after a human applies the fix:** recheck the URL, one similar URL and one unrelated URL.

### Security or deceptive-page warnings

Order matters: confirm the warning in Search Console, preserve evidence and a backup, have the host or a qualified specialist remove the cause, update software and rotate credentials, confirm the site is clean, then request a review. Never recommend requesting a review before cleanup. Never ask for passwords in chat.

### Launch checks

Confirm that staging blocks are removed, the preferred host redirects in one hop, sitemap URLs return 200, forms and phone links work, analytics records a test, and old URLs have approved redirects.

## Deliverable Format

Write the issue sheet with the columns of `templates/client-workspace/onpage-audit.template.csv`:

```text
url,issue,evidence,evidence_date,severity,affected_urls,recommended_fix,owner,effort,approval_needed,status
```

For each proposed fix, add:

```text
Fix | Why this is the lightest option | Exact steps | Backup | Test | Rollback | Approval needed
```

Severity: `Critical` blocks access, indexing or contact. `High` harms money pages. `Medium` harms quality or efficiency. `Low` is hygiene.

## Exit Criteria

Pass only when:

- Every issue has a URL, evidence and date.
- Lab and field data are labeled.
- Each fix has a test and a rollback.
- Every 301 and 410 row is still `PENDING` until a named human approves it.

Fail if a live change was made, an indexing claim lacks evidence, or a plugin was recommended without saying why a lighter option is unsuitable.
