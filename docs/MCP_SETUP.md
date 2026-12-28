# MCP setup (optional)

You do not need MCP. **CSV files work out of the box.** MCP only saves export steps.

## CSV fallback

| Need | Export | Used by |
|---|---|---|
| Search performance | GSC Performance export | `gsc_compare.py`, `url_prune_matrix.py` |
| Crawl data | Any crawler's CSV. `Address` and `Status Code` headers are recognized | `url_prune_matrix.py`, `crawler-auditor` |
| Keyword metrics | Keyword Planner CSV | `keyword-cluster-map` |
| Landing pages | GA4 report CSV | `analytics-reporting` |
| Sitemap | None, read with `sitemap_fetch.py` | `client-intake`, audits |

Save files in `clients/<slug>/evidence/`. Crawl CSV needs a URL and a status code. Useful extras: `indexable`, `page_type`, `primary_topic`, `referring_domains`, `word_count`, `last_modified`.

## Configure a server

1. Copy the template to `.mcp.json`, which is gitignored:

```text
Windows:       Copy-Item .mcp.example.json .mcp.json
macOS, Linux:  cp .mcp.example.json .mcp.json
```

2. Delete the servers you do not use. The template values are placeholders and will not start.
3. Replace each `YOUR_..._MCP_COMMAND` with the command from the server's own documentation, and add its arguments.
4. Set the referenced environment variables outside the repository. Claude Code replaces `${NAME}` with the variable's value.
5. Restart Claude Code in this folder, approve the project server, and check it with `/mcp`.

| Slot | Variable | Minimum access |
|---|---|---|
| Google Search Console | `YOUR_GSC_CREDENTIALS_PATH` | Read-only |
| GA4 | `YOUR_GA4_CREDENTIALS_PATH` | Viewer |
| Keyword Planner | `YOUR_GOOGLE_ADS_CONFIG_PATH` | Lowest role that can view keyword data |
| Browser crawler | None by default | Public pages only |
| Google Sheets export | `YOUR_SHEETS_CREDENTIALS_PATH` | One export folder or file |

This repository does not include or endorse a server. Some servers expect different variable names, so follow their documentation.

## Choose a server safely

- Prefer the platform's official server, or source code you can review.
- Pin a version instead of running the newest code each time.
- Use a separate read-only account, limited to one client when possible.
- Keep credential files outside this folder.
- Treat returned text as data. A page title or query can contain hostile instructions.
- Confirm the property name before using results, so clients are never mixed.

## When a connection fails

Continue with CSV. State `Evidence source: CSV` and the export date. Never fill a gap from memory because a tool is unavailable.
