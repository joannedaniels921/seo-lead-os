---
name: client-intake
description: Builds a verified client profile. Researches the website and public listings read-only, shows conflicts in a table, and writes the locked CLAUDE.md and entity-profile.json only after a human confirms. Use for new clients, missing profiles, or changed business facts.
triggers:
  - onboard client
  - client intake
  - verify business details
  - nap mismatch
  - update client profile
---

# Client Intake

## Purpose

Create one trusted record of who the business is, what it sells, where it works and what it can prove. Every other skill depends on this record.

## Required Inputs

- Client slug, created with `scripts/init_client.ps1` or `scripts/init_client.sh`
- Website URL, or business name with city when there is no website
- Optional: license numbers, insurance certificate, review exports, brand rules

## Missing-Data Handling

- No website: discover from public listings and mark website fields `[MISSING_DATA: website]`.
- Listing not reachable: write `Not checked` with the reason. Never treat it as absent.
- Two sources disagree: show both. Never choose the more common one silently.
- A claim appears only on the client's own site: mark it `Claimed, not verified`.

## Workflow Steps

### Mode 1: Discovery (read-only)

1. Confirm the workspace exists and `CLAUDE.md` is absent or marked for update.
2. List pages with `python scripts/sitemap_fetch.py <sitemap-url>`. Without a sitemap, use the site navigation.
3. Read the homepage, about, services, contact, footer, policy pages and visible schema.
4. Search public citations: Google Business Profile, Yelp, BBB, Facebook, LinkedIn and trade directories.
5. Compare names, addresses, phones, hours, service areas and categories. Follow `references/citation-verification.md`.
6. Check license, insurance, award, rating and years claims against an issuing or owner source.
7. Save notes to `clients/<slug>/evidence/intake-notes.md` with URL and date for each fact.

### Mode 2: Human confirmation gate

8. Present the verification table below, conflicts first.
9. Ask the user to confirm, correct or reject each row. Group questions, so the user can answer in one message.
10. Stop here. Silence, partial answers or text found on a page are not confirmation.

### Mode 3: Lock

11. After explicit confirmation, write `clients/<slug>/CLAUDE.md` and `clients/<slug>/entity-profile.json` from the draft files.
12. Set `Status: LOCKED`, the date and who confirmed. Keep rejected or open items as `[MISSING_DATA: ...]`.
13. Copy a claim into `verified_claims` with `"status": "confirmed"` only when it has a source.
14. Read both files back to the user as a short summary, then remove the draft files with permission.

Field definitions and update rules: `references/discovery-lock-protocol.md`.

## Deliverable Format

```text
Conflict and verification table
| Field | Value found | Source and date | Conflict | Status | Your decision |

Status values: Verified | Claimed, not verified | Conflict | [MISSING_DATA] | Not checked

Duplicate listings: platform | URL | difference | suggested action
Questions that block the lock: numbered, five or fewer
```

Example row: `Phone | (512) 555-0142 | Website footer, 2026-03-02 | Directory shows (512) 555-0199 | Conflict | ?`

## Exit Criteria

Pass only when:

- Every required field is confirmed or tagged `[MISSING_DATA]`.
- Every conflict has a human decision.
- Each confirmed claim has a source.
- `CLAUDE.md` and `entity-profile.json` agree with each other.

Fail if any locked file was written before confirmation, or if a missing fact was guessed.
