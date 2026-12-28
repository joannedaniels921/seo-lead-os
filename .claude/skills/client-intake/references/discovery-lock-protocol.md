# Discovery to lock protocol

## States

| State | Files present | Who can change it |
|---|---|---|
| Unstarted | None | `init_client` script |
| Draft | `CLAUDE.draft.md`, `entity-profile.draft.json` | Agent, during discovery |
| Awaiting confirmation | Draft files and a verification table | Human decides |
| Locked | `CLAUDE.md`, `entity-profile.json` | Human approval for every change |

Other skills treat every state except Locked as "client not ready".

## Fields to collect

| Group | Fields | Required to lock |
|---|---|---|
| Identity | Legal name, public name, website, business type | Public name, business type |
| Contact | Phone, email, address or service-area setting, hours | Phone, or another confirmed contact method |
| Service | Services offered, services refused, emergency policy | At least one service |
| Area | Cities truly served, areas excluded, travel limits | At least one area |
| Proof | License, insurance, years, reviews, awards, team, photos | None, but list every gap |
| Commercial | Pricing approach, financing, warranty, offers | None |
| Brand | Tone, words to avoid, competitors not to name | None |
| Access | CMS, GSC, GA4, profile manager, who approves changes | Approver name or role |

For a service-area business without a storefront, record that the address is hidden. Never publish a home address found in a registry.

## Evidence ranking

When sources differ, show this rank beside each one. Rank informs the human decision and never replaces it.

1. Issuing authority: license board, business registry, insurer
2. Owner's written confirmation
3. Client-managed profile or website
4. Independent directory
5. Search snippet or AI-generated summary: a lead to check, never evidence

## Verified claim record

```json
{
  "type": "license",
  "value": "Record number as shown by the authority",
  "source": "License authority lookup, 2026-03-02",
  "verified_on": "2026-03-02",
  "status": "confirmed"
}
```

Claim types understood by `qa_validator.py`:

`license`, `insurance`, `years_in_business`, `rating`, `review_count`, `award`, `ranking_superlative`, `price`, `guarantee`, `availability_24_7`, `response_time`

A claim with any status other than `confirmed`, or without a source, fails QA when a draft uses it. Numbers in the draft must match numbers in `value`.

## Question design

Ask for decisions, not essays.

| Weak | Strong |
|---|---|
| Tell me about your service area | The site lists Round Rock, the profile does not. Do you serve Round Rock? |
| Are you licensed? | What license number and holder name should customers see? |
| What makes you different? | Which of these can you prove with a photo, document or review? |

## Lock message

Use wording that makes the action clear:

> Reply "confirm lock" to save these facts as the source of truth for this client, or list the rows to change.

Approval to lock does not approve live site or listing changes.

## Updating a locked profile

1. Show the old value, new value, source and which pages or listings use it.
2. Get explicit approval.
3. Update both locked files in the same step.
4. Add a line to the `Lock history` section with date, field and approver.
5. List drafts and live pages that now need review.

## Expiry

Recheck these on a schedule, because they change without notice.

| Fact | Recheck |
|---|---|
| Rating and review count | Before each use |
| Offers and prices | Before each use |
| License and insurance | At renewal date, or every 6 months |
| Hours and service area | Every quarter |
| Team members and authors | Every quarter |
