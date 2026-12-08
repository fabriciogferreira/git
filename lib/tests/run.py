#!/usr/bin/env python3
"""Tests do card (host-card): roda a suite de cada repo que o card alterou.

Problema: o gate era só o Pest do api-main. Card que mexia em olie-fronts,
backoffice, landing, websocket ou nos specs e2e passava sem rodar teste/lint
desses repos e o handoff saía "verde" sem estar. Aqui cada repo alterado roda
o seu runner e o artefato só fecha `pass` se TODOS passarem
(contrato em lib/tests/ARTIFACT.md).

Modos:
  full     repos alterados rodam a suite inteira → latest.json (gate).
  changed  só o que cobre o diff → changed.json (smoke; nunca fecha o gate).
"""

from __future__ import annotations

import argparse
import json
import os
import queue
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
VERSION = 2
CACHE_ROOT = Path(os.environ.get("WORKVM_TESTS_CACHE", str(Path.home() / ".cache" / "workvm-tests")))
LINT_EXT = (".js", ".mjs", ".cjs", ".ts", ".mts", ".vue", ".tsx", ".jsx")
E2E_PREFIX = "olie/olie-e2e/"

# Smoke pack — opt-in via E2E_SUITE=smoke. Manager Tests default is full suite.
E2E_SMOKE_SPECS = [
    "tests/auth.smoke.spec.ts",
    "tests/features/dop-1242-login-redirect.spec.ts",
    "tests/content-widget.default-filter.spec.ts",
    "tests/features/dop-1121-update-dynamic-form.spec.ts",
    "tests/features/dop-1233-project-executions-filters.spec.ts",
]

# (repo, branch base do `base...HEAD`, runner). Olie: README/CLONE_REPOS em olie/project.conf.
OLIE_REPOS: list[tuple[str, str, str]] = [
    ("api-main", "develop", "pest"),
    ("olie-fronts", "develop", "yarn"),
    ("backoffice", "master", "pnpm"),
    ("landing", "develop", "pnpm"),
    ("websocket", "develop", "npm"),
    ("olie-e2e", "main", "e2e"),
]


def log(msg: str) -> None:
    print(msg, flush=True)


def git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(repo), *args], text=True, capture_output=True)


def _lines(cp: subprocess.CompletedProcess[str]) -> set[str]:
    return {ln for ln in cp.stdout.splitlines() if ln.strip()} if cp.returncode == 0 else set()


def resolve_base(repo: Path, base: str) -> str | None:
    # Clone do card tem `origin/<base>`; a branch local `<base>` pode não existir.
    for ref in (f"origin/{base}", base):
        if git(repo, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}").returncode == 0:
            return ref
    return None


def changed_paths(repo: Path, base: str, base_required: bool) -> tuple[list[str], str | None]:
    """Commits do card vs base + staged + unstaged + untracked."""
    paths: set[str] = set()
    ref = resolve_base(repo, base)
    if ref is not None:
        paths |= _lines(git(repo, "diff", "--name-only", "--find-renames", f"{ref}...HEAD"))
    elif base_required:
        return [], f"branch base ausente (origin/{base}); rode Open para refazer o clone"
    paths |= _lines(git(repo, "diff", "--cached", "--name-only", "--find-renames"))
    paths |= _lines(git(repo, "diff", "--name-only", "--find-renames"))
    paths |= _lines(git(repo, "ls-files", "--others", "--exclude-standard"))
    return sorted(paths), None


def tip_and_dirty(repo: Path) -> tuple[str, bool]:
    tip = git(repo, "rev-parse", "--short=12", "HEAD").stdout.strip()
    dirty = bool(git(repo, "status", "--porcelain").stdout.strip())
    return tip, dirty


# --- runners -----------------------------------------------------------------


def _node_script(prelude: str, install: str, steps: list[tuple[str, str]]) -> str:
    # install falha → exit 2 (erro de ambiente); step falha → exit 1 (teste vermelho).
    parts = [prelude, f"{install} || exit 2", "rc=0"]
    for label, cmd in steps:
        parts.append(f"echo '### {label}'; {cmd} || rc=1")
    parts.append("exit $rc")
    return "\n".join(p for p in parts if p)


def _docker_node(image: str, repo_dir: Path, script: str, caches: dict[str, str]) -> list[str]:
    # --user do host: node_modules criado como root quebraria o destroy do card.
    cmd = [
        "docker", "run", "--rm",
        "--user", f"{os.getuid()}:{os.getgid()}",
        "-e", "HOME=/tmp", "-e", "CI=true",
        "-v", f"{repo_dir}:/app", "-w", "/app",
    ]
    for host, dest in caches.items():
        Path(host).mkdir(parents=True, exist_ok=True)
        cmd += ["-v", f"{host}:{dest}"]
    return cmd + [image, "sh", "-c", script]


