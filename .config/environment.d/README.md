# `environment.d` — env local para apps gráficos

Este path deve ser um **diretório** de arquivos `*.conf` (estilo systemd),
nunca um arquivo único chamado `environment.d`.

O overlay `~/git/.config` → `~/.config` (vm-setup) e o Hyprland/Cursor leem
`~/.config/environment.d/*.conf` para interpolar `${env:NAME}` nos headers MCP
e para o shell do agente nas requests HTTP de management.

## Tokens Olie (dois papéis)

Crie um arquivo local (não versionado):

```bash
mkdir -p ~/.config/environment.d
cat > ~/.config/environment.d/olie.conf <<'EOF'
# MCP olie-flow-ai only (Cursor ${env:OLIE_FLOW_AI_MCP_TOKEN})
OLIE_FLOW_AI_MCP_TOKEN=seu_token_mcp_aqui
# Management HTTP API (move card, project-executions, etc.)
OLIE_MANAGEMENT_TOKEN=seu_token_management_aqui
EOF
chmod 600 ~/.config/environment.d/olie.conf
```

- **`OLIE_FLOW_AI_MCP_TOKEN`** — o proxy local do MCP `olie-flow-ai` (`127.0.0.1:47331`). O Cursor não usa o header direto: `api.olie.ai` publica OAuth e o agente fica `needsAuth`.
- **`OLIE_MANAGEMENT_TOKEN`** — Bearer das requests `https://api.olie.ai/api/management/...` nos prompts (`workflow-policy.md`). Precisa da ability `management:access` (ex.: sessão/PAT do app, não o token do MCP). O site, ao criar um card com código Olie, lê o story point com este token e com o do MCP.

### GitHub (clone + PRs)

Use **GitHub CLI** (`gh`), instalado no host (`github-cli`):

```bash
gh auth login          # escolha HTTPS
gh auth setup-git      # credential helper para fetch/push
gh auth status
```

O `project-setup` / `project-start` clona os `CLONE_REPOS` via `gh repo clone` (HTTPS) quando a sessão do `gh` está ok — sem chave SSH na VM. Sem `gh auth login`, cai no `git clone` da URL do `project.conf` (ainda SSH).

Não coloque PAT do GitHub no `environment.d` só para o agente: o pre-QA usa `gh pr create` / `gh pr edit` com a sessão do `gh`. Se ainda existir `GITHUB_PERSONAL_ACCESS_TOKEN` no `olie.conf` de tentativas antigas com MCP, pode remover.

### Contas gui1 (revisão de produção)

Senhas **não** ficam em `olie/prompts/production-review.md`. Só no live:

```bash
cat > ~/.config/environment.d/olie-gui1.conf <<'EOF'
# Production review (gui1) — never commit; never paste into prompts/chat
OLIE_GUI1_URL=https://gui1.olie.ai/auth/login
OLIE_GUI1_USER=email_primario@olie.ai
OLIE_GUI1_PASSWORD=senha_primaria
OLIE_GUI1_USER_ALT=email_secundario@exemplo.com
OLIE_GUI1_PASSWORD_ALT=senha_secundaria
EOF
chmod 600 ~/.config/environment.d/olie-gui1.conf
```

O agente faz `source` (ou lê o conf) no shell e digita no browser — sem ecoar senha no chat/relatório/card. Ver **Production verification** em `olie/prompts/workflow-policy/host.md`.

Depois feche o Cursor por completo e reabra (login gráfico) se mudou tokens Olie ou o conf gui1.

`*.conf` com secrets ficam só no live (`~/.config`); não copiar para o git.

## Token do npm (publish)

Granular access token do [npmjs.com](https://www.npmjs.com/) para `npm publish` (ex.: `@fabriciogferreira/use-url-query`). Não versionar o valor; só o layout.

```bash
cat > ~/.config/environment.d/npm.conf <<'EOF'
# Granular token (publish). Prefer Bypass 2FA off for interactive use.
NPM_TOKEN=npm_cole_o_token_aqui
EOF
chmod 600 ~/.config/environment.d/npm.conf
```

Uso no shell (sem imprimir o token):

```bash
set -a && source ~/.config/environment.d/npm.conf && set +a
# auth one-shot for this shell / CI-style:
npm config set "//registry.npmjs.org/:_authToken" "${NPM_TOKEN}" --location=project
# or: echo "//registry.npmjs.org/:_authToken=${NPM_TOKEN}" >> ~/.npmrc
npm whoami
npm publish --access public
```

Não commitar `.npmrc` com o token embutido. Se o Cursor/agente precisar publicar, recarregue o env (`source` dos `*.conf`) na sessão do shell — o login gráfico já carrega `environment.d` no Hyprland/`workvm_open_cursor`.