#!/usr/bin/env python3
"""Read a sitemap or sitemap index and list its URLs. Read-only.

Safety: http and https only, private network addresses blocked by default,
redirect targets re-checked, response and gzip sizes capped, and XML with a
DOCTYPE rejected (which stops entity expansion attacks).

Standard library only. Exit codes: 0 success, 1 partial result, 2 failure.

Examples:
  python scripts/sitemap_fetch.py https://apexvalleyplumbing.example/sitemap.xml --out urls.csv
  python scripts/sitemap_fetch.py sitemap.xml
  python scripts/sitemap_fetch.py <sitemap-url> --check-status --max-checks 50
"""
from __future__ import annotations

import argparse
import csv
import ipaddress
import socket
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.parsers import expat

USER_AGENT = "seo-lead-os-sitemap-reader/1.0"
MAX_BYTES = 52_428_800  # The sitemap protocol limit: 50 MB uncompressed.


class SitemapError(Exception):
    """Raised when a sitemap cannot be fetched or parsed safely."""


def is_public(address: str) -> bool:
    ip = ipaddress.ip_address(address)
    if ip in ipaddress.ip_network("64:ff9b::/96"):  # NAT64 can wrap a private IPv4 address.
        ip = ipaddress.ip_address(int(ip) & 0xFFFFFFFF)
    return ip.is_global and not ip.is_multicast


def host_of(url: str) -> str | None:
    try:
        return urlsplit(url).hostname
    except ValueError:
        return None


def check_url(url: str, allow_private: bool = False) -> None:
    try:
        parts = urlsplit(url)
    except ValueError as exc:
        raise SitemapError(f"invalid URL: {url}") from exc
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise SitemapError(f"only http and https URLs are allowed: {url}")
    if parts.username or parts.password:
        raise SitemapError("URLs with embedded credentials are not allowed")
    if allow_private:
        return
    try:
        port = parts.port or (443 if parts.scheme == "https" else 80)
        infos = socket.getaddrinfo(parts.hostname, port, type=socket.SOCK_STREAM)
    except (OSError, ValueError, UnicodeError) as exc:
        raise SitemapError(f"cannot resolve {parts.hostname}: {exc}") from exc
    for info in infos:
        if not is_public(info[4][0].split("%")[0]):
            raise SitemapError(f"{parts.hostname} resolves to a non-public address")


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def __init__(self, allow_private: bool) -> None:
        self.allow_private = allow_private

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_url(newurl, self.allow_private)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def gunzip_capped(data: bytes) -> bytes:
    """Decompress with a hard output cap so a small file cannot exhaust memory."""
    inflater = zlib.decompressobj(16 + zlib.MAX_WBITS)
    try:
        result = inflater.decompress(data, MAX_BYTES + 1)
    except zlib.error as exc:
        raise SitemapError(f"invalid gzip data: {exc}") from exc
    if len(result) > MAX_BYTES:
        raise SitemapError("decompressed sitemap exceeds 50 MB")
    return result


def fetch(url: str, timeout: float, allow_private: bool) -> bytes:
    check_url(url, allow_private)
    opener = urllib.request.build_opener(SafeRedirect(allow_private))
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with opener.open(request, timeout=timeout) as response:
            data = response.read(MAX_BYTES + 1)
    except (OSError, ValueError) as exc:
        raise SitemapError(f"cannot fetch {url}: {exc}") from exc
    if len(data) > MAX_BYTES:
        raise SitemapError(f"{url} exceeds 50 MB")
    return data


def parse(data: bytes) -> tuple[str, list[tuple[str, str]]]:
    """Return ('urlset' or 'sitemapindex', [(loc, lastmod), ...])."""
    if data[:2] == b"\x1f\x8b":
        data = gunzip_capped(data)

    def reject(*_args) -> None:
        raise SitemapError("XML with a DOCTYPE is rejected for safety")

    guard = expat.ParserCreate()
    guard.StartDoctypeDeclHandler = reject
    try:
        guard.Parse(data, True)
        root = ET.fromstring(data)
    except (expat.ExpatError, ET.ParseError, ValueError, LookupError) as exc:
        raise SitemapError(f"not valid sitemap XML: {exc}") from exc

    def local(tag: str) -> str:
        return tag.rsplit("}", 1)[-1]

    kind = local(root.tag)
    if kind not in ("urlset", "sitemapindex"):
        raise SitemapError(f"unexpected root element <{kind}>")
    entries = []
    for child in root:
        values = {local(item.tag): (item.text or "").strip() for item in child}
        if values.get("loc"):
            entries.append((values["loc"], values.get("lastmod", "")))
    return kind, entries


