# Histórico


## Card Spec slim + pre-qa-docs.json

- **problema:** dump do card trazia o funil inteiro + dezenas de forms; Pre-QA pedia `--docs` manual no menu.
- **por que é um problema:** tokens no agent e atrito no handoff; a etapa atual e as 2 perguntas de docs já bastam junto de Caderno/media.
- **resolvido como:** `project.slim.json` (id/code/name/description/parent_id/funnel_steps/docs form 762); dump valida etapa no catálogo DOP; `--with-parent` dumpa o pai; implementation grava `pre-qa-docs.json`; `lib/pre_qa/run.py` POSTA 4163/4164.

## Funil DOP: ids de etapa versionados

- **problema:** cada move pedia re-resolução MCP do catálogo; “mova para QA/CR” sem id estável errava ou gastava tokens.
- **por que é um problema:** etapas do Dev - Olie Principal quase não mudam; o custo de descobrir id toda vez é desperdício.
- **resolvido como:** tabela em `olie/prompts/workflow-policy/funnel-dev-olie-principal.md` + rule `olie-dev-funnel-steps.mdc`; `board.md` aponta o catálogo para moves DOP por nome.

## Caderno/media: Card Spec em todos os pastes de card

- **problema:** tools/deferred/colleague-core/production-review/test-gap/recommendation ainda mandavam walk MCP de Caderno/media depois do dump.
- **por que é um problema:** o agente reabria get-notebook/get-project-media e gastava tokens no I/O já coberto pelo manager.
- **resolvido como:** olie/locav/televisão — pastes leem `cards/<CODE>/{project,media}.md` + `notebook/`; MCP media só se dump ausente/stale e o usuário pediu; tools.md aponta Card Spec primeiro.

## implementation-validation enxuto (Card Spec)

- **problema:** depois de slim `implementation`/`correction`, `implementation-validation.md` ainda pedia MCP get-project/notebook (~74–114 linhas) e reabria o walk de contexto.
- **por que é um problema:** o passo `next prompt` após implementar voltava a gastar tokens em I/O mecânico.
- **resolvido como:** olie/locav/televisão ~55–65 linhas; contexto só do dump Card Spec; critérios/reviewers mantidos.

## Locav/Televisão: policy fatiada + Card Spec + impl/correction enxutos

- **problema:** Locav/Televisão ainda colavam `workflow-policy.md` monolítico (~43–46 KiB) e `implementation`/`correction` longos com walk MCP de Caderno/media.
- **por que é um problema:** paste 2–3× o da Olie; tokens em receita mecânica já resolvida no manager Olie.
- **resolvido como:** `*/prompts/workflow-policy/{tools,gates,board,host,card-context,evidence}.md` + índice; Caderno/media → Card Spec; `workvm-olie-card-dump --project` + menu Card Spec com olie/locav/televisao; `implementation.md`/`correction.md` ~50 linhas (ensure + dump → plan → code; Cypress/Playwright/Pest/Scribe em uma linha). Depois: ~130 cites nos prompts paste-ready retargetadas do monolito para o módulo (`host`/`gates`/`board`/…).

## Remoção de VMs de programação (tudo no host)

- **problema:** meta-repo ainda versionava Card VM / WorkVM / hooks libvirt / `vm-setup` / virtio / card-agent enquanto a programação já era host-card no jarvis.
- **por que é um problema:** fonte morta; agente e docs apontavam para virsh/guest; atrito e falsa dualidade WorkVM vs host.
- **resolvido como:** apagou bins/units guest (`ensure/drop/open-*-vm`, hooks, card-agent, `vm-setup`, virtio, `backend-vm`, ed25519 guest); sandbox só `container`; docs/rules/README/`host-cards-no-vm.md` = host; CAPTCHA/skills vídeo → `127.0.0.1`; login bootstrap (`project-setup` / `workvm.service` / `project-start`) mantido. Domains libvirt no OS ficam para limpeza manual fora do git.

## implementation.md / correction.md enxutos (Card Spec)

- **problema:** `implementation.md` (~260 linhas) e `correction.md` ainda repetiam policy (CAPTCHA passo a passo, stage/git/media longos) depois do Card Spec e do fatiamento do `workflow-policy`.
- **por que é um problema:** paste de implementação/correção ainda carregava receita mecânica; CAPTCHA canônico apontava para §7 do prompt em vez do módulo host.
- **resolvido como:** prompts ~50 linhas (ensure + dump → plan → code; correction: findings/PR prepare-only + TDD). CAPTCHA completo em `workflow-policy/host.md`; rule `local-recaptcha-bypass`, `colleague-review-core` e `olie-e2e/README` apontam para lá.

## workflow-policy fatiado (módulos)

- **problema:** `olie/prompts/workflow-policy.md` (~70k / 697 linhas) entrava inteiro em quase todo paste.
- **por que é um problema:** custo fixo de tokens; a maior parte das seções não se aplica ao prompt da vez.
- **resolvido como:** índice fino em `workflow-policy.md` + pasta `workflow-policy/{tools,gates,board,host,card-context,evidence}.md`. Depois: Locav/Televisão no mesmo padrão (ver entrada acima). Receitas mecânicas (curl move/checklist, walk Caderno/media MCP) saem dos módulos — Card Spec / Gap / Coverage / Mutation / Pre-QA.

## Pre-QA mecânico no manager (PR + checklist + move)

- **problema:** `pre-qa.md` pedia ao agente commitlint, `gh pr create`, toggle checklist, forms e move no mesmo paste que UX/docs/evidência.
- **por que é um problema:** tokens e atrito Auto-review no chat; handoff mecânico é orquestração do usuário.
- **resolvido como:** manager **Pre-QA** → `bin/workvm-host-card-pre-qa` + `lib/pre_qa/run.py` (dry-run/apply, `--docs sim|nao`). Prompt enxuto: Phase A julgamento → user Apply → Phase B lê artefato e posta Decisões/Evidência.