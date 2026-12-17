#!/usr/bin/env python3
"""Inject / strip Pest `mutates(FQCN)` blocks in sandbox *Test.php (not product).

Packed mutation (suite workvm-mutation + --parallel) needs mutates() on vias —
multi --class is unreliable. Markers keep inject idempotent; sync/destroy of the
sandbox drops the dirt. Never commit these annotations to the product branch.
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


def short_name(fqcn: str) -> str:
    return fqcn.rsplit("\\", 1)[-1]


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
    """Replace/insert marked mutates() block for the given FQCNs (order preserved)."""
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
    m = re.search(r"\n(beforeEach\(|it\(|describe\(|test\(|covers\(|mutates\()", body)
    if not m:
        raise ValueError("no insert point (beforeEach/it/describe/test) in test file")
    return body[: m.start()] + block + body[m.start() :]


def primary_via_for_classes(jobs: list[dict]) -> dict[str, list[str]]:
    """Map via → FQCNs. Each FQCN assigned to the largest Via that lists it."""
    # fqcn -> (bytes, via)
    best: dict[str, tuple[int, str]] = {}
    for job in jobs:
        via = job.get("test") or ""
        nbytes = int(job.get("bytes") or 0)
        for fqcn in job.get("classes") or []:
            if not fqcn:
                continue
            cur = best.get(fqcn)
            if cur is None or nbytes > cur[0] or (nbytes == cur[0] and via < cur[1]):
                best[fqcn] = (nbytes, via)
    via_map: dict[str, list[str]] = {}
    for fqcn, (_b, via) in sorted(best.items(), key=lambda kv: (kv[1][1], kv[0])):
        via_map.setdefault(via, []).append(fqcn)
    return via_map


def apply_jobs_to_repo(repo: Path, jobs: list[dict]) -> dict[str, list[str]]:
    """Inject mutates into repo vias; return via → fqcns written."""
    via_map = primary_via_for_classes(jobs)
    written: dict[str, list[str]] = {}
    for via, fqcns in via_map.items():
        path = repo / via
        if not path.is_file():
            raise FileNotFoundError(f"via ausente no sandbox: {path}")
        text = path.read_text(encoding="utf-8")
        path.write_text(inject_pack_block(text, fqcns), encoding="utf-8")
        written[via] = fqcns
    return written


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
        help="optional file: one safe name per line (baseline OK); omit = all jobs",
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
        written = apply_jobs_to_repo(args.repo, jobs)
        print(json.dumps({"injected": written}, ensure_ascii=False))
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
