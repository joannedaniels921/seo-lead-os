# Routing matrix

Route by the decision the user needs, not by the words they use. "Write a blog about our drain service" is often a service page request.

## Routes

| Signal in the request | Route | Minimum evidence | Main output |
|---|---|---|---|
| New client, wrong address, set up a site | Client Intake | Website URL or business name | Verification table, then locked profile |
| New domain, redesign, first site | New Site Launch Plan | Locked profile, service list | Content map and launch checklist |
| Check my site, what is wrong | Existing Site Audit | Crawl export or live URL, GSC export | Prioritized issue sheet |
| Traffic or calls fell, page vanished | Ranking Drop Diagnostic | Two comparable GSC periods | Five-step diagnosis |
| Maps, profile, reviews, AI answers | Local, GBP or GEO Optimization | Profile details, target page | Local action sheet or citability score |
| Keywords, topics, pages compete | Keyword Clustering | GSC queries or keyword export | Content map CSV |
| Page that should win calls or quotes | Service or Money Page Build | Locked profile, content map row | Page draft |
| Question, guide, comparison, cost explainer | Supporting Content Draft | Content map row, target money page | Article draft |
| Slow, not indexed, redirect, security warning | Technical or WordPress Fix | URL and observed symptom | Fix plan with rollback |
| Results for the client | Weekly or Monthly Reporting | Two GSC periods, work log | Report |

## Tie-breakers

1. **Security or deceptive-site warning:** technical route first, whatever else was asked.
2. **Drop plus fix request:** diagnose before changing anything. A fix applied during diagnosis hides the cause.
3. **Page or article:** if the searcher wants to hire someone now, it is a service page. If they want to understand something, it is an article.
4. **New page or existing page:** check the content map. If a URL already owns the intent, improve that URL.
5. **City page:** use `service-page-architect` only after `local-geo-visibility` confirms the area has unique proof. Otherwise strengthen the main service page.
6. **Local versus technical:** profile and citation problems are local. Problems with crawling the linked page are technical.
7. **Several requests at once:** order them by risk, then by dependency, and state the order.

## Ownership boundaries

Each decision has one owner, so two skills never give competing advice.

| Decision | Owner | Others must |
|---|---|---|
| Which URL owns a keyword | `keyword-cluster-map` | Read the map, never reassign |
| Business facts | `client-intake` | Use locked values only |
| Service page copy and layout | `service-page-architect` | Send requirements, not rewrites |
| Article copy | `seo-content-engine` | Same |
| Redirect, delete, noindex, canonical | `technical-wp-audit` | Recommend a review only |
| Profile, reviews, citations | `local-geo-visibility` | Same |
| Schema validity | `technical-wp-audit` | Page skills draft it from visible copy |
| Traffic interpretation | `analytics-reporting` | Quote its result with period |

## Handoff packet

Pass this between skills instead of the whole conversation:

```text
client: <slug>
goal: <one sentence>
target_url: <url or new>
primary_keyword: <from content map>
evidence_files: <paths with date ranges>
locked_facts_used: <claim types>
missing_data: <tags>
constraints: <what must not change>
```

## Heavy modes

These need an explicit request or a routed audit. State the scope first.

| Mode | Default scope | Ask before |
|---|---|---|
| Deep crawl | 500 URLs | Going higher, or crawling a site the user does not control |
| Competitor teardown | Three results for one query | More queries or results |
| Full-site pruning | Review sheet only | Any redirect or deletion |

## Requests to decline or reshape

| Request | Response |
|---|---|
| Fake reviews, invented locations, false credentials | Decline. Offer a compliant review request process |
| Hundreds of near-identical city pages | Explain doorway risk. Offer one strong service page plus areas with real proof |
| Copying a competitor's page | Offer a gap analysis and original copy |
| Guaranteed first position | Explain that nobody controls rankings. Offer measurable work and reporting |
