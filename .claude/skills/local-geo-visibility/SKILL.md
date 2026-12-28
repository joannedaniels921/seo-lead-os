---
name: local-geo-visibility
description: Improves Google Business Profile accuracy, local proof, citations, reviews and calls, and scores pages for citability in AI Overviews and other AI answers. Use for map visibility, profile audits, service areas, review replies, or AI search readiness.
triggers:
  - google business profile
  - map pack
  - review response
  - service area page
  - ai overview
  - geo audit
---

# Local and AI Search Visibility

## Purpose

Make the business easy to verify, easy to contact and easy to quote accurately. In this repository, GEO means generative engine optimization, not geography.

## Required Inputs

- Locked `CLAUDE.md` and `entity-profile.json`
- Profile details: categories, services, hours, area, links and review themes
- The target page URL or draft
- Optional: profile performance export, call log summary, citation list

## Missing-Data Handling

- No profile access: audit the public view and mark insights `[MISSING_DATA: profile performance export]`.
- Local rankings vary by place and device. Without a recorded location and date, do not state a position.
- No AI visibility test: score page readiness only. Never claim that the page is or will be cited.
- No local proof for an area: do not create an area page.

## Workflow Steps

### Track A: local

1. **Match facts.** Compare profile, website and citations with the locked profile. Fix the wrong phone, link or hours first.
2. **Categories.** Choose the primary category that best describes the main business. Add a secondary category only for work really offered.
3. **Services.** Write short, factual descriptions: what is included, who it suits, how to start. No keyword lists.
4. **Service-area test.** An area page needs at least three items unique to that place: completed work, local conditions, area-specific logistics, local customer evidence, or local rules with a source. Fewer than three means improve the main service page.
5. **Reviews.** Ask every customer the same way. Never pay for reviews, filter unhappy customers, or write reviews for people.
6. **Call path.** Audit profile and page for lost calls with `references/gbp-call-conversion.md`.

### Track B: AI search

7. **Entity clarity.** State who, what and where in plain text. Keep names identical across page, schema and profile.
8. **Answer first.** Place a complete answer of about 40 to 60 words under each question heading, then add detail.
9. **Evidence.** Add original photos, process details, measured specifications and named sources.
10. **Structure.** Use one H1, descriptive H2 and H3 headings, real lists and tables, and text that is present in the HTML.
11. **Schema alignment.** Use `LocalBusiness` or a precise subtype, `Service`, `BreadcrumbList` and author `Person` when accurate. Use `FAQPage` only when the same questions are visible. Schema clarifies content and does not guarantee a feature or citation.
12. **Score** the page with the 100-point rubric in `references/ai-search-citability.md`.

Profile edits, posts and review replies are drafts until a human approves and publishes them.

## Deliverable Format

Local action sheet:

```text
area,finding,evidence,checked_on,recommended_change,priority,needs_approval,owner
```

Citability scorecard:

```text
URL | Score /100 | Strongest element | Biggest gap | Top five fixes in order
Criterion | Points | Evidence quoted from the page | Fix
```

Review reply draft:

```text
Review theme | Suggested reply | Facts to confirm first | Privacy check
```

## Exit Criteria

Pass only when:

- All facts match the locked profile.
- Every area page recommendation lists three pieces of unique local proof.
- Each score quotes evidence from the page.
- Schema matches visible copy.
- Drafts for public posting are marked `Needs approval`.

Fail for keyword-stuffed names, invented locations, unverified ratings, review gating, or a promise of map rank or AI citation.