def collect(source: str, *, timeout: float = 15.0, max_urls: int = 5000, max_sitemaps: int = 50,
            allow_private: bool = False, cross_host: bool = False
            ) -> tuple[list[dict[str, str]], list[str]]:
    """Walk a sitemap tree and return (rows, warnings). A failing root raises."""
    is_remote = source.lower().startswith(("http://", "https://"))
    queue, visited = [source], set()
    rows: list[dict[str, str]] = []
    seen: set[str] = set()
    warnings: list[str] = []
    root_host = host_of(source) if is_remote else None
    while queue:
        current = queue.pop(0)
        if current in visited:
            continue
        if len(visited) >= max_sitemaps:
            warnings.append(f"stopped after {max_sitemaps} sitemaps")
            break
        visited.add(current)
        try:
            if is_remote:
                data = fetch(current, timeout, allow_private)
            else:
                path = Path(current)
                if path.stat().st_size > MAX_BYTES:
                    raise SitemapError(f"{current} exceeds 50 MB")
                data = path.read_bytes()
            kind, entries = parse(data)
        except (SitemapError, OSError) as exc:
            if current == source:
                raise SitemapError(str(exc)) from exc
            warnings.append(f"{current}: {exc}")
            continue
        for loc, lastmod in entries:
            if kind == "sitemapindex":
                if not is_remote:
                    warnings.append(f"child sitemap not followed from a local file: {loc}")
                elif not cross_host and host_of(loc) != root_host:
                    warnings.append(f"child sitemap on another host skipped: {loc}")
                else:
                    queue.append(loc)
                continue
            if loc in seen:
                warnings.append(f"duplicate URL: {loc}")
                continue
            if len(rows) >= max_urls:
                warnings.append(f"stopped after {max_urls} URLs")
                return rows, warnings
            seen.add(loc)
            rows.append({"url": loc, "lastmod": lastmod, "sitemap": current,
                         "status_code": "", "redirect_target": ""})
    return rows, warnings


def check_status(url: str, timeout: float, allow_private: bool) -> tuple[str, str]:
    """Return (status, redirect target) without following redirects."""
    opener = urllib.request.build_opener(NoRedirect())
    try:
        check_url(url, allow_private)
        for method in ("HEAD", "GET"):
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method=method)
            try:
                with opener.open(request, timeout=timeout) as response:
                    return str(response.status), ""
            except urllib.error.HTTPError as exc:
                if method == "HEAD" and exc.code in (403, 405, 501):
                    continue
                target = exc.headers.get("Location", "") if 300 <= exc.code < 400 else ""
                return str(exc.code), urljoin(url, target) if target else ""
    except (SitemapError, OSError, ValueError):
        pass
    return "[MISSING_DATA]", ""


def safe_cell(value: str) -> str:
    return "'" + value if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


def write_csv(handle, rows: list[dict[str, str]]) -> None:
    fields = ["url", "lastmod", "sitemap", "status_code", "redirect_target"]
    writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows({k: safe_cell(v) for k, v in row.items()} for row in rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="List URLs from a sitemap (read-only).")
    parser.add_argument("source", help="sitemap URL or local XML file")
    parser.add_argument("--out", type=Path, help="output CSV (default: stdout)")
    parser.add_argument("--timeout", type=float, default=15.0)
    parser.add_argument("--max-urls", type=int, default=5000)
    parser.add_argument("--max-sitemaps", type=int, default=50)
    parser.add_argument("--check-status", action="store_true", help="opt-in: request each listed URL")
    parser.add_argument("--max-checks", type=int, default=100)
    parser.add_argument("--delay", type=float, default=0.3, help="seconds between status checks")
    parser.add_argument("--cross-host", action="store_true", help="follow child sitemaps on other hosts")
    parser.add_argument("--allow-private-hosts", action="store_true",
                        help="permit private addresses, for your own staging server only")
    args = parser.parse_args(argv)
    try:
        rows, warnings = collect(args.source, timeout=args.timeout, max_urls=args.max_urls,
                                 max_sitemaps=args.max_sitemaps,
                                 allow_private=args.allow_private_hosts, cross_host=args.cross_host)
        if args.check_status:
            for index, row in enumerate(rows[:args.max_checks]):
                if index:
                    time.sleep(max(args.delay, 0))
                row["status_code"], row["redirect_target"] = check_status(
                    row["url"], args.timeout, args.allow_private_hosts)
            if len(rows) > args.max_checks:
                warnings.append(f"status checked for the first {args.max_checks} of {len(rows)} URLs")
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            with args.out.open("w", encoding="utf-8", newline="") as handle:
                write_csv(handle, rows)
        else:
            write_csv(sys.stdout, rows)
    except (SitemapError, OSError) as exc:
        print(f"SITEMAP ERROR: {exc}", file=sys.stderr)
        return 2
    for warning in warnings:
        print(f"WARN: {warning}", file=sys.stderr)
    print(f"{len(rows)} URL(s), {len(warnings)} warning(s)", file=sys.stderr)
    return 1 if warnings else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
