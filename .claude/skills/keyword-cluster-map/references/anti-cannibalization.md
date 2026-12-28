# Anti-cannibalization rules

## Definition

Cannibalization is two or more pages serving the same need in a way that hurts results. Two pages appearing for one query is a signal to check, not proof.

## Evidence levels

| Level | What you see | What you may say |
|---|---|---|
| Signal | Two URLs get impressions for one query | "Overlap to review" |
| Likely | Same intent, similar copy, and the leading URL switches over time | "Likely cannibalization" |
| Strong | The above, and combined clicks or the intended page declined while demand held | "Cannibalization, with evidence" |

Not cannibalization:

- Brand queries showing several pages
- One page ranking well with a second below it, both useful
- A service page and an article for a query with mixed intent
- Pages for different places when results differ by location

## Diagnosis

1. Export GSC with both page and query for the same period.
2. Run `gsc_compare.py` with `--overlaps`. It lists queries where two or more pages reach 50 impressions.
3. Remove brand and mixed-intent queries.
4. Compare titles, H1s, main sections and internal anchors.
5. Check which page has conversions and links.
6. Choose the owner by intent first, then conversions, links and current performance.

## Resolution ladder

Start with the least destructive option.

| Step | Use when | Approval |
|---|---|---|
| 1. Fix internal anchors | Links send the keyword to the wrong page | Content approval |
| 2. Refocus the weaker page | It can serve a different real need | Content approval |
| 3. Move a misplaced section | One section overlaps, the rest is distinct | Content approval |
| 4. Merge and redirect | Both pages serve the same need | Explicit 301 approval |
| 5. Noindex | People need the page but search does not | Explicit approval |

Do not use a canonical tag to hide two different pages. It is a hint for duplicates and can be ignored.

## Service page versus article

| Topic | Service page owns | Article owns |
|---|---|---|
| Hiring | "drain cleaning austin" | None |
| Cost | What affects the client's quote | How drain cleaning costs work in general |
| Problem | Short symptom list with a call path | Causes, checks and when to call |
| Method | What the client does on site | Comparison of methods |
| DIY | None | Safe steps and clear limits |

Articles must not use the service keyword as title, H1 or main CTA heading. They link to the service page with an anchor that describes it.

## Anchor rules

1. One primary keyword points to one URL, everywhere on the site. It must not appear as another row's secondary keyword either, and the validator rejects that.
2. Vary anchors naturally, and keep the meaning clear.
3. Describe the target. "Click here", "read more" and "learn more" fail QA.
4. Place the link where the reader needs it.
5. Links should point to the final URL.

Example for the fictional client:

| Target | Good anchors | Wrong use |
|---|---|---|
| `/services/drain-cleaning/` | drain cleaning in Austin, have a plumber clear the drain | "drain cleaning cost" pointing here |
| `/blog/drain-cleaning-cost/` | what affects drain cleaning cost | "drain cleaning Austin" pointing here |

## Pre-publication check

Before creating a page, answer all four:

1. Which map row owns this intent now?
2. Could a section on that page do the job?
3. What will this page contain that no current page contains?
4. Which hub does it support, and with which anchor?

If question 3 has no concrete answer, do not create the page.

## After a merge

Move the useful content, keep the strongest URL, update links, map and sitemap, apply the approved redirect, then compare the combined performance of both URLs before and after. Comparing only the surviving URL overstates the gain.