def _lintable(paths: list[str], repo_dir: Path) -> list[str]:
    return [p for p in paths if p.endswith(LINT_EXT) and (repo_dir / p).is_file()]


PNPM_PRELUDE = (
    "mkdir -p /tmp/bin && corepack enable --install-directory /tmp/bin && "
    "export PATH=/tmp/bin:$PATH COREPACK_HOME=/tmp/corepack COREPACK_ENABLE_DOWNLOAD_PROMPT=0"
)


def build_node(kind: str, name: str, repo_dir: Path, paths: list[str], mode: str) -> list[str] | None:
    """Comando docker do repo Node, ou None se não há nada a rodar."""
    files = _lintable(paths, repo_dir)
    q = " ".join(shlex.quote(f) for f in files)
    caches = {str(CACHE_ROOT / kind): f"/cache/{kind}"}

    if kind == "pnpm":
        install = "pnpm install --frozen-lockfile --store-dir /cache/pnpm"
        steps = [("typecheck", "pnpm typecheck")]
        if mode == "full":
            steps.append(("lint", "pnpm lint"))
            if name == "landing":
                steps.append(("unit", "pnpm test:unit"))
        else:
            if files:
                steps.append(("lint (changed)", f"pnpm exec eslint {q}"))
            if name == "landing" and files:
                steps.append((
                    "unit (related)",
                    f"pnpm exec vitest related --run --passWithNoTests --project unit --project nuxt {q}",
                ))
        return _docker_node("node:22-alpine", repo_dir, _node_script(PNPM_PRELUDE, install, steps), caches)

    if kind == "yarn":
        # olie-fronts: `yarn lint` = ts-check + eslint do management; cockpit/ui por conta.
        install = "yarn install --frozen-lockfile --cache-folder /cache/yarn"
        steps = [("lint", "yarn lint")]
        if any(p.startswith(("packages/cockpit/", "packages/ui/")) for p in paths):
            steps.append(("lint-cockpit", "yarn lint-cockpit"))
        steps.append((
            "unit (.test.mjs)",
            "f=$(find packages -name '*.test.mjs' -not -path '*/node_modules/*'); "
            "[ -z \"$f\" ] || node --test $f",
        ))
        return _docker_node("node:22", repo_dir, _node_script("", install, steps), caches)

    if kind == "npm":
        install = "npm ci --cache /cache/npm --no-audit --no-fund"
        if mode == "full":
            steps = [("lint", "npm run lint")]
        elif files:
            steps = [("lint (changed)", f"npx eslint {q}")]
        else:
            return None
        return _docker_node("node:20", repo_dir, _node_script("", install, steps), caches)

    return None


HEARTBEAT_S = int(os.environ.get("WORKVM_TESTS_HEARTBEAT_S", "30"))


def run_logged(argv: list[str], log_path: Path, heartbeat_s: int = HEARTBEAT_S) -> int:
    """Roda `argv` mostrando a saída no terminal e gravando em `log_path`.

    Problema: a saída ia só para o arquivo de log, então o gerenciador ficava
    mudo de "rodando" até o fim e uma suíte de vários minutos parecia travada.
    Aqui cada pedaço de saída vai para o log e para o terminal; se passarem
    `heartbeat_s` segundos sem saída, imprime um batimento com o tempo decorrido
    e a última linha vista (o batimento não entra no log).
    """
    log_path.parent.mkdir(parents=True, exist_ok=True)
    header = ("$ " + " ".join(shlex.quote(a) for a in argv) + "\n\n").encode("utf-8")
    with log_path.open("wb") as fh:
        fh.write(header)
        fh.flush()
        sys.stdout.write(header.decode("utf-8"))
        sys.stdout.flush()
        try:
            proc = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        except FileNotFoundError as e:
            msg = f"\ncomando ausente: {e}\n"
            fh.write(msg.encode("utf-8"))
            sys.stdout.write(msg)
            sys.stdout.flush()
            return 127

        chunks: queue.Queue[bytes | None] = queue.Queue()

        def pump() -> None:
            # read1 devolve assim que chega dado, sem esperar quebra de linha
            # (Pest compact escreve pontos sem \n por longos trechos).
            assert proc.stdout is not None
            while True:
                chunk = proc.stdout.read1(65536)
                if not chunk:
                    break
                chunks.put(chunk)
            chunks.put(None)

        threading.Thread(target=pump, daemon=True).start()
        started = time.monotonic()
        last_output = started
        last_line = ""
        try:
            while True:
                try:
                    chunk = chunks.get(timeout=1.0)
                except queue.Empty:
                    now = time.monotonic()
                    if heartbeat_s and now - last_output >= heartbeat_s:
                        minutes, seconds = divmod(int(now - started), 60)
                        log(f"workvm-tests: ainda rodando ({minutes}m{seconds:02d}s) — última saída: "
                            f"{last_line or '(sem saída ainda)'}")
                        last_output = now
                    continue
                if chunk is None:
                    break
                fh.write(chunk)
                fh.flush()
                sys.stdout.buffer.write(chunk)
                sys.stdout.flush()
                last_output = time.monotonic()
                text = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", chunk.decode("utf-8", errors="replace"))
                parts = [p.strip() for p in text.splitlines() if p.strip()]
                if parts:
                    last_line = parts[-1][:160]
        except KeyboardInterrupt:
            proc.terminate()
            raise
        return proc.wait()


