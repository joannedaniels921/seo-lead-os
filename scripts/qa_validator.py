#!/usr/bin/env python3
"""Deterministic QA gate for seo-lead-os drafts, reports and content maps.

Standard library only. Exit codes: 0 pass, 1 fail, 2 usage or input error.

Examples:
  python scripts/qa_validator.py drafts/page.md --content-map content-map.csv \
      --entity entity-profile.json
  python scripts/qa_validator.py drafts/page.md --final
  python scripts/qa_validator.py --content-map content-map.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
BANNED_FILE = (
    ROOT / ".claude" / "skills" / "seo-content-engine" / "references" / "banned-ai-phrases.txt"
)

TITLE_RANGE = (52, 56)
META_RANGE = (145, 155)
EM_DASH = "\u2014"
PAGE_TYPES = {"home", "service", "location", "blog", "about", "contact", "legal"}
MONEY_TYPES = {"service", "location"}
MAP_COLUMNS = ["url", "page_type", "primary_keyword", "intent", "volume", "difficulty"]
INTENTS_BY_TYPE = {
    "home": {"navigational", "commercial", "transactional"},
    "service": {"commercial", "transactional"},
    "location": {"commercial", "transactional"},
    "blog": {"informational", "commercial-investigation"},
}
GENERIC_ANCHORS = {"click here", "here", "read more", "learn more", "this page", "link", "more"}
KEYWORD_STOPWORDS = {"a", "an", "the", "in", "for", "of", "near", "me", "my", "to", "and"}
NEAR_DUPLICATE_RATIO = 0.75  # Shared words divided by all words in two keywords.

# Built from fragments so this file never contains the markers it searches for.
PLACEHOLDER_RE = re.compile(
    r"\b(?:" + "|".join(["TO" + "DO", "TB" + "D", "FIX" + "ME"]) + r")\b"
    r"|\[INS" + r"ERT\b[^\]]*\]?|lorem" + r"\s+ipsum|\{\{[^}]*\}\}",
    re.IGNORECASE,
)
MISSING_RE = re.compile(r"\[MISSING_DATA[^\]]*\]")
LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)[^)]*\)")
# An unclosed fence runs to the end of the file, so its content is still checked.
FENCE_RE = re.compile(r"^[ \t]*```[^\n]*\n.*?(?:^[ \t]*```[ \t]*$|\Z)", re.MULTILINE | re.DOTALL)
SCRIPT_RE = re.compile(r"<script\b[^>]*>.*?(?:</script\s*>|\Z)", re.IGNORECASE | re.DOTALL)
JSONLD_RES = (
    re.compile(r"^[ \t]*```[ \t]*(?:json(?:ld|-ld)?|application/ld\+json)\b[^\n]*\n(.*?)(?:^[ \t]*```[ \t]*$|\Z)",
               re.IGNORECASE | re.MULTILINE | re.DOTALL),
    re.compile(r"<script\b[^>]*application/ld\+json[^>]*>(.*?)(?:</script\s*>|\Z)", re.IGNORECASE | re.DOTALL),
)

# Claims that must be backed by a confirmed entry in entity-profile.json.
CLAIM_PATTERNS = {
    "license": r"\blicensed\b|\blicen[cs]e\s*(?:#|no\b|number\b)",
    "insurance": r"\b(?:insured|bonded)\b",
    "years_in_business": (
        r"\b(\d{1,3})\+?\s+years\b(?=[^.\n]{0,40}\b(?:experience|business|serving|service)\b)"
        r"|\b(?:serving|business|operating|owned)\b[^.\n]{0,40}\bsince\s+(\d{4})\b"
        r"|\b(?:established|founded|est\.?)\s+(?:in\s+|since\s+)?(\d{4})\b"
    ),
    "rating": r"\b([1-5](?:\.\d)?)[\s-]*(?:stars?\b|/\s?5\b|out of 5\b)|\bfive[- ]stars?\b",
    "review_count": r"\b(\d[\d,]*)\+?\s+(?:[a-z-]+\s+)?reviews\b",
    "award": r"\baward[- ]winning\b|\bvoted (?:the )?best\b",
    "ranking_superlative": r"(?<!\w)#1\b|\bnumber one\b|\btop[- ]rated\b",
    "price": r"\$\s?(\d[\d,]*(?:\.\d{2})?)|\b(\d[\d,]*)\s+dollars\b",
    "guarantee": r"\bguarantee(?:d|s)?\b|\bwarrant(?:y|ies)\b",
    "availability_24_7": r"\b24\s?/\s?7\b|\b24[- ]hours?\b",
    "response_time": r"\bsame[- ]day\b|\bwithin (\d+) (?:minutes?|hours?)\b"
                     r"|\b(\d+)[- ](?:minute|hour) (?:response|arrival)\b",
}


@dataclass
class Finding:
    level: str
    code: str
    message: str
    file: str
    line: int = 0


class InputError(Exception):
    """Raised for unreadable or malformed inputs."""


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        raise InputError(f"cannot read {path}: {exc}") from exc


def scalar(value: str) -> str:
    """Read a one-line YAML value: quotes, escapes and trailing comments."""
    value = value.strip()
    double = re.match(r'"((?:[^"\\]|\\.)*)"\s*(?:#.*)?$', value)
    if double:
        return re.sub(r'\\(["\\/])', r"\1", double.group(1))
    single = re.match(r"'((?:[^']|'')*)'\s*(?:#.*)?$", value)
    if single:
        return single.group(1).replace("''", "'")
    return re.split(r"(?:^|\s)#", value, maxsplit=1)[0].strip()


def parse_frontmatter(text: str) -> tuple[dict[str, str], str, int]:
    """Return (fields, body, number of lines before the body)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, 0
    fields: dict[str, str] = {}
    block = ""  # Key of an open YAML block such as "meta_description: >-".
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return fields, "\n".join(lines[index + 1:]), index + 1
        if block and (not line.strip() or line[0] in " \t"):
            fields[block] = f"{fields[block]} {line.strip()}".strip()
            continue
        block = ""
        key, sep, value = line.partition(":")
        if sep and key.strip() and not key.startswith((" ", "\t", "-", "#")):
            if re.fullmatch(r"[>|][+-]?", value.strip()):
                block, value = key.strip(), ""
            fields[key.strip()] = scalar(value)
    return {}, text, 0


