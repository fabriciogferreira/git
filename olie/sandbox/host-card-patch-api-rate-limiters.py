#!/usr/bin/env python3
"""Host-card only: raise login/magic-link RateLimiters in the api-main worktree.

Problema: POST /login/identify usa throttle:magic-link (10/min/IP) e login usa
8/min. Suite Playwright com N workers no mesmo IP → 429; Continuar não avança
e cada teste queima dezenas de segundos. frames.rate_limit_per_minute só afeta
throttle:api.

Não pode ir no PR do api-main — este script remenda o worktree do card e marca
skip-worktree para o Finalize/commit do produto não levar o arquivo.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import subprocess
import sys

MARKER = "HOSTCARD_E2E_RATE_LIMIT"

LOGIN_BLOCK = re.compile(
    r"RateLimiter::for\(\s*'login'\s*,\s*function\s*\(Request\s+\$request\)\s*\{.*?"
    r"return Limit::perMinute\(\s*[^)]+\)->by\(\$request->user\(\)\?->id\s*\?:\s*\$request->ip\(\)\);\s*"
    r"\}\);",
    re.S,
)

MAGIC_BLOCK = re.compile(
    r"RateLimiter::for\(\s*'magic-link'\s*,\s*function\s*\(Request\s+\$request\)\s*\{.*?"
    r"return Limit::perMinute\(\s*[^)]+\)->by\(\s*'magic-link:'\s*\.\s*\$request->ip\(\)\);\s*"
    r"\}\);",
    re.S,
)

# Defaults = product (8 / 10). Host-card e2e raises via env on the *http*
# service only (compose.host-card-shared-data). Pest runs in *app* and must
# keep prod defaults — otherwise LoginIdentify/MagicLink 429 tests get 200.
LOGIN_REPL = f"""RateLimiter::for('login', function (Request $request) {{
            // {MARKER}: host-card e2e (N workers, same IP). Not for product PR.
            $max = max(1, (int) env('LOGIN_THROTTLE_PER_MINUTE', 8));

            return Limit::perMinute($max)->by($request->user()?->id ?: $request->ip());
        }});"""

MAGIC_REPL = f"""RateLimiter::for('magic-link', function (Request $request) {{
            // {MARKER}: also backs POST /login/identify. Not for product PR.
            $max = max(1, (int) env('MAGIC_LINK_THROTTLE_PER_MINUTE', 10));

            return Limit::perMinute($max)->by('magic-link:'.$request->ip());
        }});"""


def git(cwd: pathlib.Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=False, capture_output=True)


def apply(api_main: pathlib.Path) -> int:
    path = api_main / "app/Providers/RouteServiceProvider.php"
    if not path.is_file():
        print(f"missing {path}", file=sys.stderr)
        return 1

    text = path.read_text(encoding="utf-8")
    if MARKER in text:
        # Older patch used env default 10000 — that poisoned Pest on `app`.
        fixed = text.replace(
            "env('LOGIN_THROTTLE_PER_MINUTE', 10000)",
            "env('LOGIN_THROTTLE_PER_MINUTE', 8)",
        ).replace(
            "env('MAGIC_LINK_THROTTLE_PER_MINUTE', 10000)",
            "env('MAGIC_LINK_THROTTLE_PER_MINUTE', 10)",
        )
        if fixed != text:
            path.write_text(fixed, encoding="utf-8")
            print("updated throttle env defaults to product 8/10")
        else:
            print("already patched")
        git(api_main, "update-index", "--skip-worktree", "app/Providers/RouteServiceProvider.php")
        return 0

    new, n_login = LOGIN_BLOCK.subn(LOGIN_REPL, text, count=1)
    new, n_magic = MAGIC_BLOCK.subn(MAGIC_REPL, new, count=1)
    if n_login != 1 or n_magic != 1:
        print(
            f"patch failed (login={n_login} magic-link={n_magic}); file shape changed?",
            file=sys.stderr,
        )
        return 1

    path.write_text(new, encoding="utf-8")
    git(api_main, "update-index", "--skip-worktree", "app/Providers/RouteServiceProvider.php")
    print(f"patched {path}")
    return 0


def restore(api_main: pathlib.Path) -> int:
    rel = "app/Providers/RouteServiceProvider.php"
    git(api_main, "update-index", "--no-skip-worktree", rel)
    git(api_main, "checkout", "--", rel)
    print(f"restored {rel}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("api_main", type=pathlib.Path)
    p.add_argument("--restore", action="store_true")
    args = p.parse_args()
    api = args.api_main.resolve()
    return restore(api) if args.restore else apply(api)


if __name__ == "__main__":
    raise SystemExit(main())
