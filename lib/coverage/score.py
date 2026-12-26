#!/usr/bin/env python3
"""Coverage change-set scoring + artifact writer for the project-card manager.

Problema: medir in-scope/ratchet no chat do agente gasta tokens em orquestração.
Este módulo monta o change-set, parseia Pest --coverage, aplica os gates do ledger
e grava latest.json / latest.md para o agente só implementar gaps.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

SMALL_EXECUTABLE_MAX = 80
ARTIFACT_VERSION = 1

FQCN_RE = re.compile(r"^namespace\s+([^;]+);", re.M)
CLASS_RE = re.compile(r"^(?:abstract\s+|final\s+)?(?:class|interface|enum|trait)\s+(\w+)", re.M)
ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
# Pest --coverage rows look like (after ANSI strip):
#   Exceptions/Services/.../Foo  54 / 93.3%
#   Mcp/Tools/Bar ....................... 51..59, 50..60 / 60.7%
#   Services/.../Baz ...................... 0.0%
# Also accept App\Fqcn and app/path.php (older / alternate printers).
PEST_FILE_LINE_RE = re.compile(
    r"^\s*(?P<path>"
    r"(?:App\\[\w\\]+)"
    r"|(?:app/[\w./-]+\.php)"
    r"|(?:[A-Za-z_][\w.-]*(?:/[A-Za-z_][\w.-]*)+)"
    r")\s+"
    r"(?:\.{2,}\s+)?"
    r"(?:(?P<ulist>(?:\d+(?:\.\.\d+)?)(?:\s*,\s*(?:\d+(?:\.\.\d+)?))*)\s*/\s*)?"
    r"(?P<pct>\d+(?:\.\d+)?)\s*%",
    re.M,
)
UNCOVERED_BLOCK_RE = re.compile(
    r"(?P<header>(?:App\\[\w\\]+|app/[\w./-]+\.php|[A-Za-z_][\w.-]*(?:/[A-Za-z_][\w.-]*)+))"
    r"\s*\n(?P<body>(?:^[ \t]+.+\n?)+)",
    re.M,
)
LEDGER_ROW_RE = re.compile(
    r"^\|\s*`(?P<file>app/[^`]+)`\s*\|\s*`(?P<measured>[^`]*)`\s*\|\s*"
    r"`(?P<inscope>[^`]*)`\s*\|\s*`(?P<uncovered>[^`]*)`\s*\|\s*"
    r"`(?P<raw>[^`]*)`\s*\|\s*`(?P<via>[^`]*)`\s*\|\s*(?P<notes>.*?)\s*\|$"
)


@dataclass
class FileResult:
    file: str
    fqcn: str
    status: str
    band: str
    in_scope_pct: float | None
    in_scope_uncovered: list[str]
    file_raw_pct: float | None
    prev_file_raw_pct: float | None
    ratchet_target_pct: float | None
    via_tests: list[str]
    sha: str
    agent_action: str | None
    notes: str
    executable_lines: int | None = None


@dataclass
class Artifact:
    version: int
    project: str
    code: str
    measured_at: str
    api_main: str
    tip: str
    status: str
    summary: dict[str, int]
    files: list[dict[str, Any]] = field(default_factory=list)
    logs: dict[str, str] = field(default_factory=dict)
    dirty: list[str] = field(default_factory=list)
    error: str | None = None


def dirty_paths(api_main: Path) -> list[str]:
    """Paths changed vs HEAD (staged or not) plus untracked, i.e. not in the tip commit."""
    names = set(git_lines(api_main, "diff", "--name-only", "HEAD"))
    names.update(git_lines(api_main, "ls-files", "--others", "--exclude-standard"))
    return sorted(names)


def run(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        text=True,
        capture_output=True,
        check=check,
    )


def git_lines(api_main: Path, *args: str) -> list[str]:
    cp = run(["git", "-C", str(api_main), *args], check=False)
    if cp.returncode != 0:
        return []
    return [ln for ln in cp.stdout.splitlines() if ln.strip()]


def resolve_fqcn(api_main: Path, rel: str) -> str:
    text = (api_main / rel).read_text(encoding="utf-8", errors="replace")
    ns_m = FQCN_RE.search(text)
    cl_m = CLASS_RE.search(text)
    if not ns_m or not cl_m:
        # Fallback PSR-4 guess
        return "App\\" + rel[len("app/") : -4].replace("/", "\\")
    return f"{ns_m.group(1).strip()}\\{cl_m.group(1)}"


def parse_pct(raw: str) -> float | None:
    raw = raw.strip().rstrip("%")
    if not raw or raw in {"—", "-", "n/a"}:
        return None
    try:
        return float(raw)
    except ValueError:
        return None


def format_pct(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value:.1f}%"


def expand_line_tokens(token: str) -> list[int]:
    token = token.strip().rstrip(",")
    if not token:
        return []
    if ".." in token:
        a, b = token.split("..", 1)
        start, end = int(a), int(b)
        if end < start:
            start, end = end, start
        return list(range(start, end + 1))
    return [int(token)]


def parse_uncovered_list(text: str) -> list[int]:
    lines: list[int] = []
    for part in re.split(r"[,\s]+", text.strip()):
        if not part:
            continue
        try:
            lines.extend(expand_line_tokens(part))
        except ValueError:
            continue
    return sorted(set(lines))


def compact_lines(nums: list[int]) -> list[str]:
    if not nums:
        return []
    nums = sorted(set(nums))
    out: list[str] = []
    start = prev = nums[0]
    for n in nums[1:]:
        if n == prev + 1:
            prev = n
            continue
        out.append(f"{start}..{prev}" if start != prev else str(start))
        start = prev = n
    out.append(f"{start}..{prev}" if start != prev else str(start))
    return out


def parse_hunk_added_lines(diff_text: str) -> set[int]:
    """Added/modified line numbers from unified diff -U0 (new-file side)."""
    added: set[int] = set()
    for ln in diff_text.splitlines():
        if ln.startswith("@@"):
            # @@ -a,b +c,d @@
            m = re.search(r"\+(\d+)(?:,(\d+))?", ln)
            if not m:
                continue
            start = int(m.group(1))
            count = int(m.group(2) or "1")
            if count == 0:
                continue
            for i in range(start, start + count):
                added.add(i)
    return added


def executable_php_lines(api_main: Path, rel_path: str, candidates: set[int]) -> set[int]:
    """Drop blank / comment-only lines (Scribe @response diffs ≠ PCOV executable).

    Pest expands uncovered ranges (e.g. 70..253) across docblocks; intersecting
    those ints with comment hunks falsely fails Coverage on documentation-only
    controller edits.
    """
    if not candidates:
        return set()
    fp = api_main / rel_path
    if not fp.is_file():
        return set(candidates)
    lines = fp.read_text(encoding="utf-8", errors="replace").splitlines()
    out: set[int] = set()
    in_block = False
    for n in candidates:
        if n < 1 or n > len(lines):
            continue
        raw = lines[n - 1]
        s = raw.strip()
        if not s:
            continue
        if in_block:
            if "*/" in s:
                in_block = False
            continue
        if s.startswith("/*"):
            if "*/" not in s:
                in_block = True
            continue
        if s.startswith("*") or s.startswith("//") or s.startswith("#"):
            continue
        out.add(n)
    return out


def git_merge_base_ref(api_main: Path) -> str | None:
    """First existing integration branch (Olie=develop; Locav/TV=preview).

    Prefer ``origin/<name>`` over the local branch. A stale local ``develop``
    (behind after fetch/rebase onto ``origin/develop``) made
    ``develop...HEAD`` include every file that landed on remote develop since
    the old tip — Coverage/Mutation/Gap then scored unrelated PRs as this card.
    """
    for name in ("develop", "preview", "main", "master"):
        for ref in (f"origin/{name}", name):
            cp = run(
                ["git", "-C", str(api_main), "rev-parse", "--verify", "--quiet", ref],
                check=False,
            )
            if cp.returncode == 0:
                return ref
    return None


def _card_code_uses_merge_fallback(code: str) -> bool:
    """Merge-grep fallback is for card codes (DOP-9999), not project names.

    `--code opbed` matches historical `Merge branch 'opbed-178-…'` subjects.
    On Opbed, HEAD is already `main` and the change-set is the dirty tree.
    """
    return bool(re.fullmatch(r"[A-Za-z]+-\d+", (code or "").strip()))


def _skip_merge_subject(subject: str) -> bool:
    s = subject.lower()
    return any(
        x in s
        for x in (
            "merge develop",
            "merge branch 'develop'",
            "merge preview",
            "merge branch 'preview'",
            "merge main",
            "merge branch 'main'",
        )
    )


def _merges_for_code(api_main: Path, code: str, base: str | None) -> list[str]:
    """Merge commits that mention CODE, for merged-tip change-set fallback.

    Problema: após o PR mergear em develop/preview, o checkout do card ainda fica
    na tip da feature (ancestral do merge). `git log --merges --grep=CODE` a
    partir de HEAD não vê o merge (ele é filho no branch de integração). Sem
    olhar também o tip de integração, Gap/Coverage/Mutation saem
    `skip_no_backend` com backend real no card.
    """
    tips: list[str] = ["HEAD"]
    if base:
        tips.append(base)
    seen: list[str] = []
    for tip in tips:
        for merge in git_lines(
            api_main, "log", tip, "--merges", "--grep", code, "--format=%H"
        ):
            if merge in seen:
                continue
            subject = run(
                ["git", "-C", str(api_main), "log", "-1", "--format=%s", merge],
                check=False,
            ).stdout.strip()
            if _skip_merge_subject(subject):
                continue
            seen.append(merge)
    return seen


def measure_all_enabled() -> bool:
    """Opt-in: treat every app/*.php + *Test.php as the change-set.

    Problema: tip = base → Coverage/Mutation `empty` em segundos; baseline pré-TDD
    precisa de um escape hatch. WORKVM_MEASURE_ALL=1 ou bin `--all` — temporário;
    não é o gate normal do card.
    """
    raw = (os.environ.get("WORKVM_MEASURE_ALL") or "").strip().lower()
    return raw in {"1", "true", "yes", "all"}


def change_set_paths_all(api_main: Path) -> tuple[list[str], dict[str, set[int]]]:
    """All tracked app PHP + Feature/Unit *Test.php; hunks = every line in file."""
    app_files: list[str] = []
    app_root = api_main / "app"
    if app_root.is_dir():
        for p in sorted(app_root.rglob("*.php")):
            if p.is_file():
                app_files.append(str(p.relative_to(api_main)))
    tests: list[str] = []
    tests_root = api_main / "tests"
    if tests_root.is_dir():
        for p in sorted(tests_root.rglob("*Test.php")):
            if p.is_file():
                tests.append(str(p.relative_to(api_main)))
    hunks: dict[str, set[int]] = {}
    for path in app_files:
        text = (api_main / path).read_text(encoding="utf-8", errors="replace")
        n = len(text.splitlines())
        hunks[path] = set(range(1, n + 1)) if n else set()
    return app_files + tests, hunks


def change_set_paths(api_main: Path, code: str) -> tuple[list[str], dict[str, set[int]]]:
    """Return sorted production+test paths and in-scope added lines per app file."""
    if measure_all_enabled():
        return change_set_paths_all(api_main)
    base = git_merge_base_ref(api_main)
    three_dot = f"{base}...HEAD" if base else None
    merge_base = None
    if base:
        bases = git_lines(api_main, "merge-base", base, "HEAD")
        merge_base = bases[0] if bases else None
    candidates: set[str] = set()
    uncommitted: set[str] = set()
    for args in (
        *(
            [["diff", "--name-only", "--diff-filter=ACMR", three_dot]]
            if three_dot
            else []
        ),
        ["diff", "--cached", "--name-only", "--diff-filter=ACMR"],
        ["diff", "--name-only", "--diff-filter=ACMR", "HEAD"],
        ["ls-files", "--others", "--exclude-standard"],
    ):
        found = git_lines(api_main, *args)
        candidates.update(found)
        if args[0] != "diff" or (len(args) < 4 or args[3] != three_dot):
            uncommitted.update(found)

    # Merged tip fallback when three-dot is empty but card still has backend.
    # Skip when the tree is dirty (Opbed on main) or code is not a card token.
    three = git_lines(api_main, *["diff", "--name-only", "--diff-filter=ACMR", three_dot]) if three_dot else []
    use_merge_fallback = (
        not three
        and not uncommitted
        and _card_code_uses_merge_fallback(code)
    )
    if use_merge_fallback:
        for merge in _merges_for_code(api_main, code, base):
            candidates.update(
                git_lines(api_main, "diff", "--name-only", f"{merge}^1...{merge}^2")
            )

    app_files = sorted(
        p
        for p in candidates
        if p.startswith("app/") and p.endswith(".php") and (api_main / p).is_file()
    )
    tests = sorted(
        p
        for p in candidates
        if p.startswith("tests/") and p.endswith("Test.php") and (api_main / p).is_file()
    )

    hunks: dict[str, set[int]] = {}
    for path in app_files:
        # Branch hunks + uncommitted: merge-base vs working tree (three-dot ignores the
        # working tree, so uncommitted lines in an already-changed file would be missed).
        # Fall back to HEAD; new file = all lines later.
        diff = ""
        if merge_base:
            diff = run(
                ["git", "-C", str(api_main), "diff", "-U0", merge_base, "--", path],
                check=False,
            ).stdout
        if not diff.strip():
            diff = run(
                ["git", "-C", str(api_main), "diff", "-U0", "HEAD", "--", path],
                check=False,
            ).stdout
        if not diff.strip() and path in git_lines(api_main, "ls-files", "--others", "--exclude-standard"):
            # Whole new file — mark as new via empty set sentinel handled later
            hunks[path] = set()
            continue
        # Merged tip: union merge-parent hunks for this path
        if not diff.strip() and use_merge_fallback:
            lines: set[int] = set()
            for merge in _merges_for_code(api_main, code, base):
                piece = run(
                    [
                        "git",
                        "-C",
                        str(api_main),
                        "diff",
                        "-U0",
                        f"{merge}^1...{merge}^2",
                        "--",
                        path,
                    ],
                    check=False,
                ).stdout
                lines |= parse_hunk_added_lines(piece)
            hunks[path] = lines
        else:
            hunks[path] = parse_hunk_added_lines(diff)

    return app_files + tests, hunks


def is_new_file(api_main: Path, path: str) -> bool:
    if path in git_lines(api_main, "ls-files", "--others", "--exclude-standard"):
        return True
    base = git_merge_base_ref(api_main)
    if not base:
        return False
    names = git_lines(api_main, "diff", "--name-only", "--diff-filter=A", f"{base}...HEAD")
    return path in names


def load_ledger(ledger_path: Path) -> dict[str, dict[str, Any]]:
    if not ledger_path.is_file():
        return {}
    rows: dict[str, dict[str, Any]] = {}
    for ln in ledger_path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = LEDGER_ROW_RE.match(ln)
        if not m:
            continue
        notes = m.group("notes")
        sha_m = re.search(r"sha:([0-9a-f+]+)", notes)
        inscope = m.group("inscope").strip()
        # Problema: o writer grava "100.0%" (format_pct) mas o check antigo só aceitava
        # "100%", então skip_sha nunca disparava e um rerun do mesmo código reprovava o ratchet.
        rows[m.group("file")] = {
            "file_raw": parse_pct(m.group("raw")),
            "in_scope": inscope,
            "notes": notes,
            "sha": f"sha:{sha_m.group(1)}" if sha_m else None,
            "done": inscope == "n/a" or (parse_pct(inscope) or 0.0) >= 100.0,
        }
    return rows


def ledger_sha(api_main: Path, path: str, sha_bin: Path) -> str:
    cp = run([str(sha_bin), str(api_main), path], check=False)
    if cp.returncode != 0:
        return ""
    return cp.stdout.strip()


def _php_caller_stems(api_main: Path, app: str, fqcn: str) -> list[str]:
    """Class stems of PHP files that import/use this FQCN (seeders, services)."""
    stems: list[str] = []
    app_path = (api_main / app).resolve()
    for root_name in ("app", "database"):
        root = api_main / root_name
        if not root.is_dir():
            continue
        for fp in root.rglob("*.php"):
            try:
                if fp.resolve() == app_path:
                    continue
            except OSError:
                continue
            try:
                body = fp.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if f"use {fqcn}" in body or fqcn in body:
                stems.append(fp.stem)
    return stems


def map_via_tests(api_main: Path, app_files: list[str], change_tests: list[str]) -> dict[str, list[str]]:
    """Map each app file to one or more Via tests (prefer change-set tests)."""
    mapping: dict[str, list[str]] = {}
    # Index tests by basename mentions / use FQCN
    test_texts: dict[str, str] = {}
    search_roots = list(dict.fromkeys(change_tests))
    # Always allow searching a shallow set under tests/ for fallback
    if not search_roots:
        for p in (api_main / "tests").rglob("*Test.php"):
            rel = str(p.relative_to(api_main))
            search_roots.append(rel)
            if len(search_roots) > 400:
                break

    for t in search_roots:
        fp = api_main / t
        if fp.is_file():
            test_texts[t] = fp.read_text(encoding="utf-8", errors="replace")

    for app in app_files:
        fqcn = resolve_fqcn(api_main, app)
        base = Path(app).stem
        is_mcp_app = "/Mcp/" in app.replace("\\", "/")
        hits: list[str] = []
        # Prefer change-set tests
        for t in change_tests:
            body = test_texts.get(t, "")
            test_stem = Path(t).stem.removesuffix("Test")
            # FunnelStatusCrudTest → FunnelStatus matches FunnelStatusController
            core = re.sub(r"(Crud|Feature|Tools)$", "", test_stem)
            is_mcp_test = "/Mcp/" in t.replace("\\", "/") or test_stem.endswith("Tools")
            explicit = fqcn in body or base in body
            # MCP tools must not fuzzy-match *CrudTest via "FunnelStatus" ⊂ "IndexFunnelStatusesTool"
            if is_mcp_app and not is_mcp_test and not explicit:
                continue
            fuzzy = test_stem in base or (
                core
                and len(core) >= 4
                and (
                    base == core
                    or base.startswith(core)
                    or base.endswith(core)
                    or base.endswith(core + "Controller")
                    or base.endswith(core + "Request")
                    or base.endswith(core + "Resource")
                    # IndexFunnelStatuses / StoreFunnelStatus ← FunnelStatusCrudTest
                    # (keep MCP tools out via is_mcp_app guard above)
                    or (
                        not is_mcp_app
                        and core in base
                        and base.startswith(
                            (
                                "Store",
                                "Update",
                                "Delete",
                                "Get",
                                "Index",
                                "Restore",
                                "Create",
                                "Edit",
                            )
                        )
                    )
                )
            )
            if explicit or fuzzy:
                hits.append(t)
        if not hits:
            for t, body in test_texts.items():
                if t in change_tests:
                    continue
                if f"use {fqcn}" in body or fqcn in body:
                    hits.append(t)
                    if len(hits) >= 3:
                        break
        if not hits:
            # Support classes (DemoUserConfig) are often only named in a seeder/service.
            callers = [s for s in _php_caller_stems(api_main, app, fqcn) if len(s) >= 4]
            if callers:
                extra: list[str] = []
                for p in (api_main / "tests").rglob("*Test.php"):
                    rel = str(p.relative_to(api_main))
                    if rel not in test_texts and p.is_file():
                        test_texts[rel] = p.read_text(encoding="utf-8", errors="replace")
                    extra.append(rel)
                ordered = list(dict.fromkeys([*change_tests, *extra]))
                for t in ordered:
                    stem = Path(t).stem.removesuffix("Test")
                    body = test_texts.get(t, "")
                    if any(
                        stem == caller
                        or stem.startswith(caller)
                        or caller in body
                        for caller in callers
                    ):
                        hits.append(t)
                        if len(hits) >= 3:
                            break
        mapping[app] = hits
    return mapping


def strip_ansi(text: str) -> str:
    return ANSI_RE.sub("", text)


def coverage_key_aliases(path: str, fqcn: str = "") -> list[str]:
    """Aliases Pest may use for the same app file (FQCN, app/…, path without app/.php)."""
    aliases: list[str] = []
    for raw in (path, fqcn):
        if raw and raw not in aliases:
            aliases.append(raw)
    if path.startswith("app/") and path.endswith(".php"):
        mid = path[len("app/") : -len(".php")]
        for alt in (
            mid,
            mid.replace("/", "\\"),
            "App\\" + mid.replace("/", "\\"),
            path,
        ):
            if alt not in aliases:
                aliases.append(alt)
    if fqcn.startswith("App\\"):
        mid = fqcn[len("App\\") :].replace("\\", "/")
        for alt in (mid, "app/" + mid + ".php", fqcn):
            if alt not in aliases:
                aliases.append(alt)
    return aliases


PEST_TOTAL_RE = re.compile(r"^\s*Total:\s*\d+(?:\.\d+)?\s*%", re.MULTILINE)
CLOVER_MARKER = "# clover="


def clover_rel_app_path(name: str) -> str | None:
    """Map Clover `file/@name` (often absolute) to repo-relative `app/....php`."""
    norm = name.replace("\\", "/")
    idx = norm.find("/app/")
    if idx >= 0:
        return norm[idx + 1 :]
    if norm.startswith("app/") and norm.endswith(".php"):
        return norm
    return None


def _store_coverage_row(
    by_key: dict[str, dict[str, Any]], key: str, row: dict[str, Any]
) -> None:
    """Index a coverage row under every path/FQCN alias (shared by text + Clover)."""
    aliases = coverage_key_aliases(key)
    if key.startswith("App\\"):
        aliases = coverage_key_aliases(
            "app/" + key[len("App\\") :].replace("\\", "/") + ".php", key
        )
    elif "/" in key and not key.startswith("app/") and not key.endswith(".php"):
        aliases = coverage_key_aliases(
            "app/" + key + ".php", "App\\" + key.replace("/", "\\")
        )
    for alias in aliases:
        prev = by_key.get(alias)
        if prev is None:
            by_key[alias] = dict(row)
            continue
        if (row.get("file_raw_pct") or 0) >= (prev.get("file_raw_pct") or 0):
            merged = dict(prev)
            merged.update({k: v for k, v in row.items() if v is not None})
            if row.get("uncovered_lines"):
                merged["uncovered_lines"] = row["uncovered_lines"]
                merged["uncovered_count"] = row.get(
                    "uncovered_count", len(row["uncovered_lines"])
                )
            by_key[alias] = merged


def pest_report_measured(text: str) -> bool:
    """True when the batch printed Pest's text coverage table (`Total: N%`)."""
    return bool(PEST_TOTAL_RE.search(strip_ansi(text)))


def clover_report_measured(clover_path: Path | None) -> bool:
    """True when a non-empty Clover XML from Pest is present for the batch."""
    if clover_path is None or not clover_path.is_file():
        return False
    try:
        if clover_path.stat().st_size < 32:
            return False
        # Cheap well-formed check — full parse happens in parse_clover_coverage.
        head = clover_path.read_text(encoding="utf-8", errors="replace")[:200]
    except OSError:
        return False
    return "<coverage" in head


_NO_TESTS_RE = re.compile(r"No tests found|empty test suite|suite_empty=1", re.I)


def pest_suite_empty(text: str) -> bool:
    """True when Pest ran the batch but discovered zero tests (invalid measurement).

    Empty `workvm-coverage` still emits Clover over `<source>` with 0% covered
    statements (DOP-1142). That must not score as real coverage gaps.
    """
    return bool(_NO_TESTS_RE.search(strip_ansi(text)))


def batch_coverage_measured(
    text: str, *, clover_path: Path | None = None
) -> bool:
    """True when the batch produced usable coverage (Clover preferred, text fallback).

    A batch that dies before Pest leaves neither artifact. Treating that as 100%
    gave a false `pass` on DOP-1136. Empty-suite Clover (0% on every file) is also
    not a measurement — see pest_suite_empty.
    """
    if pest_suite_empty(text):
        return False
    if clover_report_measured(clover_path):
        return True
    return pest_report_measured(text)


def parse_clover_coverage(clover_path: Path) -> dict[str, dict[str, Any]]:
    """Parse PHPUnit/Pest Clover XML into path/FQCN → metrics (same shape as text)."""
    by_key: dict[str, dict[str, Any]] = {}
    try:
        root = ET.parse(clover_path).getroot()
    except ET.ParseError:
        return by_key

    for file_el in root.iter("file"):
        name = file_el.get("name") or ""
        rel = clover_rel_app_path(name)
        if not rel:
            continue
        metrics = file_el.find("metrics")
        statements = 0
        covered = 0
        if metrics is not None:
            try:
                statements = int(metrics.get("statements") or 0)
                covered = int(metrics.get("coveredstatements") or 0)
            except ValueError:
                statements, covered = 0, 0
        if statements > 0:
            pct = round(100.0 * covered / statements, 1)
        else:
            pct = 100.0

        uncovered: list[int] = []
        for line_el in file_el.findall("line"):
            if (line_el.get("type") or "") != "stmt":
                continue
            try:
                count = int(line_el.get("count") or 0)
                num = int(line_el.get("num") or 0)
            except ValueError:
                continue
            if count == 0 and num > 0:
                uncovered.append(num)

        _store_coverage_row(
            by_key,
            rel,
            {
                "file_raw_pct": pct,
                "uncovered_count": len(uncovered),
                "uncovered_lines": uncovered,
            },
        )
    return by_key


def parse_pest_coverage(text: str) -> dict[str, dict[str, Any]]:
    """Parse Pest --coverage terminal table into path/FQCN → metrics."""
    text = strip_ansi(text)
    by_key: dict[str, dict[str, Any]] = {}

    for m in PEST_FILE_LINE_RE.finditer(text):
        key = m.group("path").strip()
        if key.lower().startswith("total"):
            continue
        pct = float(m.group("pct"))
        ulist = (m.group("ulist") or "").strip()
        uncovered_lines = parse_uncovered_list(ulist) if ulist else []
        _store_coverage_row(
            by_key,
            key,
            {
                "file_raw_pct": pct,
                "uncovered_count": len(uncovered_lines),
                "uncovered_lines": uncovered_lines,
            },
        )

    # Uncovered line blocks (best-effort multi-line form)
    for m in UNCOVERED_BLOCK_RE.finditer(text):
        key = m.group("header").strip()
        if key.lower().startswith("total"):
            continue
        body = m.group("body")
        nums = parse_uncovered_list(body.replace("\n", " "))
        _store_coverage_row(
            by_key,
            key,
            {
                "file_raw_pct": None,
                "uncovered_count": len(nums),
                "uncovered_lines": nums,
            },
        )

    return by_key


def parse_batch_coverage(
    text: str, *, clover_path: Path | None = None
) -> dict[str, dict[str, Any]]:
    """Prefer Clover XML when present; fall back to Pest text table (legacy runs)."""
    if clover_report_measured(clover_path) and clover_path is not None:
        return parse_clover_coverage(clover_path)
    return parse_pest_coverage(text)


def lookup_coverage(
    cov: dict[str, dict[str, Any]], path: str, fqcn: str
) -> dict[str, Any] | None:
    for alias in coverage_key_aliases(path, fqcn):
        if alias in cov:
            return cov[alias]
    # Last resort: suffix / class-name match
    short = path[len("app/") :] if path.startswith("app/") else path
    short_no_php = short[: -len(".php")] if short.endswith(".php") else short
    class_name = fqcn.split("\\")[-1] if fqcn else Path(path).stem
    for k, v in cov.items():
        if (
            _same_tail(k, short)
            or _same_tail(k, short_no_php)
            or _same_tail(k, class_name)
        ):
            return v
    return None


def _same_tail(key: str, tail: str) -> bool:
    """True when `key` is `tail` or ends with `/tail`. A bare endswith matched
    `StoreProjectFunnelRequest` for `ProjectFunnelRequest` (wrong file, false 0%)."""
    if not tail:
        return False
    norm = key.replace("\\", "/")
    return norm == tail or norm.endswith("/" + tail)


def score_file(
    *,
    api_main: Path,
    path: str,
    hunks: set[int],
    via: list[str],
    cov_row: dict[str, Any] | None,
    ledger_row: dict[str, Any] | None,
    sha: str,
    new_file: bool,
) -> FileResult:
    fqcn = resolve_fqcn(api_main, path)
    if not via:
        return FileResult(
            file=path,
            fqcn=fqcn,
            status="no_related_test",
            band="new" if new_file else "large",
            in_scope_pct=None,
            in_scope_uncovered=[],
            file_raw_pct=None,
            prev_file_raw_pct=(ledger_row or {}).get("file_raw"),
            ratchet_target_pct=None,
            via_tests=[],
            sha=sha,
            agent_action=f"Create or point a Via *Test.php that boots {fqcn}, then re-run Coverage in the manager.",
            notes="no related test",
        )

    # Docblock-only diffs (Scribe) must not gate Coverage / ratchet.
    hunks = executable_php_lines(api_main, path, set(hunks))

    raw = None if not cov_row else cov_row.get("file_raw_pct")
    uncovered = list((cov_row or {}).get("uncovered_lines") or [])
    uncovered_n = (cov_row or {}).get("uncovered_count")
    if raw is not None and uncovered_n is not None and raw < 100 and not uncovered:
        # Lines unknown — treat entire hunk as needing attention if report silent
        pass

    # Executable estimate from Pest: uncovered_count and raw %
    executable = None
    if raw is not None and uncovered_n is not None:
        if raw >= 100:
            executable = max(0, int(round(uncovered_n / 0.001))) if uncovered_n else None
            # When 100%, uncovered_n is 0; estimate from covered only unknown — leave None
            if uncovered_n == 0:
                executable = None
        elif raw > 0:
            # uncovered = total * (1 - raw/100)
            frac = 1.0 - (raw / 100.0)
            if frac > 0:
                executable = int(round(uncovered_n / frac))

    if new_file:
        band = "new"
        # whole file in-scope
        in_scope_lines = set(uncovered)  # unknown exec set; use uncovered ∩ all
        # If we have no uncovered list, require raw 100
        in_scope_uncovered = uncovered[:]
    else:
        if not hunks:
            # comment-only / no executable added lines detected
            in_scope_uncovered = []
            in_scope_pct = 100.0
        else:
            if uncovered:
                in_scope_uncovered = sorted(
                    executable_php_lines(api_main, path, set(uncovered) & hunks)
                )
            else:
                # No line list from Pest — if raw missing or 0 and hunks exist, flag hunks
                if cov_row is None or (raw is not None and raw == 0.0):
                    in_scope_uncovered = sorted(hunks)
                else:
                    in_scope_uncovered = []
        band = "small" if (executable is not None and executable <= SMALL_EXECUTABLE_MAX) else "large"
        if executable is None:
            # Heuristic: count non-empty non-comment lines in hunks as proxy
            band = "small" if len(hunks) <= SMALL_EXECUTABLE_MAX else "large"

    if new_file:
        in_scope_pct = 100.0 if (raw is not None and raw >= 100.0) else (
            0.0 if in_scope_uncovered else 100.0
        )
        if raw is not None and raw < 100.0 and not in_scope_uncovered and uncovered:
            in_scope_uncovered = uncovered[:]
            in_scope_pct = raw
    elif not hunks:
        in_scope_pct = 100.0
        in_scope_uncovered = []
    else:
        # Without full executable-in-hunk set, treat uncovered∩hunk empty as 100%
        in_scope_pct = 100.0 if not in_scope_uncovered else (
            100.0 * (1.0 - len(in_scope_uncovered) / max(len(hunks), 1))
        )

    prev = (ledger_row or {}).get("file_raw")
    ratchet_target = None
    if band == "large" and prev is not None and hunks:
        # No ratchet on documentation-only diffs (empty executable hunks).
        ratchet_target = min(100.0, round(prev + 1.0, 1))

    notes_parts = [fqcn, f"band={band}"]
    if hunks:
        notes_parts.append("hunks " + ",".join(compact_lines(sorted(hunks))))
    else:
        notes_parts.append("no executable in-scope lines" if not new_file else "new file")

    status = "pass"
    agent_action = None

    if not new_file and not hunks:
        # Scribe/docblock-only change — Via raw % is irrelevant.
        status = "pass"
        agent_action = None
    elif in_scope_pct < 100.0 - 1e-9:
        status = "fail"
        agent_action = (
            f"Cover in-scope lines {', '.join(compact_lines(in_scope_uncovered)) or '(unknown)'} "
            f"via {', '.join(via)} (do not change production only for coverage)."
        )
    elif band in {"new", "small"} and (raw is None or raw < 100.0 - 1e-9):
        status = "fail"
        agent_action = (
            f"{band} file requires File raw 100% (now {format_pct(raw)}); "
            f"tighten {', '.join(via)}."
        )
    elif band == "large" and ratchet_target is not None and (raw is None or raw + 1e-9 < ratchet_target):
        status = "fail"
        agent_action = (
            f"Large-file ratchet: File raw {format_pct(raw)} < target {format_pct(ratchet_target)} "
            f"(prev {format_pct(prev)}); cover cheap out-of-scope branches in the same file via "
            f"{', '.join(via)}."
        )
    elif cov_row is None:
        status = "fail"
        agent_action = (
            f"No Pest coverage report covers {fqcn} for Via {', '.join(via)}. "
            "Check pest/batch-N.log: a batch that never reached Pest is a failed measurement, "
            "not 100%. Fix the batch or make the test boot this class, then re-run Coverage."
        )

    if status == "pass" and not hunks and not new_file:
        notes_parts.append("no executable in-scope lines")
    if ratchet_target is not None:
        notes_parts.append(f"ratchet {format_pct(prev)}→≥{format_pct(ratchet_target)}")

    return FileResult(
        file=path,
        fqcn=fqcn,
        status=status,
        band=band,
        in_scope_pct=round(in_scope_pct, 1) if in_scope_pct is not None else None,
        in_scope_uncovered=compact_lines(in_scope_uncovered),
        file_raw_pct=raw,
        prev_file_raw_pct=prev,
        ratchet_target_pct=ratchet_target,
        via_tests=via,
        sha=sha,
        agent_action=agent_action,
        notes="; ".join(notes_parts),
        executable_lines=executable,
    )


def render_md(artifact: Artifact) -> str:
    lines = [
        f"# Coverage report — {artifact.project} / {artifact.code}",
        "",
        f"- measured_at: `{artifact.measured_at}`",
        f"- tip: `{artifact.tip}`",
        f"- dirty: `{', '.join(artifact.dirty) if artifact.dirty else 'no'}`",
        f"- status: **{artifact.status}**",
        f"- summary: `{json.dumps(artifact.summary)}`",
        *([f"- error: {artifact.error}"] if artifact.error else []),
        "",
        "| File | Status | In-scope | Uncovered | File raw | Band | Agent action |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for f in artifact.files:
        unc = ", ".join(f.get("in_scope_uncovered") or []) or "—"
        action = f.get("agent_action") or "—"
        lines.append(
            "| `{file}` | `{status}` | `{ins}` | `{unc}` | `{raw}` | `{band}` | {action} |".format(
                file=f["file"],
                status=f["status"],
                ins=format_pct(f.get("in_scope_pct")),
                unc=unc,
                raw=format_pct(f.get("file_raw_pct")),
                band=f.get("band") or "—",
                action=action.replace("|", "/"),
            )
        )
    lines.append("")
    lines.append(
        f"Gates: `{artifact.project}/prompts/coverage-testing.md`. "
        f"Ledger data: `~/.local/share/project-card-manager/ledgers/{artifact.project}/coverage-ledger.md`."
    )
    lines.append("Contract: `lib/coverage/ARTIFACT.md`.")
    lines.append("")
    return "\n".join(lines)


def update_ledger_rows(ledger_path: Path, results: list[FileResult], code: str, when: str) -> None:
    """Upsert pass rows into coverage-ledger.md."""
    if not ledger_path.is_file():
        return
    text = ledger_path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines(keepends=True)
    by_file = {r.file: r for r in results if r.status == "pass"}
    if not by_file:
        return

    def row_for(r: FileResult) -> str:
        unc = ", ".join(r.in_scope_uncovered) if r.in_scope_uncovered else "—"
        via = ", ".join(f"`{v}`" for v in r.via_tests) if r.via_tests else "`—`"
        # via column in ledger is plain paths historically
        via_plain = ", ".join(r.via_tests) if r.via_tests else "—"
        notes = f"{code}. {r.notes}. {r.sha}."
        return (
            f"| `{r.file}` | `{when}` | `{format_pct(r.in_scope_pct)}` | `{unc}` | "
            f"`{format_pct(r.file_raw_pct)}` | `{via_plain}` | {notes} |\n"
        )

    seen: set[str] = set()
    out: list[str] = []
    for ln in lines:
        m = LEDGER_ROW_RE.match(ln.rstrip("\n"))
        if m and m.group("file") in by_file:
            r = by_file[m.group("file")]
            out.append(row_for(r))
            seen.add(r.file)
        else:
            out.append(ln if ln.endswith("\n") else ln + "\n")

    # Append new pass rows before EOF
    for path, r in by_file.items():
        if path not in seen:
            out.append(row_for(r))

    ledger_path.write_text("".join(out), encoding="utf-8")


def write_plan(
    *,
    api_main: Path,
    code: str,
    ledger_path: Path,
    sha_bin: Path,
    out_path: Path,
    ignore_ledger: bool = False,
) -> dict[str, Any]:
    all_paths, hunks = change_set_paths(api_main, code)
    app_files = [p for p in all_paths if p.startswith("app/")]
    change_tests = [p for p in all_paths if p.startswith("tests/") and p.endswith("Test.php")]
    # First-run replay: skip_sha and ratchet prev must not hide the change-set.
    ledger = {} if ignore_ledger else load_ledger(ledger_path)
    via_map = map_via_tests(api_main, app_files, change_tests)

    remaining: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []
    for path in app_files:
        sha = ledger_sha(api_main, path, sha_bin)
        row = ledger.get(path)
        if row and row.get("done") and row.get("sha") and sha and row["sha"] == sha:
            skipped.append({"file": path, "sha": sha, "status": "skip_sha"})
            continue
        remaining.append(
            {
                "file": path,
                "fqcn": resolve_fqcn(api_main, path),
                "via_tests": via_map.get(path) or [],
                "hunks": sorted(hunks.get(path) or []),
                "new_file": is_new_file(api_main, path),
                "sha": sha,
                "prev_file_raw_pct": (row or {}).get("file_raw"),
            }
        )

    # Group by Via set. Empty-Via files share one batch (no Pest). Non-empty groups
    # are packed into WORKVM_COVERAGE_VIA_PACKS denser pest --coverage jobs (default 1)
    # so one sandbox can run a single Pest --parallel job over the change-set.
    by_via: dict[str, list[dict[str, Any]]] = {}
    no_via: list[dict[str, Any]] = []
    for item in remaining:
        vias = list(item["via_tests"] or [])
        if not vias:
            no_via.append(item)
            continue
        key = ",".join(vias)
        by_via.setdefault(key, []).append(item)

    nonempty_groups: list[tuple[list[str], list[dict[str, Any]]]] = [
        (key.split(","), files) for key, files in by_via.items()
    ]
    packed = pack_via_batches(nonempty_groups, via_pack_count())
    batches_out: list[dict[str, Any]] = list(packed)
    if no_via:
        batches_out.append({"via_tests": [], "files": no_via})

    plan = {
        "api_main": str(api_main),
        "code": code,
        "app_files": app_files,
        "change_tests": change_tests,
        "skipped_sha": skipped,
        "batches": batches_out,
    }
    out_path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    return plan


def via_pack_count() -> int:
    """How many Pest --coverage packs for non-empty Via groups.

    Unset → default 1 (one dense Pest --parallel job). Set
    WORKVM_COVERAGE_VIA_PACKS=0 to keep one Pest job per distinct Via set
    (legacy). N>1 packs into that many jobs (multi-sandbox waves).
    """
    raw = (os.environ.get("WORKVM_COVERAGE_VIA_PACKS") or "1").strip()
    try:
        n = int(raw)
    except ValueError:
        return 1
    return max(0, n)


def pack_via_batches(
    groups: list[tuple[list[str], list[dict[str, Any]]]],
    pack_count: int,
) -> list[dict[str, Any]]:
    """Merge Via groups into ≤ pack_count Pest jobs (greedy by Via+file weight).

    pack_count≤0 → one batch per group (legacy). Each output batch lists the union
    of Via paths; per-file via_tests on each item stay unchanged for scoring.
    """
    if not groups:
        return []
    if pack_count <= 0 or pack_count >= len(groups):
        return [{"via_tests": list(vias), "files": files} for vias, files in groups]

    pack_count = min(pack_count, len(groups))
    ordered = sorted(
        groups,
        key=lambda g: (len(g[0]) + len(g[1]), len(g[0])),
        reverse=True,
    )
    buckets: list[list[tuple[list[str], list[dict[str, Any]]]]] = [[] for _ in range(pack_count)]
    weights = [0] * pack_count
    for group in ordered:
        i = weights.index(min(weights))
        buckets[i].append(group)
        weights[i] += len(group[0]) + len(group[1])

    out: list[dict[str, Any]] = []
    for bucket in buckets:
        if not bucket:
            continue
        vias = sorted({v for vs, _ in bucket for v in vs})
        files = [f for _, fs in bucket for f in fs]
        out.append({"via_tests": vias, "files": files})
    return out


PEST_EXIT_MARKER = "# exit="


def measurement_error(plan: dict[str, Any], pest_dir: Path | None) -> str | None:
    """Return why the Pest measurement never ran, or None when every Via batch reported.

    The driver appends `# exit=` to each batch log once Pest (or its sandbox job) finished,
    and copies `batch-N.clover.xml` when using `--coverage-clover` (A2). A batch without
    exit marker / without Clover (and without legacy text `Total:`) never produced usable
    coverage — scoring that as "no coverage" asks the agent to write tests for lines that
    are already covered, so it is an error instead.
    """
    if pest_dir is None or not pest_dir.is_dir():
        return "pest_dir ausente: nenhuma medição foi gravada"
    missing: list[str] = []
    for index, batch in enumerate(plan.get("batches") or []):
        if not [via for via in (batch.get("via_tests") or []) if via]:
            continue
        stem = f"batch-{index}"
        log = pest_dir / f"{stem}.log"
        if not log.is_file():
            missing.append(stem)
            continue
        text = log.read_text(encoding="utf-8", errors="replace")
        if PEST_EXIT_MARKER not in text:
            missing.append(stem)
            continue
        if pest_suite_empty(text):
            return (
                f"Pest reportou suite vazia em {stem} ('No tests found' / suite_empty) "
                "com vias no batch: medição inválida (Clover 0% não é gap real). "
                "Verifique workvm-coverage / phpunit_temp e rode Coverage de novo."
            )
        clover = pest_dir / f"{stem}.clover.xml"
        if not batch_coverage_measured(text, clover_path=clover):
            missing.append(f"{stem} (sem clover/Total)")
    if missing:
        return (
            f"Pest não reportou {', '.join(missing)} "
            f"(log sem '{PEST_EXIT_MARKER}' ou sem Clover/Total): "
            "medição inválida, não é cobertura real. Verifique o pool de sandbox e rode Coverage de novo."
        )
    return None


def write_artifact_from_runs(
    *,
    project: str,
    code: str,
    api_main: Path,
    ledger_path: Path,
    sha_bin: Path,
    plan: dict[str, Any],
    pest_outputs: dict[str, str],
    out_dir: Path,
    update_ledger: bool,
    pest_dir: Path | None = None,
    ignore_ledger: bool = False,
) -> Artifact:
    tip = run(["git", "-C", str(api_main), "rev-parse", "--short=12", "HEAD"], check=False).stdout.strip()
    when = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
    measured_at = datetime.now().astimezone().isoformat(timespec="seconds")
    ledger = {} if ignore_ledger else load_ledger(ledger_path)

    # Per-batch coverage + vias. Clover (A2) preferred; Pest text omits 100% files.
    # Unrelated batches often list the same class at 0% (autoload without execution).
    # Score each change-set file only from batches whose vias intersect that file's Via
    # list; absence in a related measured batch means fully covered (100%).
    vias_root = pest_dir if pest_dir is not None else out_dir / "pest"
    batch_runs: list[tuple[list[str], dict[str, dict[str, Any]], bool]] = []
    for stem, text in pest_outputs.items():
        vias: list[str] = []
        vias_path = vias_root / f"{stem}.vias"
        if vias_path.is_file():
            vias = [ln.strip() for ln in vias_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        else:
            # Fallback: plan batch order matches batch-N stems when N is numeric.
            m = re.fullmatch(r"batch-(\d+)", stem)
            if m:
                idx = int(m.group(1))
                batches = plan.get("batches") or []
                if 0 <= idx < len(batches):
                    vias = list(batches[idx].get("via_tests") or [])
        clover_path = vias_root / f"{stem}.clover.xml"
        measured = batch_coverage_measured(text, clover_path=clover_path)
        cov = parse_batch_coverage(text, clover_path=clover_path)
        batch_runs.append((vias, cov, measured))

    # Global merge kept as fallback when a file has no Via intersection. Unmeasured
    # batches (no Pest report) contribute nothing, so they can never fake 100%.
    merged_cov: dict[str, dict[str, Any]] = {}
    for _vias, cov, measured in batch_runs:
        if not measured:
            continue
        for key, row in cov.items():
            prev = merged_cov.get(key)
            if prev is None:
                merged_cov[key] = row
                continue
            prev_pct = prev.get("file_raw_pct")
            row_pct = row.get("file_raw_pct")
            if row_pct is None:
                continue
            if prev_pct is None or row_pct > prev_pct + 1e-9:
                merged_cov[key] = row
            elif abs((row_pct or 0) - (prev_pct or 0)) < 1e-9 and len(
                row.get("uncovered_lines") or []
            ) > len(prev.get("uncovered_lines") or []):
                merged_cov[key] = row

    def coverage_for_file(path: str, fqcn: str, via: list[str]) -> dict[str, Any] | None:
        via_set = set(via)
        related_rows: list[dict[str, Any]] = []
        saw_related_batch = False
        for vias, cov, measured in batch_runs:
            if via_set and not (via_set & set(vias)):
                continue
            if not via_set and vias:
                # No Via → only consider empty-via batches (should not happen often).
                continue
            if not measured:
                # Batch never reached Pest: absence here is "unknown", not "100%".
                continue
            saw_related_batch = True
            row = lookup_coverage(cov, path, fqcn)
            if row is None:
                # Pest omits fully-covered files from the text table.
                related_rows.append(
                    {"file_raw_pct": 100.0, "uncovered_count": 0, "uncovered_lines": []}
                )
            else:
                related_rows.append(row)
        if related_rows:
            best = related_rows[0]
            for row in related_rows[1:]:
                best_pct = best.get("file_raw_pct")
                row_pct = row.get("file_raw_pct")
                if row_pct is None:
                    continue
                if best_pct is None or row_pct > best_pct + 1e-9:
                    best = row
                elif abs((row_pct or 0) - (best_pct or 0)) < 1e-9 and len(
                    row.get("uncovered_lines") or []
                ) > len(best.get("uncovered_lines") or []):
                    best = row
            return best
        if saw_related_batch:
            return {"file_raw_pct": 100.0, "uncovered_count": 0, "uncovered_lines": []}
        return lookup_coverage(merged_cov, path, fqcn)

    results: list[FileResult] = []
    for skip in plan.get("skipped_sha") or []:
        results.append(
            FileResult(
                file=skip["file"],
                fqcn=resolve_fqcn(api_main, skip["file"]),
                status="skip_sha",
                band="large",
                in_scope_pct=100.0,
                in_scope_uncovered=[],
                file_raw_pct=(ledger.get(skip["file"]) or {}).get("file_raw"),
                prev_file_raw_pct=(ledger.get(skip["file"]) or {}).get("file_raw"),
                ratchet_target_pct=None,
                via_tests=[],
                sha=skip.get("sha") or "",
                agent_action=None,
                notes="skip: ledger sha matches",
            )
        )

    for batch in plan.get("batches") or []:
        for item in batch.get("files") or []:
            path = item["file"]
            fqcn = item["fqcn"]
            via = list(item.get("via_tests") or [])
            cov = coverage_for_file(path, fqcn, via)
            results.append(
                score_file(
                    api_main=api_main,
                    path=path,
                    hunks=set(item.get("hunks") or []),
                    via=via,
                    cov_row=cov,
                    ledger_row=ledger.get(path),
                    sha=item.get("sha") or ledger_sha(api_main, path, sha_bin),
                    new_file=bool(item.get("new_file")),
                )
            )

    summary = {
        "passed": sum(1 for r in results if r.status == "pass"),
        "failed": sum(1 for r in results if r.status == "fail"),
        "skipped_sha": sum(1 for r in results if r.status == "skip_sha"),
        "blocked": sum(1 for r in results if r.status == "blocked"),
        "no_related_test": sum(1 for r in results if r.status == "no_related_test"),
    }

    error = measurement_error(plan, pest_dir) if plan.get("batches") else None
    if error is not None:
        # Per-file 0% from a run that never reached Pest is not a coverage gap.
        for result in results:
            result.agent_action = None
        status = "error"
    elif not plan.get("app_files") and not plan.get("skipped_sha"):
        status = "empty"
    elif summary["failed"] or summary["blocked"] or summary["no_related_test"]:
        status = "needs_work"
    else:
        status = "pass"

    artifact = Artifact(
        version=ARTIFACT_VERSION,
        project=project,
        code=code,
        measured_at=measured_at,
        api_main=str(api_main),
        tip=tip,
        status=status,
        summary=summary,
        files=[asdict(r) for r in results],
        logs={"pest_dir": str(out_dir / "pest")},
        dirty=dirty_paths(api_main),
        error=error,
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "latest.json").write_text(json.dumps(asdict(artifact), indent=2) + "\n", encoding="utf-8")
    (out_dir / "latest.md").write_text(render_md(artifact), encoding="utf-8")

    # Invalid measurements must not overwrite the ledger: their rows are not coverage.
    if update_ledger and error is None:
        update_ledger_rows(ledger_path, results, code, when)

    return artifact


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    plan_p = sub.add_parser("plan", help="Build Via batches + change-set plan JSON")
    plan_p.add_argument("--api-main", required=True)
    plan_p.add_argument("--code", required=True)
    plan_p.add_argument("--ledger", required=True)
    plan_p.add_argument("--sha-bin", required=True)
    plan_p.add_argument("--out", required=True)
    plan_p.add_argument(
        "--ignore-ledger",
        action="store_true",
        help="Measure as a first run: do not skip sha matches.",
    )

    art_p = sub.add_parser("artifact", help="Score pest logs + write latest.json/md")
    art_p.add_argument("--project", required=True)
    art_p.add_argument("--code", required=True)
    art_p.add_argument("--api-main", required=True)
    art_p.add_argument("--ledger", required=True)
    art_p.add_argument("--sha-bin", required=True)
    art_p.add_argument("--plan", required=True)
    art_p.add_argument("--pest-dir", required=True)
    art_p.add_argument("--out-dir", required=True)
    art_p.add_argument("--update-ledger", action="store_true")
    art_p.add_argument(
        "--ignore-ledger",
        action="store_true",
        help="Score as a first run: ignore ledger prev/ratchet.",
    )

    args = p.parse_args(argv)

    if args.cmd == "plan":
        write_plan(
            api_main=Path(args.api_main),
            code=args.code,
            ledger_path=Path(args.ledger),
            sha_bin=Path(args.sha_bin),
            out_path=Path(args.out),
            ignore_ledger=bool(args.ignore_ledger),
        )
        return 0

    if args.cmd == "artifact":
        plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
        pest_dir = Path(args.pest_dir)
        pest_outputs: dict[str, str] = {}
        if pest_dir.is_dir():
            for f in sorted(pest_dir.glob("*.log")):
                pest_outputs[f.stem] = f.read_text(encoding="utf-8", errors="replace")
        art = write_artifact_from_runs(
            project=args.project,
            code=args.code,
            api_main=Path(args.api_main),
            ledger_path=Path(args.ledger),
            sha_bin=Path(args.sha_bin),
            plan=plan,
            pest_outputs=pest_outputs,
            out_dir=Path(args.out_dir),
            update_ledger=bool(args.update_ledger),
            pest_dir=pest_dir,
            ignore_ledger=bool(args.ignore_ledger),
        )
        print(json.dumps({"status": art.status, "summary": art.summary}))
        return 0 if art.status in {"pass", "empty"} else 1

    return 2


if __name__ == "__main__":
    sys.exit(main())
