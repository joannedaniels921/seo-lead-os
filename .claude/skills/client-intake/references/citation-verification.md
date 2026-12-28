# Citation verification

## Goal

Confirm that public listings describe the same real business, and find errors that could send customers to the wrong place. This is an accuracy check, not a listing-count exercise.

## Check order

| Order | Source | Look for |
|---|---|---|
| 1 | Website contact page, footer and schema | Differences inside the client's own site |
| 2 | Google Business Profile | Name, category, phone, website link, hours, area, duplicates |
| 3 | Apple, Bing and Facebook listings | Old phone, old address, wrong map pin |
| 4 | Yelp, BBB, LinkedIn | Closed status, former names, unclaimed pages |
| 5 | Trade and manufacturer directories | Credential status, service category |
| 6 | Local chamber and supplier pages | Current membership, correct link |

## Search patterns

Replace the sample values with the client's own. Use quotation marks for exact matches.

```text
"Apex Valley Plumbing" Austin
"(512) 555-0142"
"512-555-0142" -site:apexvalleyplumbing.example
"Apex Valley Plumbing" "former address"
```

A search result proves that a page exists. Open the page before recording a value.

## Comparing values

Normalize before calling something a conflict.

| Field | Same | Different |
|---|---|---|
| Phone | `(512) 555-0142` and `512-555-0142` | Any changed digit, or a tracking number with no explanation |
| Address | `Street` and `St.`, `Suite 4` and `Ste 4` | Other number, unit, city or postal code |
| Name | Added `LLC` on a registry | Added city or keywords on a public profile |
| Website | With or without `www` when it redirects | Other domain, broken page, long redirect path |
| Hours | Same times in another format | Emergency hours shown as office hours |

Tracking numbers: record who owns the number, where it forwards and whether the main number still appears.

## Duplicate listings

Treat listings as likely duplicates when two of these match: phone, address, website, owner, photos.

1. Record both URLs and their review counts as observed on the check date.
2. Decide which one the owner controls.
3. Recommend the platform's own merge or removal process.
4. Never recommend deleting a listing with reviews before asking the platform about a merge.

Two practitioners or two departments can have valid separate listings. Ask before calling them duplicates.

## Credential checks

| Claim | Acceptable proof | Not enough |
|---|---|---|
| License | Authority lookup with name, number, status | Logo on the website |
| Insurance | Current certificate or insurer confirmation | "Fully insured" text |
| Years in business | Registry date plus owner confirmation of continuity | Copyright year, domain age |
| Rating | Platform page viewed on the check date | Screenshot with no date |
| Award | Issuer page naming the business and year | Paid badge with no criteria |
| Manufacturer status | Manufacturer's own directory | Reseller page |

License rules vary by location and trade. Find the current authority for the client's area instead of relying on memory.

## Output rows

```text
platform,url,name,phone,address,hours,website,status,conflict,checked_on,action,priority
```

Status: `Match`, `Minor format difference`, `Conflict`, `Duplicate`, `Not found`, `Not checked`.

| Priority | When |
|---|---|
| High | Wrong phone, wrong address, closed status, impersonation, wrong website |
| Medium | Wrong hours, missing category, duplicate with reviews |
| Low | Format differences, missing optional fields |

## Boundaries

- Read public pages only. Never sign in, claim or edit a listing during discovery.
- Never collect customer names or personal details from reviews.
- If a site blocks automated access, mark it `Not checked` and ask the user to look.
