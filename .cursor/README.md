# `.cursor` deste meta-repo

Contexto do agente quando o workspace é `~/git` (ou o `git/` do host-card).

**alwaysApply** = entra em todo chat. O resto só com `globs` (arquivo no contexto) ou descrição (agent-requested).

## alwaysApply (manter curto)

| Rule | Problema que evita |
| --- | --- |
| `purpose.mdc` | Tratar este repo como app / misturar rules de produto no meta |
| `why-it-exists.mdc` | Mudança sem o motivo (`HISTORICO.md`) |
| `stop-on-broken-tooling.mdc` | Engolir falha de tooling / atrito recorrente |
| `host-card-open-code-required.mdc` | `open olie` sem CODE / não rodar o CLI |
| `host-card-meta-repo-path.mdc` | Editar `~/git` bare em vez do worktree do card |
| `prompt-templates-hands-off.mdc` | Suajar `{{ code }}` nos templates |
| `olie-docs-hands-off.mdc` | Mexer em `olie/docs` |
| `commit-push-no-edit.mdc` | Editar/replicar antes de “só comitar” |

## Situacionais (`alwaysApply: false`)

| Rule | Quando carrega |
| --- | --- |
| `layout.mdc` | `bin/` `lib/` `systemd/` `actions/` `mcps/` `project.conf` … |
| `meta-repo.mdc` | bootstrap MCP/cursor/patch (`lib/cursor.sh`, `mcps/`, `project-setup`, …) |
| `local-recaptcha-bypass.mdc` | e2e / `.env` api-main / `host.md` CAPTCHA |
| `olie-dev-funnel-steps.mdc` | board/funnel DOP, cards, pre-qa |
| `host-card-e2e-path.mdc` | `olie-e2e` / prompts e2e |
| `shell.mdc` | `**/*.sh` |
| `overlays.mdc` | `*/overlay` / `.config` |
| `opbed-prompts.mdc` | prompts olie/locav/tv/opbed |

## Skills

`skills/sync-git-dotconfig` — espelhar `~/.config` ↔ `~/git/.config` (Hyprland, etc.).

## permissions.json

Fonte versionada. `workvm_apply_cursor_permissions` copia para `~/.cursor/permissions.json` no `pull-meta` / `project-setup` / `project-start`.
