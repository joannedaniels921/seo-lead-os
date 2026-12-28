# Trust signals for service pages

## Principle

Trust comes from evidence placed next to the doubt it answers. A badge row far from the decision does little.

## Evidence ladder

| Strength | Evidence | Needed before use |
|---|---|---|
| 5 | Public license record, insurer confirmation | Current source and date |
| 5 | Documented job with original photos | Permission, true location and scope |
| 4 | Review on an independent platform | Link, exact words, permission where required |
| 4 | Named technician with checked experience | Person's consent and confirmation |
| 3 | Clear process, scope and policy | Client confirms it happens every time |
| 2 | Association membership | Current directory entry |
| 1 | "Quality service" and similar | Do not use |

Use the strongest true evidence available. One good job example beats six weak badges.

## Claim to proof table

| Claim | Must have | If missing |
|---|---|---|
| Licensed | Number, holder, authority, active status | `[MISSING_DATA: license record]` |
| Insured | Current certificate | `[MISSING_DATA: insurance certificate]` |
| Years in business | Start date and continuity confirmation | Leave out |
| Star rating or count | Platform, value, check date | `[MISSING_DATA: verified rating]` |
| Award | Issuer, year, link | Leave out |
| Guarantee or warranty | Written terms and exclusions | Leave out |
| Same-day or 24/7 | Capacity confirmed by the client | "Call to check availability" |
| Price | Current written price and conditions | Cost factors only |
| Best, number one, top rated | Independent, dated basis | Leave out |

Store confirmed claims in `entity-profile.json`. The validator compares wording and numbers with that file.

## Placement

| Doubt | Place proof |
|---|---|
| Is this a real business? | First screen and footer |
| Can they do this job? | Beside scope and process |
| Will the bill surprise me? | Beside cost factors |
| Do they work in my home safely? | Beside process |
| Do others trust them? | Before the final action |

## Job proof template

```text
Situation: <what the customer noticed>
Finding: <what the technician confirmed>
Work: <what was done>
Result: <what was tested or seen>
Area: <neighborhood or city, never a private address>
Date: <month and year>
Permission: <who confirmed and when>
```

If any line is unknown, tag it. Never combine several jobs into one story.

## Reviews

- Quote the exact words. If shortened, keep the meaning.
- Use the name format the reviewer shows publicly, or initials.
- Link to the source when the platform allows it.
- Do not publish private details.
- Do not select only reviews that hide a known pattern of complaints.

## Photos

Useful: team at work, equipment used, before and after from the same angle, vehicle with branding, the real premises.

Check faces, plates, house numbers, documents and location metadata before publishing. AI-generated or stock images can illustrate an idea, but never as the client's work, team or premises.

## Value proposition worksheet

```text
For: <customer in this situation>
Who worry about: <main doubt>
We: <specific service>
By: <real method or policy>
Shown by: <evidence>
Start by: <action>
```

If "By" and "Shown by" are empty, collect facts before writing.

## Dishonest patterns to refuse

- Countdown timers that restart
- "Only 2 slots left" without live capacity
- Fake visitor or booking notifications
- Hidden fees, or conditions placed far from the offer
- Preselected add-ons
- Guilt wording on a decline option

## Conversion scorecard

Score each from 0 to 2. Below 14 of 20, fix the page before sending more traffic to it.

| Test | 0 | 2 |
|---|---|---|
| Offer clear on first screen | Unclear | Service, place, action |
| Main action easy | Hidden | Visible and tappable |
| Second contact option | None | Works on mobile |
| Scope clear | None | Included and excluded |
| Process clear | None | Steps with decision points |
| Cost clarity | Avoided | Factors and quote method |
| Proof | Generic | Specific and sourced |
| Objections | Ignored | Answered beside the doubt |
| Local fit | Name only | Useful local detail |
| Consistency | Conflicts | Matches profile and schema |

The scorecard guides editing. It does not predict a conversion rate.
