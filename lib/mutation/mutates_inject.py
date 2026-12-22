#!/usr/bin/env python3
"""Inject / strip Pest `mutates(FQCN)` blocks in sandbox *Test.php (not product).

Packed mutation (suite workvm-mutation + --parallel) needs mutates() on *every*
Pest via in the suite. Pest `--mutate` without `--path` / `--class` /
`--everything` calls `only('__pest_mutate_only')`, so files without mutates()
(or covers()) never run. Injecting only the largest via drops the rest of the
pack (TV-274: packed baseline was ConsultationStoreTest alone). Markers keep
inject idempotent; sync/destroy of the sandbox drops the dirt. Never commit
these annotations to the product branch.

PHPUnit-style *Test.php (no it/describe/beforeEach/test/covers) cannot host
mutates(); those vias are skipped. An FQCN listed only on PHPUnit vias stays
orphan (caller falls back to --class). Locav Feature suites are mostly PHPUnit
— pack may inject 0 files; the host-card bin must fall back to --class.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

BEGIN = "// workvm-mutation-pack:begin — sandbox only; do not commit"
END = "// workvm-mutation-pack:end"
BLOCK_RE = re.compile(
    rf"\n?{re.escape(BEGIN)}.*?{re.escape(END)}\n?",
    re.S,
)
INSERT_RE = re.compile(r"\n(beforeEach\(|it\(|describe\(|test\(|covers\(|mutates\()")


def short_name(fqcn: str) -> str:
    return fqcn.rsplit("\\", 1)[-1]


def has_pest_insert_point(text: str) -> bool:
    """True when Pest can host a mutates() block in this file."""
    return INSERT_RE.search(text) is not None


def ensure_use(text: str, fqcn: str) -> str:
    """Add `use FQCN;` if missing (after last top-level use)."""
    use_line = f"use {fqcn};"
    if use_line in text or f"use {fqcn} as " in text:
        return text
    lines = text.splitlines(keepends=True)
    last_use = -1
    for i, ln in enumerate(lines):
        if ln.startswith("use "):
            last_use = i
    if last_use >= 0:
        lines.insert(last_use + 1, use_line + "\n")
        return "".join(lines)
    if lines and lines[0].startswith("<?php"):
        insert = ["\n", use_line + "\n"]
        return "".join(lines[:1] + insert + lines[1:])
    return use_line + "\n" + text


def strip_pack_block(text: str) -> str:
    return BLOCK_RE.sub("\n", text, count=1)


def inject_pack_block(text: str, fqcns: list[str]) -> str:
    """Replace/insert marked mutates() block for the given FQCNs (order preserved).

    Raises ValueError when the file has no Pest insert point (caller should skip).
    """
    uniq: list[str] = []
    seen: set[str] = set()
    for fqcn in fqcns:
        if fqcn and fqcn not in seen:
            seen.add(fqcn)
            uniq.append(fqcn)
    if not uniq:
        return strip_pack_block(text)

    body = text
    for fqcn in uniq:
        body = ensure_use(body, fqcn)

    mut_lines = "\n".join(f"mutates({short_name(fqcn)}::class);" for fqcn in uniq)
    block = f"\n{BEGIN}\n{mut_lines}\n{END}\n"
    body = strip_pack_block(body)
    m = INSERT_RE.search(body)
    if not m:
        raise ValueError("no insert point (beforeEach/it/describe/test) in test file")
    return body[: m.start()] + block + body[m.start() :]


def pest_vias_for_inject(
    jobs: list[dict],
    *,
    repo: Path | None = None,
) -> dict[str, list[str]]:
    """Map every Pest-capable via → its FQCNs (not only the largest via).

    Pest ``mutates()`` / ``covers()`` mark tests ``__pest_mutate_only`` and,
    when mutation is on without CLI paths/classes, restrict the suite to that
    group. Each packed via must therefore receive mutates() or it is skipped.

    When ``repo`` is set, vias without a Pest insert point are ignored so
    PHPUnit shells never become pack inject targets. If no Pest via lists an
    FQCN, that FQCN is omitted (caller falls back to --class).
    """
    pest_ok: dict[str, bool] = {}
    if repo is not None:
        for job in jobs:
            via = job.get("test") or ""
            if not via or via in pest_ok:
                continue
            path = repo / via
            if not path.is_file():
                pest_ok[via] = False
                continue
            pest_ok[via] = has_pest_insert_point(
                path.read_text(encoding="utf-8", errors="replace")
            )

    via_map: dict[str, list[str]] = {}
    for job in jobs:
        via = job.get("test") or ""
        if not via:
            continue
        if repo is not None and not pest_ok.get(via, False):
            continue
        bucket = via_map.setdefault(via, [])
        seen = set(bucket)
        for fqcn in job.get("classes") or []:
            if not fqcn or fqcn in seen:
                continue
            seen.add(fqcn)
            bucket.append(fqcn)
        if not bucket:
            via_map.pop(via, None)
            continue
        bucket.sort()
    return {via: via_map[via] for via in sorted(via_map)}


def primary_via_for_classes(
    jobs: list[dict],
    *,
    repo: Path | None = None,
) -> dict[str, list[str]]:
    """Deprecated alias: packed inject now covers every Pest via."""
    return pest_vias_for_inject(jobs, repo=repo)


def apply_jobs_to_repo(repo: Path, jobs: list[dict]) -> dict[str, object]:
    """Inject mutates into every Pest via; skip PHPUnit-style files without raising.

    Returns ``{"injected": {via: [fqcn…]}, "skipped": {via: reason}, "orphan_fqcns": […]}``.
    """
    via_map = pest_vias_for_inject(jobs, repo=repo)
    written: dict[str, list[str]] = {}
    skipped: dict[str, str] = {}
    for job in jobs:
        via = job.get("test") or ""
        if not via or via in via_map:
            continue
        path = repo / via
        if path.is_file() and not has_pest_insert_point(
            path.read_text(encoding="utf-8", errors="replace")
        ):
            skipped[via] = "no Pest insert point (PHPUnit-style)"

    # FQCNs that appear on ok jobs but got no Pest via.
    claimed: set[str] = {fqcn for fqcns in via_map.values() for fqcn in fqcns}
    all_fqcns: set[str] = set()
    for job in jobs:
        for fqcn in job.get("classes") or []:
            if fqcn:
                all_fqcns.add(fqcn)
    orphans = sorted(all_fqcns - claimed)

    for via, fqcns in via_map.items():
        path = repo / via
        if not path.is_file():
            skipped[via] = "via ausente no sandbox"
            continue
        text = path.read_text(encoding="utf-8")
        if not has_pest_insert_point(text):
            skipped[via] = "no Pest insert point (PHPUnit-style)"
            print(
                f"workvm-mutates-inject: skip {via} (no Pest insert point)",
                file=sys.stderr,
            )
            continue
        try:
            path.write_text(inject_pack_block(text, fqcns), encoding="utf-8")
        except ValueError as exc:
            skipped[via] = str(exc)
            print(f"workvm-mutates-inject: skip {via} ({exc})", file=sys.stderr)
            continue
        written[via] = fqcns

    if orphans:
        print(
            "workvm-mutates-inject: orphan FQCNs (no Pest via; use --class fallback): "
            + ", ".join(orphans[:12])
            + ("…" if len(orphans) > 12 else ""),
            file=sys.stderr,
        )

    return {"injected": written, "skipped": skipped, "orphan_fqcns": orphans}


def strip_jobs_from_repo(repo: Path, vias: list[str]) -> None:
    for via in vias:
        path = repo / via
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        new = strip_pack_block(text)
        if new != text:
            path.write_text(new, encoding="utf-8")


def fanout_packed_log(
    packed_log: Path,
    run_dir: Path,
    jobs: list[dict],
) -> None:
    """Copy packed pest log into per-Via / per-FQCN paths score.py expects."""
    text = packed_log.read_text(encoding="utf-8", errors="replace")
    by_class = run_dir / "mutate" / "_by_class"
    by_class.mkdir(parents=True, exist_ok=True)
    for job in jobs:
        via = job.get("test") or ""
        safe = job.get("safe") or re.sub(r"[^A-Za-z0-9._-]+", "_", via)
        classes = [c for c in (job.get("classes") or []) if c]
        if not classes:
            continue
        dest_dir = run_dir / "mutate" / safe
        dest_dir.mkdir(parents=True, exist_ok=True)
        for fqcn in classes:
            safe_class = fqcn.replace("\\", "_")
            mlog = dest_dir / f"{safe_class}.log"
            cache = by_class / f"{safe_class}.log"
            header = (
                f"# packed_mutation reused_for via={via} class={fqcn}\n"
            )
            mlog.write_text(header + text, encoding="utf-8")
            if not cache.is_file() or cache.stat().st_size == 0:
                cache.write_text(header + text, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    inj = sub.add_parser("inject", help="inject mutates() into sandbox vias")
    inj.add_argument("--repo", type=Path, required=True)
    inj.add_argument("--jobs-json", type=Path, required=True)
    inj.add_argument(
        "--ok-safes",
        type=Path,
        default=None,
        help="optional file: one safe name per line; omit = all jobs",
    )

    strip_p = sub.add_parser("strip", help="remove pack blocks from vias")
    strip_p.add_argument("--repo", type=Path, required=True)
    strip_p.add_argument("--jobs-json", type=Path, required=True)

    fan = sub.add_parser("fanout", help="fan-out packed log to mutate/<safe>/<class>.log")
    fan.add_argument("--packed-log", type=Path, required=True)
    fan.add_argument("--run-dir", type=Path, required=True)
    fan.add_argument("--jobs-json", type=Path, required=True)
    fan.add_argument("--ok-safes", type=Path, default=None)

    args = p.parse_args(argv)
    jobs = json.loads(args.jobs_json.read_text(encoding="utf-8"))
    ok: set[str] | None = None
    ok_path = getattr(args, "ok_safes", None)
    if ok_path and Path(ok_path).is_file():
        ok = {
            ln.strip()
            for ln in Path(ok_path).read_text(encoding="utf-8").splitlines()
            if ln.strip()
        }
        jobs = [j for j in jobs if (j.get("safe") or "") in ok]

    if args.cmd == "inject":
        result = apply_jobs_to_repo(args.repo, jobs)
        print(json.dumps(result, ensure_ascii=False))
        # Exit 0 even when injected is empty — caller decides --class fallback.
        return 0
    if args.cmd == "strip":
        strip_jobs_from_repo(args.repo, [j.get("test") or "" for j in jobs])
        return 0
    if args.cmd == "fanout":
        fanout_packed_log(args.packed_log, args.run_dir, jobs)
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