def load_banned(path: Path = BANNED_FILE) -> list[str]:
    phrases = [line.strip() for line in read_text(path).splitlines()]
    return [p for p in phrases if p and not p.startswith("#")]


def normalize_keyword(value: str) -> str:
    """Order-insensitive key so 'austin drain cleaning' equals 'drain cleaning in austin'."""
    # Drop Latin accents only. Marks in other scripts change the word, so they stay.
    text = re.sub("[\u0300-\u036f]", "", unicodedata.normalize("NFKD", value.casefold()))
    tokens = "".join(c if unicodedata.category(c)[0] in "LMN" else " " for c in text).split()
    kept = [t for t in tokens if t not in KEYWORD_STOPWORDS] or tokens
    return " ".join(sorted(singular(t) for t in kept))


def singular(token: str) -> str:
    if len(token) > 4 and token.endswith("ies"):
        return token[:-3] + "y"
    return token[:-1] if len(token) > 3 and token.endswith("s") and not token.endswith("ss") else token


def split_url(url: str):
    """Like urlsplit, but a malformed address gives an empty result instead of a crash."""
    try:
        return urlsplit(url)
    except ValueError:
        return urlsplit("")


def host_of(url: str) -> str:
    return split_url(url).netloc.lower().removeprefix("www.")


def normalize_path(url: str) -> str:
    path = split_url(url).path.lower() or "/"
    return path if path.endswith("/") else path + "/"


def blank_fences(text: str) -> str:
    """Blank out fenced blocks while keeping line numbers stable."""
    for pattern in (FENCE_RE, SCRIPT_RE):
        text = pattern.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    return text


def line_of(text: str, position: int) -> int:
    return text.count("\n", 0, position) + 1


def load_map(path: Path) -> list[dict[str, str]]:
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            header = [h.strip().lower() for h in (reader.fieldnames or [])]
            missing = [c for c in MAP_COLUMNS if c not in header]
            if missing:
                raise InputError(f"{path} lacks columns: {', '.join(missing)}")
            return [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items()
                     if not isinstance(v, list)} for row in reader]
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        raise InputError(f"cannot read {path}: {exc}") from exc


