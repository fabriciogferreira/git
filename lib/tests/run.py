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
import hashlib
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

_TESTS_DIR = Path(__file__).resolve().parent
if str(_TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(_TESTS_DIR))

from olie_front_unit import build_olie_front_unit_cmd, resolve_suite_dir as resolve_olie_front_unit_suite
from tv_front_unit import (
    build_tv_front_unit_cmd,
    resolve_fronts_dir as resolve_tv_fronts_dir,
    resolve_suite_dir as resolve_tv_front_unit_suite,
)

ROOT = Path(__file__).resolve().parents[2]
VERSION = 2
CACHE_ROOT = Path(os.environ.get("WORKVM_TESTS_CACHE", str(Path.home() / ".cache" / "workvm-tests")))
LINT_EXT = (".js", ".mjs", ".cjs", ".ts", ".mts", ".vue", ".tsx", ".jsx")
E2E_PREFIX = "olie/olie-front-tests/"
# Legacy path prefix (pre-rename olie-e2e → olie-front-tests)
E2E_PREFIX_LEGACY = "olie/olie-e2e/"
TV_FRONT_E2E_PREFIX = "televisao/televisao-front-e2e/"
TV_MEET_E2E_PREFIX = "televisao/televisao-meet-front-e2e/"

# Smoke pack — opt-in via E2E_SUITE=smoke (fixed file list). Prefer
# E2E_SUITE=essential (--grep @essential) as the blocking critical-path pack.
# Manager Tests default remains full suite.
E2E_SMOKE_SPECS = [
    "tests/auth.smoke.spec.ts",
    "tests/features/login-redirect.spec.ts",
    "tests/content-widget.default-filter.spec.ts",
    "tests/features/update-dynamic-form.spec.ts",
    "tests/features/project-executions-filters.spec.ts",
]

# (repo, branch base do `base...HEAD`, runner).
# runner: pest | yarn | pnpm | npm | bun_lint | biome | bun_test | e2e | e2e_tv_front | e2e_tv_meet
OLIE_REPOS: list[tuple[str, str, str]] = [
    ("api-main", "develop", "pest"),
    ("olie-fronts", "develop", "yarn"),
    ("backoffice", "master", "pnpm"),
    ("landing", "develop", "pnpm"),
    ("websocket", "develop", "npm"),
    ("olie-front-tests", "main", "e2e"),
]

LOCAV_REPOS: list[tuple[str, str, str]] = [
    ("LocavApi", "preview", "pest"),
    ("locav-front", "preview", "bun_lint"),
]

TELEVISAO_REPOS: list[tuple[str, str, str]] = [
    ("televisao-api", "preview", "pest"),
    ("televisao-front", "preview", "biome"),
    ("televisao-meet-front", "preview", "biome"),
    ("televisao-meet-core", "preview", "bun_test"),
    ("televisao-front-e2e", "main", "e2e_tv_front"),
    ("televisao-meet-front-e2e", "main", "e2e_tv_meet"),
]

OPBED_REPOS: list[tuple[str, str, str]] = [
    ("opbed-backend", "main", "pest"),
    ("opbed-frontend", "main", "opbed_front"),
]

PROJECT_REPOS: dict[str, list[tuple[str, str, str]]] = {
    "olie": OLIE_REPOS,
    "locav": LOCAV_REPOS,
    "televisao": TELEVISAO_REPOS,
    "opbed": OPBED_REPOS,
}

# Fallback names if PROJECT_REPOS has no pest runner (olie uses dedicated bin).
PEST_API_REPO = {
    "olie": "api-main",
    "locav": "LocavApi",
    "televisao": "televisao-api",
    "opbed": "opbed-backend",
}


def pest_api_name(project: str) -> str:
    """Pest repo for this project — every PROJECT_REPOS entry, not only Olie."""
    for name, _base, kind in PROJECT_REPOS.get(project, []):
        if kind == "pest":
            return name
    return PEST_API_REPO.get(project, "api-main")


# Televisão host-card backend mounts at /srv. Locav host-card is
# shared-data-only (no `hc-*-app-1`); Pest goes to sandbox — do not fall
# back to login `locav-backend` (parallel CREATE DATABASE races on db__test).
PEST_DOCKER = {
    "locav": {"service": "app", "workdir": "/srv", "fallback": None},
    "televisao": {"service": "backend", "workdir": "/srv", "fallback": None},
    "opbed": {"service": "backend", "workdir": "/srv", "fallback": None},
}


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


def git_root() -> Path:
    return Path(os.environ.get("GIT_ROOT") or str(Path.home() / "git")).expanduser()


def align_shared_branches(project: str, code: str) -> None:
    """Move shared Televisão/Locav clones onto the card branch or preview.

    Another card's checkout otherwise looks changed against preview, and
    Finalize skips the repo because it is not on the card branch.
    """
    if project not in ("televisao", "locav"):
        return
    script = ROOT / "lib" / "host-card.sh"
    if not script.is_file():
        return
    subprocess.run(
        [
            "bash",
            "-c",
            'source "$1" && workvm_host_card_align_shared_branches "$2" "$3"',
            "align",
            str(script),
            project,
            code,
        ],
        check=False,
    )


def _has_git(path: Path) -> bool:
    return (path / ".git").exists()


def _has_pkg(path: Path) -> bool:
    return (path / "package.json").exists()


def resolve_repo_dir(project: str, wt_root: Path, name: str, kind: str) -> Path:
    """Prefer card worktree; Locav/Televisão fall back to ~/git/<project>/<repo>.

    Open clones product repos into the card worktree. The live-path fallback
    covers a card that has not been re-opened since that isolation.
    Same pattern as workvm_host_card_resolve_api_main.
    """
    if kind == "e2e":
        return wt_root / "git"

    if kind in ("e2e_tv_front", "e2e_tv_meet"):
        # Card worktree first so a host-card fix to run.sh is what Tests executes.
        for cand in (
            wt_root / "git" / "televisao" / name,
            wt_root / name,
            git_root() / "televisao" / name,
        ):
            if _has_git(cand) or _has_pkg(cand):
                return cand
        return git_root() / "televisao" / name

    card = wt_root / name
    if _has_git(card):
        return card
    if project in ("televisao", "locav", "opbed"):
        live = git_root() / project / name
        if _has_git(live):
            return live
    return card


def changed_paths(repo: Path, base: str, base_required: bool) -> tuple[list[str], str | None]:
    """Commits do card vs base + staged + unstaged + untracked."""
    # Package-only trees (TV e2e under meta/live without own .git) must not
    # inherit dirty files from the parent meta-repo via `git -C`.
    if not _has_git(repo):
        if base_required:
            return [], f"clone git ausente em {repo}"
        return [], None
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


def worktree_fingerprint(repo: Path) -> str:
    """Hash of HEAD + working tree so a green Pest can be reused on re-run."""
    digest = hashlib.sha256()
    head = git(repo, "rev-parse", "HEAD")
    digest.update((head.stdout if head.returncode == 0 else "").encode())
    diff = git(repo, "diff", "HEAD")
    digest.update(b"\0diff\0")
    digest.update((diff.stdout if diff.returncode == 0 else "").encode())
    untracked = git(repo, "ls-files", "--others", "--exclude-standard", "-z")
    digest.update(b"\0untracked\0")
    if untracked.returncode == 0:
        for rel in untracked.stdout.split("\0"):
            if not rel:
                continue
            digest.update(rel.encode())
            digest.update(b"\0")
            path = repo / rel
            if path.is_file():
                try:
                    digest.update(path.read_bytes())
                except OSError:
                    digest.update(b"?")
            digest.update(b"\0")
    return digest.hexdigest()[:16]


