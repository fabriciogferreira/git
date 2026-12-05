# workvm — defaults do Finalize (PR people)

Problema: o Finalize abria PRs sem assignee/reviewer quando `WORKVM_PR_*`
não estava no env.

Arquivos lidos em runtime a partir de `~/.config/workvm/` (espelhe estes):

| Arquivo | Uso |
| --- | --- |
| `pr-defaults.json` | `assignees` (fallback `@me`) e `reviewers` para `gh pr create/edit` |
| `github-logins.json` | mapa nome/e-mail do board → login GitHub |

Override por env: `WORKVM_PR_ASSIGNEE`, `WORKVM_PR_REVIEWERS`,
`WORKVM_PR_DEFAULTS`, `WORKVM_GITHUB_LOGIN_MAP`.