def tail(path: Path, n: int = 25) -> list[str]:
    if not path.is_file():
        return []
    return path.read_text(encoding="utf-8", errors="replace").splitlines()[-n:]


# --- orquestração ------------------------------------------------------------


class Ctx:
    def __init__(self, args: argparse.Namespace, meta: dict[str, Any], run_dir: Path, data_dir: Path):
        self.project = args.project
        self.code = args.code
        self.mode = "changed" if args.changed else "full"
        self.meta = meta
        self.card_id = meta.get("id") or ""
        wt = meta.get("api_worktree") or ""
        self.wt_root = Path(wt) if wt else Path(args.meta).parent / "worktree"
        self.pest_cmd = args.pest_cmd
        self.score_py = ROOT / "lib" / "pest" / "score.py"
        self.run_dir = run_dir
        self.ledger = data_dir / "ledgers" / self.project / "pest-ledger.md"


def pest_procs() -> str:
    env = os.environ.get("WORKVM_HOST_CARD_PEST_PROCESSES")
    if env:
        return env
    return str(min(os.cpu_count() or 1, 22))


def run_pest(ctx: Ctx, repo_dir: Path, paths: list[str], res: dict[str, Any]) -> None:
    base = [ctx.pest_cmd, "--project", ctx.project, "--code", ctx.code]
    log_path = ctx.run_dir / "api-main.log"
    res["log"] = str(log_path)

    if ctx.mode == "changed":
        tests = sorted(p for p in paths if p.endswith("Test.php") and (repo_dir / p).is_file())
        if not tests:
            res.update(status="skipped", reason="nenhum *Test.php alterado")
            return
        res["files"] = tests
        argv = base + ["--", "--compact", "--parallel", f"--processes={pest_procs()}", *tests]
    else:
        argv = base

    code = run_logged(argv, log_path)
    res["exit_code"] = code
    res["runner"] = "pest"

    if ctx.mode == "full":
        # score.py: resumo/falhas do log + ledger XDG quando verde.
        score_out = ctx.run_dir / "api-main-score"
        cmd = [
            sys.executable, str(ctx.score_py),
            "--project", ctx.project, "--code", ctx.code,
            "--exit-code", str(code), "--log", str(log_path),
            "--out-dir", str(score_out), "--api-main", str(repo_dir),
            "--git-root", str(Path.home() / "git"),
        ]
        if ctx.ledger.parent.is_dir() or os.environ.get("WORKVM_TESTS_FORCE_LEDGER"):
            cmd += ["--ledger", str(ctx.ledger)]
        subprocess.run(cmd, capture_output=True, text=True)
        try:
            scored = json.loads((score_out / "latest.json").read_text(encoding="utf-8"))
            res["summary"] = scored.get("summary")
            res["failures"] = scored.get("failures") or []
        except (OSError, json.JSONDecodeError):
            pass

    res["status"] = "pass" if code == 0 else "fail"


def run_node(ctx: Ctx, kind: str, name: str, repo_dir: Path, paths: list[str], res: dict[str, Any]) -> None:
    argv = build_node(kind, name, repo_dir, paths, ctx.mode)
    if argv is None:
        res.update(status="skipped", reason="nada a rodar no modo changed")
        return
    log_path = ctx.run_dir / f"{name}.log"
    res["log"] = str(log_path)
    res["runner"] = kind
    code = run_logged(argv, log_path)
    res["exit_code"] = code
    if code == 0:
        res["status"] = "pass"
    elif code in (2, 125, 126, 127):
        # 2 = install falhou; 125-127 = docker não rodou o container.
        res.update(status="error", reason="ambiente: install/docker falhou (veja o log)")
    else:
        res["status"] = "fail"