PEST_REUSE_REASON = "já passou nesta árvore; Pest não reexecutado"


def previous_full_pest_pass(out_root: Path, api_name: str) -> dict[str, Any] | None:
    path = out_root / "latest.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if data.get("mode") != "full":
        return None
    for row in data.get("repos") or []:
        if (
            row.get("name") == api_name
            and row.get("runner") == "pest"
            and row.get("status") == "pass"
        ):
            return row
    return None


def pest_pass_reusable(
    prev: dict[str, Any] | None,
    *,
    tip: str,
    dirty: bool,
    fingerprint: str,
) -> bool:
    if not prev or prev.get("tip") != tip:
        return False
    prev_fp = prev.get("fingerprint")
    if prev_fp:
        return prev_fp == fingerprint
    # Artefato antigo sem fingerprint: mesmo tip e mesmo dirty.
    return bool(prev.get("dirty")) == dirty


def pest_reuse_block_reason(
    prev: dict[str, Any] | None,
    *,
    tip: str,
    dirty: bool,
    fingerprint: str,
    force: bool,
    mode: str,
) -> str:
    if mode != "full":
        return "Test Changed não reaproveita"
    if force:
        return "WORKVM_TESTS_FORCE_PEST=1"
    if not prev:
        return "sem pass Pest na corrida full anterior"
    if prev.get("tip") != tip:
        return f"tip {prev.get('tip')} → {tip}"
    prev_fp = prev.get("fingerprint")
    if prev_fp and prev_fp != fingerprint:
        return f"árvore da API mudou ({prev_fp} → {fingerprint})"
    if not prev_fp and bool(prev.get("dirty")) != dirty:
        return "dirty mudou (artefato antigo sem fingerprint)"
    return "não reaproveitável"


def reuse_previous_pest_pass(prev: dict[str, Any], res: dict[str, Any], fingerprint: str) -> None:
    res["status"] = "pass"
    res["runner"] = "pest"
    res["reason"] = PEST_REUSE_REASON
    res["exit_code"] = 0
    res["fingerprint"] = fingerprint
    res["reused"] = True
    if prev.get("summary") is not None:
        res["summary"] = prev["summary"]
    res["failures"] = prev.get("failures") or []
    if prev.get("log"):
        res["log"] = prev["log"]


# --- runners -----------------------------------------------------------------


def _node_script(prelude: str, install: str, steps: list[tuple[str, str]]) -> str:
    # install falha → exit 2 (erro de ambiente); step falha → exit 1 (teste vermelho).
    parts = [prelude, f"{install} || exit 2", "rc=0"]
    for label, cmd in steps:
        parts.append(f"echo '### {label}'; {cmd} || rc=1")
    parts.append("exit $rc")
    return "\n".join(p for p in parts if p)


def _node_modules_dirs(repo_dir: Path) -> list[Path]:
    dirs: list[Path] = []
    root = repo_dir / "node_modules"
    if root.exists():
        dirs.append(root)
    packages = repo_dir / "packages"
    if packages.is_dir():
        for child in packages.iterdir():
            nested = child / "node_modules"
            if nested.exists():
                dirs.append(nested)
    return dirs


def ensure_node_modules_writable(repo_dir: Path) -> None:
    """node_modules de root quebra install como uid do host (yarn EACCES)."""
    stale = [path for path in _node_modules_dirs(repo_dir) if not os.access(path, os.W_OK)]
    if not stale:
        return
    targets = " ".join(
        shlex.quote("/app/" + str(path.relative_to(repo_dir))) for path in stale
    )
    uid, gid = os.getuid(), os.getgid()
    cp = subprocess.run(
        [
            "docker", "run", "--rm",
            "-v", f"{repo_dir}:/app",
            "alpine:3.20",
            "sh", "-c",
            f"chown -R {uid}:{gid} {targets} && chmod -R u+rwX {targets}",
        ],
        capture_output=True,
        text=True,
    )
    if cp.returncode != 0:
        err = ((cp.stderr or "") + (cp.stdout or "")).strip()[-400:]
        log(f"[node_modules] chown falhou em {repo_dir}: {err or cp.returncode}")


# Locav typecheck/lint ainda importa o nome antigo.
ensure_bun_modules_writable = ensure_node_modules_writable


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


def run_logged(
    argv: list[str],
    log_path: Path,
    heartbeat_s: int = HEARTBEAT_S,
    *,
    env: dict[str, str] | None = None,
    cwd: str | Path | None = None,
) -> int:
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
            proc = subprocess.Popen(
                argv,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                env=env,
                cwd=str(cwd) if cwd is not None else None,
            )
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
    return str(min(os.cpu_count() or 1, 31))


def _container_running(name: str) -> bool:
    state = subprocess.run(
        ["docker", "inspect", "-f", "{{.State.Running}}", name],
        text=True,
        capture_output=True,
    )
    return state.returncode == 0 and state.stdout.strip() == "true"


def _pest_argv_olie(ctx: Ctx, paths: list[str], repo_dir: Path, res: dict[str, Any]) -> list[str] | None:
    base = [ctx.pest_cmd, "--project", ctx.project, "--code", ctx.code]
    if ctx.mode != "changed":
        return base
    tests = sorted(p for p in paths if p.endswith("Test.php") and (repo_dir / p).is_file())
    if not tests:
        res.update(status="skipped", reason="nenhum *Test.php alterado")
        return None
    res["files"] = tests
    return base + ["--", "--compact", "--parallel", f"--processes={pest_procs()}", *tests]


def _pest_argv_compose(ctx: Ctx, paths: list[str], repo_dir: Path, res: dict[str, Any]) -> list[str] | None:
    """Pest for locav/televisao via host-card container (or Locav login fallback)."""
    spec = PEST_DOCKER[ctx.project]
    service = spec["service"]
    workdir = spec["workdir"]
    container = f"hc-{ctx.card_id}-{service}-1"
    if not _container_running(container):
        fallback = spec.get("fallback")
        if fallback and _container_running(fallback):
            container = fallback
        else:
            res.update(
                status="error",
                reason=(
                    f"container {container} parado"
                    + (f" (fallback {fallback} também ausente)" if fallback else "")
                    + "; abra/ensure o card ou suba o stack"
                ),
            )
            return None

    procs = pest_procs()
    if ctx.mode == "changed":
        tests = sorted(p for p in paths if p.endswith("Test.php") and (repo_dir / p).is_file())
        if not tests:
            res.update(status="skipped", reason="nenhum *Test.php alterado")
            return None
        res["files"] = tests
        artisan = [
            "php", "-d", "memory_limit=2G", "artisan", "test",
            "--compact", "--parallel", f"--processes={procs}", *tests,
        ]
    else:
        artisan = [
            "php", "-d", "memory_limit=2G", "artisan", "test",
        ]
        # Laravel artisan test only forwards Pest --ci when it appears
        # before --parallel. After --parallel it exits: The "--ci" option
        # does not exist. Same trap as --tia (pestphp/pest#1791).
        if ctx.project == "opbed":
            artisan.append("--ci")
        artisan.extend([
            "--compact", "--parallel", f"--processes={procs}",
        ])

    # Opbed: Laravel lê `.env.testing`. Env do processo vence phpunit.xml /
    # dotenv — não injetar APP_ENV / CACHE_STORE / DB_DATABASE.
    # TIA: Pest.php já usa locally(); PEST_TIA_LOCALLY=0 não desliga TIA.
    # Full suite desliga TIA com --ci antes de --parallel.
    if ctx.project == "opbed":
        argv = [
            "docker", "exec", "-w", workdir,
            container, *artisan,
        ]
        return argv

    testing_db = str(ctx.meta.get("testing_database") or "testing")
    argv = [
        "docker", "exec", "-w", workdir,
        "-e", f"DB_DATABASE={testing_db}",
        "-e", "APP_ENV=testing",
        "-e", "PEST_TIA_LOCALLY=0",
    ]
    # Locav compose still injects Redis; Televisão Pest reads CACHE_STORE
    # from `.env.testing`.
    if ctx.project != "televisao":
        argv.extend(["-e", "CACHE_STORE=array"])
    argv.extend([container, *artisan])
    return argv