def check_map(rows: list[dict[str, str]], name: str) -> list[Finding]:
    out: list[Finding] = []
    seen_url: dict[str, int] = {}
    seen_kw: dict[str, tuple[int, str]] = {}
    earlier: list[tuple[str, set[str], int, str]] = []
    for number, row in enumerate(rows, start=2):
        def add(level: str, code: str, message: str, line: int = number) -> None:
            out.append(Finding(level, code, message, name, line))

        url, page_type = row["url"], row["page_type"].lower()
        intent, keyword = row["intent"].lower(), row["primary_keyword"]
        if not url:
            add("ERROR", "MAP_URL_EMPTY", "row has no url")
            continue
        path = normalize_path(url)
        if path in seen_url:
            add("ERROR", "MAP_URL_DUPLICATE", f"{path} already mapped on line {seen_url[path]}")
        seen_url.setdefault(path, number)
        if page_type not in PAGE_TYPES:
            add("ERROR", "MAP_PAGE_TYPE", f"unknown page_type '{page_type}'")
        allowed = INTENTS_BY_TYPE.get(page_type)
        if allowed and intent not in allowed:
            add("ERROR", "MAP_INTENT_CONFLICT",
                f"{page_type} page cannot own '{intent}' intent (allowed: {', '.join(sorted(allowed))})")
        if keyword and not MISSING_RE.search(keyword):
            key = normalize_keyword(keyword)
            if key in seen_kw:
                other_line, other_url = seen_kw[key]
                add("ERROR", "CANNIBALIZATION",
                    f"'{keyword}' is already owned by {other_url} on line {other_line}")
            words = set(key.split())
            for other_type, other_words, other_line, other_url in earlier:
                shared = len(words & other_words) / len(words | other_words)
                if other_type == page_type and NEAR_DUPLICATE_RATIO <= shared < 1:
                    add("WARN", "NEAR_DUPLICATE_KEYWORD",
                        f"'{keyword}' is close to the keyword of {other_url} on line {other_line}, compare intent")
            earlier.append((page_type, words, number, url))
            seen_kw.setdefault(key, (number, url))
        elif allowed and not keyword:
            add("ERROR", "MAP_KEYWORD_EMPTY", f"{path} has no primary_keyword")
        for column in ("volume", "difficulty"):
            value = row[column]
            if not value:
                add("ERROR", "MAP_METRIC_BLANK", f"{column} is blank, use [MISSING_DATA]")
            elif not MISSING_RE.fullmatch(value) and not re.fullmatch(r"\d[\d,]*(?:\.\d+)?", value):
                add("ERROR", "MAP_METRIC_INVALID", f"{column} '{value}' is not a number or [MISSING_DATA]")
    for number, row in enumerate(rows, start=2):
        for term in filter(None, map(str.strip, row.get("secondary_keywords", "").split("|"))):
            owner = seen_kw.get(normalize_keyword(term))
            if owner and owner[0] != number and not MISSING_RE.search(term):
                out.append(Finding("ERROR", "CANNIBALIZATION",
                                   f"secondary keyword '{term}' is the primary keyword of {owner[1]}", name, number))
    return out


