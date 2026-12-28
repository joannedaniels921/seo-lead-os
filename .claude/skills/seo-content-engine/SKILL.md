---
name: seo-content-engine
description: Turns a content map row into a brief and then a sourced, useful article that supports a service page. Use to write, refresh or brief a blog post, guide, FAQ article or cost explainer. Not for service or location pages.
triggers:
  - write a blog post
  - article brief
  - refresh old article
  - supporting content
  - cost guide
---

# SEO Content Engine

## Purpose

Answer one real question better than a generic page can, and lead the right reader to the matching service page.

## Required Inputs

- Content map row with page type `blog`, primary keyword and parent hub
- Locked client profile
- A named author or reviewer with confirmed experience
- Sources: standards, manufacturer guidance, official pages, or the client's own process and photos
- For a refresh: the live copy and its GSC queries

## Missing-Data Handling

- No author: write `author: "[MISSING_DATA: author]"`. Never invent a person or credential.
- No source for a fact: find one, remove the fact, or tag it.
- No first-hand detail: ask the client two specific questions, and tag the slot until answered.
- No map row: route to `keyword-cluster-map`.
- Safety, legal, health or financial topic without a qualified reviewer: draft only, marked `Expert review required`.

## Workflow Steps

1. **Admission check.** Confirm that no other URL owns the intent, the topic supports a real service, and the article adds something specific. Otherwise stop and explain.
2. **Brief:**

   ```text
   Reader and situation | Question | Direct answer in 60 words or fewer
   Primary keyword | Intent | Parent hub and anchor
   What common answers leave out | First-hand detail available
   Outline: H2 and H3 with the point each one proves
   Sources: fact | URL | publisher | date checked
   Safety limits | Author | Missing data
   ```

3. **Get approval of the brief** when the topic is sensitive or evidence is thin. Otherwise continue.
4. **Draft** with `references/eeat-editorial-rules.md`:
   - First paragraph gives the direct answer in 60 words or fewer.
   - One idea per section, with the answer first.
   - Specifications and rules carry a named source.
   - The author line states relevant, confirmed experience.
   - Tables and steps appear only where they help the reader decide or act.
   - The parent hub is linked where a reader would need it.
5. **Edit.** Cut repeated points, vague openings and empty conclusions. Read `references/banned-ai-phrases.txt` and use none of its phrases.
6. **Metadata.** Title strictly 52 to 56 characters. Meta description strictly 145 to 155 characters. Zero em-dashes.
7. **Run QA:**

   ```text
   python scripts/qa_validator.py <draft.md> --content-map <map.csv> --entity <entity-profile.json>
   ```

8. **Send to `qa-gatekeeper`** for claims, usefulness and overlap.

For a refresh, keep the URL, keep sections that answer queries already earning clicks, and list every removal with a reason. Change the visible date only after a meaningful update.

## Deliverable Format

```text
---
type: blog
url: /blog/<slug>/
primary_keyword: <from the content map>
seo_title: <52 to 56 characters>
meta_description: <145 to 155 characters>
author: <confirmed name>
status: draft
---
# H1
Direct answer paragraph
## Sections
## Sources
```

After the draft, provide the source table, internal links with anchors, suggested original images, and items needed from the client.

## Exit Criteria

Pass only when:

- The validator returns no errors.
- The opening answers the question without scrolling.
- Every specification has a source, and every experience claim belongs to a real person.
- The article links to its parent hub and does not compete with it.
- At least one section contains detail that a generic article would not have, or the gap is tagged.

Fail for invented quotes, sources, tests or experience, copied structure, or unsafe do-it-yourself advice.
