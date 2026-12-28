#!/usr/bin/env python3
"""Block secrets, private client data and local paths before they are committed.

Links to hosts outside ALLOWED_HOSTS and em-dash characters are blocked too.

Default mode scans the working tree, skipping gitignored private locations.
--staged scans the exact content staged in git, which is what the hook uses.

Standard library only. Exit codes: 0 clean, 1 findings, 2 could not scan.
Matched values are masked in the output.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
BLOCKLIST_NAME = ".privacy-blocklist.local.txt"
SKIP_DIRS = {".git", "clients", "exports", "__pycache__", "node_modules", ".venv", "venv"}
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".pdf", ".xlsx", ".xls", ".docx", ".zip"}

PATTERNS = {
    "private key": re.compile(r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----"),
    "AWS access key": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "Google API key": re.compile(r"\bAIza[0-9A-Za-z_-]{35}"),
    "Google OAuth secret": re.compile(r"\bGOCSPX-[0-9A-Za-z_-]{20,}"),
    "GitHub token": re.compile(r"\b(?:gh[pousr]_[0-9A-Za-z]{36,}|github_pat_[0-9A-Za-z_]{40,})"),
    "Stripe key": re.compile(r"\b[rs]k_live_[0-9A-Za-z]{16,}"),
    "Slack token": re.compile(r"\bxox[abeprs]-[0-9A-Za-z-]{10,}"),
    "sk- style API key": re.compile(r"\bsk-[0-9A-Za-z_-]{20,}"),
    "bearer token": re.compile(r"\bBearer\s+[0-9A-Za-z._~+/-]{24,}"),
    "JSON web token": re.compile(r"\beyJ[0-9A-Za-z_-]{10,}\.eyJ[0-9A-Za-z_-]{10,}\.[0-9A-Za-z_-]{10,}"),
}
ASSIGNMENT_RE = re.compile(
    r"(?i)\b[a-z_]*(?:api[_-]?key|secret|token|passw(?:or)?d)[\"']?\s*[:=]\s*[\"']([^\"'\s]{12,})[\"']")
ENV_ASSIGNMENT_RE = re.compile(
    r"^\s*(?:export\s+)?[A-Z][A-Z0-9_]*(?:KEY|SECRET|TOKEN|PASSWORD)\s*=\s*([^\s\"'#(){}]{12,})\s*$")
SAFE_VALUE_RE = re.compile(r"^(?:YOUR_|\$\{|\$|<|\[MISSING_DATA)")
USER_PATH_RE = re.compile(
    r"(?:[A-Za-z]:[\\/]+Users[\\/]+|(?<![\w.])/(?:Users|home)/)([A-Za-z0-9._-]+)")
GENERIC_USERS = {"runner", "public", "shared", "user", "username", "default"}
EMAIL_RE = re.compile(r"(?<![\w.+-])[\w.+-]+@([\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,})")
SAFE_EMAIL_DOMAIN_RE = re.compile(r"(?:^|\.)example(?:\.(?:com|org|net))?$|^users\.noreply\.github\.com$", re.I)
# Public hosts this repository may link to. A real client site must never appear, so add a host here
# only after checking that it is a public reference. Reserved example names are always allowed.
ALLOWED_HOSTS = {"schema.org", "sitemaps.org", "github.com", "python.org", "git-scm.com", "claude.com"}
URL_HOST_RE = re.compile(r"https?://(?:[^\s/@]*@)?((?:[a-z0-9-]+\.)+[a-z][a-z0-9-]+)", re.IGNORECASE)
SAFE_HOST_RE = re.compile(r"(?:^|\.)(?:example(?:\.(?:com|org|net))?|test|invalid|localhost)$", re.IGNORECASE)
EM_DASH = "\u2014"


def is_allowed_host(host: str) -> bool:
    host = host.lower()
    return bool(SAFE_HOST_RE.search(host)) or any(host == h or host.endswith("." + h) for h in ALLOWED_HOSTS)


@dataclass
class Finding:
    path: str
    line: int
    kind: str
    sample: str


class ScanError(Exception):
    """Raised when the scan cannot be completed. Callers must treat it as a block."""


def mask(value: str) -> str:
    return value[:3] + "*" * 6 if len(value) > 6 else "*" * 6


def forbidden_path(path: str) -> str | None:
    """Return a reason when a file must never enter the repository."""
    pure = PurePosixPath(path)
    name = pure.name.lower()
    if any(part.lower() in {"clients", "exports"} for part in pure.parts[:-1]):
        return "private client workspace file"
    if name == ".env" or (name.startswith(".env.") and "example" not in name):
        return "environment file"
    if name in {".mcp.json", "settings.local.json", BLOCKLIST_NAME} or name.endswith(".local.md"):
        return "local configuration file"
    if pure.suffix.lower() in {".pem", ".p12", ".pfx", ".key"}:
        return "key file"
    if pure.suffix.lower() in BINARY_SUFFIXES:
        return "binary or document file"
    return None


def load_blocklist(root: Path) -> list[str]:
    path = root / BLOCKLIST_NAME
    if not path.is_file():
        return []
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        raise ScanError(f"cannot read {BLOCKLIST_NAME}: {exc}") from exc
    return [line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#")]


def term_regex(term: str) -> re.Pattern[str]:
    # Whole-word matching stops short names from matching inside ordinary words.
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", re.IGNORECASE)


def scan_text(path: str, text: str, blocklist: list[str]) -> list[Finding]:
    out: list[Finding] = []
    terms = [term_regex(term) for term in blocklist]
    for regex in terms:
        if regex.search(path):
            out.append(Finding(path, 0, "privacy blocklist term in file path", "******"))
    for number, line in enumerate(text.splitlines(), start=1):
        for kind, regex in PATTERNS.items():
            for match in regex.finditer(line):
                out.append(Finding(path, number, kind, mask(match.group(0))))
        for match in [*ASSIGNMENT_RE.finditer(line), *ENV_ASSIGNMENT_RE.finditer(line)]:
            if not SAFE_VALUE_RE.match(match.group(1)):
                out.append(Finding(path, number, "hard-coded credential", mask(match.group(1))))
        for match in USER_PATH_RE.finditer(line):
            if match.group(1).lower() not in GENERIC_USERS:
                out.append(Finding(path, number, "local user path", mask(match.group(1))))
        for match in EMAIL_RE.finditer(line):
            if not SAFE_EMAIL_DOMAIN_RE.search(match.group(1)):
                out.append(Finding(path, number, "real email address", mask(match.group(0))))
        for match in URL_HOST_RE.finditer(line):
            if not is_allowed_host(match.group(1)):
                out.append(Finding(path, number, "unknown external domain", mask(match.group(1))))
        if EM_DASH in line:
            out.append(Finding(path, number, "em-dash character", "use a comma, colon or hyphen"))
        for regex in terms:
            if regex.search(line):
                out.append(Finding(path, number, "privacy blocklist term", "******"))
    return out


def decode(data: bytes) -> str | None:
    """Decode text files, including UTF-16 as saved by some Windows tools."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", errors="replace")
    if b"\x00" in data[:8192]:
        return None
    return data.decode("utf-8", errors="replace")