def load_entity(path: Path) -> dict:
    try:
        data = json.loads(read_text(path))
    except json.JSONDecodeError as exc:
        raise InputError(f"{path} is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise InputError(f"{path} must contain a JSON object")
    return data


def confirmed_claims(entity: dict) -> dict[str, str]:
    claims: dict[str, str] = {}
    for item in entity.get("verified_claims") or []:
        if (isinstance(item, dict) and item.get("status") == "confirmed" and item.get("source")
                and not MISSING_RE.search(f"{item['source']} {item.get('value', '')}")):
            key = str(item.get("type", ""))
            claims[key] = (claims.get(key, "") + " " + str(item.get("value", ""))).strip()
    return claims


def numbers_in(text: str) -> set[float]:
    return {float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*(?:\.\d+)?", text)}


def iter_nodes(node):
    if isinstance(node, dict):
        yield node
        for key, value in node.items():
            if key != "@context":
                yield from iter_nodes(value)
    elif isinstance(node, list):
        for value in node:
            yield from iter_nodes(value)


def types_of(node: dict) -> set[str]:
    value = node.get("@type") or []
    return {str(v) for v in (value if isinstance(value, list) else [value])}


def flat_text(value: str) -> str:
    """Lowercase plain text without markdown emphasis or link targets."""
    text = LINK_RE.sub(lambda m: m.group(1), value)
    return " ".join(re.sub(r"[*_`]", "", text).replace("\u2019", "'").lower().split())


def phone_key(value: str) -> str:
    return re.sub(r"\D", "", value)[-10:]


def check_document(path: Path, *, doc_type: str | None = None, banned: list[str] | None = None,
                   content_map: list[dict[str, str]] | None = None, entity: dict | None = None,
                   final: bool = False) -> list[Finding]:
    raw = read_text(path)
    fields, body, offset = parse_frontmatter(raw)
    kind = (doc_type or fields.get("type") or "").lower()
    out: list[Finding] = []

    def add(level: str, code: str, message: str, line: int = 0) -> None:
        out.append(Finding(level, code, message, str(path), line))

    # A typo here must never switch the page checks off without notice.
    if raw.lstrip().startswith("---") and not fields:
        add("ERROR", "FRONTMATTER_INVALID", "frontmatter must start on line 1 and end with a --- line")
    elif not kind:
        add("ERROR", "TYPE_MISSING", "add type to the frontmatter or use --type")
    elif kind not in PAGE_TYPES | {"report"}:
        add("ERROR", "TYPE_UNKNOWN", f"type '{kind}' is not one of: {', '.join(sorted(PAGE_TYPES | {'report'}))}")

    # Whole-file text hygiene.
    for match in re.finditer(EM_DASH, raw):
        add("ERROR", "EM_DASH", "em-dash found, use a comma, colon or hyphen", line_of(raw, match.start()))
    for match in PLACEHOLDER_RE.finditer(raw):
        add("ERROR", "PLACEHOLDER", f"unfinished marker '{match.group(0)}'", line_of(raw, match.start()))
    for match in MISSING_RE.finditer(raw):
        add("ERROR" if final else "WARN", "MISSING_DATA",
            f"unresolved {match.group(0)}", line_of(raw, match.start()))
    flat = raw.lower().replace("\u2019", "'")
    for phrase in banned if banned is not None else load_banned():
        for match in re.finditer(r"(?<!\w)" + r"\s+".join(map(re.escape, phrase.split())) + r"(?!\w)", flat):
            add("ERROR", "BANNED_PHRASE", f"banned phrase '{phrase}'", line_of(flat, match.start()))

    if kind not in PAGE_TYPES:
        return out

    prose = blank_fences(body)

    # Metadata contract.
    for key, (low, high), code in (("seo_title", TITLE_RANGE, "TITLE_LENGTH"),
                                   ("meta_description", META_RANGE, "META_LENGTH")):
        size = len(unicodedata.normalize("NFC", fields.get(key, "")))
        if not low <= size <= high:
            add("ERROR", code, f"{key} is {size} characters, required {low} to {high}")
    keyword = fields.get("primary_keyword", "")
    if not keyword:
        add("ERROR", "KEYWORD_MISSING", "frontmatter needs primary_keyword")
    if kind == "blog" and not fields.get("author"):
        add("ERROR", "AUTHOR_MISSING", "blog drafts need a named author or [MISSING_DATA: author]")

    # Heading structure.
    headings = [(len(m.group(1)), m.group(2).strip(), m.start())
                for m in re.finditer(r"^(#{1,6})[ \t]+(.+)$", prose, re.MULTILINE)]
    h1s = [h for h in headings if h[0] == 1]
    if len(h1s) != 1:
        add("ERROR", "H1_COUNT", f"found {len(h1s)} H1 headings, required exactly 1")
    previous = 0
    for level, text, position in headings:
        if previous and level > previous + 1:
            add("ERROR", "HEADING_SKIP", f"H{previous} jumps to H{level}: {text}",
                line_of(prose, position) + offset)
        previous = level

    # Keyword placement: every keyword token must appear, in any order.
    if keyword and h1s:
        intro = prose[h1s[0][2]:].split("\n", 1)[-1]
        first_words = " ".join(intro.split()[:120])
        for label, area in (("seo_title", fields.get("seo_title", "")), ("H1", h1s[0][1]),
                            ("opening 120 words", first_words)):
            wanted = set(normalize_keyword(keyword).split())
            if not wanted <= set(normalize_keyword(area).split()):
                add("WARN", "KEYWORD_PLACEMENT", f"primary keyword is not fully present in {label}")
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", intro) if p.strip()]
        lead = next((p for p in paragraphs if not p.startswith(("#", "[", "|", "-", "*", ">"))), "")
        if kind == "blog" and (not lead or len(lead.split()) > 60 or lead.endswith("?")):
            add("WARN", "DIRECT_ANSWER", "open with a direct answer paragraph of 60 words or fewer")

    # Links, anchors and conversion paths.
    links = [(m.group(1).strip(), m.group(2), m.start()) for m in LINK_RE.finditer(prose)]
    site_host = host_of(str((entity or {}).get("website", "")))
    map_paths = {normalize_path(r["url"]) for r in content_map or [] if r["url"]}
    owners = {normalize_keyword(r["primary_keyword"]): normalize_path(r["url"])
              for r in content_map or [] if r["primary_keyword"] and r["url"]}
    own_path = normalize_path(fields["url"]) if fields.get("url") else ""
    for anchor, target, position in links:
        line = line_of(prose, position) + offset
        if anchor.lower() in GENERIC_ANCHORS:
            add("ERROR", "GENERIC_ANCHOR", f"anchor '{anchor}' does not describe its target", line)
        internal = (target.startswith("/") and not target.startswith("//")) or (
            site_host and host_of(target) == site_host)
        if not internal or content_map is None:
            continue
        target_path = normalize_path(target)
        if target_path not in map_paths:
            add("ERROR", "LINK_NOT_IN_MAP", f"{target_path} is not in the content map", line)
        if target_path == own_path:
            add("WARN", "SELF_LINK", "page links to itself", line)
        owner = owners.get(normalize_keyword(anchor))
        if owner and owner != target_path:
            add("ERROR", "ANCHOR_CANNIBALIZATION",
                f"anchor '{anchor}' belongs to {owner}, not {target_path}", line)

    if content_map is not None and own_path:
        row = next((r for r in content_map if r["url"] and normalize_path(r["url"]) == own_path), None)
        if row is None:
            add("ERROR", "URL_NOT_IN_MAP", f"{own_path} has no row in the content map")
        else:
            if normalize_keyword(row["primary_keyword"]) != normalize_keyword(keyword):
                add("ERROR", "KEYWORD_MAP_MISMATCH",
                    f"draft targets '{keyword}', map assigns '{row['primary_keyword']}'")
            if row["page_type"].lower() != kind:
                add("ERROR", "TYPE_MAP_MISMATCH", f"draft is '{kind}', map says '{row['page_type']}'")

    if kind in MONEY_TYPES:
        first_h2 = next((h[2] for h in headings if h[0] == 2), len(prose))
        ctas = [p for _, target, p in links
                if target.startswith("tel:") or re.search(r"contact|quote|book|estimate|#form", target)]
        if not any(t.startswith("tel:") and p < first_h2 for _, t, p in links):
            add("ERROR", "CTA_ABOVE_FOLD", "money page needs a tel: link before the first H2")
        if not any(p > first_h2 for p in ctas):
            add("ERROR", "CTA_SECONDARY", "money page needs a second call or form CTA lower on the page")

    # Facts must match the locked entity profile.
    nap = (entity or {}).get("nap")
    nap_phone = str(nap.get("phone", "")) if isinstance(nap, dict) else ""
    if phone_key(nap_phone):
        for _, target, position in links:
            if target.startswith("tel:") and phone_key(target) != phone_key(nap_phone):
                add("ERROR", "PHONE_MISMATCH", f"{target} differs from the locked phone",
                    line_of(prose, position) + offset)
    claims = confirmed_claims(entity or {})

    def check_claims(area: str, locate) -> None:
        clean = MISSING_RE.sub(lambda m: " " * len(m.group(0)), area)
        for claim, pattern in CLAIM_PATTERNS.items():
            for match in re.finditer(pattern, clean, re.IGNORECASE):
                line = locate(clean, match.start())
                number = next((g for g in match.groups() if g), None)
                if claim not in claims:
                    level = "ERROR" if entity is not None else "WARN"
                    add(level, "UNVERIFIED_CLAIM", f"'{match.group(0)}' needs confirmed '{claim}' evidence", line)
                elif number and not numbers_in(number) <= numbers_in(claims[claim]):
                    add("ERROR", "CLAIM_VALUE_MISMATCH",
                        f"'{match.group(0)}' differs from confirmed value '{claims[claim]}'", line)

    check_claims(" \n".join([fields.get("seo_title", ""), fields.get("meta_description", "")]), lambda *_: 0)
    check_claims(prose, lambda text, position: line_of(text, position) + offset)

    # Structured data must be complete, parse, and match visible copy.
    visible = flat_text(prose)
    for match in (m for pattern in JSONLD_RES for m in pattern.finditer(body)):
        line = line_of(body, match.start()) + offset
        try:
            data = json.loads(match.group(1))
        except json.JSONDecodeError as exc:
            add("ERROR", "JSONLD_INVALID", f"JSON-LD does not parse: {exc}", line)
            continue
        roots = data if isinstance(data, list) else [data]
        if not all(isinstance(root, dict) and "schema.org" in str(root.get("@context", "")) for root in roots):
            add("ERROR", "JSONLD_CONTEXT_MISSING", "JSON-LD needs @context https://schema.org", line)
        nodes = list(iter_nodes(data))
        defined = {n["@id"] for n in nodes if "@id" in n and types_of(n)}
        for node in nodes:
            kinds = types_of(node)
            if set(node) == {"@id"}:
                if node["@id"] not in defined:
                    add("WARN", "JSONLD_REFERENCE", f"{node['@id']} is not defined in this block", line)
            elif not kinds and not set(node) <= {"@context", "@graph"}:
                shown = node.get("name") or node.get("@id") or ", ".join(list(node)[:3])
                add("ERROR", "JSONLD_TYPE_MISSING", f"schema node without @type: {shown}", line)
            if "Question" in kinds:
                question = flat_text(str(node.get("name", "")))
                if not question or question not in visible:
                    add("ERROR", "FAQ_NOT_VISIBLE", f"FAQ question is not visible: {node.get('name')}", line)
                answer = node.get("acceptedAnswer")
                reply = flat_text(str(answer.get("text", ""))) if isinstance(answer, dict) else ""
                if not reply or reply not in visible:
                    add("ERROR", "FAQ_NOT_VISIBLE", f"FAQ answer is not visible for: {node.get('name')}", line)
            if "aggregateRating" in node and "rating" not in claims:
                add("ERROR", "SCHEMA_UNVERIFIED_RATING", "aggregateRating has no confirmed rating", line)
            for key, claim in (("ratingValue", "rating"), ("reviewCount", "review_count")):
                if key in node and claim in claims and not numbers_in(str(node[key])) <= numbers_in(claims[claim]):
                    add("ERROR", "CLAIM_VALUE_MISMATCH", f"schema {key} differs from '{claims[claim]}'", line)
            phone = node.get("telephone")
            if phone and phone_key(nap_phone) and phone_key(str(phone)) != phone_key(nap_phone):
                add("ERROR", "PHONE_MISMATCH", f"schema telephone {phone} differs from the locked phone", line)
            for key in ("description", "slogan", "award"):
                if isinstance(node.get(key), str):
                    check_claims(node[key], lambda *_, at=line: at)
    return out


def verdict(findings: list[Finding]) -> str:
    if any(f.level == "ERROR" for f in findings):
        return "FAIL"
    return "PASS_WITH_WARNINGS" if findings else "PASS"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="QA gate for drafts, reports and content maps.")
    parser.add_argument("files", nargs="*", type=Path, help="markdown files to validate")
    parser.add_argument("--type", choices=sorted(PAGE_TYPES) + ["report"], help="override the frontmatter type")
    parser.add_argument("--content-map", type=Path, help="validate this map and check links against it")
    parser.add_argument("--entity", type=Path, help="entity-profile.json used to verify claims and phone")
    parser.add_argument("--final", action="store_true", help="treat unresolved [MISSING_DATA] as errors")
    parser.add_argument("--json", action="store_true", help="print machine-readable output")
    args = parser.parse_args(argv)
    if not args.files and not args.content_map:
        parser.error("give at least one file or --content-map")
    try:
        findings: list[Finding] = []
        rows = load_map(args.content_map) if args.content_map else None
        if rows is not None:
            findings += check_map(rows, str(args.content_map))
        entity = load_entity(args.entity) if args.entity else None
        banned = load_banned() if args.files else []
        for path in args.files:
            findings += check_document(path, doc_type=args.type, banned=banned, content_map=rows,
                                       entity=entity, final=args.final)
    except InputError as exc:
        print(f"INPUT ERROR: {exc}", file=sys.stderr)
        return 2
    result = verdict(findings)
    if args.json:
        print(json.dumps({"verdict": result, "findings": [asdict(f) for f in findings]}, indent=2))
    else:
        for f in findings:
            where = f"{f.file}:{f.line}" if f.line else f.file
            print(f"[{f.level}] {f.code} {where}: {f.message}")
        errors = sum(f.level == "ERROR" for f in findings)
        print(f"{result}: {errors} error(s), {len(findings) - errors} warning(s)")
    return 1 if result == "FAIL" else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
