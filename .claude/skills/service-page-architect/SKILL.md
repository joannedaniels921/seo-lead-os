---
name: service-page-architect
description: Plans and writes local service and money pages that satisfy search intent and turn visitors into calls or quote requests, using only verified proof. Use to build, rewrite or improve a service page, location page or landing page.
triggers:
  - write a service page
  - improve money page
  - landing page copy
  - page gets traffic but no calls
  - location page
---

# Service Page Architect

## Purpose

Build a page that ranks for one hiring intent and gives a careful customer enough clarity and proof to make contact.

## Required Inputs

- Locked `CLAUDE.md` and `entity-profile.json`
- The content map row for this URL
- What the service includes, excludes and requires from the customer
- Contact method, hours and response promise that the client confirmed
- Optional: GSC queries for the URL, customer questions, call notes, photos, reviews with permission

## Missing-Data Handling

- Proof is absent: insert `[MISSING_DATA: client proof needed]` with a short note on what fits there. Never write around the gap with a vague claim.
- Price is absent: explain what changes the price and how a quote works. Never give a range.
- Response time is absent: write "Call to check availability".
- No content map row: route to `keyword-cluster-map` first.
- Existing page: list what already earns clicks and keep it, unless evidence supports a change.

## Workflow Steps

1. **Confirm ownership.** One URL, one primary keyword, one main action. Location pages must pass the area test in `local-geo-visibility`.
2. **Write the decision brief:** customer situation, urgency, main worry, reason to choose this client, evidence, next action.
3. **Collect proof** with `references/cro-trust-signals.md` before writing claims.
4. **Outline** with `references/local-conversion-blueprint.md`. Include:
   - Headline with service, place and useful outcome
   - Call or form action before the first H2
   - Trust bar made only of confirmed facts
   - Local problem framing
   - Scope: what is included and what is not
   - Step-by-step process
   - Cost factors, with no invented prices
   - Real proof
   - Service area in one natural passage
   - Questions that handle real objections
   - Second action near the end
5. **Draft** in plain language. Lead each section with the answer. Use the primary keyword in the title, H1 and opening, then write naturally.
6. **Write metadata:** title 52 to 56 characters, meta description 145 to 155 characters. Promise only what the page delivers.
7. **Add schema** that matches visible copy and the locked profile.
8. **Prepare tracking:** phone link locations, form success event and the profile link, as described in the WordPress playbook.
9. **Run QA:**

   ```text
   python scripts/qa_validator.py <draft.md> --content-map <map.csv> --entity <entity-profile.json>
   ```

10. **Before publishing,** resolve every gap and run the same command with `--final`.

## Deliverable Format

A markdown file in `clients/<slug>/drafts/`:

```text
---
type: service
url: /services/<slug>/
primary_keyword: <from the content map>
seo_title: <52 to 56 characters>
meta_description: <145 to 155 characters>
status: draft
---
# H1
Opening, call link, trust bar
## Sections from the blueprint
JSON-LD in a fenced json block
```

After the draft, provide:

```text
Proof ledger: claim | source | confirmed or missing
Objection map: worry | section that answers it
Links: anchor | target | reason
Tracking: action | event | location
Needed from client: numbered list
```

## Exit Criteria

Pass only when:

- The validator returns no errors.
- A visitor can tell within one screen what is offered, where, and how to start.
- Every claim is confirmed or visibly tagged as missing.
- Scope, process, cost factors and at least three real objections are covered.
- The copy could not be reused for another company by changing the name.

Fail for invented proof, false urgency, fake scarcity, copied competitor text, stuffed city lists, or no phone or form action before the first H2.
