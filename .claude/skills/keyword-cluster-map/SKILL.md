---
name: keyword-cluster-map
description: Groups queries by intent and assigns each group to exactly one URL, with hub and spoke links and anchor guidance. Use for keyword research, content planning, site structure, topic ideas, or pages that compete with each other.
triggers:
  - keyword clusters
  - content map
  - keyword cannibalization
  - topic ideas
  - site structure
---

# Keyword Cluster Map

## Purpose

Decide which page should answer which need. The content map is the only place where keyword ownership is assigned.

## Required Inputs

- Locked services and service areas
- At least one of: GSC query and page export, Keyword Planner export, dated search result observations
- Existing URL list from the sitemap or a crawl

## Missing-Data Handling

- No volume or difficulty: write `[MISSING_DATA]` in the cell. Never leave it blank and never estimate.
- No search result check: set confidence to `Low` and add a review task.
- Autocomplete or AI suggestions are ideas, not demand evidence. Label the source.
- A keyword for a service the client does not offer: exclude it and list it separately.

## Workflow Steps

1. **Inventory.** List every indexable URL with its page type and current purpose.
2. **Collect.** Combine queries, keep the source and period, and remove duplicates and irrelevant terms. Keep brand terms apart.
3. **Classify intent** with `references/intent-mapping-rubric.md`.
4. **Cluster by need.** Put queries together when one page could fully satisfy them. Similar search results support a merge. Similar words alone do not.
5. **Assign one URL.** Use an existing URL when it matches the intent. Propose a new page only when no page fits and the business can add something useful.
6. **Separate page types.** Service and location pages own hiring intent. Articles own learning intent. The homepage owns the brand and the broadest offer.
7. **Resolve conflicts** with `references/anti-cannibalization.md`. For two GSC exports, run:

   ```text
   python scripts/gsc_compare.py --before <a.csv> --after <b.csv> --by query --overlaps <overlaps.csv>
   ```

8. **Plan links.** Each service page is a hub. Every supporting article links to its hub, and the hub links back to the articles that help a buyer decide.
9. **Write anchors.** Give two or three natural anchor examples per target. An anchor that equals another page's primary keyword must point to that other page.
10. **Validate:**

    ```text
    python scripts/qa_validator.py --content-map clients/<slug>/content-map.csv
    ```

11. **Prioritize** by business value, evidence strength and effort. High volume with weak fit goes last.

## Deliverable Format

`clients/<slug>/content-map.csv` with these columns:

```text
url,page_type,primary_keyword,secondary_keywords,intent,funnel_stage,parent_hub,internal_links_to,anchor_guidance,volume,difficulty,data_source,status,confidence
```

| Column | Rule |
|---|---|
| `page_type` | `home`, `service`, `location`, `blog`, `about`, `contact`, `legal` |
| `intent` | `navigational`, `transactional`, `commercial`, `commercial-investigation`, `informational` |
| `funnel_stage` | `BOFU`, `MOFU`, `TOFU` |
| Lists | Separate values with ` \| ` inside the cell |
| `data_source` | Tool, export date and period |
| `status` | `live`, `improve`, `planned`, `merge-review` |

Then add a short summary: clusters found, conflicts resolved, top five pages to work on, and excluded terms with reasons.

## Exit Criteria

Pass only when:

- The validator reports no errors.
- Every primary keyword has one owner.
- Every article has a parent hub and links to it.
- Every metric has a source, or `[MISSING_DATA]`.

Fail if a new page duplicates an existing intent, or if a redirect or merge is presented as approved.