def _e2e_workers_from_container(container: str) -> str | None:
    """Read E2E_WORKERS from the running e2e container env (compose default)."""
    try:
        out = subprocess.run(
            [
                "docker",
                "exec",
                container,
                "printenv",
                "E2E_WORKERS",
            ],
            text=True,
            capture_output=True,
            check=False,
        )
    except OSError:
        return None
    val = (out.stdout or "").strip()
    return val if val.isdigit() and int(val) > 0 else None


def run_e2e(ctx: Ctx, paths: list[str], fronts_changed: bool, res: dict[str, Any]) -> None:
    specs = sorted(p[len(E2E_PREFIX):] for p in paths if p.endswith((".spec.ts", ".spec.js")))
    if ctx.mode == "changed":
        if not specs:
            res.update(status="skipped", reason="nenhum spec e2e alterado")
            return
    elif not (fronts_changed or specs):
        res.update(status="skipped", reason="sem front alterado nem spec e2e alterado")
        return

    container = f"hc-{ctx.card_id}-olie-e2e-1"
    state = subprocess.run(
        ["docker", "inspect", "-f", "{{.State.Running}}", container], text=True, capture_output=True
    )
    if state.returncode != 0 or state.stdout.strip() != "true":
        res.update(
            status="error",
            reason=f"container {container} parado: o card precisa do grupo front "
                   "(workvm-host-card add --group front)",
        )
        return

    # Pass --workers explicitly (compose sets E2E_WORKERS; CLI makes it visible
    # in the log and wins over a stale playwright.config default).
    workers = os.environ.get("E2E_WORKERS") or _e2e_workers_from_container(container)
    # chromium (+ setup dep) covers shared-seed storageState; chromium-auth is
    # real/stub login specs without storageState.
    projects = ["--project=chromium", "--project=chromium-auth"]
    argv = [
        "docker",
        "exec",
        "-w",
        "/app",
        container,
        "npx",
        "playwright",
        "test",
        *projects,
    ]
    if workers:
        argv += ["--workers", str(workers)]
    suite = (os.environ.get("E2E_SUITE") or "full").strip().lower()
    if ctx.mode == "changed":
        argv += specs
        res["files"] = specs
    elif suite == "smoke":
        argv += E2E_SMOKE_SPECS
        res["files"] = list(E2E_SMOKE_SPECS)
        res["suite"] = "smoke"
        log(f"[olie-e2e] suite=smoke ({len(E2E_SMOKE_SPECS)} files); omita E2E_SUITE ou use full para a suite inteira")
    else:
        res["suite"] = "full"
    log_path = ctx.run_dir / "olie-e2e.log"
    res["log"] = str(log_path)
    res["runner"] = "playwright"
    res["workers"] = workers
    code = run_logged(argv, log_path)
    res["exit_code"] = code
    res["status"] = "pass" if code == 0 else "fail"


def run_repos(ctx: Ctx) -> list[dict[str, Any]]:
    # Fase 1: o que cada repo alterou (e2e depende de olie-fronts).
    info: dict[str, dict[str, Any]] = {}
    for name, base, kind in OLIE_REPOS:
        git_dir = ctx.wt_root / "git" if kind == "e2e" else ctx.wt_root / name
        res: dict[str, Any] = {"name": name, "runner": kind, "status": "skipped", "reason": ""}
        info[name] = {"res": res, "git_dir": git_dir, "kind": kind, "paths": []}
        if not (git_dir / ".git").exists():
            res["reason"] = "clone ausente no card"
            continue
        paths, err = changed_paths(git_dir, base, base_required=kind != "e2e")
        if err:
            res.update(status="error", reason=err)
            continue
        if kind == "e2e":
            paths = [p for p in paths if p.startswith(E2E_PREFIX)]
        res["changed_count"] = len(paths)
        res["tip"], res["dirty"] = tip_and_dirty(git_dir)
        info[name]["paths"] = paths
        if not paths and kind != "e2e":
            res["reason"] = "repo não alterado pelo card"

    fronts_changed = bool(info["olie-fronts"]["paths"])

    # Fase 2: roda.
    for name, base, kind in OLIE_REPOS:
        entry = info[name]
        res = entry["res"]
        if res["status"] == "error" or res["reason"] in (
            "clone ausente no card",
            "repo não alterado pelo card",
        ):
            log(f"[{name}] {res['status']}: {res['reason']}")
            continue
        repo_dir: Path = entry["git_dir"]
        paths = entry["paths"]
        log(f"[{name}] rodando ({kind}, {len(paths)} arquivo(s) alterado(s))...")
        started = time.time()
        if kind == "pest":
            run_pest(ctx, repo_dir, paths, res)
        elif kind == "e2e":
            run_e2e(ctx, paths, fronts_changed, res)
        else:
            run_node(ctx, kind, name, repo_dir, paths, res)
        res["duration_s"] = round(time.time() - started, 1)
        if res["status"] in ("fail", "error"):
            res["tail"] = tail(Path(res["log"])) if res.get("log") else []
        suffix = f" — {res['reason']}" if res.get("reason") else ""
        log(f"[{name}] {res['status']} ({res['duration_s']}s){suffix}")
    return [info[n]["res"] for n, _, _ in OLIE_REPOS]


