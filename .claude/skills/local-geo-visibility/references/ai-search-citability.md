# AI search citability

Citability means a system can find a passage, understand it alone, and trust it enough to refer to it. This rubric measures page readiness. It does not predict citations.

## Prerequisites

If any of these fail, fix them before scoring.

- The page returns 200, is indexable and is not blocked for search crawlers.
- Main copy is present in the rendered HTML.
- The page allows snippets. `nosnippet` limits use in search features.
- The canonical points to itself or to the intended page.

Rules for AI training crawlers and search crawlers can differ. Explain the choice to the site owner and never change robots.txt without approval.

## 100-point rubric

| Criterion | Points | Full marks | Zero marks |
|---|---|---|---|
| Entity clarity | 15 | Name, service and area stated in one early sentence, same as schema and profile | Reader must guess who offers what |
| Answer-first passages | 20 | Key questions answered fully in the first 40 to 60 words of each section | Answers buried or missing |
| Verifiable facts | 20 | Specific facts with a named source, date or own measurement | Vague or unsupported claims |
| Original proof | 15 | Own photos, process, job detail or data | Only generic text |
| Structure | 10 | One H1, descriptive headings, real lists and tables | Long unbroken text |
| Schema alignment | 10 | Valid, relevant and equal to visible copy | Missing, broken or contradictory |
| Author and business trust | 10 | Named qualified author or accountable business, contact and policies | Anonymous |

Bands: 80 or more is ready, 60 to 79 needs targeted fixes, below 60 needs a rebuild of weak sections. A page with a false or unverified claim cannot be `ready`, whatever its score.

Give partial marks in steps of 5. Quote the page text that earned the points. If you cannot quote it, give zero.

## Passage pattern

```text
Heading: the question in the customer's words
Sentence 1: the direct answer
Sentence 2: the condition or exception that changes it
Sentence 3: the evidence, source or next step
Then: details, table, steps or photo
```

Weak:

> Many factors affect drain cleaning. Our experts have the solution you deserve.

Strong:

> A single slow sink usually points to a blockage near that fixture. Several slow drains at once suggest a blockage in the main line. Stop using water and call a plumber if waste water comes up through a floor drain.

The strong version names conditions, separates cases and gives a safe next step.

## Passage tests

1. **Standalone:** does it make sense when copied without the heading?
2. **Specific:** would it be wrong for a different business or situation?
3. **Checkable:** can a reader confirm it from a source, photo or person?
4. **Current:** is the date visible when time matters?
5. **Modest:** are limits stated?

## Source quality

| Use | Avoid |
|---|---|
| Official standards, regulators, manufacturers | Copied statistics with no original source |
| The client's own dated measurements | Precise numbers with no method |
| Named expert with relevant experience | Invented expert quotes |
| Local authority pages for rules | Another company's sales page |

## Schema guide

| Type | Use when | Watch for |
|---|---|---|
| `LocalBusiness` or subtype such as `Plumber` | The page represents the business | Phone, name and area equal the locked profile |
| `Service` | The page describes one service | `provider` refers to the same business ID |
| `BreadcrumbList` | Breadcrumbs are visible | URLs are final URLs |
| `Person` | A real author or reviewer is shown | Credentials are confirmed |
| `FAQPage` | Questions and answers are visible | It clarifies content, and a rich result should not be expected |

Do not mark up your own business with self-collected ratings to seek stars. Validate syntax and check current search engine documentation for eligibility.

## Observation log

To check AI answers, record what was seen instead of drawing a trend from one try.

```text
date,platform,location,signed_in,prompt,brand_mentioned,page_linked,exact_url,other_sources,notes
```

Repeat the same small prompt set on a schedule. Answers vary between users and runs, so report "seen in 3 of 10 checks", not "ranked".

## Low-value tactics

- Repeating the business name in every paragraph
- Adding dozens of thin FAQs
- Hidden text or instructions aimed at AI systems
- Changing dates without changing content
- Treating an `llms.txt` file as a ranking factor. It is optional and does not replace crawlable pages
