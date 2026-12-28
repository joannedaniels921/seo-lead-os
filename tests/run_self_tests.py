#!/usr/bin/env python3
"""Self-tests for seo-lead-os. Standard library only, no internet access needed.

Run: python tests/run_self_tests.py
"""
from __future__ import annotations

import contextlib
import csv
import gzip
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.dont_write_bytecode = True
# Hooks export GIT_DIR and similar variables. Drop them so test repositories stay separate.
for _name in [n for n in os.environ if n.startswith("GIT_")]:
    del os.environ[_name]

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "examples" / "sample-client-apex-plumbing"
TEMPLATE = ROOT / "templates" / "client-workspace"
SKILLS = ROOT / ".claude" / "skills"
BASE = "https://apexvalleyplumbing.example"

SKILL_REFS = {
    "seo-lead": ["routing-matrix.md", "intake-to-report-sop.md"],
    "client-intake": ["discovery-lock-protocol.md", "citation-verification.md"],
    "technical-wp-audit": ["lightweight-wp-playbook.md", "url-pruning-rules.md"],
    "local-geo-visibility": ["gbp-call-conversion.md", "ai-search-citability.md"],
    "keyword-cluster-map": ["anti-cannibalization.md", "intent-mapping-rubric.md"],
    "service-page-architect": ["local-conversion-blueprint.md", "cro-trust-signals.md"],
    "seo-content-engine": ["eeat-editorial-rules.md", "banned-ai-phrases.txt"],
    "analytics-reporting": ["ranking-drop-diagnostic.md", "report-schemas.md"],
}
AGENTS = ["crawler-auditor", "serp-gap-analyst", "qa-gatekeeper", "safety-reviewer"]
MANIFEST = set("""
README.md CLAUDE.md AGENTS.md LICENSE CHANGELOG.md CONTRIBUTING.md .gitignore .gitattributes .mcp.example.json
.privacy-blocklist.example.txt .claude/settings.example.json
templates/client-workspace/CLAUDE.md templates/client-workspace/entity-profile.example.json
templates/client-workspace/content-map.template.csv
templates/client-workspace/url-prune-approval.template.csv
templates/client-workspace/redirect-map.template.csv
templates/client-workspace/onpage-audit.template.csv
templates/client-workspace/weekly-report.template.md
scripts/init_client.ps1 scripts/init_client.sh scripts/install_git_hooks.ps1
scripts/install_git_hooks.sh scripts/qa_validator.py scripts/url_prune_matrix.py
scripts/sitemap_fetch.py scripts/gsc_compare.py scripts/secret_scan.py
docs/QUICKSTART_WINDOWS.md docs/QUICKSTART_MAC_LINUX.md docs/DATA_TRUTH_POLICY.md
docs/SAFETY_GATES.md docs/PRIVACY_AND_PUBLISHING.md docs/MCP_SETUP.md docs/QA_STANDARDS.md
docs/DESIGN_DECISIONS.md
examples/sample-client-apex-plumbing/CLAUDE.md
examples/sample-client-apex-plumbing/entity-profile.json
examples/sample-client-apex-plumbing/gsc-period-a.sample.csv
examples/sample-client-apex-plumbing/gsc-period-b.sample.csv
examples/sample-client-apex-plumbing/crawl-export.sample.csv
examples/sample-client-apex-plumbing/sitemap.sample.xml
examples/sample-client-apex-plumbing/content-map.sample.csv
examples/sample-client-apex-plumbing/service-page-draft.sample.md
examples/sample-client-apex-plumbing/weekly-report.sample.md
tests/run_self_tests.py
""".split())
MANIFEST |= {f".claude/agents/{name}.md" for name in AGENTS}
for _skill, _refs in SKILL_REFS.items():
    MANIFEST |= {f".claude/skills/{_skill}/SKILL.md"}
    MANIFEST |= {f".claude/skills/{_skill}/references/{ref}" for ref in _refs}


