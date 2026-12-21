#!/usr/bin/env python3
"""Host-card only: rewrite api-main Runtime docs to the card PHP container.

Problema: CLAUDE.md e o overlay Cursor mandam `docker exec olie-api-main`.
No host-card esse container não existe — o PHP é `hc-<id>-app-1`. O agente
segue o texto injetado e o comando falha.

Não pode ir no PR do api-main — este script remenda o worktree do card.
CLAUDE.md é tracked: skip-worktree. `.cursor/rules/*.mdc` já é gitignored.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

MARKER = "HOSTCARD_RUNTIME"

CLAUDE_RUNTIME = re.compile(
    r"## Runtime & Commands\n.*?(?=\n## Architecture:)",
    re.S,
)

MDC_RUNTIME = re.compile(
    r"## Runtime\n.*?(?=\n## Non-negotiables)",
    re.S,
)

TESTING_RUN = re.compile(
    r"Run via:\n\n`[^`]+`",
    re.S,
)


def git(cwd: pathlib.Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=False, capture_output=True)


def skip_if_tracked(api_main: pathlib.Path, rel: str) -> None:
    tracked = subprocess.run(
        ["git", "ls-files", "--error-unmatch", rel],
        cwd=api_main,
        check=False,
        capture_output=True,
    )
    if tracked.returncode == 0:
        git(api_main, "update-index", "--skip-worktree", rel)


def infer_card(api_main: pathlib.Path) -> tuple[pathlib.Path, dict] | None:
    worktree = api_main.parent
    card_dir = worktree.parent
    if worktree.name != "worktree" or api_main.name != "api-main":
        return None
    meta_path = card_dir / "meta.json"
    if not meta_path.is_file():
        return None
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if meta.get("project") != "olie":
        return None
    card_id = meta.get("id") or card_dir.name
    code = meta.get("code")
    if not card_id or not code:
        return None
    meta["id"] = card_id
    meta["code"] = code
    return card_dir, meta


def card_containers(card_id: str) -> dict[str, str]:
    return {
        "app": f"hc-{card_id}-app-1",
        "http": f"hc-{card_id}-http-1",
        "front": f"hc-{card_id}-front-management-1",
        "e2e": f"hc-{card_id}-olie-e2e-1",
    }


def container_map_md(card_id: str) -> str:
    c = card_containers(card_id)
    return f"""Card containers (`hc-{{id}}-…`; do **not** `docker ps` to discover them):

| Service | Container | Use |
| --- | --- | --- |
| `app` | `{c["app"]}` | artisan, Composer, Pest, PHP logs |
| `http` | `{c["http"]}` | nginx + php-fpm; API access log (`docker logs`) |
| `front-management` | `{c["front"]}` | Vite do management |
| `olie-e2e` | `{c["e2e"]}` | Playwright |

`sb-mut-*` / `sb-cov-*` are manager Mutation/Coverage sandboxes, not the card app. Access log is on `http`, not `app`, `web`, or a container named nginx. Shared data: `hc-olie-data`. DNS: `*.{{slug}}.olie.localhost`.
"""


def pest_bin(card_dir: pathlib.Path) -> str:
    candidate = card_dir / "worktree" / "git" / "bin" / "workvm-host-card-pest"
    if candidate.is_file():
        return str(candidate)
    live = pathlib.Path.home() / "git" / "bin" / "workvm-host-card-pest"
    if live.is_file():
        return str(live)
    return str(candidate)


def claude_runtime(container: str, pest: str, code: str, card_id: str) -> str:
    return f"""## Runtime & Commands

<!-- {MARKER}: host-card local rewrite. Do not commit. -->

This worktree runs on a **host-card**, not the WorkVM. The PHP container is `{container}` (compose service `app`). Do **not** use `olie-api-main`.

Always prefix PHP/artisan/composer commands with `docker exec {container}`:

```bash
docker exec {container} php artisan <cmd>          # artisan
docker exec {container} composer <cmd>             # composer
docker exec {container} vendor/bin/pint --dirty --format agent   # lint
```

Tests — prefer the host-card Pest wrapper (uses `testing_*`, not the card API DB):