def aggregate(repos: list[dict[str, Any]]) -> tuple[str, str | None]:
    failing = [r["name"] for r in repos if r["status"] == "fail"]
    errored = [r for r in repos if r["status"] == "error"]
    ran = [r for r in repos if r["status"] == "pass"]
    if failing:
        return "needs_work", (
            "Fix failing tests in: " + ", ".join(failing) + ". Do not run the suites in chat; "
            "user re-runs Tests in the manager until pass."
        )
    if errored:
        why = "; ".join(f"{r['name']}: {r.get('reason') or 'error'}" for r in errored)
        return "error", f"Environment problem, not a code fix: {why}. Tell the user; do not write pre-qa-docs.json."
    return ("pass" if ran else "empty"), None


def render_md(data: dict[str, Any]) -> str:
    lines = [
        f"# Tests ({data['mode']}) — {data['code']}",
        "",
        f"- status: `{data['status']}`",
        f"- measured_at: {data['measured_at']}",
        f"- logs: `{data['log_dir']}`",
        "",
        "| Repo | Status | Runner | Alterados | Tip | Duração |",
        "| --- | --- | --- | ---: | --- | ---: |",
    ]
    for r in data["repos"]:
        note = f" — {r['reason']}" if r.get("reason") else ""
        lines.append(
            f"| {r['name']} | `{r['status']}`{note} | {r.get('runner', '')} | "
            f"{r.get('changed_count', '')} | {r.get('tip', '')} | {r.get('duration_s', '')} |"
        )
    for r in data["repos"]:
        if r["status"] in ("fail", "error") and r.get("tail"):
            lines += ["", f"## {r['name']} (últimas linhas)", "", "```", *r["tail"], "```"]
    if data.get("agent_action"):
        lines += ["", f"**agent_action:** {data['agent_action']}"]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", required=True)
    p.add_argument("--code", required=True)
    p.add_argument("--meta", required=True, help="meta.json do host-card")
    p.add_argument("--changed", action="store_true")
    p.add_argument("--pest-cmd", default=str(ROOT / "bin" / "workvm-host-card-pest"))
    p.add_argument(
        "--data-dir",
        default=str(Path(os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local" / "share"))) / "project-card-manager"),
    )
    args = p.parse_args(argv)

    if args.project != "olie":
        log("tests: só olie por enquanto (locav/televisao ainda não têm runners)")
        return 1
    try:
        meta = json.loads(Path(args.meta).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        log(f"tests: meta.json ilegível: {e}")
        return 1
    if shutil.which("git") is None:
        log("tests: git ausente")
        return 1

    data_dir = Path(args.data_dir)
    safe = re.sub(r"[^a-z0-9._-]+", "_", args.code.lower())
    out_root = data_dir / "tests" / args.project / safe
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    run_dir = out_root / stamp
    run_dir.mkdir(parents=True, exist_ok=True)

    ctx = Ctx(args, meta, run_dir, data_dir)
    repos = run_repos(ctx)
    status, action = aggregate(repos)

    api = next((r for r in repos if r["name"] == "api-main"), {})
    data = {
        "version": VERSION,
        "project": args.project,
        "code": args.code,
        "mode": ctx.mode,
        "measured_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "status": status,
        "tip": api.get("tip", ""),
        "repos": repos,
        "failures": [
            f"{r['name']}: {f}" for r in repos for f in (r.get("failures") or [])
        ] or [f"{r['name']}: see log" for r in repos if r["status"] == "fail"],
        "agent_action": action,
        "log_dir": str(run_dir),
    }
    name = "latest" if ctx.mode == "full" else "changed"
    md = render_md(data)
    for target in (out_root, run_dir):
        (target / f"{name}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (target / f"{name}.md").write_text(md, encoding="utf-8")

    log("")
    log(md)
    log(f"JSON: {out_root / (name + '.json')}")
    return 0 if status in ("pass", "empty") else 1


if __name__ == "__main__":
    raise SystemExit(main())