def load_script(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


qa = load_script("qa_validator")
prune = load_script("url_prune_matrix")
sitemap = load_script("sitemap_fetch")
gsc = load_script("gsc_compare")
scan = load_script("secret_scan")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def run_main(module, *args) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = module.main([str(a) for a in args])
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


def find_powershell() -> str | None:
    return shutil.which("powershell") or shutil.which("pwsh")


def find_bash() -> str | None:
    """Return a working bash. On Windows the WSL launcher can exist without a system behind it."""
    path = shutil.which("bash")
    if not path:
        return None
    try:
        probe = subprocess.run([path, "-c", "printf ok"], capture_output=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return path if probe.stdout == b"ok" else None


class TempCase(unittest.TestCase):
    def setUp(self) -> None:
        holder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(holder.cleanup)
        self.tmp = Path(holder.name).resolve()

    def write(self, name: str, text: str) -> Path:
        path = self.tmp / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        return path


class RepositoryTests(unittest.TestCase):
    def test_manifest_is_exact(self) -> None:
        missing = sorted(p for p in MANIFEST if not (ROOT / p).is_file())
        self.assertEqual([], missing)
        actual = set()
        for folder, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in {".git", "clients", "exports", "__pycache__"}]
            actual |= {(Path(folder) / f).relative_to(ROOT).as_posix() for f in files}
        ignored = {".mcp.json", ".env", ".privacy-blocklist.local.txt", ".claude/settings.local.json",
                   ".DS_Store", "Thumbs.db"}
        extra = {p for p in actual - MANIFEST - ignored if not p.endswith((".local.md", ".pyc"))}
        self.assertEqual(set(), extra)

    def test_text_hygiene(self) -> None:
        marker = re.compile(r"\b(?:" + "|".join(["TO" + "DO", "TB" + "D", "FIX" + "ME"]) + r")\b"
                            + r"|\[INS" + r"ERT|lorem" + r"\s+ipsum", re.IGNORECASE)
        for name in sorted(MANIFEST):
            with self.subTest(name):
                data = (ROOT / name).read_bytes()
                text = data.decode("utf-8")
                self.assertTrue(text.strip(), "file is empty")
                self.assertFalse(data.startswith(b"\xef\xbb\xbf"), "unexpected byte order mark")
                self.assertNotIn("\u2014", text)
                self.assertIsNone(marker.search(text))

    def test_line_limits(self) -> None:
        for path in SKILLS.glob("*/SKILL.md"):
            self.assertLessEqual(len(read(path).splitlines()), 160, path)
        for path in SKILLS.glob("*/references/*"):
            self.assertLessEqual(len(read(path).splitlines()), 220, path)
        for path in (ROOT / ".claude" / "agents").glob("*.md"):
            self.assertLessEqual(len(read(path).splitlines()), 120, path)

    def test_skill_contract(self) -> None:
        sections = ["Purpose", "Required Inputs", "Missing-Data Handling", "Workflow Steps",
                    "Deliverable Format", "Exit Criteria"]
        for name, refs in SKILL_REFS.items():
            with self.subTest(name):
                text = read(SKILLS / name / "SKILL.md")
                fields, body, _ = qa.parse_frontmatter(text)
                self.assertEqual(name, fields["name"])
                self.assertTrue(40 <= len(fields["description"]) <= 1024)
                self.assertNotIn(": ", fields["description"], "unquoted colon breaks YAML")
                self.assertRegex(text, r"(?m)^triggers:\n(?:  - .+\n){3,}")
                for section in sections:
                    self.assertIn(f"## {section}", body)
                for ref in refs:
                    self.assertIn(f"references/{ref}", body)

    def test_agent_contract(self) -> None:
        for name in AGENTS:
            fields, body, _ = qa.parse_frontmatter(read(ROOT / ".claude" / "agents" / f"{name}.md"))
            self.assertEqual(name, fields["name"])
            self.assertNotIn(": ", fields["description"])
            self.assertNotIn("Write", fields["tools"])
            self.assertNotIn("Edit", fields["tools"])
            self.assertIn("## Output", body)

    def test_orchestrator_names_every_specialist(self) -> None:
        text = read(SKILLS / "seo-lead" / "SKILL.md")
        for name in list(SKILL_REFS) + ["qa-gatekeeper", "safety-reviewer"]:
            self.assertIn(name, text)

    def test_banned_phrases(self) -> None:
        phrases = qa.load_banned()
        self.assertGreaterEqual(len(phrases), 25)
        self.assertEqual(len(phrases), len(set(phrases)))
        self.assertEqual(phrases, [p.lower() for p in phrases])

    def test_json_files_parse(self) -> None:
        for name in (n for n in MANIFEST if n.endswith(".json")):
            json.loads(read(ROOT / name))
        settings = json.loads(read(ROOT / ".claude" / "settings.example.json"))["permissions"]
        self.assertTrue(any("git push" in rule for rule in settings["deny"]))
        self.assertIn("Write", settings["ask"])

    def test_csv_files_are_rectangular_and_match_docs(self) -> None:
        for name in (n for n in MANIFEST if n.endswith(".csv")):
            with (ROOT / name).open(encoding="utf-8", newline="") as handle:
                self.assertEqual(1, len({len(row) for row in csv.reader(handle)}), name)
        schemas = read(SKILLS / "analytics-reporting" / "references" / "report-schemas.md")
        for path in TEMPLATE.glob("*.csv"):
            self.assertIn(read(path).strip(), schemas, path.name)
        header = read(TEMPLATE / "url-prune-approval.template.csv").strip()
        self.assertEqual(prune.OUTPUT_COLUMNS, header.split(","))
        self.assertIn(",".join(gsc.COLUMNS), schemas)

    def test_markdown_links_resolve(self) -> None:
        for name in ("README.md", "AGENTS.md", "CONTRIBUTING.md"):
            for target in re.findall(r"\]\((?!https?:|#)([^)]+)\)", read(ROOT / name)):
                self.assertTrue((ROOT / target).exists(), f"{name}: {target}")

    def test_gitignore_and_docs_basics(self) -> None:
        lines = read(ROOT / ".gitignore").splitlines()
        for rule in ("clients/", ".env", ".env.*", ".mcp.json", ".claude/settings.local.json",
                     ".privacy-blocklist.local.txt", "exports/", "__pycache__/", "*.pyc", ".DS_Store",
                     "Thumbs.db", "*.local.md", "*.png", "*.jpg", "*.jpeg", "*.webp", "*.pdf", "*.xlsx"):
            self.assertIn(rule, lines)
        self.assertIn("```mermaid", read(ROOT / "README.md"))
        self.assertIn("seo-lead-os contributors", read(ROOT / "LICENSE"))

    def test_scripts_import_standard_library_only(self) -> None:
        for path in (ROOT / "scripts").glob("*.py"):
            for module in re.findall(r"(?m)^(?:from|import) ([a-z_]+)", read(path)):
                self.assertIn(module, sys.stdlib_module_names, f"{path.name}: {module}")

    def test_referenced_repository_paths_exist(self) -> None:
        pattern = re.compile(r"(?<![\w/<>-])((?:scripts|docs|templates|examples|tests|references|\.claude)/[\w./-]+\.\w+)")
        for name in sorted(n for n in MANIFEST if n.endswith(".md")):
            for target in pattern.findall(read(ROOT / name).replace("\\", "/")):
                if target == ".claude/settings.local.json":
                    continue  # Created by the user and gitignored.
                base = (ROOT / name).parent if target.startswith("references/") else ROOT
                self.assertTrue((base / target).is_file(), f"{name}: {target}")
        routes = read(SKILLS / "seo-lead" / "references" / "routing-matrix.md")
        self.assertEqual(set(SKILL_REFS) - {"seo-lead"},
                         {n for n in SKILL_REFS if f"`{n}`" in routes} - {"seo-lead"})

    def test_clones_keep_lf(self) -> None:
        # Without this, a default Git for Windows clone turns every script into CRLF.
        self.assertIn("* text=auto eol=lf", read(ROOT / ".gitattributes").splitlines())

    def test_powershell_scripts_parse_and_avoid_version_7_syntax(self) -> None:
        for path in (ROOT / "scripts").glob("*.ps1"):
            code = re.sub(r"(?s)<#.*?#>|@'.*?\n'@|'[^'\n]*'|\"[^\"\n]*\"|#[^\n]*", "", read(path))
            self.assertIsNone(re.search(r"&&|\|\||\?\?|\?\.|\s\?\s", code), path.name)
        shell = find_powershell()
        if not shell:
            self.skipTest("PowerShell is not installed")
        command = ("$bad = 0; foreach ($f in Get-ChildItem scripts -Filter *.ps1) { $t = $null; $e = $null; "
                   "[void][System.Management.Automation.Language.Parser]::ParseFile($f.FullName, [ref]$t, [ref]$e); "
                   "$bad += $e.Count }; exit $bad")
        self.assertEqual(0, subprocess.run([shell, "-NoProfile", "-Command", command], cwd=ROOT, timeout=60).returncode)

    def test_shell_scripts_use_lf(self) -> None:
        for path in (ROOT / "scripts").glob("*.sh"):
            self.assertNotIn(b"\r", path.read_bytes(), path.name)

    def test_repository_passes_its_own_secret_scan(self) -> None:
        self.assertEqual([], scan.scan_tree(ROOT, []))


class QaValidatorTests(TempCase):
    def setUp(self) -> None:
        super().setUp()
        self.page = read(SAMPLE / "service-page-draft.sample.md")
        self.map = qa.load_map(SAMPLE / "content-map.sample.csv")
        self.entity = qa.load_entity(SAMPLE / "entity-profile.json")

    def codes(self, text: str, level: str = "ERROR", **kwargs) -> set[str]:
        options = {"content_map": self.map, "entity": self.entity} | kwargs
        findings = qa.check_document(self.write("draft.md", text), **options)
        return {f.code for f in findings if f.level == level}

    def swap(self, old: str, new: str) -> str:
        self.assertIn(old, self.page)
        return self.page.replace(old, new)

    def test_sample_page_passes_with_only_tagged_gaps(self) -> None:
        self.assertEqual(set(), self.codes(self.page))
        self.assertEqual({"MISSING_DATA"}, self.codes(self.page, "WARN"))
        self.assertEqual({"MISSING_DATA"}, self.codes(self.page, final=True))

    def test_command_line(self) -> None:
        page, cmap = SAMPLE / "service-page-draft.sample.md", SAMPLE / "content-map.sample.csv"
        args = [page, "--content-map", cmap, "--entity", SAMPLE / "entity-profile.json"]
        code, out, _ = run_main(qa, *args)
        self.assertEqual(0, code, out)
        self.assertIn("PASS_WITH_WARNINGS", out)
        self.assertEqual(1, run_main(qa, *args, "--final")[0])
        code, out, _ = run_main(qa, *args, "--json")
        self.assertEqual("PASS_WITH_WARNINGS", json.loads(out)["verdict"])
        self.assertEqual(2, run_main(qa, self.tmp / "absent.md")[0])
        self.assertEqual(2, run_main(qa)[0])

    def test_sample_report_passes(self) -> None:
        findings = qa.check_document(SAMPLE / "weekly-report.sample.md")
        self.assertEqual({"MISSING_DATA"}, {f.code for f in findings})

    def test_metadata_boundaries(self) -> None:
        for key, low, high, code in (("seo_title", 52, 56, "TITLE_LENGTH"),
                                     ("meta_description", 145, 155, "META_LENGTH")):
            for size in (low - 1, low, high, high + 1):
                text = re.sub(rf"(?m)^{key}: .*$", f"{key}: " + "x" * size, self.page)
                self.assertEqual(not low <= size <= high, code in self.codes(text), (key, size))

    def test_text_rules(self) -> None:
        self.assertIn("EM_DASH", self.codes(self.page + "\nA\u2014B"))
        self.assertIn("BANNED_PHRASE", self.codes(self.page + "\nIt\u2019s worth noting this."))
        self.assertIn("PLACEHOLDER", self.codes(self.page + "\nTO" + "DO"))
        self.assertIn("PLACEHOLDER", self.codes(self.page + "\n{{NAME}}"))

    def test_headings(self) -> None:
        self.assertIn("H1_COUNT", self.codes(self.page + "\n# Second\n"))
        self.assertIn("HEADING_SKIP", self.codes(self.page + "\n## A\n\n#### B\n"))

    def test_links_and_anchors(self) -> None:
        self.assertIn("GENERIC_ANCHOR", self.codes(self.page + "\n[Click here](/contact/)"))
        self.assertIn("LINK_NOT_IN_MAP", self.codes(self.page + "\n[septic help](/septic/)"))
        self.assertIn("ANCHOR_CANNIBALIZATION",
                      self.codes(self.page + "\n[drain cleaning in Austin](/blog/drain-cleaning-cost/)"))

    def test_conversion_rules(self) -> None:
        early = "[Call (512) 555-0142](tel:+15125550142) or [request a written quote](/contact/)."
        late = "[Call (512) 555-0142](tel:+15125550142) or [contact the office](/contact/)."
        self.assertIn("CTA_ABOVE_FOLD", self.codes(self.swap(early, "Call us.")))
        self.assertIn("CTA_SECONDARY", self.codes(self.swap(late, "Call us.")))

    def test_claims_need_confirmed_evidence(self) -> None:
        for claim in ("We are fully insured.", "Prices start at $89.", "Rated 4.9 stars.",
                      "Open 24/7.", "20 years of experience.", "Work is guaranteed.", "Same-day visits."):
            self.assertIn("UNVERIFIED_CLAIM", self.codes(self.page + "\n" + claim), claim)
        self.assertIn("UNVERIFIED_CLAIM", self.codes(self.page + "\nInsured.", "WARN", entity=None))
        entity = json.loads(json.dumps(self.entity))
        entity["verified_claims"].append(
            {"type": "price", "value": "89", "source": "Price list", "status": "confirmed"})
        self.assertEqual(set(), self.codes(self.page + "\nFrom $89.", entity=entity))
        self.assertIn("CLAIM_VALUE_MISMATCH", self.codes(self.page + "\nFrom $79.", entity=entity))

    def test_claim_in_metadata_is_checked(self) -> None:
        self.assertIn("UNVERIFIED_CLAIM", self.codes(self.swap("Call today.", "Insured.  ")))

    def test_phone_and_schema(self) -> None:
        self.assertIn("PHONE_MISMATCH", self.codes(self.page + "\n[Call us](tel:+15125550199)"))
        self.assertIn("PHONE_MISMATCH", self.codes(self.swap("+1-512-555-0142", "+1-512-555-0100")))
        self.assertIn("JSONLD_INVALID", self.codes(self.swap('"@graph": [', '"@graph": [,')))
        self.assertIn("FAQ_NOT_VISIBLE",
                      self.codes(self.swap('"name": "Can the price', '"name": "Why can the price')))
        self.assertIn("SCHEMA_UNVERIFIED_RATING",
                      self.codes(self.swap('"@type": "Plumber",', '"@type": "Plumber", "aggregateRating": {},')))

    def test_broken_setup_never_skips_the_page_checks(self) -> None:
        self.assertIn("FRONTMATTER_INVALID", self.codes(self.swap("fictional_sample: true\n---", "fictional_sample: true")))
        self.assertIn("TYPE_UNKNOWN", self.codes(self.swap("type: service", "type: services")))
        self.assertIn("TYPE_MISSING", self.codes(self.swap("type: service\n", "")))

    def test_bom_crlf_and_yaml_values(self) -> None:
        self.assertEqual(set(), self.codes("\ufeff" + self.page.replace("\n", "\r\n")))
        fields, _, _ = qa.parse_frontmatter(
            '---\na: plain # note\nb: "say \\"hi\\"" # note\nc: \'it\'\'s\'\nd: >-\n  one\n  two\ne: Fix #1\n---\n')
        self.assertEqual({"a": "plain", "b": 'say "hi"', "c": "it's", "d": "one two", "e": "Fix"}, fields)

    def test_lengths_count_characters(self) -> None:
        for title in ("\u00e9" * 52, "e\u0301" * 52, "\u09a1" * 52):
            text = re.sub(r"(?m)^seo_title: .*$", "seo_title: " + title, self.page)
            self.assertNotIn("TITLE_LENGTH", self.codes(text))

    def test_banned_phrase_boundaries(self) -> None:
        self.assertIn("BANNED_PHRASE", self.codes(self.page + "\nWhen it\ncomes to drains"))
        for clean in ("We delve intoxicated.", "regame changers", "Water can reach the next level of the house."):
            self.assertNotIn("BANNED_PHRASE", self.codes(self.page + "\n" + clean), clean)

    def test_schema_structure(self) -> None:
        self.assertIn("JSONLD_TYPE_MISSING", self.codes(self.swap('      "@type": "Service",\n', "")))
        self.assertIn("JSONLD_CONTEXT_MISSING", self.codes(self.swap('  "@context": "https://schema.org",\n', "")))
        self.assertIn("JSONLD_REFERENCE",
                      self.codes(self.swap('"provider": { "@id": "https://apexvalleyplumbing.example/#business" }',
                                           '"provider": { "@id": "https://apexvalleyplumbing.example/#other" }'), "WARN"))
        self.assertIn("FAQ_NOT_VISIBLE", self.codes(self.swap('"text": "It can. Grease', '"text": "No. Grease')))
        listed = self.page.replace('"@type": "Question"', '"@type": ["Question"]')
        self.assertEqual(set(), self.codes(listed))
        self.assertIn("FAQ_NOT_VISIBLE", self.codes(listed.replace('"name": "Can the', '"name": "Why can the')))
        self.assertIn("UNVERIFIED_CLAIM",
                      self.codes(self.swap('"@type": "Service",', '"@type": "Service", "description": "Insured",')))

    def test_every_schema_block_is_read(self) -> None:
        wrong = self.swap("+1-512-555-0142", "+1-512-555-0100")
        for fence in ("```json\n", "```JSON\n", "```jsonld\n", "```application/ld+json\n"):
            self.assertIn("PHONE_MISMATCH", self.codes(wrong.replace("```json\n", fence)), fence)
        good = '\n```json\n{"@context": "https://schema.org", "@type": "Thing"}\n```\n'
        self.assertEqual(set(), self.codes(self.page + good))
        self.assertIn("JSONLD_INVALID", self.codes(self.page + good + "\n```json\n{bad\n```\n"))
        self.assertIn("JSONLD_INVALID", self.codes(self.page + '\n<script type="application/ld+json">{bad</script>'))
        self.assertIn("JSONLD_INVALID", self.codes(self.page + "\n```json\n{never closed\n"))

    def test_odd_links_and_profiles(self) -> None:
        self.assertEqual(set(), self.codes(self.page + "\n[odd link](http://[bad)"))
        self.assertIn("LINK_NOT_IN_MAP",
                      self.codes(self.page + "\n[septic help](https://www.apexvalleyplumbing.example/septic/)"))
        self.assertIn("UNVERIFIED_CLAIM", self.codes(self.page, entity={"nap": None, "verified_claims": None}))
        for claim in ("In business since 1998.", "Established in 1998.", "Arrives within 1 hour.", "Five-star work."):
            self.assertIn("UNVERIFIED_CLAIM", self.codes(self.page + "\n" + claim), claim)

    def test_map_agreement(self) -> None:
        self.assertIn("KEYWORD_MAP_MISMATCH",
                      self.codes(self.swap("primary_keyword: drain cleaning austin", "primary_keyword: pipe repair")))
        self.assertIn("URL_NOT_IN_MAP", self.codes(self.swap("url: /services/drain-cleaning/", "url: /new/")))

    def test_blog_rules(self) -> None:
        text = ("---\ntype: blog\nprimary_keyword: drain odor\n---\n# Drain Odor\n\n"
                + "word " * 70 + "\n\n## Next\n")
        self.assertIn("AUTHOR_MISSING", self.codes(text))
        self.assertIn("DIRECT_ANSWER", self.codes(text, "WARN"))

    def test_content_map(self) -> None:
        self.assertEqual([], qa.check_map(self.map, "map"))
        base = {"url": "/a/", "page_type": "service", "primary_keyword": "drain cleaning in Austin",
                "intent": "transactional", "volume": "[MISSING_DATA]", "difficulty": "12"}

        def codes(**change) -> set[str]:
            return {f.code for f in qa.check_map([base, base | {"url": "/b/", "primary_keyword": "x"} | change], "m")}

        self.assertEqual(set(), codes())
        self.assertIn("CANNIBALIZATION", codes(primary_keyword="austin drain cleaning"))
        self.assertIn("CANNIBALIZATION", codes(primary_keyword="austin drain cleaning near me"))
        self.assertIn("CANNIBALIZATION", codes(secondary_keywords="drain cleaning austin"))
        self.assertEqual({"NEAR_DUPLICATE_KEYWORD"}, codes(primary_keyword="drain cleaning austin tx"))
        self.assertEqual(set(), codes(primary_keyword="drain repair austin"))
        self.assertNotEqual(qa.normalize_keyword("\u09a1\u09cd\u09b0\u09c7\u09a8"), qa.normalize_keyword("\u09aa\u09be\u09a8\u09bf"))
        self.assertEqual(qa.normalize_keyword("caf\u00e9 plumbing companies"), qa.normalize_keyword("cafe plumbing company"))
        self.assertIn("MAP_URL_DUPLICATE", codes(url="/a"))
        self.assertIn("MAP_URL_DUPLICATE", codes(url="/A/"))
        self.assertIn("MAP_INTENT_CONFLICT", codes(page_type="blog"))
        self.assertIn("MAP_METRIC_BLANK", codes(volume=""))
        self.assertIn("MAP_METRIC_INVALID", codes(volume="high"))
        self.assertIn("MAP_PAGE_TYPE", codes(page_type="landing"))


class PruneTests(TempCase):
    def matrix(self, crawl: Path, gsc_path: Path | None) -> dict[str, dict[str, str]]:
        rows = prune.build_matrix(crawl, gsc_path, as_of=date(2026, 4, 1))
        return {r["url"].removeprefix(BASE): r for r in rows}

    def test_sample_decisions(self) -> None:
        rows = self.matrix(SAMPLE / "crawl-export.sample.csv", SAMPLE / "gsc-period-b.sample.csv")
        expected = {
            "/blog/old-coupon-2019/": "410_DELETE_REVIEW",
            "/blog/drain-smell-tips/": "301_CONSOLIDATE_REVIEW",
            "/promo-2020/": "301_CONSOLIDATE_REVIEW",
            "/blog/pipe-noise/": "REFRESH",
            "/blog/garbage-disposal-jam/": "REFRESH",
        }
        self.assertEqual(15, len(rows))
        for url, row in rows.items():
            self.assertEqual(expected.get(url, "KEEP"), row["action"], url)
            self.assertEqual("PENDING" if row["action"].endswith("_REVIEW") else "NOT_REQUIRED",
                             row["approval_status"])
        self.assertEqual(BASE + "/blog/why-drains-smell/", rows["/blog/drain-smell-tips/"]["suggested_target"])
        self.assertIn("MISSING_DATA", rows["/promo-2020/"]["suggested_target"])

    def test_missing_evidence_never_deletes(self) -> None:
        rows = self.matrix(SAMPLE / "crawl-export.sample.csv", None)
        self.assertNotIn("410_DELETE_REVIEW", {r["action"] for r in rows.values()})
        for blank in ("referring_domains", "last_modified"):
            values = {"referring_domains": "0", "last_modified": "2019-01-01"} | {blank: ""}
            crawl = self.write("c.csv", "url,status_code,page_type,referring_domains,last_modified\n"
                               f"{BASE}/x/,200,blog,{values['referring_domains']},{values['last_modified']}\n")
            row = self.matrix(crawl, SAMPLE / "gsc-period-b.sample.csv")["/x/"]
            self.assertEqual("REFRESH", row["action"], blank)

    HEAD = "url,status_code,indexable,page_type,primary_topic,referring_domains,last_modified\n"

    def decide(self, *rows: str, gsc_text: str = f"page,clicks,impressions\n{BASE}/z/,1,2\n") -> dict:
        crawl = self.write("c.csv", self.HEAD + "".join(f"{BASE}{r}\n" for r in rows))
        return self.matrix(crawl, self.write("g.csv", gsc_text))

    def test_unusable_gsc_export_never_deletes(self) -> None:
        for text in ("", "page,clicks,impressions\n", "page,clicks,impressions\nhttps://other.example/,5,50\n"):
            with self.assertRaises(prune.InputError):
                self.decide("/x/,200,true,blog,,0,2019-01-01", gsc_text=text)

    def test_pages_that_must_not_be_removed(self) -> None:
        rows = self.decide("/,200,true,,,0,2019-01-01", "/services/x/,200,true,,,0,2019-01-01",
                           "/thank-you/,200,false,blog,,0,2019-01-01")
        self.assertEqual(["KEEP", "REFRESH", "KEEP"], [r["action"] for r in rows.values()])
        rows = self.decide("/Blog/Hit/,200,true,blog,,0,2019-01-01",
                           gsc_text=f"page,clicks,impressions\n{BASE.replace('//', '//www.')}/blog/hit,900,9000\n")
        self.assertEqual("900", rows["/Blog/Hit/"]["clicks"])

    def test_redirect_target_is_never_removed(self) -> None:
        rows = self.decide("/a/,200,true,blog,t,0,2019-01-01", "/z/,200,true,blog,t,0,2019-01-01")
        self.assertEqual(("301_CONSOLIDATE_REVIEW", BASE + "/z/"), (rows["/a/"]["action"], rows["/a/"]["suggested_target"]))
        self.assertEqual("REFRESH", rows["/z/"]["action"])

    def test_crawler_headers_bom_crlf_and_quotes(self) -> None:
        crawl = self.write("sf.csv", "\ufeffAddress,Status Code,Status,Indexability,Title 1\r\n"
                           f'{BASE}/a/,200,OK,Non-Indexable,"Drains, ""fast"" help"\r\n,,,,\r\n')
        top = self.write("g.csv", f"\ufeffTop pages,Clicks,Impressions,CTR,Position\r\n{BASE}/a,\"1,200\",9000,13%,3\r\n")
        row = self.matrix(crawl, top)["/a/"]
        self.assertEqual(("KEEP", "1200"), (row["action"], row["clicks"]))
        listing = self.write("s.csv", f"url,lastmod,sitemap,status_code,redirect_target\n{BASE}/b/,2019-01-01,s,200,\n")
        self.assertEqual("REFRESH", self.matrix(listing, top)["/b/"]["action"])

    def test_redirect_map_check(self) -> None:
        crawl = SAMPLE / "crawl-export.sample.csv"

        def check(*rows: str) -> tuple[int, str]:
            path = self.write("map.csv", read(TEMPLATE / "redirect-map.template.csv") + "".join(
                f"{r},,,PENDING,,,,,\n" for r in rows))
            return run_main(prune, "--check-redirects", path, "--crawl", crawl)[:2]

        good = f"{BASE}/blog/drain-smell-tips/,{BASE}/blog/why-drains-smell/,same topic"
        self.assertEqual(0, check(good)[0], check(good)[1])
        self.assertEqual(0, check("/blog/drain-smell-tips/,/blog/why-drains-smell/,paths only")[0])
        self.assertEqual(0, check("http://apexvalleyplumbing.example/about/," + BASE + "/about/,https")[0])
        for rows, code in ((["/a/,/a/,x"], "SELF_REDIRECT"), (["/a/,/b/,x", "/b/,/a,x"], "LOOP"),
                           (["/a/,/b/,x", "/b/,/c/,x"], "CHAIN"), (["/a/,/b/,x", "/a,/c/,x"], "CONFLICT"),
                           (["/a/,/promo-2020/,x"], "BAD_TARGET"),
                           (["/a/,/thank-you/,x"], "BAD_TARGET"), (["/a/,,x"], "INCOMPLETE")):
            rows = [r if code == "INCOMPLETE" else ",".join(
                [BASE + p for p in r.split(",")[:2]] + ["x"]) for r in rows]
            status, out = check(*rows)
            self.assertEqual(1, status, code)
            self.assertIn(code, out)

    def test_header_only_sheet_from_init_can_be_filled(self) -> None:
        out = self.write("sheet.csv", read(TEMPLATE / "url-prune-approval.template.csv"))
        args = ["--crawl", SAMPLE / "crawl-export.sample.csv", "--out", out]
        self.assertEqual(0, run_main(prune, *args)[0])
        self.assertEqual(2, run_main(prune, *args)[0], "a sheet with rows must be protected")

    def test_formula_injection_and_bad_input(self) -> None:
        crawl = self.write("c.csv", "url,status_code\n=HYPERLINK(1),200\n")
        self.assertTrue(prune.build_matrix(crawl, None)[0]["url"].startswith("'="))
        self.assertEqual(2, run_main(prune, "--crawl", self.write("bad.csv", "a,b\n1,2\n"))[0])

    def test_existing_approvals_are_protected(self) -> None:
        out = self.write("sheet.csv", "keep me")
        args = ["--crawl", SAMPLE / "crawl-export.sample.csv", "--out", out]
        self.assertEqual(2, run_main(prune, *args)[0])
        self.assertEqual("keep me", read(out))
        self.assertEqual(0, run_main(prune, *args, "--force")[0])
        self.assertTrue(read(out).startswith("url,action"))


class GscTests(TempCase):
    A, B = SAMPLE / "gsc-period-a.sample.csv", SAMPLE / "gsc-period-b.sample.csv"

    def test_sample_totals_match_report(self) -> None:
        code, out, _ = run_main(gsc, "--before", self.A, "--after", self.B, "--json")
        self.assertEqual(0, code)
        data = json.loads(out)
        self.assertEqual({"clicks": 272.0, "impressions": 13659.0, "ctr_pct": 1.99, "position": 10.6},
                         data["totals"]["before"])
        self.assertEqual({"clicks": 262.0, "impressions": 15087.0, "ctr_pct": 1.74, "position": 11.4},
                         data["totals"]["after"])
        rows = {r["key"].removeprefix(BASE): r for r in data["rows"]}
        drain = rows["/services/drain-cleaning/"]
        self.assertEqual(("DROP_CRITICAL", 83.0, 40.0, 7.6, 10.8), (drain["status"], drain["clicks_before"],
                         drain["clicks_after"], drain["position_before"], drain["position_after"]))
        self.assertEqual("position worsened", drain["likely_pattern"])
        self.assertEqual({"DROP_CRITICAL", "DROP_MODERATE", "STABLE", "GAIN", "NEW", "LOST"},
                         {r["status"] for r in data["rows"]})
        report = read(SAMPLE / "weekly-report.sample.md")
        for url in ("/services/drain-cleaning/", "/services/water-heater-repair/",
                    "/blog/drain-cleaning-cost/", "/blog/why-drains-smell/"):
            r = rows[url]
            self.assertIn(f"| `{url}` | {r['status']} | {r['clicks_before']:.0f} | {r['clicks_after']:.0f} | "
                          f"{r['position_before']} | {r['position_after']} |", report)

    def test_overlaps(self) -> None:
        out = self.tmp / "o.csv"
        code, _, _ = run_main(gsc, "--before", self.A, "--after", self.B, "--by", "query",
                              "--overlaps", out, "--out", self.tmp / "q.csv")
        self.assertEqual(0, code)
        with out.open(encoding="utf-8", newline="") as handle:
            self.assertEqual(["drain cleaning austin"] * 2, [r["query"] for r in csv.DictReader(handle)])

    def test_period_scaling_and_ui_headers(self) -> None:
        a = self.write("a.csv", "Top pages,Clicks,Impressions,CTR,Position\n/x,\"1,000\",\"20,000\",5%,3\n")
        code, out, _ = run_main(gsc, "--before", a, "--after", a, "--days-before", 28, "--days-after", 7, "--json")
        self.assertEqual(0, code)
        self.assertEqual(250.0, json.loads(out)["rows"][0]["clicks_before"])

    def test_negative_numbers_stay_numeric(self) -> None:
        _, out, _ = run_main(gsc, "--before", self.A, "--after", self.B)
        self.assertIn(",-16.0,", out)

    def test_real_export_quirks(self) -> None:
        head = "\ufeffAddress,Clicks,Impressions,Position\r\n"
        a = self.write("a.csv", head + f"{BASE}/A/,10,100,3\r\n,,,\r\n")
        b = self.write("b.csv", head + f"{BASE}/a,6,100,3\r\n{BASE}/a/?x=1,1,10,3\r\n")
        code, out, _ = run_main(gsc, "--before", a, "--after", b, "--json")
        self.assertEqual(0, code)
        self.assertEqual({f"{BASE}/a": "DROP_MODERATE", f"{BASE}/a/?x=1": "NEW"},
                         {r["key"]: r["status"] for r in json.loads(out)["rows"]})

    def test_unsafe_values_and_paths(self) -> None:
        for value in ("nan", "inf", "-5", "x"):
            bad = self.write("bad.csv", f"Page,Clicks,Impressions,Position\n/x,{value},1,1\n")
            self.assertEqual(2, run_main(gsc, "--before", bad, "--after", self.B)[0], value)
        for text in ("", "Page,Clicks,Impressions,Position\n"):
            self.assertEqual(2, run_main(gsc, "--before", self.write("e.csv", text), "--after", self.B)[0])
        raw = self.write("raw.csv", "Page,Clicks,Impressions,Position\n/x,1,1,1\n")
        self.assertEqual(2, run_main(gsc, "--before", raw, "--after", raw, "--out", raw)[0])
        self.assertTrue(read(raw).startswith("Page,Clicks"))

    def test_bad_input(self) -> None:
        bad = self.write("bad.csv", "Page,Clicks\n/x,1\n")
        self.assertEqual(2, run_main(gsc, "--before", bad, "--after", self.B)[0])
        self.assertEqual(2, run_main(gsc, "--before", self.A, "--after", self.B, "--days-before", 7)[0])


class SitemapTests(TempCase):
    def test_sample(self) -> None:
        rows, warnings = sitemap.collect(str(SAMPLE / "sitemap.sample.xml"))
        self.assertEqual((11, []), (len(rows), warnings))
        with (SAMPLE / "crawl-export.sample.csv").open(encoding="utf-8", newline="") as handle:
            crawl = {r["url"]: r for r in csv.DictReader(handle)}
        listed = {r["url"] for r in rows}
        live = {u for u, r in crawl.items() if r["status_code"] == "200" and r["indexable"] == "true"}
        self.assertEqual({f"{BASE}/blog/garbage-disposal-jam/"}, live - listed, "the only orphan is documented")
        self.assertEqual(set(), listed - live)

    def test_unsafe_xml_is_rejected(self) -> None:
        bomb = b'<!DOCTYPE x [<!ENTITY a "b">]><urlset><url><loc>&a;</loc></url></urlset>'
        for data in (bomb, bomb.decode().encode("utf-16"), b"<html></html>", b"not xml"):
            with self.assertRaises(sitemap.SitemapError):
                sitemap.parse(data)

    def test_gzip_and_its_size_cap(self) -> None:
        data = (SAMPLE / "sitemap.sample.xml").read_bytes()
        self.assertEqual(11, len(sitemap.parse(gzip.compress(data))[1]))
        original = sitemap.MAX_BYTES
        self.addCleanup(setattr, sitemap, "MAX_BYTES", original)
        sitemap.MAX_BYTES = 100
        with self.assertRaises(sitemap.SitemapError):
            sitemap.parse(gzip.compress(data))

    def test_unsafe_urls_are_blocked(self) -> None:
        for url in ("http://127.0.0.1/s.xml", "http://[::1]/s.xml", "http://169.254.169.254/",
                    "http://10.0.0.1/", "http://172.16.0.1/", "http://192.168.0.1/", "http://0.0.0.0/",
                    "http://100.64.0.1/", "http://224.0.0.1/", "http://[fe80::1]/", "http://[fc00::1]/",
                    "http://[::ffff:127.0.0.1]/", "http://[64:ff9b::7f00:1]/", "http://[bad/",
                    "file:///etc/hosts", "ftp://192.0.2.1/", "http://a:b@192.0.2.1/"):
            with self.assertRaises(sitemap.SitemapError, msg=url):
                sitemap.check_url(url)

    def test_local_server_crawl(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                host = f"http://127.0.0.1:{self.server.server_port}"
                pages = {
                    "/index.xml": f"<sitemapindex><sitemap><loc>{host}/a.xml</loc></sitemap>"
                                  f"<sitemap><loc>{host}/gone.xml</loc></sitemap>"
                                  "<sitemap><loc>https://other.example/b.xml</loc></sitemap></sitemapindex>",
                    "/a.xml": f"<urlset><url><loc>{host}/ok</loc></url><url><loc>{host}/old</loc></url></urlset>",
                    "/ok": "fine",
                    "/loop.xml": "",
                }
                body = pages.get(self.path, "").encode()
                moved = {"/old": "/ok", "/loop.xml": "/loop.xml", "/file.xml": "file:///etc/hosts"}.get(self.path)
                self.send_response(301 if moved else 200 if body else 404)
                if moved:
                    self.send_header("Location", moved)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                if self.command == "GET":
                    self.wfile.write(body)

            do_HEAD = do_GET

            def log_message(self, *_args) -> None:
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        host = f"http://127.0.0.1:{server.server_port}"
        self.assertEqual(2, run_main(sitemap, f"{host}/index.xml")[0])
        for path in ("loop.xml", "file.xml"):
            self.assertEqual(2, run_main(sitemap, f"{host}/{path}", "--allow-private-hosts")[0], path)
        rows, warnings = sitemap.collect(f"{host}/a.xml", allow_private=True, max_urls=1)
        self.assertEqual((1, 1), (len(rows), len(warnings)))
        code, out, err = run_main(sitemap, f"{host}/index.xml", "--allow-private-hosts",
                                  "--check-status", "--delay", 0)
        self.assertEqual(1, code, err)
        rows = list(csv.DictReader(io.StringIO(out)))
        self.assertEqual([("200", ""), ("301", f"{host}/ok")],
                         [(r["status_code"], r["redirect_target"]) for r in rows])
        self.assertIn("another host skipped", err)


class SecretScanTests(TempCase):
    def test_patterns(self) -> None:
        samples = {
            "private key": "-----BEGIN " + "RSA PRIVATE KEY-----",
            "AWS access key": "AKIA" + "ABCDEFGHIJKLMNOP",
            "Google API key": "AIza" + "a" * 35,
            "GitHub token": "ghp_" + "a" * 36,
            "sk- style API key": "sk-" + "a" * 30,
            "hard-coded credential": 'client_secret = "' + "a1b2c3d4e5f6g7" + '"',
            "local user path": "C:\\Users\\" + "somebody\\x",
            "real email address": "person" + "@" + "realmail.com",
            "Stripe key": "sk_" + "live_" + "a" * 24,
            "unknown external domain": "https://" + "realclient.com/page",
            "em-dash character": "one \u2014 two",
        }
        for kind, text in samples.items():
            found = scan.scan_text("f.txt", text, [])
            self.assertIn(kind, {f.kind for f in found}, kind)
            self.assertTrue(all(text not in f.sample for f in found))
        env = "API_" + "KEY=a1b2c3d4e5f6g7"
        self.assertIn("hard-coded credential", {f.kind for f in scan.scan_text("f", env, [])})
        self.assertIn("local user path", {f.kind for f in scan.scan_text("f", "/ho" + "me/somebody/x", [])})

    def test_safe_values(self) -> None:
        text = 'info@apexvalleyplumbing.example\n"token": "YOUR_TOKEN_GOES_HERE"\n/services/home/repair\n'
        text += "https://schema.org https://www.sitemaps.org/x https://api.github.com/x https://a.example/"
        self.assertEqual([], scan.scan_text("f.txt", text, []))

    def test_blocklist(self) -> None:
        self.write(scan.BLOCKLIST_NAME, "# note\nHidden Client\n")
        self.write("notes.md", "Call HIDDEN CLIENT now")
        self.write("clients/x/private.md", "Hidden Client")
        found = scan.scan_tree(self.tmp, scan.load_blocklist(self.tmp))
        self.assertEqual([("notes.md", "privacy blocklist term")], [(f.path, f.kind) for f in found])
        code, out, _ = run_main(scan, "--root", self.tmp)
        self.assertEqual(1, code)
        self.assertNotIn("HIDDEN", out)

    def test_forbidden_paths(self) -> None:
        for path in ("clients/a/CLAUDE.md", ".env", ".env.local", ".mcp.json", "a/shot.png", "notes.local.md",
                     "docs/exports/x.csv", scan.BLOCKLIST_NAME):
            self.assertIsNotNone(scan.forbidden_path(path), path)
        for path in (".env.example", ".mcp.example.json", "docs/a.md"):
            self.assertIsNone(scan.forbidden_path(path), path)

    def test_bom_crlf_and_binary_files(self) -> None:
        data = b"\xef\xbb\xbffirst\r\n" + ("person" + "@" + "realmail.com").encode() + b"\r\n"
        self.assertEqual([("real email address", 2)], [(f.kind, f.line) for f in scan.scan_bytes("f", data, [])])
        for data in (bytes(range(256)), b"\x89PNG\r\n\x1a\n\x00\xff", b""):
            self.assertLessEqual(len(scan.scan_bytes("f", data, [])), 1)

    def test_utf16_is_scanned(self) -> None:
        data = ("person" + "@" + "realmail.com").encode("utf-16")
        self.assertEqual("real email address", scan.scan_bytes("f", data, [])[0].kind)


class SetupScriptTests(TempCase):
    def setUp(self) -> None:
        super().setUp()
        self.repo = self.tmp / "repo"
        shutil.copytree(ROOT / "scripts", self.repo / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(ROOT / "templates", self.repo / "templates")

    def run_in_repo(self, *args: str, **kwargs) -> subprocess.CompletedProcess:
        return subprocess.run(args, cwd=self.repo, capture_output=True, text=True, timeout=120,
                              encoding="utf-8", errors="replace", **kwargs)

    def check_init(self, run) -> None:
        for slug, domain in (("Bad Slug", ""), ("../up", ""), ("con", ""), ("ok", "https://x.example/")):
            self.assertEqual(2, run(slug, domain).returncode, slug)
        self.assertFalse((self.repo / "clients").exists())
        result = run("apex-plumbing", "apexvalleyplumbing.example")
        self.assertEqual(0, result.returncode, result.stderr)
        client = self.repo / "clients" / "apex-plumbing"
        self.assertFalse((client / "CLAUDE.md").exists(), "init must never create a locked profile")
        profile = json.loads(read(client / "entity-profile.draft.json"))
        self.assertEqual(BASE, profile["website"])
        for path in (p for p in client.rglob("*") if p.is_file()):
            self.assertNotIn("{{", read(path), path.name)
            self.assertFalse(path.read_bytes().startswith(b"\xef\xbb\xbf"))
        self.assertTrue(all((client / d).is_dir() for d in ("evidence", "drafts", "approvals", "reports")))
        (client / "content-map.csv").write_text("mine", encoding="utf-8")
        self.assertEqual(2, run("apex-plumbing", "").returncode)
        self.assertEqual("mine", read(client / "content-map.csv"))

    def test_init_powershell(self) -> None:
        shell = find_powershell()
        if not shell:
            self.skipTest("PowerShell is not installed")

        def run(slug: str, domain: str):
            args = [shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "scripts/init_client.ps1",
                    "-Slug", slug]
            return self.run_in_repo(*args, *(["-Domain", domain] if domain else []))

        self.check_init(run)

    def test_init_bash(self) -> None:
        shell = find_bash()
        if not shell:
            self.skipTest("bash is not installed")
        self.check_init(lambda slug, domain: self.run_in_repo(
            shell, "scripts/init_client.sh", slug, *([domain] if domain else [])))

    def check_hooks(self, *command: str) -> None:
        if not shutil.which("git"):
            self.skipTest("git is not installed")
        empty = self.write("gitconfig", "")
        env = os.environ | {"GIT_CONFIG_GLOBAL": str(empty), "GIT_CONFIG_NOSYSTEM": "1",
                            "PATH": str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]}

        def run(*args: str) -> subprocess.CompletedProcess:
            return self.run_in_repo(*args, env=env)

        self.assertEqual(2, run(*command).returncode, "must refuse outside a git repository")
        run("git", "init")
        run("git", "config", "user.name", "Sample")
        run("git", "config", "user.email", "sample@apexvalleyplumbing.example")
        run("git", "config", "core.hooksPath", str(self.tmp / "shared"))
        self.assertEqual(2, run(*command).returncode, "must refuse shared hooks")
        self.assertFalse((self.tmp / "shared").exists())
        run("git", "config", "--unset", "core.hooksPath")
        hook = self.repo / ".git" / "hooks" / "pre-commit"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8", newline="\n")
        result = run(*command)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertTrue(hook.with_name("pre-commit.backup").exists())
        self.assertNotIn(b"\r", hook.read_bytes())
        self.assertEqual(0, run(*command).returncode, "must be safe to run twice")

        note = self.repo / "note.md"
        note.write_text("person" + "@" + "realmail.com", encoding="utf-8")
        run("git", "add", "note.md")
        # The staged version must be scanned, even after the file on disk is cleaned.
        note.write_text("clean", encoding="utf-8")
        blocked = run("git", "commit", "-m", "test")
        self.assertNotEqual(0, blocked.returncode)
        self.assertIn("real email address", blocked.stdout + blocked.stderr)
        run("git", "add", "note.md")
        allowed = run("git", "commit", "-m", "test")
        self.assertEqual(0, allowed.returncode, allowed.stdout + allowed.stderr)

        (self.repo / scan.BLOCKLIST_NAME).write_text("Hidden Client\n", encoding="utf-8")
        bad = {"key.txt": "AIza" + "a" * 35, "path.txt": "C:\\Users\\" + "bob\\notes.txt",
               "link.txt": "https://" + "realclient.com/", "dash.txt": "a \u2014 b", "name.txt": "hidden client",
               "shot.png": "not really an image"}
        for name, text in bad.items():
            (self.repo / name).write_text(text, encoding="utf-8")
        run("git", "add", "-f", *bad)
        blocked = run("git", "commit", "-m", "test")
        self.assertEqual(1, blocked.returncode)
        for name in bad:
            self.assertIn(f"[BLOCK] {name}", blocked.stdout + blocked.stderr)
        self.assertEqual("1", run("git", "rev-list", "--count", "HEAD").stdout.strip())

    def test_hooks_powershell(self) -> None:
        shell = find_powershell()
        if not shell:
            self.skipTest("PowerShell is not installed")
        self.check_hooks(shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "scripts/install_git_hooks.ps1")

    def test_hooks_bash(self) -> None:
        shell = find_bash()
        if not shell:
            self.skipTest("bash is not installed")
        self.check_hooks(shell, "scripts/install_git_hooks.sh")


if __name__ == "__main__":
    unittest.main(verbosity=2)