def scan_bytes(path: str, data: bytes, blocklist: list[str]) -> list[Finding]:
    text = decode(data)
    if text is None:
        return [Finding(path, 0, "binary content", "not scanned, review manually")]
    return scan_text(path, text, blocklist)


def scan_tree(root: Path, blocklist: list[str]) -> list[Finding]:
    out: list[Finding] = []

    def fail(error: OSError) -> None:
        raise ScanError(str(error))

    for folder, dirs, files in os.walk(root, onerror=fail):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            full = Path(folder) / name
            relative = full.relative_to(root).as_posix()
            reason = forbidden_path(relative)
            if reason in {"environment file", "local configuration file"} or name.endswith(".pyc"):
                continue  # Gitignored by design. --staged still blocks a forced add.
            if reason:
                out.append(Finding(relative, 0, reason, "remove or relocate"))
                continue
            try:
                out += scan_bytes(relative, full.read_bytes(), blocklist)
            except OSError as exc:
                raise ScanError(f"cannot read {relative}: {exc}") from exc
    return out


def git(root: Path, *args: str) -> bytes:
    try:
        return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True).stdout
    except FileNotFoundError as exc:
        raise ScanError("git is not installed or not on PATH") from exc
    except subprocess.CalledProcessError as exc:
        raise ScanError(exc.stderr.decode("utf-8", "replace").strip() or "git failed") from exc


def scan_staged(root: Path, blocklist: list[str]) -> list[Finding]:
    out: list[Finding] = []
    listing = git(root, "diff", "--cached", "--name-only", "--diff-filter=ACMRT", "-z")
    for raw in filter(None, listing.split(b"\x00")):
        path = os.fsdecode(raw)
        reason = forbidden_path(path)
        if reason:
            out.append(Finding(path, 0, reason, "unstage this file"))
            continue
        out += scan_bytes(path, git(root, "show", f":{path}"), blocklist)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scan for secrets and private client data.")
    parser.add_argument("--staged", action="store_true", help="scan content staged in git")
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root to scan")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        if not root.is_dir():
            raise ScanError(f"{root} is not a directory")
        blocklist = load_blocklist(root)
        findings = scan_staged(root, blocklist) if args.staged else scan_tree(root, blocklist)
    except ScanError as exc:
        print(f"SCAN ERROR: {exc}", file=sys.stderr)
        return 2
    for item in findings:
        where = f"{item.path}:{item.line}" if item.line else item.path
        print(f"[BLOCK] {where}: {item.kind} ({item.sample})")
    if not blocklist:
        print(f"NOTE: no {BLOCKLIST_NAME} terms loaded, so private names are not checked.")
    print(f"{'FAIL' if findings else 'PASS'}: {len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
