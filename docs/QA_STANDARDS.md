# QA standards

Quality has two layers. Python checks what can be measured. The `qa-gatekeeper` agent checks meaning. Both are needed.

## Commands

```text
python scripts/qa_validator.py <draft.md> --content-map <map.csv> --entity <profile.json>
python scripts/qa_validator.py <draft.md> --content-map <map.csv> --entity <profile.json> --final
python scripts/qa_validator.py --content-map <map.csv>
python scripts/qa_validator.py <report.md> --type report
```

Exit codes: `0` pass, `1` fail, `2` input problem. Add `--json` for machine-readable output.

## Verdicts

| Verdict | Meaning |
|---|---|
| `PASS` | No finding |
| `PASS_WITH_WARNINGS` | No error, but gaps or weak points remain |
| `FAIL` | At least one error |

Automated `PASS` means the coded rules passed. It does not mean the page is accurate, useful or ready to publish.

## Automated checks

| Area | Codes | Level |
|---|---|---|
| Setup | `FRONTMATTER_INVALID`, `TYPE_MISSING`, `TYPE_UNKNOWN` | Error |
| Metadata | `TITLE_LENGTH` (52 to 56), `META_LENGTH` (145 to 155) | Error |
| Text | `EM_DASH`, `BANNED_PHRASE`, `PLACEHOLDER` | Error |
| Gaps | `MISSING_DATA` | Warning, or error with `--final` |
| Headings | `H1_COUNT`, `HEADING_SKIP` | Error |
| Keyword | `KEYWORD_MISSING` | Error |
| Keyword | `KEYWORD_PLACEMENT` | Warning |
| Article | `AUTHOR_MISSING` | Error |
| Article | `DIRECT_ANSWER` | Warning |
| Links | `GENERIC_ANCHOR`, `LINK_NOT_IN_MAP`, `ANCHOR_CANNIBALIZATION` | Error |
| Links | `SELF_LINK` | Warning |
| Money page | `CTA_ABOVE_FOLD`, `CTA_SECONDARY` | Error |
| Facts | `UNVERIFIED_CLAIM` | Error with `--entity`, otherwise warning |
| Facts | `CLAIM_VALUE_MISMATCH`, `PHONE_MISMATCH` | Error |
| Schema | `JSONLD_INVALID`, `JSONLD_CONTEXT_MISSING`, `JSONLD_TYPE_MISSING`, `FAQ_NOT_VISIBLE`, `SCHEMA_UNVERIFIED_RATING` | Error |
| Schema | `JSONLD_REFERENCE` (an `@id` not defined in the block) | Warning |
| Map match | `URL_NOT_IN_MAP`, `KEYWORD_MAP_MISMATCH`, `TYPE_MAP_MISMATCH` | Error |
| Content map | `CANNIBALIZATION`, `MAP_INTENT_CONFLICT`, `MAP_URL_DUPLICATE`, `MAP_URL_EMPTY`, `MAP_KEYWORD_EMPTY`, `MAP_PAGE_TYPE`, `MAP_METRIC_BLANK`, `MAP_METRIC_INVALID` | Error |
| Content map | `NEAR_DUPLICATE_KEYWORD` | Warning |

## Known limits

- Claim checks use English patterns. They can miss unusual wording or flag an innocent sentence. Rewrite the sentence or add the evidence.
- `CANNIBALIZATION` means the same words in any order, ignoring plurals, accents and words such as "near me". `NEAR_DUPLICATE_KEYWORD` means 75 percent shared words on the same page type. Neither compares meaning. Synonyms need human review.
- Lengths count Unicode characters after normalization, so an accented letter counts once.
- Character limits are a house standard. Search engines measure width and may rewrite both fields.
- The parser supports simple frontmatter, standard markdown links, and JSON-LD in a fenced block or script tag. HTML headings and HTML links are not read.
- The script does not check live pages, facts on the internet or rich result eligibility.

## Change a standard

Character limits and claim patterns are constants near the top of `qa_validator.py`. Banned phrases are in `.claude/skills/seo-content-engine/references/banned-ai-phrases.txt`, one lowercase phrase per line. Update the matching instructions and tests in the same change.