```bash
{pest} --project olie --code {code} -- --compact                # full suite
{pest} --project olie --code {code} -- -p                       # parallel
{pest} --project olie --code {code} -- --compact --filter=X     # single test
```

{container_map_md(card_id)}
Other services live on this card's compose (`hc-…`) and shared data (`hc-olie-data`), not the VM names (`olie-horizon`, `olie-mysql`, `olie-mailhog`, `olie-web`, …). Host-card DNS is `*.{{slug}}.olie.localhost`.
"""


def mdc_runtime(container: str, pest: str, code: str, card_id: str) -> str:
    c = card_containers(card_id)
    return f"""## Runtime

<!-- {MARKER}: host-card local rewrite. Do not commit. -->

PHP/Artisan/Composer:

`docker exec {container} <command>`

Tests — prefer the host-card Pest wrapper:

`{pest} --project olie --code {code} -- --compact --filter=X`

Card containers: `app` `{c["app"]}`; `http` `{c["http"]}` (API access log); `front-management` `{c["front"]}`; `olie-e2e` `{c["e2e"]}`. Do not `docker ps` to discover them. Do not use `web`, nginx-named, or `olie-*` VM containers.

Do not run bare `php artisan` on the host. Do not use `olie-api-main` (VM container name).
"""


def patch_claude(path: pathlib.Path, container: str, pest: str, code: str, card_id: str) -> int:
    if not path.is_file():
        print(f"missing {path}", file=sys.stderr)
        return 1
    text = path.read_text(encoding="utf-8")
    new, n = CLAUDE_RUNTIME.subn(claude_runtime(container, pest, code, card_id), text, count=1)
    if n != 1:
        print("CLAUDE.md runtime section not found; file shape changed?", file=sys.stderr)
        return 1
    if new != text:
        path.write_text(new, encoding="utf-8")
        print(f"patched {path}")
    else:
        print(f"already patched {path}")
    return 0


def patch_olie_project(path: pathlib.Path, container: str, pest: str, code: str, card_id: str) -> None:
    if not path.is_file():
        return
    text = path.read_text(encoding="utf-8")
    new, n = MDC_RUNTIME.subn(mdc_runtime(container, pest, code, card_id), text, count=1)
    if n != 1:
        new = text.replace("docker exec olie-api-main <command>", f"docker exec {container} <command>")
        new = new.replace("olie-api-main", container)
    if new != text:
        path.write_text(new, encoding="utf-8")
        print(f"patched {path}")


def patch_testing(path: pathlib.Path, pest: str, code: str, container: str) -> None:
    if not path.is_file():
        return
    text = path.read_text(encoding="utf-8")
    repl = f"Run via:\n\n`{pest} --project olie --code {code} -- --compact --filter=X`"
    new, n = TESTING_RUN.subn(repl, text, count=1)
    if n != 1:
        new = text.replace(
            "docker exec olie-api-main php artisan test --compact --filter=X",
            f"{pest} --project olie --code {code} -- --compact --filter=X",
        )
        new = new.replace("olie-api-main", container)
    if MARKER not in new:
        new = new.rstrip() + f"\n\n<!-- {MARKER}: host-card local rewrite. Do not commit. -->\n"
    if new != text:
        path.write_text(new, encoding="utf-8")
        print(f"patched {path}")


def apply(api_main: pathlib.Path) -> int:
    inferred = infer_card(api_main)
    if inferred is None:
        print("skip: not an olie host-card api-main worktree")
        return 0
    card_dir, meta = inferred
    card_id = str(meta["id"])
    container = card_containers(card_id)["app"]
    pest = pest_bin(card_dir)
    code = str(meta["code"])

    rc = patch_claude(api_main / "CLAUDE.md", container, pest, code, card_id)
    if rc != 0:
        return rc
    skip_if_tracked(api_main, "CLAUDE.md")

    patch_olie_project(
        api_main / ".cursor" / "rules" / "olie-project.mdc",
        container,
        pest,
        code,
        card_id,
    )
    patch_testing(
        api_main / ".cursor" / "rules" / "testing.mdc",
        pest,
        code,
        container,
    )
    return 0


def restore(api_main: pathlib.Path) -> int:
    rel = "CLAUDE.md"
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
