#!/usr/bin/env python3
"""Compare two Google Search Console CSV exports, period over period.

CTR is recomputed from clicks and impressions, and position is weighted by
impressions, because averaging exported averages gives wrong totals.

Standard library only. Exit codes: 0 success, 2 usage or input error.

Examples:
  python scripts/gsc_compare.py --before a.csv --after b.csv --by page --out delta.csv
  python scripts/gsc_compare.py --before a.csv --after b.csv --by query --overlaps overlaps.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit

HEADERS = {
    "page": ("page", "top pages", "url", "landing page", "address"),
    "query": ("query", "top queries", "keyword"),
}
COLUMNS = [
    "key", "status", "clicks_before", "clicks_after", "clicks_delta", "clicks_delta_pct",
    "impressions_before", "impressions_after", "impressions_delta", "ctr_before_pct",
    "ctr_after_pct", "position_before", "position_after", "position_change", "likely_pattern",
]
MODERATE_PCT = 10.0  # A smaller click change is STABLE.
CRITICAL_PCT = 40.0  # DROP_CRITICAL needs this percentage and this many clicks lost,
CRITICAL_CLICKS = 10  # so a fall from 2 clicks to 1 is never called critical.


class InputError(Exception):
    """Raised for unreadable or malformed inputs."""


@dataclass
class Metrics:
    clicks: float = 0.0
    impressions: float = 0.0
    weighted_position: float = 0.0

    def add(self, clicks: float, impressions: float, position: float) -> None:
        self.clicks += clicks
        self.impressions += impressions
        self.weighted_position += position * impressions

    @property
    def ctr(self) -> float:
        return 100 * self.clicks / self.impressions if self.impressions else 0.0

    @property
    def position(self) -> float | None:
        return self.weighted_position / self.impressions if self.impressions else None


def number(value: str, label: str) -> float:
    try:
        result = float(value.replace(",", "").replace("%", "").strip())
    except ValueError as exc:
        raise InputError(f"'{value}' is not a valid {label}") from exc
    if not math.isfinite(result) or result < 0:
        raise InputError(f"'{value}' is not a valid {label}")
    return result


def join_key(value: str, dimension: str) -> str:
    """Match rows that differ only in scheme, www, letter case, encoding or trailing slash."""
    if dimension == "query":
        return " ".join(value.lower().split())
    try:
        parts = urlsplit(value)
    except ValueError:
        return value.lower()
    path = unquote(parts.path).lower().rstrip("/") or "/"
    return parts.netloc.lower().removeprefix("www.") + path + (f"?{parts.query}" if parts.query else "")


def load(path: Path) -> list[dict]:
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            names = {(n or "").strip().lower(): n for n in reader.fieldnames or []}
            for required in ("clicks", "impressions", "position"):
                if required not in names:
                    raise InputError(f"{path} lacks a {required} column")
            dims = {dim: next((names[h] for h in options if h in names), None)
                    for dim, options in HEADERS.items()}
            rows = []
            for row in reader:
                if not any((v or "").strip() for v in row.values() if not isinstance(v, list)):
                    continue  # Spreadsheet tools often leave an empty last row.
                item = {dim: (row[col] or "").strip() if col else None for dim, col in dims.items()}
                for metric in ("clicks", "impressions", "position"):
                    item[metric] = number(row[names[metric]] or "", f"{metric} in {path}")
                rows.append(item)
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        raise InputError(f"cannot read {path}: {exc}") from exc
    if not rows:
        raise InputError(f"{path} has no data rows")
    return rows


def aggregate(rows: list[dict], dimension: str, path: Path, names: dict[str, str] | None = None
              ) -> dict[str, Metrics]:
    """Sum rows by normalized key. `names` collects the spelling to show for each key."""
    if rows[0][dimension] is None:
        raise InputError(f"{path} has no {dimension} column")
    result: dict[str, Metrics] = defaultdict(Metrics)
    shown: dict[str, str] = names if names is not None else {}
    for row in rows:
        key = join_key(row[dimension], dimension)
        shown.setdefault(key, row[dimension])
        result[key].add(row["clicks"], row["impressions"], row["position"])
    return dict(result)


def pattern(before: Metrics, after: Metrics, change: float | None) -> str:
    """Describe the arithmetic pattern. This is a lead to investigate, not a cause."""
    if after.clicks >= before.clicks or change is None:
        return ""
    demand_down = before.impressions and after.impressions < before.impressions * 0.85
    if change >= 1:
        return "position worsened with fewer impressions" if demand_down else "position worsened"
    if demand_down:
        return "impressions fell with stable position"
    if after.ctr < before.ctr * 0.9:
        return "CTR fell with stable position"
    return "small mixed movement"


def compare(before: dict[str, Metrics], after: dict[str, Metrics], *, scale: float = 1.0,
            min_impressions: float = 0, names: dict[str, str] | None = None) -> list[dict]:
    rows = []
    for key in sorted(set(before) | set(after)):
        old, new = before.get(key), after.get(key)
        b = Metrics()
        if old:
            b = Metrics(old.clicks * scale, old.impressions * scale, old.weighted_position * scale)
        a = new or Metrics()
        if max(b.impressions, a.impressions) < min_impressions:
            continue
        delta = a.clicks - b.clicks
        pct = 100 * delta / b.clicks if b.clicks else None
        change = a.position - b.position if a.position is not None and b.position is not None else None
        if old is None:
            status = "NEW"
        elif new is None:
            status = "LOST"
        elif delta == 0 or (pct is not None and abs(pct) < MODERATE_PCT):
            status = "STABLE"
        elif delta > 0:
            status = "GAIN"
        else:
            critical = -pct >= CRITICAL_PCT and -delta >= CRITICAL_CLICKS
            status = "DROP_CRITICAL" if critical else "DROP_MODERATE"
        shown = lambda value, digits=1: "" if value is None else round(value, digits)
        rows.append({
            "key": (names or {}).get(key, key), "status": status,
            "clicks_before": shown(b.clicks), "clicks_after": shown(a.clicks),
            "clicks_delta": shown(delta), "clicks_delta_pct": shown(pct),
            "impressions_before": shown(b.impressions), "impressions_after": shown(a.impressions),
            "impressions_delta": shown(a.impressions - b.impressions),
            "ctr_before_pct": shown(b.ctr, 2), "ctr_after_pct": shown(a.ctr, 2),
            "position_before": shown(b.position), "position_after": shown(a.position),
            "position_change": shown(change), "likely_pattern": pattern(b, a, change),
        })
    rows.sort(key=lambda r: (r["clicks_delta"], r["key"]))
    return rows


def total(rows: list[dict], scale: float = 1.0) -> dict[str, float]:
    m = Metrics()
    for row in rows:
        m.add(row["clicks"] * scale, row["impressions"] * scale, row["position"])
    return {"clicks": round(m.clicks, 1), "impressions": round(m.impressions, 1),
            "ctr_pct": round(m.ctr, 2), "position": round(m.position or 0, 1)}


def find_overlaps(rows: list[dict], min_impressions: float = 50) -> list[dict]:
    """List queries where two or more pages each earn meaningful impressions."""
    pages: dict[str, dict[str, Metrics]] = defaultdict(lambda: defaultdict(Metrics))
    names: dict[str, str] = {}
    for row in rows:
        key = join_key(row["page"], "page")
        names.setdefault(key, row["page"])
        pages[join_key(row["query"], "query")][key].add(row["clicks"], row["impressions"], row["position"])
    out = []
    for query in sorted(pages):
        strong = {p: m for p, m in pages[query].items() if m.impressions >= min_impressions}
        if len(strong) < 2:
            continue
        for page, m in sorted(strong.items(), key=lambda kv: -kv[1].impressions):
            out.append({"query": query, "page": names[page], "clicks": round(m.clicks, 1),
                        "impressions": round(m.impressions, 1), "position": round(m.position or 0, 1),
                        "review": "check intent before calling this cannibalization"})
    return out


def write_csv(target, columns: list[str], rows: list[dict]) -> None:
    def safe(value):
        # Only text cells can carry formulas. Numeric deltas keep their minus sign.
        if isinstance(value, str) and value[:1] in ("=", "+", "-", "@", "\t", "\r"):
            return "'" + value
        return value

    writer = csv.DictWriter(target, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    writer.writerows({k: safe(v) for k, v in row.items()} for row in rows)


def save(path: Path, columns: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        write_csv(handle, columns, rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare two GSC exports.")
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--by", choices=("page", "query"), default="page")
    parser.add_argument("--days-before", type=int, help="days in the earlier period")
    parser.add_argument("--days-after", type=int, help="days in the later period")
    parser.add_argument("--min-impressions", type=float, default=0)
    parser.add_argument("--overlaps", type=Path, help="also write queries shared by several pages")
    parser.add_argument("--out", type=Path, help="output CSV (default: stdout)")
    parser.add_argument("--json", action="store_true", help="print totals and rows as JSON")
    args = parser.parse_args(argv)
    if (args.days_before is None) != (args.days_after is None):
        parser.error("use --days-before and --days-after together")
    if args.days_before is not None and min(args.days_before, args.days_after) <= 0:
        parser.error("period lengths must be positive")
    scale = args.days_after / args.days_before if args.days_before else 1.0
    try:
        inputs = {args.before.resolve(), args.after.resolve()}
        if any(p and p.resolve() in inputs for p in (args.out, args.overlaps)):
            raise InputError("an output path would replace an input export")
        before, after = load(args.before), load(args.after)
        names: dict[str, str] = {}
        current = aggregate(after, args.by, args.after, names)
        rows = compare(aggregate(before, args.by, args.before, names), current,
                       scale=scale, min_impressions=args.min_impressions, names=names)
        summary = {"before": total(before, scale), "after": total(after), "scale_applied": round(scale, 4)}
        if args.overlaps:
            if after[0]["page"] is None or after[0]["query"] is None:
                raise InputError("--overlaps needs both page and query columns in the later export")
            save(args.overlaps, ["query", "page", "clicks", "impressions", "position", "review"],
                 find_overlaps(after))
        if args.out:
            save(args.out, COLUMNS, rows)
        if args.json:
            print(json.dumps({"totals": summary, "rows": rows}, indent=2))
        elif not args.out:
            write_csv(sys.stdout, COLUMNS, rows)
    except (InputError, OSError) as exc:
        print(f"INPUT ERROR: {exc}", file=sys.stderr)
        return 2
    print(f"Totals before: {summary['before']}", file=sys.stderr)
    print(f"Totals after:  {summary['after']}", file=sys.stderr)
    if any(row["status"] in ("NEW", "LOST") for row in rows):
        print("NEW and LOST mean the row is missing from one export. Check the page before reporting a loss.",
              file=sys.stderr)
    print("Totals cover exported rows only. GSC omits anonymized queries and caps rows.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
