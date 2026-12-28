#!/usr/bin/env python3
"""Classify URLs as KEEP, REFRESH, 301_CONSOLIDATE_REVIEW or 410_DELETE_REVIEW.

This script only writes a review sheet. It never edits a site, and every 301 or
410 row starts as PENDING until a human approves it. Missing evidence can never
produce a 410 recommendation.

Standard library only. Exit codes: 0 success, 1 redirect problems, 2 usage or input error.

Example:
  python scripts/url_prune_matrix.py --crawl crawl.csv --gsc gsc.csv --out approvals/prune.csv
  python scripts/url_prune_matrix.py --check-redirects approvals/redirect-map.csv --crawl crawl.csv
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit

MISSING = "[MISSING_DATA]"
PROTECTED_TYPES = {"home", "service", "location", "contact", "about", "legal"}
OUTPUT_COLUMNS = [
    "url", "action", "reason", "clicks", "impressions", "referring_domains", "word_count",
    "suggested_target", "confidence", "approval_status", "approved_by", "approved_date", "notes",
]
PAGE_HEADERS = ("page", "top pages", "url", "landing page", "address")
# Crawler export names mapped to the column names used here.
ALIASES = {
    "address": "url", "status code": "status_code", "indexability": "indexable",
    "word count": "word_count", "last modified": "last_modified", "lastmod": "last_modified",
    "redirect url": "redirect_target", "page type": "page_type", "primary topic": "primary_topic",
    "referring domains": "referring_domains",
}


class InputError(Exception):
    """Raised for unreadable or malformed inputs."""


def read_rows(path: Path) -> list[dict[str, str]]:
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames:
                raise InputError(f"{path} is empty")
            rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items()
                     if not isinstance(v, list)} for row in reader]
            # A column that already has the expected name wins over an alias.
            return [{(k if k not in ALIASES or ALIASES[k] in row else ALIASES[k]): v for k, v in row.items()}
                    for row in rows if any(row.values())]
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        raise InputError(f"cannot read {path}: {exc}") from exc


def to_int(value: str | None) -> int | None:
    """Return an int, or None when the value is absent or not numeric."""
    try:
        return int(float((value or "").replace(",", "")))
    except (ValueError, OverflowError):
        return None


def url_key(url: str) -> str:
    """Match URLs that differ only in scheme, www, letter case, encoding or trailing slash."""
    try:
        parts = urlsplit(url.strip())
    except ValueError:
        return url.strip().lower()
    path = unquote(parts.path).lower().rstrip("/") or "/"
    query = f"?{parts.query}" if parts.query else ""
    return f"{parts.netloc.lower().removeprefix('www.')}{path}{query}"


def safe_cell(value: str) -> str:
    """Neutralize spreadsheet formulas arriving from untrusted crawl data."""
    return "'" + value if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


def load_gsc(path: Path) -> dict[str, tuple[int, int]]:
    rows = read_rows(path)
    if not rows:
        raise InputError(f"{path} has no data rows. An empty export is missing evidence, not zero clicks")
    header = next((h for h in PAGE_HEADERS if h in rows[0]), None)
    if header is None or "clicks" not in rows[0] or "impressions" not in rows[0]:
        raise InputError(f"{path} needs page, clicks and impressions columns")
    totals: dict[str, tuple[int, int]] = {}
    for row in rows:
        clicks, impressions = to_int(row["clicks"]), to_int(row["impressions"])
        if clicks is None or impressions is None:
            raise InputError(f"{path} has a non-numeric clicks or impressions value for {row[header]}")
        key = url_key(row[header])
        old = totals.get(key, (0, 0))
        totals[key] = (old[0] + clicks, old[1] + impressions)
    return totals


def is_indexable(row: dict[str, str]) -> bool:
    return row.get("indexable", "").lower() not in {"false", "no", "0", "non-indexable", "noindex"}


def age_days(value: str, as_of: date) -> int | None:
    try:
        return (as_of - date.fromisoformat(value[:10])).days
    except ValueError:
        return None


def find_target(row: dict[str, str], rows: list[dict[str, str]],
                gsc: dict[str, tuple[int, int]]) -> str:
    """Pick the strongest live, indexable URL that shares the same primary_topic."""
    topic = row.get("primary_topic", "").lower()
    if not topic:
        return ""
    candidates = [
        r for r in rows
        if url_key(r["url"]) != url_key(row["url"]) and r.get("primary_topic", "").lower() == topic
        and to_int(r.get("status_code")) == 200 and is_indexable(r)
    ]
    own = gsc.get(url_key(row["url"]), (0, 0))
    best = max(candidates, key=lambda r: (gsc.get(url_key(r["url"]), (0, 0)), r["url"]), default=None)
    if best is None or gsc.get(url_key(best["url"]), (0, 0)) <= own:
        return ""
    return best["url"]


def classify(row: dict[str, str], rows: list[dict[str, str]], gsc: dict[str, tuple[int, int]] | None,
             *, min_clicks: int, min_impressions: int, min_age: int, as_of: date) -> dict[str, str]:
    status = to_int(row.get("status_code"))
    refs = to_int(row.get("referring_domains"))
    page_type = row.get("page_type", "").lower()
    if not page_type and url_key(row["url"]).endswith("/"):
        page_type = "home"  # Only a root URL keeps its slash in url_key.
    performance = gsc.get(url_key(row["url"]), (0, 0)) if gsc is not None else None
    in_export = gsc is not None and url_key(row["url"]) in gsc
    clicks, impressions = performance if performance else (None, None)
    target = find_target(row, rows, gsc or {})
    age = age_days(row.get("last_modified", ""), as_of)
    notes = ""
    if gsc is not None and not in_export:
        notes = "URL absent from GSC export, confirm zero performance before approval"

    def decide() -> tuple[str, str, str]:
        if status is None:
            return "KEEP", "Status code missing, recrawl before any decision", "low"
        if status >= 500:
            return "KEEP", "Server error, fix availability before judging the page", "low"
        if 300 <= status < 400:
            return "KEEP", "Already redirects, verify it is a single hop", "high"
        if status in (404, 410):
            if refs or clicks:
                return "301_CONSOLIDATE_REVIEW", "Dead URL still has links or clicks", "medium"
            if status == 410:
                return "KEEP", "Already returns 410, remove from sitemap and internal links", "high"
            if refs == 0 and performance is not None:
                return "410_DELETE_REVIEW", "Dead URL with no links and no clicks", "medium"
            return "KEEP", "Dead URL but link or GSC evidence is missing", "low"
        if status != 200:
            return "KEEP", f"Status {status} needs manual review", "low"
        if page_type in PROTECTED_TYPES:
            if performance is not None and impressions < min_impressions and page_type in {"service", "location"}:
                return "REFRESH", "Core money page with weak visibility, improve and never prune", "medium"
            return "KEEP", f"Protected page type: {page_type}", "high"
        if performance is None:
            return "KEEP", "No GSC evidence supplied, no pruning decision allowed", "low"
        if not is_indexable(row):
            return "KEEP", "Not indexable, so GSC cannot show its value, review by hand", "low"
        if clicks >= min_clicks:
            return "KEEP", f"Earns {clicks} clicks in the period", "high"
        if impressions >= min_impressions:
            return "REFRESH", f"{impressions} impressions but only {clicks} clicks", "medium"
        if not page_type:
            return "REFRESH", "Weak URL but page_type is missing, so it may be a money page", "low"
        if target:
            return "301_CONSOLIDATE_REVIEW", "Weak URL overlaps a stronger page on the same topic", "medium"
        if refs is None:
            return "REFRESH", "Weak URL but referring domain evidence is missing", "low"
        if refs > 0:
            return "301_CONSOLIDATE_REVIEW", f"Weak URL holds links from {refs} referring domain(s)", "medium"
        if age is None:
            return "REFRESH", "Weak URL but last_modified is missing", "low"
        if age < min_age:
            return "KEEP", f"Only {age} days since last change, allow time to settle", "medium"
        return "410_DELETE_REVIEW", "Below the click threshold, no links, no overlap target, stale", "medium" if in_export else "low"

    action, reason, confidence = decide()
    review = action.endswith("_REVIEW")
    suggested = ""
    if action == "301_CONSOLIDATE_REVIEW":
        suggested = target or "[MISSING_DATA: choose a relevant target]"
    shown = lambda number: MISSING if number is None else str(number)
    return {
        "url": safe_cell(row["url"]), "action": action, "reason": reason,
        "clicks": shown(clicks), "impressions": shown(impressions), "referring_domains": shown(refs),
        "word_count": shown(to_int(row.get("word_count"))), "suggested_target": safe_cell(suggested),
        "confidence": confidence, "approval_status": "PENDING" if review else "NOT_REQUIRED",
        "approved_by": "", "approved_date": "", "notes": notes,
    }


def build_matrix(crawl: Path, gsc_path: Path | None, *, min_clicks: int = 10, min_impressions: int = 100,
                 min_age: int = 180, as_of: date | None = None) -> list[dict[str, str]]:
    rows = read_rows(crawl)
    if rows and ("url" not in rows[0] or "status_code" not in rows[0]):
        raise InputError(f"{crawl} needs url and status_code columns")
    unique: dict[str, dict[str, str]] = {}
    for row in rows:
        if row["url"]:
            unique.setdefault(row["url"], row)
    rows = list(unique.values())
    gsc = load_gsc(gsc_path) if gsc_path else None
    if gsc is not None and rows:
        hosts = [{key.split("/")[0] for key in keys} for keys in (map(url_key, unique), gsc)]
        if not hosts[0] & hosts[1]:
            raise InputError(f"{crawl} and {gsc_path} share no hostname, check the property and use full URLs")
    matrix = [classify(r, rows, gsc, min_clicks=min_clicks, min_impressions=min_impressions,
                       min_age=min_age, as_of=as_of or date.today()) for r in rows]
    # A page that receives a redirect must stay live, or the redirect becomes a chain or a dead end.
    targets = {url_key(r["suggested_target"]) for r in matrix if r["action"].startswith("301")}
    for row in matrix:
        if row["action"].endswith("_REVIEW") and url_key(row["url"]) in targets:
            row.update(action="REFRESH", reason="Proposed redirect target for a weaker page, keep it live",
                       suggested_target="", approval_status="NOT_REQUIRED")
    return matrix


def check_redirects(path: Path, crawl: Path | None = None) -> list[str]:
    """Return problems in a redirect map: self-redirects, loops, chains, conflicts and bad targets."""
    every = read_rows(path)
    if every and not {"source_url", "target_url"} <= set(every[0]):
        raise InputError(f"{path} needs source_url and target_url columns")
    rows = [r for r in every if r.get("approval_status", "").upper() != "REJECTED"]
    status = {url_key(r["url"]): r for r in read_rows(crawl)} if crawl else {}
    if status and "status_code" not in next(iter(status.values())):
        raise InputError(f"{crawl} needs url and status_code columns")

    def key(url: str) -> str:
        # A map may mix full URLs with paths, so compare paths when the host is absent.
        return url_key(url) if "//" in url else default_host + url_key(url)

    urls = [u for r in rows for u in (r["source_url"], r["target_url"]) if "//" in u]
    default_host = url_key(urls[0]).split("/")[0] if urls else ""
    goes_to: dict[str, str] = {}
    problems = []
    for row in rows:
        source, target = row["source_url"], row["target_url"]
        if not source or not target or target.startswith("["):
            problems.append(f"INCOMPLETE: '{source}' has no final target")
            continue
        if source == target:
            problems.append(f"SELF_REDIRECT: {source}")
            continue
        start, end = key(source), key(target)
        if start == end:
            continue  # Slash, case, scheme or www cleanup. The live test must confirm one hop.
        if goes_to.get(start, end) != end:
            problems.append(f"CONFLICT: {source} has two different targets")
        goes_to[start] = end
        found = status.get(end)
        if found and to_int(found.get("status_code")) != 200:
            problems.append(f"BAD_TARGET: {target} returned {found['status_code'] or 'no status'} in the crawl")
        elif found and not is_indexable(found):
            problems.append(f"BAD_TARGET: {target} is not indexable")
        if row.get("approval_status", "").upper() == "APPROVED" and not (
                row.get("approved_by") and re.fullmatch(r"\d{4}-\d{2}-\d{2}", row.get("approved_date", ""))):
            problems.append(f"APPROVAL: {source} is APPROVED without a name and an ISO date")
    for start in goes_to:
        seen, current = [start], goes_to[start]
        while current in goes_to and current not in seen:
            seen.append(current)
            current = goes_to[current]
        if current in seen:
            problems.append(f"LOOP: {' > '.join(seen + [current])}")
        elif len(seen) > 1:
            problems.append(f"CHAIN: {' > '.join(seen + [current])}, point {start} at {current}")
    return problems


def holds_work(path: Path) -> bool:
    """True unless the file is only the header row written by init_client."""
    try:
        lines = path.read_text(encoding="utf-8-sig").split()
    except (OSError, UnicodeDecodeError):
        return True
    return lines != [",".join(OUTPUT_COLUMNS)]


def write_csv(handle, rows: list[dict[str, str]]) -> None:
    writer = csv.DictWriter(handle, fieldnames=OUTPUT_COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build a human-approval URL pruning sheet.")
    parser.add_argument("--crawl", type=Path, help="crawl export CSV")
    parser.add_argument("--gsc", type=Path, help="GSC page export CSV")
    parser.add_argument("--out", type=Path, help="output CSV (default: stdout)")
    parser.add_argument("--check-redirects", type=Path, metavar="MAP",
                        help="only check a redirect map for loops, chains and bad targets")
    parser.add_argument("--min-clicks", type=int, default=10)
    parser.add_argument("--min-impressions", type=int, default=100)
    parser.add_argument("--min-age-days", type=int, default=180)
    parser.add_argument("--as-of", type=date.fromisoformat, help="reference date, YYYY-MM-DD")
    parser.add_argument("--force", action="store_true", help="overwrite an existing output file")
    args = parser.parse_args(argv)
    if not args.crawl and not args.check_redirects:
        parser.error("give --crawl, or --check-redirects")
    try:
        if args.check_redirects:
            problems = check_redirects(args.check_redirects, args.crawl)
            print("\n".join(problems + [f"{'FAIL' if problems else 'PASS'}: {len(problems)} redirect problem(s)"]))
            return 1 if problems else 0
        if args.out and args.out.resolve() in {p.resolve() for p in (args.crawl, args.gsc) if p}:
            raise InputError("--out would replace an input file")
        if args.out and args.out.exists() and not args.force and holds_work(args.out):
            raise InputError(f"{args.out} exists and may hold approvals, use --force to replace it")
        matrix = build_matrix(args.crawl, args.gsc, min_clicks=args.min_clicks,
                              min_impressions=args.min_impressions, min_age=args.min_age_days,
                              as_of=args.as_of)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            with args.out.open("w", encoding="utf-8", newline="") as handle:
                write_csv(handle, matrix)
        else:
            write_csv(sys.stdout, matrix)
    except (InputError, OSError) as exc:
        print(f"INPUT ERROR: {exc}", file=sys.stderr)
        return 2
    counts = Counter(r["action"] for r in matrix)
    print("; ".join(f"{k}={v}" for k, v in sorted(counts.items())) or "no URLs", file=sys.stderr)
    print("301 and 410 rows are PENDING. Nothing has been changed on the site.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