def _sandbox_state(sb_bin: str, sid: str) -> str:
    proc = subprocess.run([sb_bin, "status", sid], text=True, capture_output=True)
    if proc.returncode != 0 or not proc.stdout.strip():
        return ""
    try:
        return str(json.loads(proc.stdout).get("state") or "")
    except json.JSONDecodeError:
        return ""


def run_locav_pest_sandbox(
    ctx: Ctx,
    repo_dir: Path,
    paths: list[str],
    res: dict[str, Any],
    log_path: Path,
) -> None:
    """Pest da Locav no sandbox quando o host-card não tem container de app.

    O host-card Locav é shared-data-only: sem `hc-<id>-app-1`. O login
    `locav-backend` não é usado no gate (race de CREATE DATABASE). Coverage
    e Mutation já medem no pool de sandboxes.
    """
    sb_bin = str(ROOT / "bin" / "workvm-sandbox")
    safe = re.sub(r"[^a-z0-9._-]+", "_", ctx.code.lower())
    sid = f"tests-{safe}-0"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    notes: list[str] = []
    # Drop compose "container parado" so the artifact reflects sandbox Pest.
    res.pop("reason", None)

    def fail_env(reason: str, detail: str) -> None:
        log_path.write_text(detail, encoding="utf-8")
        res.update(status="error", reason=reason, runner="pest", exit_code=1)

    if not Path(sb_bin).is_file():
        fail_env("workvm-sandbox ausente", f"ausente: {sb_bin}\n")
        return

    state = _sandbox_state(sb_bin, sid)
    if state not in ("ready", "idle", "running_job"):
        subprocess.run([sb_bin, "destroy", sid], text=True, capture_output=True)
        created = subprocess.run(
            [sb_bin, "create", "--name", sid, "--project", "locav", "--profile", "tests"],
            text=True,
            capture_output=True,
        )
        notes.append(created.stdout)
        notes.append(created.stderr)
        state = _sandbox_state(sb_bin, sid)
        if state not in ("ready", "idle", "running_job"):
            fail_env(
                f"sandbox {sid} não ficou pronto (state={state or 'desconhecido'})",
                "".join(notes),
            )
            return

    synced = subprocess.run(
        [sb_bin, "sync", sid, "--from", str(repo_dir), "--repo", "LocavApi"],
        text=True,
        capture_output=True,
    )
    notes.append(synced.stdout)
    notes.append(synced.stderr)
    if synced.returncode != 0:
        fail_env(f"sync do sandbox {sid} falhou", "".join(notes))
        return

    # Serial: o banco de teste do sandbox é um só. --parallel pediria
    # bancos extras que este provisionamento não cria.
    cmd = [
        "env", "PEST_TIA_LOCALLY=0", "APP_ENV=testing", "CACHE_STORE=array",
        "php", "-d", "memory_limit=2G", "vendor/bin/pest", "--compact",
    ]
    if ctx.mode == "changed":
        tests = sorted(p for p in paths if p.endswith("Test.php") and (repo_dir / p).is_file())
        if not tests:
            res.update(status="skipped", reason="nenhum *Test.php alterado")
            return
        res["files"] = tests
        cmd.extend(tests)

    job = subprocess.run([sb_bin, "job", "run", sid, "--", *cmd], text=True, capture_output=True)
    job_id = ""
    for line in reversed((job.stdout or "").splitlines()):
        if line.strip():
            job_id = line.strip().split()[-1]
            break
    data_home = Path(os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local" / "share")))
    job_dir = data_home / "workvm" / "sandboxes" / sid / "jobs" / job_id
    chunks = ["".join(notes), f"sandbox={sid} job={job_id}\n"]
    for name in ("stdout.log", "stderr.log"):
        part = job_dir / name
        if part.is_file():
            chunks.append(part.read_text(encoding="utf-8", errors="replace"))
    if job.stderr:
        chunks.append(job.stderr)
    text = "".join(chunks)
    log_path.write_text(text, encoding="utf-8")
    res["exit_code"] = job.returncode
    res["runner"] = "pest"
    if not job_id or "before_job failed" in text or "ensure_running failed" in text:
        res.update(status="error", reason=f"Pest no sandbox {sid} não rodou")
        return
    if ctx.mode == "full":
        score_out = ctx.run_dir / "LocavApi-score"
        score_cmd = [
            sys.executable, str(ctx.score_py),
            "--project", ctx.project, "--code", ctx.code,
            "--exit-code", str(job.returncode), "--log", str(log_path),
            "--out-dir", str(score_out), "--api-main", str(repo_dir),
            "--git-root", str(Path.home() / "git"),
        ]
        if ctx.ledger.parent.is_dir() or os.environ.get("WORKVM_TESTS_FORCE_LEDGER"):
            score_cmd += ["--ledger", str(ctx.ledger)]
        subprocess.run(score_cmd, capture_output=True, text=True)
        try:
            scored = json.loads((score_out / "latest.json").read_text(encoding="utf-8"))
            res["summary"] = scored.get("summary")
            res["failures"] = scored.get("failures") or []
        except (OSError, json.JSONDecodeError):
            pass
    res["status"] = "pass" if job.returncode == 0 else "fail"


def run_pest(ctx: Ctx, repo_dir: Path, paths: list[str], res: dict[str, Any]) -> None:
    api_name = pest_api_name(ctx.project)
    log_path = ctx.run_dir / f"{api_name}.log"
    res["log"] = str(log_path)

    if ctx.project == "olie":
        argv = _pest_argv_olie(ctx, paths, repo_dir, res)
    else:
        argv = _pest_argv_compose(ctx, paths, repo_dir, res)
    if argv is None:
        if (
            ctx.project == "locav"
            and res.get("status") == "error"
            and "parado" in str(res.get("reason") or "")
        ):
            run_locav_pest_sandbox(ctx, repo_dir, paths, res, log_path)
        return

    # Clear config cache so testing DB env wins (olie bin does this; mirror here).
    if ctx.project != "olie" and argv[:2] == ["docker", "exec"]:
        cont_i = next(
            (i for i, a in enumerate(argv) if a.startswith("hc-") or a == "locav-backend"),
            None,
        )
        if cont_i is not None:
            subprocess.run(
                argv[: cont_i + 1] + ["php", "artisan", "config:clear"],
                capture_output=True,
                text=True,
            )

    code = run_logged(argv, log_path)
    res["exit_code"] = code
    res["runner"] = "pest"

    if ctx.mode == "full":
        score_out = ctx.run_dir / f"{api_name}-score"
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
    if kind in ("yarn", "pnpm", "npm"):
        ensure_node_modules_writable(repo_dir)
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


def _host_or_docker_bun(repo_dir: Path, script: str) -> list[str]:
    """Prefer host bun; else oven/bun image with the repo mounted."""
    # Locav lint chama `eslint` via node_modules. Sem install, o script sai 127.
    prepared = script
    if script == "bun run lint":
        ensure_node_modules_writable(repo_dir)
        prepared = "bun install --frozen-lockfile || exit 2; bun run lint"
    bun = shutil.which("bun") or shutil.which("bunx")
    if bun and Path(bun).name == "bun":
        return ["sh", "-c", f"cd {shlex.quote(str(repo_dir))} && {prepared}"]
    if shutil.which("bunx") and "biome" in script:
        return ["sh", "-c", f"cd {shlex.quote(str(repo_dir))} && {script}"]
    return _docker_node(
        "oven/bun:1",
        repo_dir,
        f"cd /app && {prepared}",
        {str(CACHE_ROOT / "bun"): "/cache/bun"},
    )


def run_bun_cmd(ctx: Ctx, name: str, repo_dir: Path, paths: list[str], res: dict[str, Any], kind: str) -> None:
    if ctx.mode == "changed" and not paths:
        res.update(status="skipped", reason="nada a rodar no modo changed")
        return
    if kind == "bun_lint":
        script = "bun run lint"
    elif kind == "biome":
        script = "bunx biome check ."
    elif kind == "bun_test":
        script = "bun test"
    else:
        res.update(status="error", reason=f"runner desconhecido: {kind}")
        return
    argv = _host_or_docker_bun(repo_dir, script)
    log_path = ctx.run_dir / f"{name}.log"
    res["log"] = str(log_path)
    res["runner"] = kind
    code = run_logged(argv, log_path)
    res["exit_code"] = code
    if code == 0:
        res["status"] = "pass"
    elif code in (2, 125, 126, 127):
        res.update(status="error", reason="ambiente: bun/docker falhou (veja o log)")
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


def _olie_e2e_dir(ctx: Ctx) -> Path:
    """Private front-tests suite root (olie-front-tests; legacy olie-e2e)."""
    for cand in (
        ctx.wt_root / "olie-front-tests",
        ctx.wt_root / "olie-e2e",
        ctx.wt_root / "git" / "olie" / "olie-front-tests",
        ctx.wt_root / "git" / "olie" / "olie-e2e",
    ):
        if (cand / "playwright.config.ts").is_file():
            return cand
    return resolve_olie_front_unit_suite(ctx.wt_root)


def _strip_e2e_prefix(path: str) -> str:
    for pref in (E2E_PREFIX, E2E_PREFIX_LEGACY):
        if path.startswith(pref):
            return path[len(pref) :]
    return path


def _is_e2e_suite_path(path: str) -> bool:
    return path.startswith(E2E_PREFIX) or path.startswith(E2E_PREFIX_LEGACY)


def _paths_touch_front_unit(paths: list[str]) -> bool:
    """True when meta paths touch private Vitest (unit/) or suite package manifests."""
    for p in paths:
        if not _is_e2e_suite_path(p):
            continue
        rel = _strip_e2e_prefix(p)
        if rel.startswith("unit/") or rel in ("package.json", "package-lock.json"):
            return True
    return False


def run_olie_front_unit(ctx: Ctx, log_path: Path) -> int:
    """Vitest unit/component against olie-fronts sources (private suite)."""
    suite = _olie_e2e_dir(ctx)
    fronts = ctx.wt_root / "olie-fronts"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    if not (suite / "package.json").is_file():
        log_path.write_text("olie-front-tests package.json ausente\n", encoding="utf-8")
        return 2
    if not (fronts / "packages" / "management").is_dir():
        log_path.write_text(
            f"olie-fronts ausente em {fronts} (OLIE_FRONTS_ROOT para Vitest)\n",
            encoding="utf-8",
        )
        return 2

    Path(CACHE_ROOT / "npm").mkdir(parents=True, exist_ok=True)
    cmd = build_olie_front_unit_cmd(suite, fronts, cache_root=CACHE_ROOT)
    log(f"[olie-front-tests] vitest unit → {log_path.name}")
    return run_logged(cmd, log_path)


def ensure_olie_e2e_config_bind(ctx: Ctx) -> str | None:
    """Force-recreate olie-e2e when the playwright.config.ts file bind is stale.

    Compose mounts that path as a *file* bind (inode). After `git checkout` /
    pull replaces the host file, the container keeps the old inode until
    recreate — AUTH_DRIVEN globs lag → chromium runs auth specs → login-email
    timeouts. Televisão e2e already force-recreates; olie only did this on ensure.
    Returns an error string, or None when the bind matches / recreate succeeded.
    """
    container = f"hc-{ctx.card_id}-olie-e2e-1"
    e2e_dir = _olie_e2e_dir(ctx)
    host_cfg = e2e_dir / "playwright.config.ts"
    if not host_cfg.is_file():
        return None

    reason: str | None = None
    if not _container_running(container):
        reason = "container parado"
    else:
        host_ino = host_cfg.stat().st_ino
        cp = subprocess.run(
            ["docker", "exec", container, "stat", "-c", "%i", "/app/playwright.config.ts"],
            text=True,
            capture_output=True,
        )
        cont_ino = (cp.stdout or "").strip()
        if cp.returncode == 0 and cont_ino.isdigit() and int(cont_ino) == host_ino:
            return None
        reason = f"playwright.config.ts inode host={host_ino} container={cont_ino or '?'}"

    compose_dir = Path(str(ctx.meta.get("compose_dir") or ""))
    pname = str(ctx.meta.get("compose_project") or f"hc-{ctx.card_id}")
    if not compose_dir.is_dir() or not (compose_dir / "compose.e2e-host.yml").is_file():
        return (
            f"olie-e2e bind stale ({reason}) e compose.e2e-host.yml ausente "
            f"em {compose_dir or '(vazio)'}"
        )

    (e2e_dir / "test-results").mkdir(parents=True, exist_ok=True)
    (e2e_dir / "playwright-report").mkdir(parents=True, exist_ok=True)

    log(f"[olie-e2e] force-recreate ({reason})")
    cp = subprocess.run(
        [
            "docker", "compose", "-p", pname, "up", "-d",
            "--force-recreate", "--no-deps", "olie-e2e",
        ],
        cwd=str(compose_dir),
        text=True,
        capture_output=True,
    )
    if cp.returncode != 0:
        tail = ((cp.stderr or "") + (cp.stdout or ""))[-800:]
        return f"olie-e2e recreate falhou: {tail}"

    want_ino = host_cfg.stat().st_ino
    for _ in range(30):
        if _container_running(container):
            check = subprocess.run(
                ["docker", "exec", container, "stat", "-c", "%i", "/app/playwright.config.ts"],
                text=True,
                capture_output=True,
            )
            got = (check.stdout or "").strip()
            if check.returncode == 0 and got.isdigit() and int(got) == want_ino:
                return None
        time.sleep(1)
    return f"olie-e2e Up mas playwright.config.ts ainda stale após recreate ({reason})"


def _compose_env_value(compose_dir: Path, key: str) -> str:
    env_file = compose_dir / ".env"
    if not env_file.is_file():
        return ""
    prefix = f"{key}="
    value = ""
    for line in env_file.read_text(encoding="utf-8").splitlines():
        if line.startswith(prefix):
            value = line[len(prefix) :].strip().strip("'\"")
    return value


def _container_env_value(container: str, key: str) -> str:
    cp = subprocess.run(
        ["docker", "exec", container, "printenv", key],
        text=True,
        capture_output=True,
    )
    if cp.returncode != 0:
        return ""
    return (cp.stdout or "").strip()


def ensure_olie_e2e_auth_token(ctx: Ctx) -> str | None:
    """loginAsE2EUser precisa do token; sem ele a suite cai no /auth com storageState."""
    container = f"hc-{ctx.card_id}-olie-e2e-1"
    compose_dir = Path(str(ctx.meta.get("compose_dir") or ""))
    pname = str(ctx.meta.get("compose_project") or f"hc-{ctx.card_id}")
    file_token = _compose_env_value(compose_dir, "E2E_AUTH_TOKEN") if compose_dir.is_dir() else ""
    live_token = _container_env_value(container, "E2E_AUTH_TOKEN") if _container_running(container) else ""
    if live_token:
        return None
    if not file_token:
        return (
            "E2E_AUTH_TOKEN vazio no compose .env e no container olie-e2e. "
            "Re-Open o card para o ensure mintar o token."
        )
    if not compose_dir.is_dir() or not (compose_dir / "compose.e2e-host.yml").is_file():
        return "E2E_AUTH_TOKEN no .env mas compose.e2e-host.yml ausente para recreate"
    log("[olie-e2e] force-recreate (E2E_AUTH_TOKEN ausente no container)")
    cp = subprocess.run(
        [
            "docker", "compose", "-p", pname, "up", "-d",
            "--force-recreate", "--no-deps", "olie-e2e",
        ],
        cwd=str(compose_dir),
        text=True,
        capture_output=True,
    )
    if cp.returncode != 0:
        tail = ((cp.stderr or "") + (cp.stdout or ""))[-800:]
        return f"olie-e2e recreate por token falhou: {tail}"
    for _ in range(30):
        if _container_running(container) and _container_env_value(container, "E2E_AUTH_TOKEN"):
            return None
        time.sleep(1)
    return "olie-e2e Up mas E2E_AUTH_TOKEN continua vazio após recreate"


def run_e2e(ctx: Ctx, paths: list[str], fronts_changed: bool, res: dict[str, Any]) -> None:
    specs = sorted(
        _strip_e2e_prefix(p)
        for p in paths
        if p.endswith((".spec.ts", ".spec.js")) and _is_e2e_suite_path(p)
    )
    unit_hit = _paths_touch_front_unit(paths)
    # Vitest when fronts change (sources under test) or private unit/ suite changes.
    run_unit = fronts_changed or unit_hit
    run_pw = False
    if ctx.mode == "changed":
        run_pw = bool(specs)
        if not run_unit and not run_pw:
            res.update(status="skipped", reason="nenhum spec e2e nem unit/ alterado")
            return
    else:
        if not (fronts_changed or specs or unit_hit):
            res.update(status="skipped", reason="sem front alterado nem suite front-tests")
            return
        run_pw = True
        run_unit = True

    codes: list[int] = []
    logs: list[str] = []
    steps_run: list[str] = []

    if run_unit:
        unit_log = ctx.run_dir / "olie-front-tests-unit.log"
        unit_code = run_olie_front_unit(ctx, unit_log)
        codes.append(unit_code)
        logs.append(str(unit_log))
        steps_run.append("vitest")
        res["unit_exit_code"] = unit_code
        if unit_code != 0:
            log(f"[olie-front-tests] vitest exit={unit_code}")

    suite = (os.environ.get("E2E_SUITE") or "full").strip().lower()
    if run_pw and suite in ("off", "none", "skip", "unit") and ctx.mode != "changed":
        # User asked to skip Playwright; Vitest + product lint still run above/alongside.
        res["suite"] = suite
        res["playwright_exit_code"] = 0
        log(f"[olie-front-tests] playwright skipped (E2E_SUITE={suite})")
        run_pw = False

    if run_pw:
        container = f"hc-{ctx.card_id}-olie-e2e-1"
        bind_err = ensure_olie_e2e_config_bind(ctx)
        if bind_err:
            res.update(status="error", reason=bind_err, log=logs[-1] if logs else None)
            if logs:
                res["log"] = logs[-1]
            return
        if not _container_running(container):
            res.update(
                status="error",
                reason=f"container {container} parado: o card precisa do grupo front "
                "(workvm-host-card add --group front)",
                log=logs[-1] if logs else None,
            )
            if logs:
                res["log"] = logs[-1]
            return
        token_err = ensure_olie_e2e_auth_token(ctx)
        if token_err:
            res.update(status="error", reason=token_err, log=logs[-1] if logs else None)
            if logs:
                res["log"] = logs[-1]
            return

        workers = os.environ.get("E2E_WORKERS") or _e2e_workers_from_container(container)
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
        if ctx.mode == "changed":
            argv += specs
            res["files"] = specs
        elif suite == "essential":
            argv += ["--grep", "@essential"]
            res["suite"] = "essential"
            log("[olie-front-tests] playwright suite=essential (--grep @essential)")
        elif suite == "ux":
            argv += ["--grep", "@ux"]
            res["suite"] = "ux"
            log("[olie-front-tests] playwright suite=ux (--grep @ux)")
        elif suite == "smoke":
            argv += E2E_SMOKE_SPECS
            res["files"] = list(E2E_SMOKE_SPECS)
            res["suite"] = "smoke"
            log(
                f"[olie-front-tests] playwright suite=smoke ({len(E2E_SMOKE_SPECS)} files); "
                "prefer E2E_SUITE=essential for tagged critical path"
            )
        else:
            res["suite"] = "full"
        pw_log = ctx.run_dir / "olie-e2e.log"
        res["workers"] = workers
        log(f"[olie-front-tests] playwright → {pw_log.name}")
        pw_code = run_logged(argv, pw_log)
        codes.append(pw_code)
        logs.append(str(pw_log))
        steps_run.append("playwright")
        res["playwright_exit_code"] = pw_code

    res["log"] = logs[-1] if logs else str(ctx.run_dir / "olie-front-tests.log")
    res["logs"] = logs
    res["runner"] = "+".join(steps_run) if steps_run else "front-tests"
    res["exit_code"] = next((c for c in codes if c != 0), 0)
    if any(c == 2 for c in codes):
        res["status"] = "error"
    elif any(c != 0 for c in codes):
        res["status"] = "fail"
    else:
        res["status"] = "pass"


def _tv_e2e_urls(meta: dict[str, Any], name: str) -> tuple[str, str]:
    """Host-card DNS from meta.json (same origin as NEXT_PUBLIC_API_URL).

    Prefer `front_dns`/`api_dns` over `*_url` ports: Playwright on host network
    opening :24901 while the Next bundle calls api.*.olie.localhost is cross-origin
    → login waitForResponse timeouts and auth smoke flakes.
    """
    api = str(meta.get("api_dns") or meta.get("api_url") or "http://127.0.0.1:8000")
    if name == "televisao-meet-front-e2e":
        port_base = meta.get("port_base")
        card_meet = (
            f"http://127.0.0.1:{int(port_base) + 2}"
            if port_base is not None
            else "http://127.0.0.1:3001"
        )
        base = str(
            os.environ.get("E2E_BASE_URL")
            or meta.get("meet_front_url")
            or card_meet
        )
    else:
        base = str(meta.get("front_dns") or meta.get("front_url") or "http://127.0.0.1:3000")
    return base, api


def _tv_e2e_container_candidates(card_id: str, name: str) -> list[str]:
    return [f"hc-{card_id}-{name}-1", f"{name}-1", name]


def _tv_api_container(ctx: Ctx) -> str:
    """Backend container for e2e seed scripts (artisan tinker)."""
    hc = f"hc-{ctx.card_id}-backend-1"
    if _container_running(hc):
        return hc
    if _container_running("televisao-backend"):
        return "televisao-backend"
    return hc


def ensure_tv_db_seed(ctx: Ctx) -> str | None:
    """Run DatabaseSeeder when the card DB has no users.

    setup.sh skips db:seed when shared `storage/app/.docker_initialized` exists,
    so a new host-card database stays empty and e2e seed scripts fail.
    """
    container = _tv_api_container(ctx)
    if not _container_running(container):
        return f"API container ausente ({container})"
    count_cp = subprocess.run(
        [
            "docker", "exec", container,
            "php", "artisan", "tinker", "--execute",
            r"echo \App\Models\User::count();",
        ],
        text=True,
        capture_output=True,
    )
    raw = (count_cp.stdout or "").strip().splitlines()
    users = next((ln for ln in reversed(raw) if ln.isdigit()), "0")
    if int(users) > 0:
        log(f"[televisao-api] DB já tem {users} users — skip db:seed")
        return None
    log(f"[televisao-api] DB sem users — php artisan db:seed ({container})")
    seed_cp = subprocess.run(
        [
            "docker", "exec", container,
            "php", "artisan", "db:seed", "--force", "--no-interaction",
        ],
        text=True,
        capture_output=True,
    )
    if seed_cp.returncode != 0:
        tail_err = ((seed_cp.stderr or "") + (seed_cp.stdout or ""))[-800:]
        return f"db:seed falhou em {container}: {tail_err}"
    return None


def _http_ok(url: str) -> bool:
    cp = subprocess.run(
        ["curl", "-fsS", "--connect-timeout", "2", "-o", "/dev/null", url],
        text=True,
        capture_output=True,
    )
    return cp.returncode == 0


def _set_env_key(path: Path, key: str, value: str) -> None:
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    prefix = f"{key}="
    replaced = False
    out: list[str] = []
    for line in lines:
        if line.startswith(prefix):
            out.append(prefix + value)
            replaced = True
        else:
            out.append(line)
    if not replaced:
        out.append(prefix + value)
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def ensure_tv_meet_front(ctx: Ctx) -> str | None:
    """Start the card meet-front on port_base+2 when the meet suite runs.

    Ensure used to leave meet-front stopped. The suite then required login :3001,
    which is closed on a host-card that never started that process.
    """
    base, _api = _tv_e2e_urls(ctx.meta, "televisao-meet-front-e2e")
    probe = base.rstrip("/") + "/"
    pname = str(ctx.meta.get("compose_project") or f"hc-{ctx.card_id}")
    meet_ctr = f"{pname}-meet-front-1"
    env_ready = False
    if _http_ok(probe):
        cur = subprocess.run(
            ["docker", "exec", meet_ctr, "printenv", "VITE_STUN_URL"],
            text=True,
            capture_output=True,
        )
        env_ready = cur.returncode == 0 and bool((cur.stdout or "").strip())
        if env_ready:
            return None

    compose_dir = Path(str(ctx.meta.get("compose_dir") or ""))
    if not compose_dir.is_dir():
        return f"meet-front ausente em {base} (compose_dir ausente)"

    src = ROOT / "televisao" / "sandbox" / "compose.host.yml"
    if src.is_file():
        shutil.copyfile(src, compose_dir / "compose.yaml")

    port_base = int(ctx.meta.get("port_base") or 0)
    meet_src = git_root() / "televisao" / "televisao-meet-front"
    card_meet = ctx.wt_root / "televisao-meet-front"
    if (card_meet / "package.json").is_file():
        meet_src = card_meet
    if not (meet_src / "package.json").is_file():
        return f"televisao-meet-front ausente em {meet_src}"

    env_file = compose_dir / ".env"
    _set_env_key(env_file, "SB_MEET_FRONT", str(meet_src))
    _set_env_key(env_file, "SB_PORT_MEET", str(port_base + 2))
    _set_env_key(env_file, "E2E_MEET_BASE_URL", f"http://127.0.0.1:{port_base + 2}")

    log(f"[televisao-meet-front] compose up -d meet-front (-p {pname} @ {compose_dir})")
    cp = subprocess.run(
        [
            "docker", "compose", "-p", pname, "up", "-d", "--no-deps",
            "--force-recreate", "meet-front",
        ],
        cwd=str(compose_dir),
        text=True,
        capture_output=True,
    )
    if cp.returncode != 0:
        tail_err = ((cp.stderr or "") + (cp.stdout or ""))[-800:]
        return f"meet-front compose up falhou: {tail_err}"

    for _ in range(90):
        if _http_ok(probe):
            return None
        time.sleep(2)
    return f"meet-front não respondeu em {base}"


def ensure_tv_e2e_container(ctx: Ctx, name: str, e2e_dir: Path) -> str | None:
    """Bring up per-card televisao-*-e2e on the host-card compose project.

    Service lives in `compose.e2e-host.yml` → `hc-<id>-televisao-*-e2e-1`
    (same idea as olie-e2e). Legacy fixed names (`televisao-front-e2e`) are
    only a fallback for the login stack.
    """
    candidates = _tv_e2e_container_candidates(ctx.card_id, name)
    base, api = _tv_e2e_urls(ctx.meta, name)
    running = next((c for c in candidates if _container_running(c)), None)
    if running:
        cur = subprocess.run(
            ["docker", "exec", running, "printenv", "E2E_BASE_URL"],
            text=True,
            capture_output=True,
        )
        want = base if name != "televisao-meet-front-e2e" else base
        if (cur.stdout or "").strip() == want:
            return running
        log(f"[{name}] E2E_BASE_URL drift ({(cur.stdout or '').strip()!r} → {want}) — recreate")

    (e2e_dir / "test-results").mkdir(parents=True, exist_ok=True)
    (e2e_dir / "playwright-report").mkdir(parents=True, exist_ok=True)

    compose_dir = Path(str(ctx.meta.get("compose_dir") or ""))
    pname = str(ctx.meta.get("compose_project") or f"hc-{ctx.card_id}")
    service = name  # televisao-front-e2e | televisao-meet-front-e2e
    if compose_dir.is_dir() and (compose_dir / "compose.e2e-host.yml").is_file():
        env = {**os.environ, "E2E_BASE_URL": base, "E2E_API_URL": api}
        if name == "televisao-meet-front-e2e":
            env["E2E_MEET_BASE_URL"] = base
        log(f"[{name}] compose up -d {service} (-p {pname} @ {compose_dir})")
        cp = subprocess.run(
            [
                "docker", "compose", "-p", pname, "up", "-d", "--build",
                "--force-recreate", "--no-deps", service,
            ],
            cwd=str(compose_dir),
            env=env,
            text=True,
            capture_output=True,
        )
        if cp.returncode != 0:
            tail_err = ((cp.stderr or "") + (cp.stdout or ""))[-800:]
            log(f"[{name}] card compose up falhou: {tail_err}")
            return None
    else:
        # Login / sem host-card: compose da suíte (container_name fixo).
        compose = e2e_dir / "docker-compose.yml"
        if not compose.is_file():
            compose = e2e_dir / "compose.yml"
        if not compose.is_file():
            return None
        env = {**os.environ, "E2E_BASE_URL": base, "E2E_API_URL": api}
        env.pop("COMPOSE_FILE", None)
        log(f"[{name}] docker compose up -d (legacy suite @ {e2e_dir})")
        cp = subprocess.run(
            ["docker", "compose", "up", "-d", "--build", "--force-recreate", "--remove-orphans"],
            cwd=str(e2e_dir),
            env=env,
            text=True,
            capture_output=True,
        )
        if cp.returncode != 0:
            tail_err = ((cp.stderr or "") + (cp.stdout or ""))[-800:]
            log(f"[{name}] compose up falhou: {tail_err}")
            return None

    for _ in range(45):
        running = next((c for c in candidates if _container_running(c)), None)
        if running:
            return running
        time.sleep(1)
    return None


def _tv_suite_key(kind: str) -> str:
    return "meet" if kind == "e2e_tv_meet" else "front"


def _tv_paths_touch_unit(paths: list[str], prefix: str) -> bool:
    for p in paths:
        rel = p[len(prefix) :] if p.startswith(prefix) else p
        if rel.startswith("unit/") or rel in ("package.json", "package-lock.json"):
            return True
    return False


def run_tv_front_unit(ctx: Ctx, kind: str, log_path: Path) -> int:
    """Vitest unit/component against televisao-front or meet-front sources."""
    suite = _tv_suite_key(kind)
    suite_dir = resolve_tv_front_unit_suite(ctx.wt_root, suite)
    fronts = resolve_tv_fronts_dir(ctx.wt_root, suite)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    folder = "televisao-meet-front-e2e" if suite == "meet" else "televisao-front-e2e"
    if not (suite_dir / "package.json").is_file():
        log_path.write_text(f"{folder} package.json ausente\n", encoding="utf-8")
        return 2
    Path(CACHE_ROOT / "npm").mkdir(parents=True, exist_ok=True)
    cmd = build_tv_front_unit_cmd(suite_dir, fronts, suite, cache_root=CACHE_ROOT)
    log(f"[{folder}] vitest unit → {log_path.name}")
    return run_logged(cmd, log_path)


def run_e2e_tv(
    ctx: Ctx,
    name: str,
    kind: str,
    paths: list[str],
    fronts_changed: bool,
    res: dict[str, Any],
) -> None:
    """Vitest + Playwright for televisao-*-e2e private suites."""
    prefix = TV_FRONT_E2E_PREFIX if kind == "e2e_tv_front" else TV_MEET_E2E_PREFIX
    # paths are relative to the e2e package root when git_dir is the package itself.
    specs = sorted(
        p for p in paths
        if p.endswith((".spec.ts", ".spec.js")) and not p.startswith("../")
    )
    # Also accept meta-relative paths if the scan was on git/
    specs += sorted(
        p[len(prefix):] for p in paths if p.startswith(prefix) and p.endswith((".spec.ts", ".spec.js"))
    )
    specs = sorted(set(specs))
    unit_hit = _tv_paths_touch_unit(paths, prefix)
    run_unit = fronts_changed or unit_hit
    run_pw = False
    if ctx.mode == "changed":
        run_pw = bool(specs)
        if not run_unit and not run_pw:
            res.update(status="skipped", reason="nenhum spec e2e nem unit/ alterado")
            return
    else:
        if not (fronts_changed or specs or unit_hit):
            res.update(status="skipped", reason="sem front alterado nem suite front-tests")
            return
        run_pw = True
        run_unit = True

    codes: list[int] = []
    logs: list[str] = []
    if run_unit:
        unit_log = ctx.run_dir / f"{name}-unit.log"
        unit_code = run_tv_front_unit(ctx, kind, unit_log)
        codes.append(unit_code)
        logs.append(str(unit_log))
        res["unit_exit_code"] = unit_code
        if unit_code != 0:
            log(f"[{name}] vitest exit={unit_code}")

    suite_env = (os.environ.get("E2E_SUITE") or "full").strip().lower()
    if run_pw and suite_env in ("off", "none", "skip", "unit") and ctx.mode != "changed":
        res["suite"] = suite_env
        res["playwright_exit_code"] = 0
        log(f"[{name}] playwright skipped (E2E_SUITE={suite_env})")
        run_pw = False

    if not run_pw:
        if any(c == 2 for c in codes):
            res["status"] = "error"
        elif any(c != 0 for c in codes):
            res["status"] = "fail"
        else:
            res["status"] = "pass"
        res["log"] = logs[-1] if logs else str(ctx.run_dir / f"{name}.log")
        res["runner"] = "vitest+playwright"
        return

    e2e_dir = resolve_repo_dir(ctx.project, ctx.wt_root, name, kind)
    seed_err = ensure_tv_db_seed(ctx)
    if seed_err:
        res.update(status="error", reason=seed_err)
        if logs:
            res["logs"] = logs
            res["log"] = logs[-1]
            res["runner"] = "vitest+playwright"
        return
    if kind == "e2e_tv_meet":
        meet_err = ensure_tv_meet_front(ctx)
        if meet_err:
            res.update(status="error", reason=meet_err)
            if logs:
                res["logs"] = logs
                res["log"] = logs[-1]
                res["runner"] = "vitest+playwright"
            return
    container = ensure_tv_e2e_container(ctx, name, e2e_dir)
    if not container:
        res.update(
            status="error",
            reason=(
                f"container e2e ausente ({name}); "
                "ensure/compose up falhou — veja E2E_COMPOSE_DIRS / Docker"
            ),
        )
        if logs:
            res["logs"] = logs
            res["log"] = logs[-1]
            res["runner"] = "vitest+playwright"
        return

    # Prefer WORKVM_TV_E2E_WORKERS / E2E_WORKERS; default 12 (menu Tests).
    workers = (
        os.environ.get("WORKVM_TV_E2E_WORKERS")
        or os.environ.get("E2E_WORKERS")
        or "12"
    )
    base, api = _tv_e2e_urls(ctx.meta, name)
    api_ctr = _tv_api_container(ctx)
    run_sh = e2e_dir / "run.sh"
    log_path = ctx.run_dir / f"{name}.log"
    res["log"] = str(log_path)
    res["runner"] = "playwright"
    res["workers"] = workers

    # Official path is ./run.sh (seeds E2E_* + chromium). Bare docker exec
    # skipped seeds → mass "E2E_* is required" / empty-login flakes.
    if run_sh.is_file():
        env = {**os.environ}
        env.pop("COMPOSE_FILE", None)
        env.update(
            {
                "E2E_BASE_URL": base,
                "E2E_API_URL": api,
                "E2E_API_CONTAINER": api_ctr,
                "E2E_WORKERS": str(workers),
                # Container already up with card URLs from ensure_tv_e2e_container.
                "E2E_SKIP_COMPOSE": "1",
                # Per-card compose project/service (hc-<id>-televisao-*-e2e-1).
                "E2E_COMPOSE_PROJECT": str(
                    ctx.meta.get("compose_project") or f"hc-{ctx.card_id}"
                ),
                "E2E_COMPOSE_SERVICE": name,
            }
        )
        argv = ["bash", str(run_sh)]
        if ctx.mode == "changed":
            argv += specs
            res["files"] = specs
        log(f"[{name}] via run.sh (API={api_ctr} BASE={base})")
        code = run_logged(argv, log_path, env=env, cwd=e2e_dir)
    else:
        argv = [
            "docker", "exec", "-u", "pwuser", "-w", "/app", container,
            "npx", "playwright", "test", "--project=chromium",
        ]
        if workers:
            argv += ["--workers", str(workers)]
        if ctx.mode == "changed":
            argv += specs
            res["files"] = specs
        code = run_logged(argv, log_path)

    codes.append(code)
    logs.append(str(log_path))
    res["playwright_exit_code"] = code
    res["exit_code"] = next((c for c in codes if c != 0), 0)
    res["log"] = logs[-1]
    res["runner"] = "vitest+playwright"
    if any(c == 2 for c in codes):
        res["status"] = "error"
    elif any(c != 0 for c in codes):
        res["status"] = "fail"
    else:
        res["status"] = "pass"


def run_opbed_front(ctx: Ctx, repo_dir: Path, paths: list[str], res: dict[str, Any]) -> None:
    """Lint + Vitest + Playwright do opbed-frontend no container host-card."""
    container = f"hc-{ctx.card_id}-frontend-1"
    log_path = ctx.run_dir / "opbed-frontend.log"
    res["log"] = str(log_path)
    res["runner"] = "opbed_front"
    if not _container_running(container):
        res.update(
            status="error",
            reason=f"container {container} parado; abra/ensure o Opbed ou suba o stack",
        )
        return

    lint_paths = [p for p in paths if p.endswith(LINT_EXT)]
    unit_paths = [
        p for p in paths
        if p.endswith((".ts", ".tsx")) and (p.startswith("src/tests/") or p.endswith(".test.ts") or p.endswith(".test.tsx"))
    ]
    e2e_paths = [p for p in paths if p.startswith("tests/e2e/") and p.endswith(".spec.ts")]

    steps: list[str] = []
    if ctx.mode == "changed":
        if lint_paths:
            quoted = " ".join(shlex.quote(p) for p in lint_paths)
            steps.append(f"bunx eslint {quoted}")
        if unit_paths:
            quoted = " ".join(shlex.quote(p) for p in unit_paths)
            steps.append(f"bunx vitest related --run --passWithNoTests {quoted}")
        if e2e_paths:
            quoted = " ".join(shlex.quote(p) for p in e2e_paths)
            steps.append("bunx playwright install chromium")
            steps.append(f"bunx playwright test {quoted}")
        if not steps:
            res.update(status="skipped", reason="nada a rodar no modo changed")
            return
        res["files"] = lint_paths + unit_paths + e2e_paths
    else:
        steps = [
            "bun run lint",
            "bun run test --run",
            "bunx playwright install chromium",
            "bunx playwright test",
        ]

    script = " && ".join(steps)
    argv = [
        "docker", "exec", "-w", "/srv",
        "-e", "E2E_BASE_URL=http://127.0.0.1:3000",
        "-e", "PLAYWRIGHT_BROWSERS_PATH=/ms-playwright",
        container, "sh", "-c", script,
    ]
    code = run_logged(argv, log_path)
    res["exit_code"] = code
    if code == 0:
        res["status"] = "pass"
    elif code in (2, 125, 126, 127):
        res.update(status="error", reason="ambiente: bun/playwright no frontend falhou (veja o log)")
    else:
        res["status"] = "fail"


def run_repos(ctx: Ctx) -> list[dict[str, Any]]:
    repos_table = PROJECT_REPOS[ctx.project]
    info: dict[str, dict[str, Any]] = {}
    for name, base, kind in repos_table:
        git_dir = resolve_repo_dir(ctx.project, ctx.wt_root, name, kind)
        res: dict[str, Any] = {"name": name, "runner": kind, "status": "skipped", "reason": ""}
        info[name] = {"res": res, "git_dir": git_dir, "kind": kind, "paths": []}
        is_e2e = kind.startswith("e2e")
        if not (_has_git(git_dir) or (is_e2e and _has_pkg(git_dir))):
            res["reason"] = "clone ausente no card"
            continue
        paths, err = changed_paths(git_dir, base, base_required=not is_e2e)
        if err:
            res.update(status="error", reason=err)
            continue
        if kind == "e2e":
            paths = [p for p in paths if _is_e2e_suite_path(p)]
        elif kind == "e2e_tv_front":
            # When scanning the package root, keep all; when scanning git/, filter prefix.
            if git_dir.name == "git":
                paths = [p for p in paths if p.startswith(TV_FRONT_E2E_PREFIX)]
        elif kind == "e2e_tv_meet":
            if git_dir.name == "git":
                paths = [p for p in paths if p.startswith(TV_MEET_E2E_PREFIX)]
        res["changed_count"] = len(paths)
        res["tip"], res["dirty"] = tip_and_dirty(git_dir) if (git_dir / ".git").exists() else ("", False)
        info[name]["paths"] = paths
        if not paths and not is_e2e:
            res["reason"] = "repo não alterado pelo card"

    if ctx.project == "olie":
        fronts_changed = bool(info.get("olie-fronts", {}).get("paths"))
    elif ctx.project == "televisao":
        fronts_changed = bool(info.get("televisao-front", {}).get("paths")) or bool(
            info.get("televisao-meet-front", {}).get("paths")
        )
    elif ctx.project == "opbed":
        fronts_changed = bool(info.get("opbed-frontend", {}).get("paths"))
    else:
        fronts_changed = bool(info.get("locav-front", {}).get("paths"))

    for name, base, kind in repos_table:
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
        # e2e may still run when fronts changed even with empty e2e paths
        if kind.startswith("e2e") and not paths and not fronts_changed:
            res["reason"] = "repo não alterado pelo card"
            log(f"[{name}] skipped: {res['reason']}")
            continue
        started = time.time()
        if kind == "pest":
            fingerprint = (
                worktree_fingerprint(repo_dir) if (repo_dir / ".git").exists() else ""
            )
            res["fingerprint"] = fingerprint
            api_name = pest_api_name(ctx.project)
            prev = previous_full_pest_pass(ctx.run_dir.parent, api_name)
            force = os.environ.get("WORKVM_TESTS_FORCE_PEST") == "1"
            if (
                ctx.mode == "full"
                and not force
                and pest_pass_reusable(
                    prev,
                    tip=str(res.get("tip") or ""),
                    dirty=bool(res.get("dirty")),
                    fingerprint=fingerprint,
                )
            ):
                reuse_previous_pest_pass(prev or {}, res, fingerprint)
                log(f"[{name}] skip Pest: {PEST_REUSE_REASON}")
            else:
                if prev and ctx.mode == "full" and not force:
                    why = pest_reuse_block_reason(
                        prev,
                        tip=str(res.get("tip") or ""),
                        dirty=bool(res.get("dirty")),
                        fingerprint=fingerprint,
                        force=force,
                        mode=ctx.mode,
                    )
                    log(f"[{name}] Pest de novo: {why}")
                log(f"[{name}] rodando ({kind}, {len(paths)} arquivo(s) alterado(s))...")
                run_pest(ctx, repo_dir, paths, res)
                res["fingerprint"] = fingerprint
        else:
            log(f"[{name}] rodando ({kind}, {len(paths)} arquivo(s) alterado(s))...")
            if kind == "e2e":
                run_e2e(ctx, paths, fronts_changed, res)
            elif kind in ("e2e_tv_front", "e2e_tv_meet"):
                front_key = "televisao-front" if kind == "e2e_tv_front" else "televisao-meet-front"
                run_e2e_tv(ctx, name, kind, paths, bool(info.get(front_key, {}).get("paths")), res)
            elif kind in ("bun_lint", "biome", "bun_test"):
                run_bun_cmd(ctx, name, repo_dir, paths, res, kind)
            elif kind == "opbed_front":
                run_opbed_front(ctx, repo_dir, paths, res)
            else:
                run_node(ctx, kind, name, repo_dir, paths, res)
        res["duration_s"] = round(time.time() - started, 1)
        if res["status"] in ("fail", "error"):
            res["tail"] = tail(Path(res["log"])) if res.get("log") else []
        suffix = f" — {res['reason']}" if res.get("reason") else ""
        log(f"[{name}] {res['status']} ({res['duration_s']}s){suffix}")
    return [info[n]["res"] for n, _, _ in repos_table]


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

    if args.project not in PROJECT_REPOS:
        log(f"tests: projeto sem runners: {args.project} (olie|locav|televisao|opbed)")
        return 1
    try:
        meta = json.loads(Path(args.meta).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        log(f"tests: meta.json ilegível: {e}")
        return 1
    if shutil.which("git") is None:
        log("tests: git ausente")
        return 1
    align_shared_branches(args.project, args.code)

    data_dir = Path(args.data_dir)
    safe = re.sub(r"[^a-z0-9._-]+", "_", args.code.lower())
    out_root = data_dir / "tests" / args.project / safe
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    run_dir = out_root / stamp
    run_dir.mkdir(parents=True, exist_ok=True)

    ctx = Ctx(args, meta, run_dir, data_dir)
    repos = run_repos(ctx)
    status, action = aggregate(repos)

    api_name = pest_api_name(args.project)
    api = next((r for r in repos if r["name"] == api_name), {})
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
