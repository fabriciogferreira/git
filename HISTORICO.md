# Histórico

## Opbed Tests: sem `PEST_TIA_LOCALLY=0`

- **problema:** o manager **Tests** do Opbed ainda fazia `docker exec -e PEST_TIA_LOCALLY=0` no Pest do host-card.
- **por que é um problema:** `tests/Pest.php` liga TIA com `locally()`. O Pest só trata essa variável como interruptor para ligar o modo local; `=0` não desliga TIA. O full suite já passa `--ci` antes de `--parallel`, que é o que faz a suíte completa.
- **resolvido como:** o argv de Opbed em `lib/tests/run.py` deixa de injetar `PEST_TIA_LOCALLY`. O teste `opbed_pest_argv_test.py` exige a ausência dessa env.

## Opbed: remove stack compartilhada `opbed-hc-*`

- **problema:** o host-card Opbed subia `opbed-hc-pgsql` e `opbed-hc-redis` (`hc-opbed-data`) junto com o Postgres próprio do card (`hc-opbed-opbed-pgsql-1`). O produto não tem cards e não usa Redis.
- **por que é um problema:** o ensure copiava a stack compartilhada dos projetos com cards. Sobravam um Redis ocioso e um segundo Postgres, enquanto Coverage/Mutation apontavam para `opbed-hc-pgsql`.
- **resolvido como:** o ensure deixa de subir `hc-opbed-data`. Cada sandbox de Coverage/Mutation sobe o próprio PostgreSQL em `compose.slim.yml`. Removidos `compose.host-data.yml`, `compose.sandbox-shared-data.yml` e `host-card-shared-data.sh`.

## Mutation: patcher cobre pest-plugin-mutate v4

- **problema:** o timeout serial e o abort no timeout foram aplicados no plugin v5 do Opbed e da Televisão. Olie e Locav ainda usam `pest-plugin-mutate` v4.0.1: o runner monta `coveredLines` com `lineCoverage()`, e `calculateTimeout` lê o `TelemetryRepository` direto no `Container`. O patcher abortava nessas âncoras, então a próxima Mutation desses projetos falharia no patch em vez de aplicar o teto serial e o stop no timeout.
- **por que é um problema:** o manager Mutation é o mesmo binário para `olie|locav|televisao|opbed`. Sem as âncoras v4, a solução do timeout ficava só nos vendors v5.
- **resolvido como:** `patch_mutate_plugin.py` aceita o hook v4 e o `calculateTimeout` v4, além do v5. Teste `test_patches_stock_v4_plugin_and_is_idempotent`. Contrato em `lib/mutation/ARTIFACT.md`.

## Mutation: timeout aborta o comando

- **problema:** o Pest trata timeout de mutante como kill, imprime `t` e segue. O job sai 0. O score só lê `UNTESTED`. Com o teto serial os `t` falsos zeraram; um timeout que ainda ocorra é filho morto no meio da corrida, e a Mutation parecia só lenta.
- **por que é um problema:** o resultado do mutante fica desconhecido, o score infla, e o manager não sinaliza erro. Sem parar, a investigação começa tarde.
- **resolvido como:** o patch do plugin chama `stopExecution` no timeout, grava `timeout no mutante …; abortando mutation.` e devolve exit 1 se `timedOut() > 0`. `score.py` marca `blocked` quando o log tem timeout > 0 ou essa mensagem. Testes: `lib/mutation/patch_mutate_plugin_test.py`, `lib/mutation/score_test.py`. Contrato em `lib/mutation/ARTIFACT.md`.

## Host-card: regra de path `~/git` voltou a carregar no Opbed

- **problema:** no apply do timeout serial da Mutation, o agente copiou `lib/mutation/*` e `HISTORICO.md` para o clone vivo `~/git`. A rule `host-card-meta-repo-path.mdc` já proibia isso, mas no Opbed o ensure ainda movia `.cursor/rules/*.mdc` para `rules.hostcard-hidden`, e o índice do meta nem versionava mais essas rules depois de `acb2312`. O chat não recebia o alwaysApply.
- **por que é um problema:** o write canônico é o `git/` do workspace. Espelhar em `~/git` suja o clone de login, pede permissão fora do workspace e deixa dois estados. Sem a rule no chat, o mesmo furo volta.
- **resolvido como:** rule recolocada em `.cursor/rules/host-card-meta-repo-path.mdc` (`alwaysApply`) com proibição explícita de `cp`/`rsync` para `~/git` depois do edit. `workvm_host_card_silence_meta_clone_always_apply` trata `opbed` como Olie/Locav/Televisão e restaura as rules escondidas. Teste `lib/host_card_meta_rules_dedupe_test.sh`. Policy `opbed/prompts/workflow-policy.md`.

## Mutation: timeout do mutante pelo tempo serial do arquivo cobridor

- **problema:** no packed do Opbed, 50 mutantes de `UserUpdateRequest` estouravam o timeout (~150 s). O Pest calcula o teto com o wall paralelo da suíte inicial (~125 s + 20%). O filho de cada mutante corre os testes cobridores em série; `UserUpdateTest` sozinho leva ~117 s, e com 32 filhos em paralelo vários passavam de 150 s. Timeout conta como morto no score Pest.
- **por que é um problema:** o 92% inflava com `t`; sobrevivente real virava kill. Subir um número fixo no vendor não sobrevive a `composer install` e não acompanha o próximo arquivo grande.
- **resolvido como:** `patch_mutate_plugin.py` mede, depois da coverage, a duração serial de cada arquivo cobridor e grava no `TelemetryRepository`. Cada mutante usa `max(estoque, ceil(serial × 1,5))`, com serial = soma dos arquivos que cobrem as linhas dele. Medida serial vermelha aborta. Validado na medição: teto 176 s a partir de 116,94 s × 1,5; timeouts 50 → 0.

## Ledger-upsert do Opbed dependia do clone `~/git` atrasado

- **problema:** depois de `ffd242d` já estar em `origin/main` com `ALLOWED_PROJECTS` incluindo `opbed`, o Mutation drain do Opbed ainda falhou o `agent-host` com `invalid choice: 'opbed'`. O systemd executa `~/git/bin/workvm-host-card-agent-bridge`, e `~/git` estava em `bbb0dc5` (atrás 1) com alterações locais em `opbed/sandbox/*`. `git pull --ff-only` recusou por rebase + dirty; o upsert vivo continuou o allowlist antigo.
- **por que é um problema:** o equivalente L156 de `UserConfigTransactionSideServiceNormalizeTest` não entra no ledger, o próximo Mutation remede o arquivo, e o funil para. Um worktree atualizado não adianta enquanto o bridge lê só `~/git`.
- **resolvido como:** `git pull --ff-only --no-rebase` em `~/git` (runtime, dirty sem overlap). `agent-host` tenta o `ledger-upsert` do clone que o invocou antes do bridge. O bridge prefere `worktree/git` do card quando esse bin existe. Teste `lib/ledger/upsert_rows_test.py`. Prompt `opbed/prompts/mutation-testing.md`. `lib/coverage/ARTIFACT.md` lista `opbed` no ledger de coverage.

## Ledger-upsert recusava `--project opbed`

- **problema:** no drain de Mutation do Opbed, os equivalentes do `UserUpdateTest` precisavam ir para o ledger XDG via `ledger-upsert`. `lib/ledger/upsert_rows.py` só aceitava `olie|locav|televisao`, e o bridge systemd ainda executa `~/git/bin/workvm-host-card-agent-bridge` (`~/git/lib/ledger/upsert_rows.py`). O `agent-host` saía com `invalid choice: 'opbed'`.
- **por que é um problema:** o score só faz `skip_sha` de `equivalent` com `sha:` batendo. Sem a linha no ledger, o próximo Mutation remede o `UserUpdateTest` e os quatro mutantes HTTP-equivalentes voltam como fail. O agente não pode `Path.write` o ledger XDG.
- **resolvido como:** no worktree meta do card, `ALLOWED_PROJECTS` e o help do `agent-host` passam a incluir `opbed`. A linha `equivalent` foi gravada com o binário do worktree (`bin/workvm-host-card-ledger-upsert`), porque o bridge vivo continua no clone `~/git`. `lib/mutation/ARTIFACT.md` lista `opbed` nos ledgers de Mutation.

## Mutation: source estreito omitia classes de covers() e o pack abortava

- **problema:** no Opbed o manager **Mutation** saiu `needs_work` / `blocked` nas duas Vias. O packed log tinha 22 passed, 306 warnings e exit 1, sem linha `Mutations`/`Score`. `UserUpdateTest` declara `covers(UserController, UserService, UserUpdateRequest)`; o phpunit temp da Mutation estreita `<source>` só aos `app/*.php` do change-set (`UserUpdateRequest` + `UserConfigForeignKeyService`). Controller e Service ficam fora do source, o PHPUnit marca `covers()` como alvo inválido, o Pest trata warning como falha da suíte inicial e não muta.
- **por que é um problema:** o Coverage já unia as classes de `covers()` ao source estreito; a Mutation não. Qualquer Feature que cubra Controller + Service além do arquivo do lote derruba o pack. Re-rodar Mutation repetia o mesmo bloqueio. Sem `Mutations`/`Score` o score marca `blocked`, nunca 100%.
- **resolvido como:** `lib/mutation/phpunit_temp.py` passa a unir os arquivos de `covers()` das Vias ao `<source>` estreito, igual ao Coverage. Teste `test_narrow_source_includes_covers_targets_from_via` em `lib/mutation/phpunit_temp_test.py`. Docs: `lib/mutation/ARTIFACT.md` e `lib/coverage/ARTIFACT.md`.

## Tests: pular Pest já verde em todos os projetos

- **problema:** o manager **Tests** reexecutava o Pest depois de um `pass` quando o re-run era para o front ainda vermelho. A regra tinha sido documentada no Olie; o Opbed (e qualquer projeto novo) precisava do mesmo skip.
- **por que é um problema:** a suíte Pest leva minutos; o backend já verde pagava de novo enquanto o gate ainda esperava o outro repo.
- **resolvido como:** `pest_api_name()` lê o runner `pest` em `PROJECT_REPOS` (olie, locav, televisao, opbed). O modo full reaproveita o `pass` da `latest.json` quando tip + fingerprint batem. Se o Pest rodar de novo, o log diz o motivo (`árvore da API mudou`, tip, force). Force: `WORKVM_TESTS_FORCE_PEST=1`. Test Changed não reaproveita. Teste `lib/tests/pest_reuse_test.py`. Prompt `opbed/prompts/tests-parallel.md`.

## Opbed: Playwright no host-card não via o Chromium instalado como root

- **problema:** o gate **Tests** do Opbed passou lint e Vitest e falhou 65 specs Playwright em 1–6 ms com `Executable doesn't exist at /home/bun/.cache/ms-playwright/chromium_headless_shell-1243`. A imagem `Dockerfile.dev` instalava o Chromium como root em `/root/.cache/ms-playwright`; o compose sobe o frontend como `HOST_UID` (1000) e o Playwright procura em `/home/bun/.cache`.
- **por que é um problema:** o gate nunca media o e2e no host-card. Recriar o container repetia o mesmo furo.
- **resolvido como:** browsers em `/ms-playwright` (`PLAYWRIGHT_BROWSERS_PATH`), legíveis pelo uid do host. `Dockerfile.dev` e `compose.host.yml` fixam o path. `lib/tests/run.py` roda `bunx playwright install chromium` antes da suite e injeta o path. CMD do frontend reinstala o Chromium depois do `bun install` do bind-mount.

## Opbed: compose host-card injetava CACHE_STORE e a migration de roles abortava

- **problema:** o `compose.yaml` vivo do card Opbed ainda injetava `APP_ENV` / `DB_DATABASE` / `CACHE_STORE=database` no `backend`. Env do processo vence `.env.testing`. Com `CACHE_STORE=database`, o `cache->forget()` do Spatie aborta a transação da migration `create_permission_tables`, a tabela `roles` some e `members` falha com `relation "roles" does not exist`.
- **por que é um problema:** o gate **Tests** no host-card não consegue migrar o banco de teste. Coverage/Mutation no sandbox já passam; o host-card não.
- **resolvido como:** `compose.host.yml` deixa de injetar env Laravel (o `.env` montado basta). O ensure copia o compose do worktree (`prefer_meta_file`). Recriei o `hc-opbed-opbed-backend-1` sem essas vars. `UserUpdateRequestTest` passou 137/137 com `--parallel --processes=31`.

## Opbed: Tests `--ci` depois de `--parallel` derruba o artisan

- **problema:** no manager **Tests** do Opbed, o Pest full suite rodava `php artisan test --compact --parallel --processes=31 --ci` e o artisan saía em 0.3s com `The "--ci" option does not exist.` A suite nem começava.
- **por que é um problema:** o gate Tests nunca media o backend. `php artisan test --ci --parallel` funciona; `--parallel --ci` cai no mesmo encaminhamento do Pest que já rejeita `--tia` depois de `--parallel` (pestphp/pest#1791).
- **resolvido como:** `lib/tests/run.py` emite `--ci` logo após `artisan test`, antes de `--compact --parallel`. Teste `lib/tests/opbed_pest_argv_test.py` exige essa ordem. Policy **Agent test workers** / **Pest TIA** e `pre-deploy.md` documentam `--ci` antes de `--parallel`.

## Opbed: chat Pest serial vs manager `--parallel`

- **problema:** no chat do host-card Opbed, o agente rodava `php artisan test --compact` sem `--parallel` (dois arquivos, ~3 min). O manager **Tests** já usa `--parallel --processes=min(nproc,31)`.
- **por que é um problema:** o TDD no chat fica várias vezes mais lento que o gate, e o Boost/`AGENTS.md` ensinava o comando serial.
- **resolvido como:** guidelines, `.ai/rules/parallel-tests.md` e `opbed/prompts/workflow-policy.md` (**Agent test workers**) mandam o chat seguir os mesmos flags do manager. ParaTest aceita um path; vários arquivos = um comando `--parallel` por arquivo.

## Opbed: fluxo `i finished` sem cards (Gap → Finalize)

- **problema:** o Opbed não tem cards nem prompt triggers, mas o manager ainda mostrava **Prepare** e os menus **Tests** / **Typecheck** / **Finalize** só listavam olie|locav|televisao. Sem isso o ship (suite, tipo, commit+push) não fechava no host-card.
- **por que é um problema:** qualquer alteração em `opbed-backend` / `opbed-frontend` / meta precisa do funil; o usuário dispara com `i finished`. Sem runners Opbed o gate não media o produto, e o Finalize Olie tentaria board/PR.
- **resolvido como:** menu Opbed omite Prepare / Card Spec / Expand Repos. Tests/Typecheck/Finalize aceitam `opbed` com código padrão. Pest no `hc-*-backend-1` sem injetar env Laravel; front lint+Vitest+Playwright. Typecheck: PHPStan + Type Coverage + `tsc`. Finalize (`lib/opbed_finalize`) exige os gates, CS Fixer, commit e push `main`. Prompts `i-finished.md` / `tests-parallel.md` / `typecheck.md` / `finalize.md` + rule `opbed-i-finished.mdc`.

## Opbed: Coverage não listava o projeto e perdia o contexto do host-card

- **problema:** no manager aberto em `opbed / opbed`, **Coverage** pedia o projeto só com `olie|locav|televisao`. O contexto do host-card não auto-respondia e o bin recusava `--project opbed` — o mesmo buraco do Gap, agora no gate de coverage.
- **por que é um problema:** não dava para medir coverage no Opbed; escolher outro produto media o card errado.
- **resolvido como:** menu Coverage inclui `opbed` e, sem cards, usa o código padrão `opbed`. `workvm_host_card_mutation_coverage_project_ok` aceita Opbed; o bin synca `opbed-backend`. Escape `HOST_SERIAL` usa o serviço compose `backend`. `--code opbed` não usa o fallback de merge-grep (casava `opbed-178-…`). Sandbox Opbed fica sem teto (`max=0`) porque a contagem é global e sandboxes Olie órfãs bloqueavam `cov-opbed-*`. Pool incompleto aborta em vez de score 0%. `job run` sem `--service` lê `default_service` do sandbox (Opbed = `backend`; o default hardcoded `app` fazia Pest falhar com `service "app" is not running`). `opbed/sandbox/project.sh` cria `/tmp/pest-hc` no `backend` antes de cada job (`TMPDIR` do Coverage; `UploadedFile::fake` quebrava igual à Televisão). O compose do sandbox monta `SB_API_GIT` no path absoluto do clone; Pest Coverage passa `--no-tia` porque `Pest.php` liga TIA com `locally()` mesmo com `PEST_TIA_LOCALLY=0`.

## Opbed: Gap não listava o projeto e perdia o contexto do host-card

- **problema:** no manager aberto em `opbed / opbed`, **Gap** pedia o projeto só com `olie|locav|televisao`. O contexto do host-card não auto-respondia, o seed recusava `--project opbed` e ainda exigia Card Spec — o Opbed não tem cards.
- **por que é um problema:** não dava para rodar Gap no Opbed; escolher outro produto media o card errado.
- **resolvido como:** menu Gap inclui `opbed` e, sem cards, usa o código padrão `opbed`. `workvm-host-card-gap` aceita o projeto; `resolve_api_main` aponta `opbed-backend` (worktree do card ou `~/git/opbed/opbed-backend`). Seed coleta Pest + Vitest/Playwright do front e segue sem Card Spec (`{{ feature }}` no chat). Prompt `opbed/prompts/test-gap-analysis.md`. Teste `lib/gap/seed_test.py`.

## Mutation: teto default 22 processos (`min(nproc-1, 22)`)

- **problema:** no DOP-1291 o packed Mutation com teto **24** passou a suíte Coverage (62 testes, 1409 assertions) e o mutate ainda estourou o cgroup 15g (`exit=137`, `OOMKilled=true`) às 16:14, depois de ~1068/2546 marcas.
- **por que é um problema:** o manager marca a via Coverage `blocked` sem log de mutante. Re-rodar com 24 processos volta a cair no OOM.
- **resolvido como:** `workvm_mutation_slot_processes` capa o default em **22** (`min(nproc-1, 22)`). Override `WORKVM_MUTATION_PROCESSES` permanece. Coverage segue `nproc-1` sem teto. Mem 15g inalterada. Docs ARTIFACT, ORCHESTRATION e prompts mutation/host dos três projetos. Teste `lib/tests/worker_defaults_test.sh`. Sessão DOP-1291.

## Mutation: teto default 24 processos (`min(nproc-1, 24)`)

- **problema:** no DOP-1291 o packed Mutation com teto **25** passou a suíte Coverage (62 testes, 1409 assertions) e o mutate ainda estourou o cgroup 15g (`exit=137`, `OOMKilled=true`) às 16:06, depois de ~1026/2546 marcas.
- **por que é um problema:** o manager marca a via Coverage `blocked` sem log de mutante. Re-rodar com 25 processos volta a cair no OOM.
- **resolvido como:** `workvm_mutation_slot_processes` capa o default em **24** (`min(nproc-1, 24)`). Override `WORKVM_MUTATION_PROCESSES` permanece. Coverage segue `nproc-1` sem teto. Mem 15g inalterada. Docs ARTIFACT, ORCHESTRATION e prompts mutation/host dos três projetos. Teste `lib/tests/worker_defaults_test.sh`. Sessão DOP-1291.

## Mutation: teto default 25 processos (`min(nproc-1, 25)`)

- **problema:** no DOP-1291 o packed Mutation com teto **26** passou a suíte Coverage (62 testes, 1409 assertions) e o mutate ainda estourou o cgroup 15g (`exit=137`, `OOMKilled=true`) às 15:59, depois de ~1057/2546 marcas.
- **por que é um problema:** o manager marca a via Coverage `blocked` sem log de mutante. Re-rodar com 26 processos volta a cair no OOM.
- **resolvido como:** `workvm_mutation_slot_processes` capa o default em **25** (`min(nproc-1, 25)`). Override `WORKVM_MUTATION_PROCESSES` permanece. Coverage segue `nproc-1` sem teto. Mem 15g inalterada. Docs ARTIFACT, ORCHESTRATION e prompts mutation/host dos três projetos. Teste `lib/tests/worker_defaults_test.sh`. Sessão DOP-1291.

## Mutation: teto default 26 processos (`min(nproc-1, 26)`)

- **problema:** no DOP-1291 o packed Mutation com teto **27** passou a suíte Coverage (62 testes, 1409 assertions) e o mutate ainda estourou o cgroup 15g (`exit=137`, `OOMKilled=true`) às 15:51, depois de ~1051/2546 marcas.
- **por que é um problema:** o manager marca a via Coverage `blocked` sem log de mutante. Re-rodar com 27 processos volta a cair no OOM.
- **resolvido como:** `workvm_mutation_slot_processes` capa o default em **26** (`min(nproc-1, 26)`). Override `WORKVM_MUTATION_PROCESSES` permanece. Coverage segue `nproc-1` sem teto. Mem 15g inalterada. Docs ARTIFACT, ORCHESTRATION e prompts mutation/host dos três projetos. Teste `lib/tests/worker_defaults_test.sh`. Sessão DOP-1291.

## Mutation: teto default 27 processos (`min(nproc-1, 27)`)

- **problema:** no DOP-1291 o packed Mutation com teto **28** passou a suíte Coverage (61 e depois 62 testes) e o mutate ainda estourou o cgroup 15g (`exit=137`, `OOMKilled=true`) em duas medições seguidas (15:23 e 15:44). A medição das 15:35 com 28 processos tinha completado.
- **por que é um problema:** o manager marca a via Coverage `blocked` sem log de mutante. Re-rodar com 28 processos volta a cair no OOM intermitente.
- **resolvido como:** `workvm_mutation_slot_processes` capa o default em **27** (`min(nproc-1, 27)`). Override `WORKVM_MUTATION_PROCESSES` permanece. Coverage segue `nproc-1` sem teto. Mem 15g inalterada. Docs ARTIFACT, ORCHESTRATION e prompts mutation/host dos três projetos. Teste `lib/tests/worker_defaults_test.sh`. Sessão DOP-1291.

## Olie sandbox: mut/cov montam o vendor do card, não o da develop

- **problema:** no DOP-1291 o packed Mutation de 2026-12-26 ficou `blocked` (`Tests: 2 failed`, sem `Mutations:`). `get-project-funnels` deu 500: `allowedFilters([...])` com `spatie/laravel-query-builder` **7.3.11** no sandbox. O card e o `composer.lock` estão em **6.4.4**. O Pest da host-card passou. Create do sandbox reescrevia `SB_API_VENDOR` para `~/git/olie/api-main/vendor`.
- **por que é um problema:** remount manual do `.env` some no próximo create/recreate do pool. Coverage e Mutation voltam a medir contra o lock da develop.
- **resolvido como:** `workvm_sandbox_olie_api_vendor` resolve `mut-<code>-*` / `cov-<code>-*` para `meta.json` `api_vendor` (fallback `…/<card>/vendor`). Card presente sem vendor aborta o create. Sandbox fora da host-card continua no clone base. Teste `lib/olie_sandbox_card_vendor_test.sh`. Policy em `workflow-policy/host.md`. Sessão DOP-1291.

## Mutation: teto default 28 processos (`min(nproc-1, 28)`)

- **problema:** no DOP-1291 o packed Mutation com teto **30** passou a suíte (884 testes) e o mutate ainda estourou o cgroup 15g (`exit=137`). Um worker PHP chegou a ~11,3 GiB RSS.
- **por que é um problema:** o manager marca 16 vias `blocked` sem log de mutante. Re-rodar com 30 processos repete o OOM.
- **resolvido como:** `workvm_mutation_slot_processes` capa o default em **28** (`min(nproc-1, 28)`). Override `WORKVM_MUTATION_PROCESSES` permanece. Coverage segue `nproc-1` sem teto. Mem 15g inalterada. Docs ARTIFACT, ORCHESTRATION e prompts mutation/host dos três projetos. Teste `lib/tests/worker_defaults_test.sh`. Sessão DOP-1291.

## Mutation: teto default 30 processos (`min(nproc-1, 30)`)

- **problema:** no DOP-1291 o packed Mutation passou a suíte (884 testes) e o mutate com `nproc-1=31` estourou o cgroup 15g (`exit=137`). Um worker PHP chegou a ~11 GiB RSS.
- **por que é um problema:** o manager marca 16 vias `blocked` sem log de mutante. Re-rodar com 31 processos repete o OOM.
- **resolvido como:** `workvm_mutation_slot_processes` capa o default em **30** (`min(nproc-1, 30)`). Override `WORKVM_MUTATION_PROCESSES` permanece. Coverage segue `nproc-1` sem teto. Mem 15g inalterada. Docs ARTIFACT, ORCHESTRATION e prompts mutation/host dos três projetos. Teste `lib/tests/worker_defaults_test.sh`. Sessão DOP-1291.

## Mutation pack: falha aborta; sem fallback `--class`

- **problema:** no DOP-1291 o packed Mutation passou a suíte (884 testes) e o processo Pest caiu com SIGSEGV (exit 139) na geração de mutantes. O manager logou `pack falhou — fallback 1 --class/run` e passou a mutar classe a classe (~30–40s cada).
- **por que é um problema:** o fallback automático troca um crash visível por dezenas de minutos de mutate serial. O usuário prefere o erro, corrige e re-roda o packed.
- **resolvido como:** `bin/workvm-host-card-mutation` (olie/locav/televisao) deixa de cair para `--class` quando o pack falha ou o inject fica incompleto. Grava `packed.log` e o score marca `blocked`. `score.py` não cede mais um packed incompleto a logs `--class`. Opt-in explícito `WORKVM_MUTATION_PACK=0` / `HOST_SERIAL=1` continua 1 `--class` por run. Teste `lib/mutation/score_test.py`. Contrato em `lib/mutation/ARTIFACT.md` e prompts mutation dos três projetos. Sessão DOP-1291.

## Gap: seed Olie ignorava o clone `olie-front-tests`

- **problema:** no Gap do DOP-1291 o seed saiu `ready` com `olie-front-tests` em `clean, 0 path(s)` e `tests[]` só com Pest. A suíte do card estava na branch e tinha Vitest/Playwright de funil. `resolve_repo_dir` devolvia o meta `worktree/git`; o clone aninhado está no `.gitignore` (`olie/*`), então o change-set da suíte não aparecia.
- **por que é um problema:** o agente julga o card sem os testes privados. Front parece sem cobertura, ou o Gap pede de novo um seed que continua vazio.
- **resolvido como:** `lib/gap/seed.py` prefere o clone com `.git` em `worktree/olie-front-tests` ou `worktree/git/olie/olie-front-tests` (e o legado `olie-e2e`). Paths do clone entram relativos à suíte; o prefixo `olie/olie-front-tests/` fica só no layout antigo sem `.git` próprio. Teste `lib/gap/seed_test.py`. Contrato em `lib/gap/ARTIFACT.md`. Sessão DOP-1291.

## Olie: Open copiava vendor da develop para branch com lock antigo

- **problema:** no Open do DOP-1140 o migrate e o mint do `E2E_AUTH_TOKEN` caíram com `Class "Intervention\Image\ImageServiceProvider" not found`. O clone do card está em `feature/DOP-1140-funnel-config-unified-api` com `intervention/image` 2.7.2; `prepare_olie_isolation` copiava o vendor da base (`~/git/olie/api-main`, lock da develop, image 4.4.4) e gravava o stamp da **base**. O `packages.php` do card ainda registrava o provider 2.7.2.
- **por que é um problema:** qualquer card cuja branch não rebaseou o bump do Intervention sobe o PHP com vendor incompatível. Status do vendor parecia ok porque o stamp batia com a develop, não com o lock do card. DOP-1291 estava no mesmo mismatch.
- **resolvido como:** `workvm_host_card_ensure_olie_card_vendor` hasheia o `composer.lock` do api-main do card. Lock igual ao da base copia o vendor da base; lock diferente reusa cache/`vendor` de outro card com o mesmo stamp, senão `composer install` no cache. Stamp do card = lock do card. Troca de stamp apaga `bootstrap/cache/packages.php` e `services.php`. Recópia usa `rsync --delete` no mesmo diretório para o bind `SB_API_VENDOR` do container em execução não perder `autoload.php`. Teste `lib/host_card_olie_card_vendor_test.sh`. Sessão DOP-1140.

## Olie: vendor do card seguia o lock da develop, não o do worktree

- **problema:** no DOP-1140 o `workvm-host-card-pest` fazia `config:clear` e o artisan caía com `Class "Intervention\Image\ImageServiceProvider" not found`. O worktree do card ainda pede `intervention/image` 2.7.2; a `develop` em `~/git/olie/api-main` já está em 4.4.4. O ensure carimbava o vendor do card com o sha do lock da **base** e recopiáva esse vendor quando o stamp não era o da develop. Depois do `config:clear`, o `packages.php` do card ainda registra `ImageServiceProvider`, que a v4 não tem.
- **por que é um problema:** Pest, artisan e o save da tela no card ficam mortos mesmo com o código do PR intacto. Cards irmãos com o lock antigo (DOP-1141 etc.) quebrariam no próximo Open.
- **resolvido como:** `workvm_host_card_sync_card_vendor` usa o sha do `composer.lock` do worktree do card. Lock igual ao da base → copia o vendor da base. Lock diferente → `composer install` no vendor do card. Pest chama `workvm_host_card_assert_card_vendor_matches_lock` antes do `config:clear`. Teste `lib/host_card_card_vendor_lock_test.sh`. Policy em `workflow-policy/host.md`. Sessão DOP-1140.

## Finalize: suíte privada em `main` não era commitada

- **problema:** no OS-575 o Finalize colleague Pass saiu `pass`, moveu o card para Validação e aprovou o PR, mas `olie-front-tests` ficou sujo em `main` com `tests/features/form-unsaved-markdown.spec.ts`. A suíte não tinha a branch `bugfix/OS-575-prevent-form-text-loss`; o ensure caiu em `main`. `commit_dirty_repos` pulava qualquer clone cujo checkout não era a branch do card.
- **por que é um problema:** o Pass parece completo e as specs do revisor não entram no remoto da suíte. Re-rodar Finalize em Validação só reaprovava o PR.
- **resolvido como:** o ensure cria a branch local do card a partir de `main` quando ela ainda não existe, inclusive com working tree sujo. `commit_dirty_repos` alinha a suíte privada à branch do card antes de commitar. Re-run em Validação com `review-outcome` pass commita leftover sujo e faz push, depois aprova. Testes: `lib/pre_qa/run_private_suite_commit_test.py`, `lib/private_test_repos_test.sh`. Contrato em `lib/pre_qa/ARTIFACT.md` e `workflow-policy/private-test-repos.md`. Sessão OS-575.

## Host-card: sync do meta clone abortava em stub MCP skip-worktree

- **problema:** no Open do DOP-1291 o `workvm_host_card_sync_meta_clone` falhou com `Entry 'televisao/televisao-front-e2e/.cursor/mcp.json' not uptodate`. O clone do card ainda tinha as suítes e2e versionadas e stubs MCP com `skip-worktree`; `git status` estava limpo. O `checkout -f -B main` recusou avançar, o ensure seguiu com o meta antigo (sem `public_dns_slug`) e o open caiu.
- **por que é um problema:** o login já restaura skip-worktree antes do pull (`workvm_mcp_prepare_repo_pull`); o sync do meta do card não. Qualquer card atrás da main, com stub local nesses paths, fica preso no commit velho e o hook do card quebra em função que só existe na main nova.
- **resolvido como:** `workvm_host_card_sync_meta_clone` carrega `lib/common.sh` se preciso, chama `workvm_mcp_prepare_repo_pull` no `worktree/git` antes do fetch/checkout e `workvm_reapply_skip_worktree_repo` depois. Teste `lib/host_card_sync_meta_clone_test.sh`. Sessão DOP-1291.

## Olie: Open falhava sem clone de `olie-fronts-tests`

- **problema:** depois de tirar `olie/olie-front-tests` do meta, o Open do OS-575 chegou no compose e o `olie-e2e` abortou no bind de `playwright.config.ts`. O Docker criou diretórios root em `playwright.config.ts` e `tests/` porque o path no worktree do card era só leftover (`node_modules`, `test-results`). O LCV-14, sem leftover, já falhava antes com `olie-front-tests ausente`.
- **por que é um problema:** a suíte passou a ser o clone privado `fabriciogferreira/olie-fronts-tests`. O ensure da Olie só testava se a pasta existia; a Televisão já clonava. Sem o clone, cards front não sobem e cards back-only também param no mesmo check.
- **resolvido como:** `olie/sandbox/host-card-ensure.sh` chama `workvm_ensure_project_private_test_clones` no worktree do card (branch do `olie-fronts` do card, senão `main`) e no `~/git/olie`. Exige `playwright.config.ts` arquivo + `tests/`. `olie/post-clone.sh` clona no login/setup. Policy em `private-test-repos.md`.

## Locav: Open/Gap escolhia `DL-102-locav-cards` em vez do PR atual

- **problema:** na colleague review do DL-102 o Open e o Gap alinharam `LocavApi`/`locav-front` a `feature/DL-102-locav-cards` (PRs #222/#326, change-set misturado). Os campos atuais do card são LocavApi#223 e LocavFront#327 em `feature/DL-102-relatorio-contabil-mensal`. `workvm_host_card_resolve_card_branch` devolvia a primeira branch cujo nome contém `DL-102`; o fallback do PR no Card Spec só rodava quando **nenhuma** branch tinha o código. O dump `prs.md` ainda veio com `gh` HTTP 503, sem linha `branch:`.
- **por que é um problema:** Gap, Coverage, Mutation, Tests, Typecheck e a review leem o clone do card. Medir o pacote antigo inventa change-set, pede Gap de novo e pode mandar o card a Validação/Corrigir com o diff errado.
- **resolvido como:** `workvm_host_card_resolve_repo_branch` usa primeiro o PR atual do Card Spec (`branch_from_card_spec`); se `prs.md` não tiver `branch:`, resolve `headRefName` com `gh pr view`. O match por código fica só como fallback. Open/ensure, Gap, Coverage, Mutation, Tests e Typecheck passam por esse resolve. Teste em `lib/host_card_align_shared_branches_test.sh`. `workflow-policy/host.md` e o bootstrap de `colleague-review.md` atualizados. Sessão DL-102.

## Host-card Olie: Tests yarn EACCES e e2e sem E2E_AUTH_TOKEN

- **problema:** no OS-575 o menu Tests saiu `needs_work`. O lint de `olie-fronts` falhou com `EACCES: permission denied, unlink '.../node_modules/.yarn-integrity'` (`node_modules` `root:root` `755`). A suite Playwright falhou 132 testes: `loginAsE2EUser` esperava o heading `Logar no gerencial` e a tela era **Continuar como**, porque o container `olie-e2e` estava com `E2E_AUTH_TOKEN` vazio. O Open reescreve o compose `.env` sem o token, o mint no ensure seguia em falha silenciosa (`seguindo sem token`), e o `front-management` rodava `yarn install` como root no bind do worktree.
- **por que é um problema:** parece regressão do card. Sem o token, dezenas de specs com `storageState` tentam login de UI em `/auth` já autenticado. Sem `node_modules` gravável, Tests e Typecheck do front nem começam. O `chown` de `lib/tests/run.py` só cobria o lint Locav (`bun`).
- **resolvido como:** `compose.front.yml` sobe o Vite como `HOST_UID` com `HOME=/tmp`. O ensure faz `chown` de `node_modules` antes do compose up, preserva `E2E_AUTH_TOKEN` no rewrite do `.env`, retenta o mint e aborta se o token não gravar ou o e2e subir vazio. `lib/tests/run.py` e `lib/typecheck/run.py` chamam `ensure_node_modules_writable` (raiz + `packages/*/node_modules`) antes do install yarn/pnpm/npm. Tests recrea o e2e se o `.env` tem token e o container não; se ambos vazios, `error`. Contrato em `lib/tests/ARTIFACT.md` e `workflow-policy/host.md`. Sessão OS-575.

## Coverage/Mutation: sync do sandbox ignorava `*Test.php` untracked

- **problema:** no LCV-38 o Coverage saiu `error`: Pest não reportou batch-0 (sem clover/Total). O log era `Test file ".../ContractDueReportSupportTest.php" not found`. O scorer viu a Via untracked no worktree do card (`dirty` no `latest.json`), mas `workvm_*_sync_if_needed` decidia “tip limpo” com `git status --porcelain --untracked-files=no`. Com HEAD já stamped, o rsync era pulado e o arquivo novo não existia no sandbox `cov-*`.
- **por que é um problema:** a colleague review deixa testes do revisor uncommitted até o Finalize. Sem o arquivo no sandbox, Coverage/Mutation falham e o gate mente (`error` / 0% fictício). Re-rodar o menu sozinho não resolve.
- **resolvido como:** `workvm_host_card_worktree_dirty` usa porcelain com untracked; Coverage e Mutation chamam esse helper antes de pular o sync. Teste `lib/host_card_worktree_dirty_test.sh`. Contrato em `lib/coverage/ARTIFACT.md` e `lib/mutation/ARTIFACT.md`. Sessão LCV-38.

## Mutation pack: fallback `--class` quando o via é PHPUnit

- **problema:** no DL-235 o Mutation saiu `needs_work` / `blocked`. `tests/Feature/Reports/MonthlyPaymentsReportTest.php` é PHPUnit; o inject pulou a via (`injected: {}`, FQCNs órfãs `AppServiceProvider` e `FinancialLedgerService`). O pack mesmo assim rodou `pest --mutate` sem `--class`; a suíte passou (12 testes) e o Pest exigiu `covers()`/`mutates()`. `workvm_mutation_run_packed_on_sandbox` devolvia `0` após `exit=1`, então o `if ! pack` não caía no `--class`.
- **por que é um problema:** Locav é majoritariamente PHPUnit. Sem o fallback, todo card com Feature test PHPUnit fica `blocked` e a colleague review não mede mutantes in-scope. Reescrever o teste do autor para Pest não é o contrato.
- **resolvido como:** o pack aborta se inject=0 ou há FQCN órfã, e devolve o exit do Pest; o caller apaga `packed.log` e roda 1 `--class` por run. O score usa os logs `--class` quando o packed ficou incompleto. Inject registra skip PHPUnit. Testes: `lib/mutation/mutates_inject_test.py`, `lib/mutation/score_test.py`. Contrato em `lib/mutation/ARTIFACT.md`. Sessão DL-235.

## Locav e Televisão: janelas de cards compartilhavam o mesmo clone

- **problema:** trocar a branch de `LocavApi` ou `locav-front` numa janela Cursor de um card trocava a mesma branch nas outras janelas. O mesmo valia para os clones de produto da Televisão. Todas as janelas apontavam para `~/git/locav/…` e `~/git/televisao/…`.
- **por que é um problema:** dois cards abertos ao mesmo tempo não conseguiam ficar cada um na própria branch. Gap, Tests, Typecheck e a colleague review liam o checkout do outro card.
- **resolvido como:** a Olie já evita isso com clone por card em `worktree/`. Locav e Televisão passam a fazer o mesmo: `prepare_product_isolation` faz `git clone --local` de cada repo de produto para `dir/worktree/<repo>`, o bind do workspace e o compose da Televisão montam esses clones, e `align_shared_branches` faz checkout só no clone do card. Os clones de login em `~/git/<project>/` continuam a base. Rules do meta clone voltam a ficar visíveis (o worktree do card não faz parent-walk em `~/git`). Testes: `lib/host_card_product_isolation_test.sh`, `lib/host_card_align_shared_branches_test.sh`, `lib/host_card_workspace_shared_test.sh`, `lib/host_card_meta_rules_dedupe_test.sh`.

## Locav: Open deixava o clone na branch de outro card

- **problema:** o Open do LCV-38 retomou o card e o Card Spec, mas `LocavApi` ficou em `feature/DL-102-locav-cards` e `locav-front` em `preview`. O ensure imprimiu `workvm_host_card_dns_slug: comando não encontrado`. Os PRs do card estão em `feature/LCV-39-relatorio-vencimentos`, nome que não contém `LCV-38`.
- **por que é um problema:** Gap, Coverage, Mutation, Tests e a colleague review leem o clone compartilhado. Medir DL-102/`preview` inventa change-set e pode mandar o card para Validação sem o diff certo. Sem `dns_slug` o hook Locav não grava DB/prefixo do card.
- **resolvido como:** o hook Locav carrega `lib/host-card-proxy.sh` antes de `dns_slug` e grava `public_dns_slug`. `workvm_host_card_align_shared_branches` passa a valer para Locav (`LocavApi`, `locav-front`), busca `origin`, alinha o tip e, se o nome não tiver o código, usa o branch do PR atual em `media.md`/`prs.md`. Open realinha depois do dump. Gap, Coverage e Mutation também alinham. Teste em `lib/host_card_align_shared_branches_test.sh`.

## Tests Televisão: Pest lê cache/fila de `.env.testing`

- **problema:** o runner do gate injetava `CACHE_STORE` no `docker exec`, e o compose host-card também gravava `CACHE_STORE` / `QUEUE_CONNECTION` no `backend`. Env do processo vence `.env.testing`, então a suíte não via o driver atualizado no arquivo (`CACHE_STORE=database`, `QUEUE_CONNECTION=redis`).
- **por que é um problema:** o teste deixava de usar o serviço declarado no `.env.testing`; qualquer troca nesse arquivo exigia outro override no manager.
- **resolvido como:** `_pest_argv_compose` não passa `CACHE_STORE` no Televisão. Compose host-card deixa de injetar `CACHE_STORE` e `QUEUE_CONNECTION`. Sandbox `testing-db-cache` não patcha mais `CACHE_STORE` no `phpunit.xml`. Locav continua com `-e CACHE_STORE=array`.

## Tests Televisão: fila database + cache database (sem array/sync)

- **problema:** no TV-274 o gate Tests falhou 13 Pest de face discrepancy (`ConsultationFaceDiscrepancyStarted` / e-mail não disparados) com `QUEUE_CONNECTION=database` e nenhum worker. `artisan test --parallel` no container ainda via `CACHE_STORE=redis` do compose host-card → `face-check:slot` compartilhado → HTTP 503 `unavailable` no lugar de 422. Trocar o ambiente para `array`/`sync` fazia a suíte passar e deixava de simular `.env` / `.env.testing`.
- **por que é um problema:** o teste deixava de exercitar lock e fila reais; 503 vs 422 e listener `ShouldQueue` só aparecem no driver de produção.
- **resolvido como:** testes que afirmam efeito de listener enfileirado chamam `$this->processQueuedJobs()` (`queue:work --stop-when-empty`) e mantêm `QUEUE_CONNECTION=database`. Compose host-card Televisão usa `CACHE_STORE=database`; manager Pest e sandbox `testing-db-cache` passam o mesmo driver. Isolamento paralelo continua no DB por token. Locav permanece em `CACHE_STORE=array`.

## Mutation pack: `mutates()` em cada via Pest (não só a maior)

- **problema:** no TV-274 o packed Mutation listou 8 vias e o Pest rodou **32 passed / 142 assertions** nas duas medições — exatamente `ConsultationStoreTest.php`. O inject gravava `mutates()` só na via Pest maior de cada FQCN. `pest --mutate --testsuite=workvm-mutation` (sem `--path` / `--class`) chama `only('__pest_mutate_only')`, então as outras vias da suíte não executavam. O mutante in-scope `44fd92a44a67c8ff` L67 `RemoveMethodCall` (lock da clínica) ficou UNTESTED mesmo com `ConsultationScheduleServiceTest` no pack.
- **por que é um problema:** o score copia o mesmo `packed.log` para todas as vias. Qualquer card com mais de um `*Test.php` no change-set mede só o arquivo maior e pode falhar (ou passar) mutantes que os outros testes matariam.
- **resolvido como:** `lib/mutation/mutates_inject.py` injeta `mutates()` em **cada** via Pest da suíte, com os FQCNs daquele job. PHPUnit continua skip. Teste `lib/mutation/mutates_inject_test.py`. Contrato em `lib/mutation/ARTIFACT.md`. Sessão TV-274.

## Host-card: Caddy cai com dois projetos no mesmo CODE (`tv-274`)

- **problema:** `olie-tv-274` (portas 26000) e `televisao-tv-274` (26400) geravam o mesmo `dns_slug=tv-274`. O writer em `lib/host-card-proxy.sh` emitia dois blocos `http://api.tv-274.olie.localhost`. Caddy saía com `ambiguous site definition`; `workvm-host-card-proxy` ficava `Exited (1)`. Playwright em `devframe.tv-274.olie.localhost` dava `ERR_CONNECTION_REFUSED` enquanto `:26401` respondia 200. HISTORICO já cobria proxy down por Caddyfile-as-directory; esta causa é slug duplicado entre projetos.
- **por que é um problema:** o DNS público era derivado só do código do card. Qualquer CODE repetido em dois produtos derruba o Caddy compartilhado e o e2e de todos os cards em `:80`. Renomear `dns_slug` quebraria DB/redis (`db_tv_274`, `hc_tv_274_`).
- **resolvido como:** `dns_slug` continua sendo identidade de DB. `workvm_host_card_public_dns_slug` mantém o slug curto no card mais antigo (`created_at`) e usa o `id` do card nos colisores mais novos (`televisao-tv-274`). O writer do Caddyfile publica o slug público e `assert_caddyfile_unique_sites` falha se ainda houver Host duplicado. Ensure hooks gravam `public_dns_slug` + `api_dns`/`front_dns` e carregam `lib/host-card-proxy.sh` do worktree do card. Teste `lib/tests/host_card_public_dns_test.sh`.

## Televisão: suítes privadas Playwright + Vitest (branch por card)

- **problema:** as suítes `televisao-front-e2e` / `televisao-meet-front-e2e` viviam versionadas no meta-repo, com uma ponta compartilhada entre cards. Migração de rota num card derrubava Tests nos outros. A Olie já extraiu isso para `fabriciogferreira/olie-fronts-tests` (Playwright + Vitest, branch por card).
- **por que é um problema:** TV-274 e cards seguintes precisam escrever testes pessoais sem misturar ponta de suíte no meta, e sem colocar Vitest/Playwright pessoal nos remotes da empresa (`televisao-front` já tem `bun test` no CI).
- **resolvido como:** clones privados `fabriciogferreira/televisao-front-tests` e `televisao-meet-front-tests` (pastas locais continuam `televisao-*-e2e`). `post-clone` / host-card ensure clonam e fazem checkout da branch do card. Manager Tests roda Vitest (Docker `node:22` + npm) + Playwright. Finalize commita e faz push da suíte, sem PR da empresa. Prompts/policy em `workflow-policy/frontend-testing.md` e `private-test-repos.md`. Testes `lib/tests/tv_front_unit_test.py`, `lib/pre_qa/plan_test.py`, `lib/gap/seed_test.py`.

## Card Spec: dump recusa etapa de outro funil no mesmo card

- **problema:** no OS-575 o menu **Card Spec** saía com `current funnel_step id 1558 ('Em andamento') is not in Dev - Olie Principal catalog`. O card está em **QA/CR** (`1452`) no funil Dev (`286`) e em **Em andamento** (`1558`) no funil **Olie - Suporte** (`304`). `slim_project` validava todas as `funnel_steps` contra o catálogo Dev. O caso L/T em HISTORICO (“catálogo de funil por projeto”) era outro: projeto errado, não segundo funil no mesmo card Olie.
- **por que é um problema:** todo card OS- (ou outro prefixo) ligado também ao Dev - Olie Principal quebrava Card Spec / dump do Open; colleague-review e correction paravam em Spec ausente.
- **resolvido como:** `catalog_funnel_steps` em `lib/olie_card_dump.py` ignora `project_funnel_id` de outro funil e só valida/grava a etapa do catálogo do `--project`. Cited stage (`cited_stage_row` / `refresh_cited_card_folder`) usa o mesmo filtro, senão `steps[0]` podia ser Em andamento. Etapa desconhecida **no** funil Dev continua abortando. Testes em `lib/dev_funnel_test.py` e `lib/olie_card_dump_cited_test.py`.

## Coverage: nproc-1 sem teto 18

- **problema:** o Coverage paralelo ficou em `nproc-1` com teto 18 depois do jarvis antigo; Mutation já usava `nproc-1` sem teto.
- **por que é um problema:** no i9-13900K (`nproc=32`) o Coverage deixava 13 threads ociosas em relação ao Mutation.
- **resolvido como:** `workvm_coverage_slot_processes` passa a `nproc-1` sem teto, igual Mutation (neste host: 31). Override `WORKVM_COVERAGE_PROCESSES` permanece. Guards de suíte vazia / Clover 0% continuam. Docs ARTIFACT, ORCHESTRATION e prompts Coverage dos três projetos. Teste `lib/tests/worker_defaults_test.sh`.

## Tests: não reexecutar Pest já verde

- **problema:** re-rodar o manager **Tests** depois de um Pest `pass` (por exemplo com fronts/e2e ainda vermelhos) disparava de novo `php artisan test` / a suíte completa.
- **por que é um problema:** no Olie a suíte Pest leva minutos; o re-run existia para os outros repos, e o backend já verde pagava o mesmo custo.
- **resolvido como:** `lib/tests/run.py` no modo full (todos os projetos com runner Pest) reaproveita o `pass` Pest da `latest.json` anterior quando tip + fingerprint da árvore da API batem. Artefato antigo sem fingerprint reaproveita se tip e dirty forem iguais. Os outros repos continuam rodando. Force: `WORKVM_TESTS_FORCE_PEST=1`. Test Changed não reaproveita. Teste `lib/tests/pest_reuse_test.py`. Contrato em `lib/tests/ARTIFACT.md`.

## Pest: teto de 31 processes

- **problema:** o default do Pest paralelo ficou em 22 (`min(nproc, 22)` / `WORKVM_HOST_CARD_PEST_PROCESSES=22`) por SIGSEGV no jarvis antigo com nproc=24.
- **por que é um problema:** o host atual é i9-13900K com nproc=32; o teto 22 deixa 10 threads ociosas no Tests e no `workvm-host-card-pest`.
- **resolvido como:** teto **31** em `bin/workvm-host-card-pest`, `lib/tests/run.py`, `actions/tests.sh` e no warm de DBs (`olie/sandbox/host-card-pest-db.sh`, prewarm). Override `WORKVM_HOST_CARD_PEST_PROCESSES` permanece. Coverage e Mutation seguem `nproc-1`. Locav host-card Pest continua serial. Teste `lib/tests/worker_defaults_test.sh`.


## Mutation: sem baseline separado por *Test.php

- **problema:** o medidor rodava `php artisan test` em cada via antes do `pest --mutate`. O Pest já reexecuta a suíte e não muta se o exit for ≠ 0. O score lia `baseline/*.log`; packed vermelho sem UNTESTED virava `pass` 100%.
- **por que é um problema:** no DOP-1291 várias corridas `--ignore-ledger` imprimiram pass com packed `16 failed` / `FrameMaxLimitException` e mutate que nunca começou. O passo extra não filtrava o pack (vias vinham de `ok.safes` da baseline, mas o gate real é o Pest).
- **resolvido como:** `workvm-host-card-mutation` muta direto (pack com todas as vias remaining; PACK=0 / HOST_SERIAL vão a `--class`). `lib/mutation/score.py` lê `mutate/packed.log` ou os logs de mutate: suíte inicial vermelha, infra, log vazio ou suíte verde sem `Mutations`/`Score` → `blocked`. Teste `lib/mutation/score_test.py`. Docs ARTIFACT, prompts mutation (olie/locav/televisao), ORCHESTRATION Olie/Televisão.

## Coverage/Mutation: ignorar o ledger (`--ignore-ledger`)

- **problema:** Coverage e Mutation pulam arquivos com `skip_sha` e o Coverage aplica ratchet `prev+1`. Não havia como remedir o change-set como se o ledger estivesse vazio.
- **por que é um problema:** testar o medidor (primeira corrida, ratchet, skip) exigia apagar rows do ledger XDG à mão.
- **resolvido como:** `--ignore-ledger` e `WORKVM_IGNORE_LEDGER=1` em `workvm-host-card-coverage` / `-mutation`, `actions/coverage.sh` / `mutation.sh` e `manager.sh`. O plan não marca `skip_sha`; o score de Coverage trata `prev` como ausente. Pass continua fazendo upsert. `--all` permanece o hatch da árvore inteira. Teste `lib/tests/ignore_ledger_test.py`.

## Gap: testes de todos os repositórios do card

- **problema:** o manager **Gap** (Olie, Locav e Televisão) só listava `*Test.php` da API. Card que mudava front / Cypress / Vitest / Playwright saía com seed só de backend; front-only virava `skip_no_backend`. No Televisão, `*.test.tsx` também ficava de fora.
- **por que é um problema:** o handoff exige teste em cada camada que o card tocou, em qualquer produto. Gap só de Pest deixa buraco de front passar até Tests.
- **resolvido como:** `lib/gap/seed.py` v2 varre os mesmos repos do manager Tests em `olie` / `locav` / `televisao` (dirty + untracked), inclusive `.test.tsx`. `tests[]` ganha `repo`/`kind`. Front-only fica `ready`. Prompts dos três produtos julgam Pest + front + suíte privada. Teste `lib/gap/seed_test.py`.

## Workers oficiais: mutation/coverage 18, Pest 22, e2e 12

- **problema:** o menu Tests ainda forçava e2e Olie em 6; `televisao-front-e2e/run.sh` caía em 1; configs Playwright da Televisão e `.env.example` falavam 3; docs de mutation/coverage ainda descreviam `nproc-1` sem teto.
- **por que é um problema:** o agente e o gate mediam com quantidades diferentes das oficiais (mutation/coverage 18, Pest 22, e2e 12).
- **resolvido como:** `actions/tests.sh` default `E2E_WORKERS=12` em todo projeto; runners e configs da Televisão em 12; prompts/ORCHESTRATION passam a citar o teto 18. Pest do sandbox Locav continua serial (um DB de teste). Locav não tem Playwright. Teste `lib/tests/worker_defaults_test.sh`.

## Host-card: mapa de containers no Runtime, sem `docker ps`

- **problema:** no DOP-1291 o agente rodou `docker ps` e chutou `web`/nginx para achar o access log da API. O PHP `app` já estava no `CLAUDE.md`; o log HTTP fica no compose `http` (`hc-olie-<code>-http-1`). O Runtime só dizia “outros serviços no compose `hc-…`”.
- **por que é um problema:** cada verificação de request no card paga descoberta de container e nomes da VM (`olie-web`, nginx).
- **resolvido como:** `host.md` **Card containers** lista `app` / `http` / `front-management` / `olie-e2e`. O Open (`host-card-patch-api-runtime-docs.py`) injeta o mesmo mapa no `CLAUDE.md` e em `olie-project.mdc`. Teste `host-card-patch-api-runtime-docs_test.sh`.

## Host-card: Vitest privado no Docker + npm, não Yarn no host

- **problema:** no DOP-1291 o agente rodou `yarn test:unit` no shell do host e levou `yarn: command not found`. O host-card não instala Yarn no host. `front-management` tem Yarn mas só monta `olie-fronts`; `olie-e2e` monta Playwright, não `unit/`. A policy ainda mandava `npm install` / `npm run test:unit` no host.
- **por que é um problema:** todo card de front que prova helper Vitest cai no PATH do host e o agente improvisa (`./node_modules/.bin/vitest`) em vez do runner do manager.
- **resolvido como:** `bin/workvm-host-card-front-unit` sobe `node:22` com npm, o mesmo `build_olie_front_unit_cmd` de `lib/tests/run.py`. Prompts/rules (`implementation.md`, `frontend-testing.md`, `host.md`, README e rules da suíte) mandam esse wrapper. Teste `lib/tests/olie_front_unit_test.py`.

## Host-card: CLAUDE.md manda `olie-api-main`

- **problema:** no DOP-1291 o agente rodou `docker exec olie-api-main` e o container não existia. O PHP do card é `hc-olie-dop-1291-app-1`. O texto injetado vinha do `CLAUDE.md` da empresa e das rules overlay `olie-project.mdc` / `testing.mdc`.
- **por que é um problema:** todo Open de host-card injeta o nome da VM; o primeiro artisan/Pest do card falha até alguém diagnosticar o compose.
- **resolvido como:** `host-card-patch-api-runtime-docs.py` reescreve Runtime no worktree (`hc-<id>-app-1` + `workvm-host-card-pest`) e marca `CLAUDE.md` com skip-worktree. Roda depois do overlay (Open/Expand) e no reapply pós-checkout. O `CLAUDE.md` remoto não muda. Teste `olie/sandbox/host-card-patch-api-runtime-docs_test.sh`. Nota em `olie/prompts/workflow-policy/host.md`.

## MCP shadcn: shim `npx` sem Node ativo no mise

- **problema:** no DOP-1291 o plugin Cursor `shadcn` subia `npx shadcn@latest mcp` e morria com `mise ERROR No version is set for shim: npx`. Node `26.15.1` já estava instalado; faltava versão global. `workvm-ensure-mise-node.sh` só rodava `mise install --force` e o shim continuava inativo — o Open ainda engolia o erro (`|| true`).
- **por que é um problema:** todo card novo reabria o Cursor com o MCP shadcn `disconnected`; o paliativo `mise use -g` na sessão não cobre wipe de `~/.config/mise` nem máquina sem o arquivo.
- **resolvido como:** o ensure ativa a versão já instalada com `mise use -g` e só reinstala se o `npx` ainda falhar. Teste `bin/workvm-ensure-mise-node_test.sh` (config isolada). Nota em `olie/prompts/workflow-policy/host.md`.

## Card Spec: etapa dos cards citados em `cited.md`

- **problema:** no DOP-1291 o plano precisava da etapa de 11 dependências. O Card Spec só dumpava o card, o pai e os filhos. Pastas irmãs em `cards/` eram dumps velhos (DOP-1140 ainda **Em progresso**). O agente fez 11 `get-project-details` — payload inteiro só para ler a etapa.
- **por que é um problema:** cada implementação com “Depende de” pagava MCP pesado; dump irmão stale mentia o bloqueio.
- **resolvido como:** o dump lê códigos e ids **rotulados** só na descrição + Caderno deste card (não UUID de `media.md`). Um salto. Atualiza a etapa no disco (`stage.json`; dump completo antigo só troca a etapa, sem apagar Caderno/PR) e grava `cited.md` no card aberto. Sem recursão. Prompt: ler `cited.md`, não MCP. Teste `lib/olie_card_dump_cited_test.py`.

## Olie: branch do card vem da timeline, não do form 394

- **problema:** no DOP-1291 o `implementation.md` pedia a branch **do form**. O slim do Card Spec só guarda o form 762, então o agente chamou `get-project-details` / forms ao vivo. O nome `feature/DOP-1291-funnel-config-rest-routes` já estava no `media.md` (`Campo Branch` / `[Gerador de branch]`).
- **por que é um problema:** cada implementação pagava MCP pesado só para ler um campo que o dump da timeline já tinha.
- **resolvido como:** contrato em `olie/prompts/implementation.md` + **Card branch** em `olie/prompts/workflow-policy/card-context.md`: a branch é o último evento da timeline. Sem o evento → parar e pedir Card Spec de novo; não buscar o form 394. `olie_card_dump.py` copia esse nome para `project.md` **Branch**. Teste em `lib/olie_card_dump_branch_test.py`.

## Olie host-card: inferência de repo pelo Card Spec

- **problema:** no DOP-1291 o Open clonou só `api-main` + `git`. O título dizia **Front da configuração de funil** e o Caderno mandava levantar no `olie-fronts`, mas o script só olhava PR e branch. A palavra `Front` não casava com `front-end`, as páginas do Caderno não entravam no texto lido, e `docs`/`Postman` do dump marcavam o card como ambíguo sem acrescentar o repo. Sem branch no `olie-fronts`, o stack ficou só `back`. Foi preciso Expand Repos.
- **por que é um problema:** card de front óbvio abre sem o repositório e sem a stack da UI; o agente para até o Expand.
- **resolvido como:** `lib/host_card_repos.py` lê título/descrição deste card (slim + `project.md`) e o Caderno, e grava o repo com source `spec` quando o sinal é claro. No título/descrição, `Front` basta (DOP-1291). No Caderno só entram pistas fortes (`olie-fronts`, Vue, cockpit, e2e…), para o épico não herdar o filho “Front da configuração”. `tela` sozinha não puxa o front. `media.md` / `prs.md` / lista de filhos ficam de fora (tabela de review e PR de locale marcavam API como front). Dump `docs`/Postman deixa de contar como pista. O ensure promove `stack_groups` para `back front` quando `repos.json` inclui `olie-fronts`. Testes em `host_card_repos_test.py`. Nota em `olie/prompts/workflow-policy/host.md`.

## Mutation pack: skip PHPUnit vias + --class fallback (Locav)

- **problema:** no DL-102 Mutation `--all` o pack inject abortava com `ValueError: no insert point` em shells PHPUnit (`AuthTest`, etc.). Dentro de `if ! pack…` o `set -e` não abortava a função → mutate packed rodava sem inject (falsos 100%) ou score `needs_work` com blocked em massa.
- **por que é um problema:** Locav tem ~7 Pest `it()` vs ~118 PHPUnit; `mutates()` só cabe em Pest. MEASURE_ALL marcava “No tests found” como baseline OK.
- **resolvido como:** `lib/mutation/mutates_inject.py` escolhe só vias Pest e não levanta em PHPUnit; `workvm-host-card-mutation` aborta pack se inject=0 → fallback `--class`; baseline “No tests found” não entra em ok.safes; `score.py` marca esses como `empty`. Sessão DL-102.

## Prepare Locav/TV: adicionar Revisor(es) em QA/CR

- **problema:** no DL-102 (e demais Locav/TV) o Prepare em QA/CR iniciava a execução sem preencher **Revisor(es)**. Olie tem automação #5625 (“ao iniciar execução, adicionar quem iniciou como Revisor”); Locav/Televisão não. Colleague ficava fora do campo até editar à mão.
- **por que é um problema:** board sem revisor no funil; handoff de review invisível; atrito repetido em todo card L/TV em QA/CR.
- **resolvido como:** `add_authenticated_revisor` em `lib/pre_qa/mgmt.py` (append no form 117 / edge 2068); Prepare (`lib/prepare/run.py`) chama em Locav/Televisão quando etapa = QA/CR, o card **não** está atribuído a mim e eu **não** estou na lista. Constantes em `locav_dev_funnel` / `televisao_dev_funnel`; helpers em `plan.py`; testes em `plan_test.py`; `board.md` L/TV.

## Locav sandbox: remover Passport (Sanctum only)

- **problema:** no DL-102 a Mutation `--all` bloqueou 118 baselines: `before_job` falhava com `There are no commands defined in the "passport" namespace` e `chmod: cannot access 'storage/oauth-*.key'`.
- **por que é um problema:** LocavApi já usa Sanctum (`composer` sem Passport). O hook ainda gerava/chmod oauth keys → todo Pest no sandbox (Mutation/Coverage/Tests) abortava sem summary.
- **resolvido como:** `locav/sandbox/project.sh` remove `ensure_passport_keys` e o chmod oauth; `locav/start.hook.sh` remove `passport:keys` / `passport:client`; docs `locav/README.md` + `locav/sandbox/README.md`. Destruir sandbox mut antigo e re-medir. Sessão DL-102.

## Finalize: push `locav-front` com clone em `preview` (src refspec)

- **problema:** no LCV-39 o Finalize saiu `needs_work`: após commit/Format no LocavApi, `push_repos` tentou `git push origin feature/lcv-39-…` no `locav-front` em `preview` sem branch local → `src refspec … não corresponde a nenhum`.
- **por que é um problema:** clones Locav/TV são shared; o front do card já está no remoto com PR aberto. Sem o skip, o handoff trava; o `HEAD:<branch>` ainda arriscaria sobrescrever o tip da feature com `preview`.
- **resolvido como:** `lib/pre_qa/run.py` `push_card_branch` — se HEAD ≠ card branch e não há ref local, `skipped` (não `needs_work`). Sessão LCV-39.

## Sandbox sync: Permission denied em `storage/app/public` (uploads Pest)

- **problema:** no LCV-39 o gate Tests saiu `error` no sync: `rsync --delete` falhou em `storage/app/public/materials/old_*.png` (nobody:nobody) no sandbox `tests-lcv-39-0`.
- **por que é um problema:** Pest grava uploads no container; o host não apaga esses arquivos. Qualquer re-sync (Tests/Coverage/Mutation) quebra com Permission denied até limpeza manual.
- **resolvido como:** `lib/sandbox/manager.sh` exclui `storage/app/public` e `storage/app/private` do rsync (como logs/framework); `locav/sandbox/project.sh` `ensure_writable_dirs` faz `find … -delete` + chmod no container. Sessão LCV-39.

## Manager Tests: default Pest `WORKVM_HOST_CARD_PEST_PROCESSES=22`

- **problema:** o menu Tests forçava 12 processos quando a env estava vazia; no jarvis o teto seguro do bin é 22 (`min(nproc,22)`).
- **por que é um problema:** suite mais lenta sem necessidade; o cap 12 era headroom de RAM da época Cursor+e2e no mesmo cgroup — o gate já roda fora do `app-cursor-*.scope`.
- **resolvido como:** `actions/tests.sh` default `22`; doc em `olie/prompts/workflow-policy/host.md`. Override ainda livre. Sessão LCV-39.

## Coverage Locav: `/tmp/pest-hc` ausente no sandbox (ParaTest)

- **problema:** no LCV-39 o Coverage saiu `error`: Pest não reportou batch-0 (sem clover/Total). Log: `touch(): Unable to create file /tmp/pest-hc/worker_… No such file or directory` no ParaTest (`WrapperWorker.php`).
- **por que é um problema:** `workvm-host-card-coverage` passa `TMPDIR=/tmp/pest-hc` com `--parallel`; Olie/Televisão já criavam o dir no `before_job`, Locav não. Medição inválida, `agent_action` nulo, re-run sozinho falha igual.
- **resolvido como:** `locav/sandbox/project.sh` — `workvm_sandbox_locav_ensure_pest_tmpdir` em `ensure_writable_dirs` + `before_job`; nota em `locav/sandbox/README.md`. Sessão LCV-39.

## Locav: agent-docker Pest hang (shared-data-only) → pest via sandbox

- **problema:** no LCV-39 a correção rodou `workvm-host-card agent-docker --container app -- php artisan test…` e ficou ~5 min em “aguardando bridge” até SIGTERM. `meta.stack` = `locav-shared-data-only` (sem `hc-*-app-1`); bridge user unit estava inactive; `locav-backend` ausente; host sem `php`.
- **por que é um problema:** o prompt `host.md` ainda apontava `agent-docker --container app` / fallback Sail. Agentes e correções travam o Pest e disparam stop-on-broken-tooling em todo card Locav.
- **resolvido como:** `workvm-host-card-agent-docker` falha rápido em Locav shared-data / `--container app` e aponta o caminho certo; `workvm-host-card-pest --project locav` sync+job no sandbox `tests-<code>-0` (igual `lib/tests/run.py`); `locav/prompts/workflow-policy/host.md` + `gates.md` documentam o Pest via sandbox e proíbem agent-docker/app e `locav-backend`. Sessão LCV-39.

## LocavApi: rule de comentários `//* … imports` (CR LCV-39)

- **problema:** review pediu “Comentar importações corretamente”; a convenção só existia nos arquivos e a IA omitia. `.cursor/` no clone LocavApi é excluído do git (`info/exclude`).
- **por que é um problema:** o mesmo miss volta em todo card PHP novo.
- **resolvido como:** overlay `locav/overlay/LocavApi/cursor/rules/php-import-sections.mdc` (espelho no `.cursor/rules` do clone no ensure). Sessão LCV-39.

## Coverage: suite vazia (`No tests found`) não vira `needs_work` + teto 18 procs

- **problema:** `workvm-host-card-coverage` no DOP-1142 pediu Pest `--parallel` com `nproc-1=23`, o job levou ~145s (prep de testing DBs) e o Pest devolveu `No tests found` em 0,24s com Clover 0% nos `app/` do batch. O score tratava o Clover como medição real → `needs_work` com dezenas de fails fictícios; CPU quase idle.
- **por que é um problema:** o agente/revisor fecha gaps que não existem; gate Coverage mente; parallel “no papel” não exercita a suite.
- **resolvido como:** (1) `workvm_coverage_slot_processes` teto 18 (igual Mutation). (2) guard pós-`phpunit_temp` (0 `*Test.php` na suite → abort). (3) `--fail-on-empty-test-suite` + descarte de Clover se o log tem `No tests found` / `suite_empty`. (4) `score.pest_suite_empty` / `batch_coverage_measured` / `measurement_error` → `error` em vez de gaps. Cópia forense `batch-N.phpunit.xml`. Docs: `lib/coverage/ARTIFACT.md`. Sessão DOP-1142.

## Finalize: shim `yarn` no commit + `finalize-skip-gates.json` (Tests)

- **problema:** (1) `olie-fronts` husky `yarn commitlint` falhava no Finalize (`yarn: comando não encontrado`, exit 127). (2) author handoff bloqueava em Tests `needs_work` mesmo com skip explícito do usuário (e2e/proxy).
- **por que é um problema:** handoff trava com api-main já commitado; e2e infra não pode ser resolvido no produto.
- **resolvido como:** `commit_env_for` + shim `~/.cache/workvm/bin/yarn` encaminha para `commitlint` em `node_modules/.bin`; `finalize-skip-gates.json` (`skipped: ["tests"]`) + `tests_gate_blocks`. Sessão DOP-1140.

## Typecheck: PHPStan via vendor do container (`SB_API_VENDOR`), não stub do worktree

- **problema:** `lib/typecheck/run.py` checava `repo/vendor/bin/phpstan` no host; no host-card Olie esse path é só `README.host-card.md` (vendor real em `…/<card>/vendor` montado como `SB_API_VENDOR` → `/var/www/html/vendor`). Resultado: `api-main` sempre `skipped` / gate `empty` sem analisar PHP (DOP-1140).
- **por que é um problema:** Typecheck “verde” sem PHPStan; tipagem do change-set não entra no artefato.
- **resolvido como:** `container_has_file` + probe `docker exec … test -f <workdir>/vendor/bin/phpstan` antes do `analyse`. Teste `lib/typecheck/run_phpstan_test.py`. Sessão DOP-1140.

## Mutation: teto default 18 processos (`nproc-1`)

- **problema:** packed mutate com `nproc-1` uncapped (23–24) estourava RAM+swap >90% e o oomd matava Cursor/Chrome no meio da medição (DOP-1140).
- **por que é um problema:** gate sem `latest.json` novo; sessão do agente/browser cai.
- **resolvido como:** `workvm_mutation_slot_processes` capa o default em 18; `WORKVM_MUTATION_PROCESSES` continua override explícito. Sessão DOP-1140.

## Mutation/Coverage: reclaim `running_job` órfão (não dropar slot)

- **problema:** abort do manager/Cursor no meio do baseline deixava `mut-<code>-0` em `state=running_job`; o próximo Mutation syncava ok e depois `pool: drop … running_job — sem baseline vazio` / `sem slots ready/idle` (exit 1), sem gravar `latest.json`.
- **por que é um problema:** medição impossível até destroy manual; mensagem do manager apontava JSON inexistente; agente não tinha artefato.
- **resolvido como:** `lib/sandbox/job.sh` (`reclaim-orphan` + soft reclaim no `job run` se `running_job`); `workvm-sandbox reclaim-orphan [--force]`; `workvm-host-card-mutation` (owned `--force`, external soft) e Coverage create/external. Prompt `mutation-testing.md`. Sessão DOP-1140.

## Mutation: pack suite + `mutates()` + `--parallel` (default)

- **problema:** cada `--class` no warm pool reexecutava baseline da suíte cheia (~1833 tests) × N FQCNs; multi-`--class` / multi-path + ParaTest falhavam; wall da Mutation dominava o card.
- **por que é um problema:** TV-281 com 10 classes: ~222s em fila vs ~41s empacotado (~5.4×); Coverage já empacota vias numa suite temp.
- **resolvido como:** `workvm-host-card-mutation` default `WORKVM_MUTATION_PACK=1` — suite `workvm-mutation` (`lib/mutation/phpunit_temp.py`), inject sandbox-only `mutates()` (`mutates_inject.py`), um `pest --mutate --covered-only --parallel`, fan-out de log para o score. Opt-out `PACK=0`. Docs: ARTIFACT, prompts mutation (olie/locav/televisao), ORCHESTRATION, spike `lib/mutation/spikes/tv-281/`.

## Host-card Postgres shared-data: wait estável pós-initdb

- **problema:** no first boot de `televisao-hc-pgsql` (e pares Locav/opbed/boilerplate), `pg_isready` passava no servidor temporário do `initdb`; o provision (`CREATE DATABASE`) caía no shutdown com `FATAL: the database system is shutting down` e o Open falhava.
- **por que é um problema:** primeira abertura de TV/Locav/… no jarvis quebrava mesmo com containers “Started”; retry manual só funcionava depois do Postgres real subir.
- **resolvido como:** `host-card-shared-data.sh` (televisao/locav/opbed/boilerplate-laravel) exige 3 checks consecutivos de ready (loop até 90×2s) antes de retornar ok.


## Host-card: reforço `host-card-meta-repo-path` (nunca `~/git`)

- **problema:** o agente ainda escrevia em bare `~/git` (ex.: `olie/sandbox/compose.slim.yml`) e pedia permissão fora do workspace; a rule versionada tinha sido removida no refactor local.
- **por que é um problema:** atrito de approve, estado duplicado, clone do card fica sem a alteração.
- **resolvido como:** recriada `.cursor/rules/host-card-meta-repo-path.mdc` (`alwaysApply`) no `git/` do card — writes só em roots do workspace; dentro do workspace não pedir permissão; `~/git` só se o usuário pedir explícito.

## Sandbox uncapped global + Coverage/Mutation 1 slot (todos os projetos)

- **problema:** 1 sandbox / nproc-1 / sem cpus-mem tinha ficado só no Olie; Locav/TV/opbed/… ainda devolviam 1g/1.5 e o manager forçava caps.
- **por que é um problema:** mesma medição em outro projeto voltava ao pool largo e CPU limitada.
- **resolvido como:** manager default `mem/cpus=0` para **qualquer** project (`--mem/--cpus` ou `WORKVM_SANDBOX_MEM/CPUS` / `USE_PROJECT_LIMITS=1` para teto); strip central pós-`render_compose`; plugins `project_*` → `0`; Coverage/Mutation bins já eram globais (`JOBS|1`, `nproc-1`); prewarm cov/mut = 1.

## Olie host-card: `add --group front` rebinda via Expand Repos

- **problema:** `add --group front` só re-rodava ensure; com meta do card atrasado do bind seletivo, o workspace montava backoffice/landing/docs/… mesmo com `repos.json` só em `api-main`.
- **por que é um problema:** multi-root voltava a injetar Rules de repos fora do card; Expand Repos existia mas o `add` não chamava.
- **resolvido como:** após o ensure, `workvm_host_card_add` chama `expand-repos` (`--repo olie-fronts` quando o grupo é front). Allowlist + workspace ficam coerentes com `repos.json`.

## Olie host-card: Revisão produção → workspace só `git`

- **problema:** Open seletivo ainda montava `api-main` (+ fronts do sticky `repos.json`) quando o card já estava em **Revisão produção**; a revisão é só gui1 e o chat pagava Rules/CLAUDE dos product repos à toa.
- **por que é um problema:** tokens sem ganho; produção não edita código local.
- **resolvido como:** Card Spec (`project.slim.json`) marca `workspace-mode=meta-only`; `bind_workspace_worktree` monta só meta `git`; discover pula LLM e **não** encolhe `repos.json` (sticky para Corrigir/Expand). Testes em `host_card_repos_test.py` / `host_card_repos_bind_test.sh`. Notas em `olie/prompts/workflow-policy/host.md` + `production-review.md`.

## Olie host-card: discover antes do Cursor (infer + LLM opcional)

- **problema:** mesmo com workspace seletivo, o Open ainda clonava/bindava `api-main` antes de saber o escopo; o chat de descoberta pagava ~10K do `CLAUDE.md` e o paste do prompt vinha depois.
- **por que é um problema:** Spec já existe via dump sem janela; LLM no multi-root com api-main é pedágio inútil.
- **resolvido como:** `workvm_host_card_olie_discover_repos` no ensure hook **antes** do prepare — Card Spec → infer script → se ambíguo, `agent -p --cwd worktree/git` (só meta) grava extras em `repos.json` → aí clones/compose → Open abre Cursor. `WORKVM_HOST_CARD_LLM_REPOS=auto|force|off`. CLI `discover-repos`. Heurística/parse em `lib/host_card_repos.py`. Testes unitários de ambiguous/LLM parse.

## Olie host-card: clone/workspace seletivo (tokens / CLAUDE.md)

- **problema:** Open clonava todos os `CLONE_REPOS` e o `.code-workspace` montava backoffice/docs/landing/… — cada chat pagava ~28K tokens de Rules (`CLAUDE.md` / mintlify) só no “oi”.
- **por que é um problema:** multi-root injeta `CLAUDE.md` da raiz de cada pasta sempre; a maior parte dos cards só mexe em api-main (+ às vezes fronts).
- **resolvido como:** `olie/cards/<CODE>/repos.json` (sempre `api-main`; infer PRs/`prs.md` + branch na base; sticky). `prepare_olie_isolation` / `bind_workspace_worktree` só allowlist; meta `git` sempre. Open/ensure resolvem cedo; CLI/menu **Expand Repos** (`workvm-host-card expand-repos`) para o agente completar depois. Stack front continua via `add --group front` / infer. Testes: `lib/host_card_repos_test.py`, `lib/host_card_repos_bind_test.sh`. Notas em `olie/prompts/workflow-policy/host.md` + `implementation.md`.


## Caderno «Como validar em produção»: agente só texto; Finalize posta

- **problema:** no LCV-39 o `implementation.md` mandava o agente chamar `create-notebook-page-tool` / `edit-notebook-page-tool` para gravar «Como validar em produção». A chamada MCP pedia Auto-review Ask e o usuário pulou — a página não ia para o Caderno.
- **por que é um problema:** mesmo contrato da Evidência/Decisões (agente gera texto; script executa) quebrava no Caderno; atrito de aprovação MCP no paste de implementação.
- **resolvido como:** agente grava só `finalize-notebook-como-validar.json` sob `*/cards/<CODE>/`. `lib/pre_qa/run.py` (`post_notebook_como_validar`) no Finalize author faz upsert (create ou replace blocks). Prompts olie/locav/televisão (`implementation`, `finalize`, `card-context`), `ARTIFACT.md`, rule `finalize-script-owns-card-writes.mdc`.

## GitHub só via `gh` (sem plugin MCP)

- **problema:** o plugin GitHub do Cursor entrava em todo chat (schema das tools) e a policy ainda preferia GitHub MCP para leituras/approve, enquanto Finalize/`gh` já cobriam o fluxo.
- **por que é um problema:** tokens extras sem ganho; dois caminhos (MCP vs `gh`) para a mesma API.
- **resolvido como:** policy `*/prompts/workflow-policy/tools.md` + `meta-repo.mdc` + `permissions.json` — GitHub só com `gh` (`all` por keyring). Desligar o plugin GitHub no Cursor. Olie MCP permanece para board/card.

## Agent sandbox: `gh` “token invalid” / Forbidden (keyring)

- **problema:** no Shell do agent sem `required_permissions: ["all"]`, `gh auth status` / `gh api` reportavam token invalid / Forbidden; no terminal do usuário o `gh` (keyring) estava ok. O agente pedia `gh auth login` de novo.
- **por que é um problema:** atrito recorrente e falso diagnóstico; o token nunca quebrou — o sandbox não lê o keyring.
- **resolvido como:** allow em `.cursor/permissions.json` elevando `gh` com `all`; `stop-on-broken-tooling` + `*/prompts/workflow-policy/host.md` tratam esse sintoma como cluster de sandbox (não pedir `gh auth login`). `workvm_apply_cursor_permissions` promove o JSON para `~/.cursor/permissions.json`.

## Meta-rules: silence é local — não versionar stubs

- **problema:** o commit que deduplicava rules no host-card commitou `.cursor/rules.hostcard-hidden/*.mdc` como stubs e **apagou** o texto real de `.cursor/rules/` no git. Um `pull` no `~/git` live destruiria o `alwaysApply`. Restaurar as rules no working tree do card **sem** re-rodar o silence fazia o Cursor descobrir de novo `~/git` + `worktree/git` (Rules ~2×).
- **por que é um problema:** as rules do meta deixam de existir na discovery (`~/git/.cursor/rules`); só restam stubs — ou, no restore, voltam duplicadas até o silence.
- **resolvido como:** restaurar o conteúdo completo em `.cursor/rules/` (fonte versionada); `workvm_host_card_silence_meta_clone_always_apply` continua **só no working tree** do card (`mv` + `skip-worktree`). `.gitignore`: `.cursor/rules.hostcard-hidden/` **depois** de `!.cursor/**` (senão o negate reabre a pasta). Não commitar stubs no lugar das rules. Após restore/edit em `.cursor/rules/` no card Locav/TV, re-silence ou ensure.

## MCP Vercel só no fabriciogferreira (sem plugin global)

- **problema:** o plugin Vercel do Cursor entrava em todos os projetos e gastava ~2k tokens só com o schema das tools, mesmo sem uso.
- **por que é um problema:** chat Locav/Olie/TV pagava Vercel sem necessidade; o merge MCP do host-card só tratava `MCP=olie`.
- **resolvido como:** `mcps/vercel.json` + `MCP=vercel` em `fabriciogferreira/project.conf`; `workvm_host_card_ensure_olie_mcp` faz merge genérico quando `MCP≠olie`. Tirar o plugin Vercel no Cursor; no open/login do fabriciogferreira o server vai para `~/.cursor/mcp.json`.

## Host-card Locav/TV: rules `.cursor` em dobro (token)

- **problema:** no host-card Locav/Televisão o `.code-workspace` tem clones sob `~/git/<project>/…` **e** a pasta `git` (meta clone). O Cursor carrega `alwaysApply` de `~/git/.cursor/rules` (parent-walk a partir do clone) **e** de `worktree/git/.cursor/rules` — a mesma rule duas vezes (~22KiB×2 só nos alwaysApply).
- **por que é um problema:** todo chat do card paga meta-rules duplicadas; Olie não sofre (clones só no worktree do card).
- **resolvido como:** `workvm_host_card_silence_meta_clone_always_apply` após sync/bind — nos projetos ≠ olie, move `.cursor/rules/*.mdc` → `.cursor/rules.hostcard-hidden/` (local, `skip-worktree` nos paths indexados). Stub/frontmatter não bastam: o Cursor ainda lista/injeta as duas pastas. Discovery só em `~/git/.cursor/rules`. Teste: `lib/host_card_meta_rules_dedupe_test.sh`.

## Card Spec: dump dos filhos (`children[]`)

- **problema:** `workvm-olie-card-dump` só seguia `parent_id` (`--with-parent`). Filhos diretos do get-project (`children[]`, até 3) não ganhavam pasta em `cards/`; deferred decisions / parent-child no prompt pediam dumps que o menu Card Spec não criava.
- **por que é um problema:** agente lia só o Spec do CODE aberto; contexto do filho (Caderno/AC) ficava fora do disco sem um segundo Card Spec manual.
- **resolvido como:** default `--with-children` (e `--no-with-children`); `slim_children` + dump recursivo one-hop (`with_parent=False`/`with_children=False` nos related); README/manifest listam `child_codes`. Teste: `lib/olie_card_dump_children_test.py`.

## Tests Locav: workdir `/var/www/html` e fallback `locav-backend` no gate

- **problema:** no LCV-12 o menu Tests falhou LocavApi em ~0.2s com `Could not open input file: artisan` (`-w /var/www/html` no `locav-backend`). Depois do workdir `/srv`, o Pest rodou no stack de login e ~40 testes falharam com `duplicate key … pg_database_datname_index` / `db__test` (race do `CREATE DATABASE` no `TestCase` sob `--parallel`).
- **por que é um problema:** o host-card Locav é shared-data-only; o login `locav-backend` (Cypress/dev) não é o runner do gate. Workdir errado = falso vermelho imediato; fallback = flaky paralelo na DB compartilhada.
- **resolvido como:** `PEST_DOCKER["locav"]["fallback"]=None` — sem container `hc-*-app-1`, o runner cai no sandbox `tests-<code>-0` (já existente desde LCV-31). `workdir` `/srv` mantido por se um dia houver app no card. Prompts Locav (`project.md`, `test-gap-analysis.md`) usam `-w /srv` para exec manual no login stack.

## LocavApi: migration antiga editada (produção) — uuidMorphs em personal_access_tokens

- **problema:** no LCV-12 (Passport→Sanctum) o agent alterou `2024_09_18_125318_create_personal_access_tokens_table.php` (`morphs` → `uuidMorphs`) em vez de só a migration nova. LocavApi **já está em produção**; installs antigos não re-rodam o create.
- **por que é um problema:** fresh vs prod divergem; risco de “corrigir” histórico já aplicado; `dropMorphs` sem olhar dados apaga/invalida linhas. User é UUID — bigint `tokenable_id` quebra `createToken`, mas o fix tem de ser **forward-only**.
- **resolvido como:** reverter o create antigo; só `2026_12_14_205057_use_uuid_morphs_on_personal_access_tokens_table` (delete dos PATs incompatíveis + uuidMorphs; Passport fica em `oauth_*`). Regra em `locav/prompts/implementation.md` (Quality): produção → não editar migration já rodada; considerar dados reais. Overlay rule `locav/overlay/LocavApi/cursor/rules/production-migrations.mdc`.

## Coverage/Mutation: tip==base → empty em segundos (baseline cego)

- **problema:** com HEAD = `preview` e worktree limpo, Coverage/Mutation saem `status=empty` sem Pest (change-set vazio). Parecia “não mediu”.
- **por que é um problema:** baseline pré-TDD (ex. LCV-12 Passport→Sanctum) não tem % para comparar.
- **resolvido como:** escape hatch `WORKVM_MEASURE_ALL=1` / `--all` em `workvm-host-card-coverage` e `-mutation` (`change_set_paths_all` em `lib/coverage/score.py`). Temporário — não é o gate normal. Mutation `--all` em Locav (~100+ testes) tem wall-clock alto.

## Card Spec: slim sem etiquetas (N:N projeto↔funil)

- **problema:** `slim_project` em `lib/olie_card_dump.py` descartava `tags` do get-project. Locav/TV precisam das etiquetas do funil Dev para derivar o `grupo` da branch (`feature`/`bugfix`/`refactor`); o Spec não tinha como o agente ler sem MCP de novo.
- **por que é um problema:** re-rodar Card Spec não bastava; o agent inventava ou pedia branch; a relação N:N (card ↔ FunnelTag com `project_funnel_id`) ficava invisível no dump.
- **resolvido como:** `slim_tags` + `tags` no slim; seção **Tags** em `project.md` (destaque do funil do catálogo). Agent filtra por `FUNNEL_ID` do `--project`. Prompts Locav/TV: **Card branch** em `*/prompts/workflow-policy/card-context.md` (`{grupo}/{código}-{nome}` a partir de Spec + etiquetas; sem form Olie).

## Finalize: `git add -A` subia fixture/snapshot gerado no commit do card

- **problema:** no DOP-1141 o Finalize (colleague Pass) commitou `automation-catalog-snapshot.json` (~73KB) porque o working tree estava dirty e o script fazia `git add -A` com só a mensagem em `finalize-commits.json`.
- **por que é um problema:** artefato gerado / dump de contrato entra no PR sem allowlist; o agente não consegue limitar o commit ao PHP de teste.
- **resolvido como:** `finalize-commits.json` aceita objeto `{"message","paths"}`; `commit_entry_for` / `dirty_outside_allowlist` em `lib/pre_qa/plan.py`; `commit_dirty_repos` só dá `git add --` nos paths e aborta com `needs_work` se sobrar dirty fora da lista. String pura continua = `add -A` (compat). Docs: `ARTIFACT.md`, prompts finalize/colleague-review.

## Tests olie-e2e: file bind de `playwright.config.ts` fica stale após git checkout

- **problema:** no DOP-1142 o gate Tests falhou e2e (`login-email` / redirect) com AUTH_DRIVEN já corrigido no host (`**/*mobile-controls.spec.ts`), mas o container ainda lia globs `**/dop-1251-…`. Inodes divergiam (host ≠ container).
- **por que é um problema:** `compose.e2e-host.yml` monta `playwright.config.ts` como *file* bind. `git checkout`/pull troca o inode no host; o container mantém o arquivo antigo até recreate. Parecia regressão AUTH_DRIVEN / flake de auth; o strip de CODE no nome do spec agravava o mismatch.
- **resolvido como:** `ensure_olie_e2e_config_bind` em `lib/tests/run.py` — antes do Playwright, compara inode host×container e faz `compose up --force-recreate --no-deps olie-e2e` se divergir (mesmo padrão da TV). Comentário no compose + nota em `workflow-policy/host.md`. Recreate imediato no card afetado; próximo **Tests** já auto-corrige.

## Tests olie-e2e: mobile-controls stub só em `api.olie.localhost`

- **problema:** depois do fix AUTH_DRIVEN, o DOP-1141 ainda falhava mobile-controls: UI em inglês (`Filters` / `More actions`) vs asserts `Filtros` / `Mais ações`. Screenshot mostrava kanban real (Vendas), não o stub.
- **por que é um problema:** `stubSession` usava `page.route(/api\.olie\.localhost/)`. No host-card a API é `api.{slug}.olie.localhost` → stub nunca interceptava; login/API reais + locale EN.
- **resolvido como:** `routeOlieApi` + `lang: 'pt_br'` no stub de get-auth-user; locators bilíngues (`Filtros|Filters`, etc.).

## Tests olie-e2e: AUTH_DRIVEN_SPECS com nome pré-strip → login-email timeout

- **problema:** no DOP-1141 o gate Tests passou api-main/fronts e falhou ~12 e2e (muitos `login-email` / login-submit timeout em mobile-controls, funnel-list, login-redirect). `changed_count` do e2e era 0; specs de outros cards.
- **por que é um problema:** `host_card_e2e_strip_code` renomeia `dop-1251-mobile-controls.spec.ts` → `mobile-controls.spec.ts` (e equivalentes OS-/DOP-). `AUTH_DRIVEN_SPECS` em `playwright.config.ts` ainda listava só o nome com CODE. O `testMatch` do `chromium-auth` não pegava o arquivo; o `chromium` (com `storageState`) rodava o spec. O `signIn` local ia a `/auth` já autenticado → formulário não aparece → timeout em massa. Parecia flake de worker/proxy.
- **resolvido como:** `AUTH_DRIVEN_SPECS` passou a globs `**/*suffix.spec.ts` (sobrevive ao strip e ao nome com CODE). Comentário no config + nota no `host_card_e2e_strip_code.py`. Re-run **Tests** no card.

## Finalize: push NFF pós-rebase sem `--force-with-lease`

- **problema:** no DOP-1140 o Finalize author commitou e Formatou, mas o push saiu `needs_work` com `non-fast-forward` depois do rebase da correção em `develop`. O tip local e o remoto divergiram; o script só tentava `git push` normal.
- **por que é um problema:** o PR ficava no tip pré-rebase, forms/move não rodavam, e o `agent_actions` pedia “Rebase/resolve” mesmo com o rebase já feito. Todo card que rebaseia na correção batia no mesmo muro.
- **resolvido como:** `push_card_branch` em `lib/pre_qa/run.py` — após NFF, `fetch` + só `--force-with-lease` quando HEAD e `origin/<branch>` divergem (nunca se só estamos atrás; nunca em develop/preview/main/master). Helpers testáveis em `plan.py`. Docs: `ARTIFACT.md`.

## Finalize de produção destruía o host-card na hora

- **problema:** o Finalize de Pass da revisão de produção movia o card para Concluído e em seguida destruía o host-card. No DOP-1143 isso apagou o worktree logo depois do move.
- **por que é um problema:** o login já faz esse teardown com `purge-done` (Concluído ≥10d, worktree limpo). Destruir no Finalize some com o card antes dessa limpeza e fecha a janela no meio do fluxo.
- **resolvido como:** `lib/pre_qa/run.py` não chama mais destroy depois do move para Concluído. O host-card permanece; `purge-done` no login continua sendo o teardown.

## Close: menu do card não achava actions/ depois do destroy

- **problema:** no DOP-1298 o Finalize de produção passou, moveu o card para Concluído e destruiu o host-card. A janela `olie-dop-1298 (Workspace)` ficou aberta. O Close do manager dessa janela não executava: o menu chamava `actions/close.sh` no clone meta já apagado.
- **por que é um problema:** `manager.sh` guarda `SCRIPT_DIR` do clone do card. Depois do destroy esse caminho não existe, então Close, Stop e as outras ações do menu falham antes de rodar. O Close sem `meta.json` já sabe limpar o resto e fechar a janela, mas o menu do card destruído não chega a chamá-lo.
- **resolvido como:** `manager_action_root` em `lib/manager-context.sh` devolve `SCRIPT_DIR` enquanto `actions/close.sh` existir ali. Se o clone sumiu, devolve `GIT_ROOT` ou `~/git`. O menu usa essa pasta em cada ação. O caso está em `lib/manager_action_root_test.sh`.

## Finalize: destroy abortava e o Close ficava sem meta.json

- **problema:** no DOP-1137 o Finalize de produção passou, moveu o card para Concluído e o destroy do host-card saiu com erro. O workspace ficou só com `worktree/api-main/storage/framework`. O Close seguinte respondeu `card ausente: olie-dop-1137` e saiu com código 1. O DOP-1299 gravou o mesmo erro de destroy.
- **por que é um problema:** o Finalize executa o bin do clone meta do card. O destroy apaga esse clone e depois faz `source` de `lib/host-card-proxy.sh` a partir dele. Com `set -e`, o arquivo ausente aborta o teardown. O `rm -rf` ainda pode perder a corrida com um diretório recriado em `storage/framework`. Sem `meta.json`, o Close recusa o card e a janela fica presa no workspace quebrado. O erro gravado no artefato corta em 400 caracteres e esconde a falha real.
- **resolvido como:** `workvm_host_card_load_proxy_helpers` carrega o proxy antes de apagar o clone e, se o arquivo do clone já sumiu, lê o checkout vivo. `workvm_host_card_rm_card_dir` tenta de novo a remoção e falha se o diretório continuar. Destroy sem `meta.json` também apaga o resto. Close sem `meta.json` remove esse resto, fecha a janela Cursor do card e retorna 0. O artefato do Finalize guarda o fim do stderr do destroy, não só os primeiros 400 caracteres.

## Correção: agente postava Evidência com save-media-tool

- **problema:** no DOP-1306 a correção chamou `save-media-tool` para postar `### Evidência — 3º Correção`. O prompt de correção dizia “Post Evidência now”, e o agente tratou isso como ação no card.
- **por que é um problema:** postar Evidência, Decisões e form é papel do script Finalize. A chamada MCP no paste de correção pede aprovação, duplica o post do script e foge do contrato em que o agente só gera o texto.
- **resolvido como:** `correction.md` da Olie, Locav e Televisão manda escrever só `finalize-evidence.md`. `workflow-policy/evidence.md` e a rule `finalize-script-owns-card-writes.mdc` deixam explícito que o agente gera o markdown e o Finalize posta.

## Coverage Televisão: sandbox sem WebP no GD

- **problema:** no TV-289 o Coverage do sandbox falhou em `ClinicUpdateTest` e `DoctorSignUpTest` com `LogicException: imagewebp function is not defined and image cannot be generated.` Os jobs saíram com exit 2. O GD de `televisao/api-sandbox:latest` não tinha WebP; o backend do host-card tem.
- **por que é um problema:** os testes geram `logo.webp` e `photo.webp` com `UploadedFile::fake()->image()`. Sem `imagewebp`, esses casos falham em todo card medido no sandbox, e o Coverage parece defeito de produto.
- **resolvido como:** `televisao/sandbox/Dockerfile.app` instala `libwebp-dev` e configura GD com `--with-webp`. O build confere `imagewebp`. O `create` reconstrói a imagem quando o Dockerfile muda. Os containers antigos do pool precisam ser recriados para usar a imagem nova.

## Coverage Televisão: /tmp/pest-hc ausente no sandbox

- **problema:** no TV-289 o Coverage do pool falhou nos testes com upload: `fwrite(): Argument #1 ($stream) must be of type resource, false given`. O artefato saiu `needs_work` com linhas descobertas. Os containers `cov-tv-289-*` não tinham `/tmp/pest-hc`.
- **por que é um problema:** o job passa `TMPDIR=/tmp/pest-hc`, e o caminho do pool não cria esse diretório. `UploadedFile::fake` não grava o temporário, e o Coverage parece falta de teste.
- **resolvido como:** `televisao/sandbox/project.sh` cria `/tmp/pest-hc` no container antes do cache de teste e de cada job, no mesmo ponto em que prepara `bootstrap/cache`.

## Coverage e Mutation Televisão: bootstrap/cache ausente no sandbox

- **problema:** no TV-289 o Pest do sandbox parou em `The /work/televisao-api/bootstrap/cache directory must be present and writable.` O Mutation marcou 18 baselines como `blocked` sem resumo Pest. O Coverage gravou `needs_work` com linhas descobertas, porque os jobs falharam na mesma exceção.
- **por que é um problema:** o sync exclui `bootstrap/cache` e `storage/framework`, e o worktree do sandbox não recria `bootstrap/cache`. Coverage e Mutation da Televisão não chegam a executar os testes, e o gate parece falha do card.
- **resolvido como:** `televisao/sandbox/project.sh` cria `bootstrap/cache`, `storage/framework/*`, `storage/logs` e `storage/app/*` no worktree antes do cache de teste e de cada job. O `chmod` roda dentro do container, porque `storage/logs` e `storage/framework/testing/disks` podem pertencer a root.

## Televisão: clone compartilhado ficava na branch de outro card

- **problema:** no TV-41 o `televisao-meet-front` estava em `refactor/TV-289-replace-image-with-media`, porque esse clone não tem branch do TV-41 e o open deixava o HEAD como estava. O diff contra `preview` tratava o meet-front como alterado. O Finalize não commitou nem enviou esse repo, porque o checkout não estava na branch do card.
- **por que é um problema:** Tests, Typecheck e Finalize medem o clone compartilhado. A branch de outro card entra no gate, e a alteração local desse clone fica sem commit.
- **resolvido como:** `workvm_host_card_align_shared_branches` em `lib/host-card.sh` faz checkout de `preview` quando nenhum branch contém o código do card, e mantém a branch do card quando ela existe. Trabalho sujo vai para o stash antes da troca. A função roda no ensure e no início de Tests, Typecheck e Finalize. O caso está em `lib/host_card_align_shared_branches_test.sh`.

## Typecheck: `tsc` com exit 2 virava erro de ambiente

- **problema:** no TV-41 o Typecheck do meet-front saiu `error` com `ambiente: bun/docker falhou`. O log mostrou `bun install --frozen-lockfile` concluído e `tsc --noEmit` com diagnósticos `TS2578`, `TS2307`, `TS2352`, `TS2353` e `TS2339`. O processo terminou com código 2.
- **por que é um problema:** o `tsc` usa exit 2 quando há diagnósticos. O runner tratava todo exit 2 como falha de ambiente e descartava os findings, então o gate não separava erro no change-set de erro fora dele.
- **resolvido como:** `lib/typecheck/plan.py` só classifica exit 2 como ambiente quando o log não tem linha de diagnóstico do `tsc`. Com findings, `lib/typecheck/run.py` julga o change-set. Exit 125, 126 e 127 continuam erro de ambiente. O caso está em `lib/typecheck/plan_test.py`.

## Tests Televisão: e2e do host-card com `docker exec -T` e meet-front parado

- **problema:** no TV-41 o Tests passou Pest e Biome, e as suítes Playwright falharam. `televisao-front-e2e` saiu 125 com `unknown shorthand flag: 'T' in -T`, porque o `run.sh` do host-card chamava `docker exec -T` e o Docker 29.9.2 não aceita esse flag (`-T` é do `docker compose exec`). `televisao-meet-front-e2e` saiu 1 com `televisao-meet-front not reachable at http://127.0.0.1:3001`: o ensure não subia o meet-front e a suíte apontava para a porta do login.
- **por que é um problema:** o gate Tests fica `needs_work` em todo card Televisão cujo front ou meet-front mudou, mesmo com a suíte de produto verde. O Playwright do card nem chega a abrir.
- **resolvido como:** `televisao/televisao-front-e2e/run.sh` e `televisao/televisao-meet-front-e2e/run.sh` chamam `docker exec` sem `-T`. O meet passa `E2E_BASE_URL` para o processo do Playwright. `compose.host.yml` sobe `meet-front` em `port_base+2`, e `host-card-ensure.sh` grava `SB_MEET_FRONT`, `SB_PORT_MEET` e `meet_front_url`. `lib/tests/run.py` executa a cópia e2e do meta do card e sobe `meet-front` quando a URL do card ainda não responde. O serviço recebe as `VITE_*` que `src/env.ts` exige; sem elas o Vite responde 200 e o `#root` fica vazio. Tests recria o container quando `VITE_STUN_URL` ainda não está no ambiente.

## Host-card: Laravel Boost MCP estoura o handshake

- **problema:** no TV-41 o Laravel Boost conectou e listou 10 tools, e cerca de 13s depois ficou em erro. O log do Cursor registrou `MCP error -32001: Request timed out`. A janela do card sobe o MCP antes do backend `hc-*-backend-1` existir. `workvm-docker-mcp.sh` espera o container em silêncio por até 180s, e o Cursor abandona o `initialize` em ~30s. Depois do timeout o servidor fica sem tools, mesmo com `php artisan boost:mcp` respondendo.
- **por que é um problema:** a correção Laravel pede as tools do Boost (`search-docs`, `application-info`). Com a discovery falha, o prompt para no host-card seguinte sempre que o compose ainda está subindo.
- **resolvido como:** `bin/workvm-host-card-boost-mcp.sh` passa a achar também `hc-*-backend-1` e delega a `bin/workvm-host-card-boost-mcp-proxy.py`. Se o container subiu há menos de 45s, ou o artisan ainda não responde, o proxy devolve o `initialize` na hora e encaminha o stdio quando o Boost do container aceita o handshake. Com o container já estável, o caminho continua sendo o `docker exec` direto.

## Finalize Locav: Format sem container de app

- **problema:** no LCV-31 o Finalize commitou `LocavApi` e parou no Format com `container parado: hc-locav-lcv-31-app-1`. O commit ficou local, `ahead 1`, sem push.
- **por que é um problema:** o host-card Locav é `shared-data-only` e não sobe container de aplicação. O Format exige `hc-<id>-app-1`, então o handoff não envia o commit nem move o card.
- **resolvido como:** `bin/workvm-host-card-format` roda Pint ou PHP CS Fixer em `locav/api-sandbox:latest` quando o projeto é `locav` e esse container não está no ar. O `vendor` vazio do clone usa o `vendor` já instalado num sandbox Locav, ou `composer install --no-scripts` na imagem.

## Finalize parava no 401 do token de management

- **problema:** no LCV-31 o Finalize abortou com `HTTP 401 GET https://api.olie.ai/api/management/projects/...` e `Unauthenticated`. O `latest.json` não foi gravado e o commit não rodou. O token do MCP seguia válido.
- **por que é um problema:** o handoff lê o card pela API de management antes de commitar. Com `OLIE_MANAGEMENT_TOKEN` recusado, nenhum card sai de Em andamento, mesmo com o MCP autenticado.
- **resolvido como:** `project_for_handoff` em `lib/pre_qa/mgmt.py` usa o payload de `get-project-details-tool` quando o HTTP de management responde 401. Esse payload já traz funis, etapas e forms. O move já caía no MCP quando o HTTP falhava.

## Finalize recusava `.env.testing` já versionado

- **problema:** no LCV-31 o handoff precisava gravar a `APP_KEY` de teste em `.env.testing`, arquivo já versionado. O Finalize trata todo `.env.*` sujo como segredo e para com `refusing to commit secrets`.
- **por que é um problema:** a chave curta impede a suíte, e a correção não consegue commitar o arquivo que a suíte lê. O card fica sem saída para QA/CR.
- **resolvido como:** `lib/pre_qa/plan.py` deixa passar `.env.testing` quando o arquivo já está no índice. Um `.env.testing` ainda não rastreado continua recusado, assim como `.env` e os demais `.env.*`. O caso está em `lib/pre_qa/plan_test.py`.

## Tests Locav: sandbox sem GD

- **problema:** no LCV-31 o Pest do sandbox falhou em `MaterialStoreTest` e `MaterialUpdateTest` com `LogicException: GD extension is not installed.` `UploadedFile::fake()->image()` gera o arquivo com GD, e `locav/api-sandbox:latest` não instalava a extensão.
- **por que é um problema:** o host-card Locav roda Tests no sandbox. Sem GD, os testes de upload de material falham em todo card, e o gate fica `needs_work` sem defeito de produto.
- **resolvido como:** `locav/sandbox/Dockerfile.app` instala `gd` com PNG, JPEG, FreeType e WebP, e o build confere `php -m`. O `create` reconstrói `locav/api-sandbox:latest` quando o Dockerfile muda. `README.md` e `compose.slim.yml` citam a extensão.

## Tests Locav: chaves Passport 777, memória do Pest e node_modules de root

- **problema:** no LCV-31 o Pest no sandbox falhou em massa e abortou com `Allowed memory size of 134217728 bytes exhausted`. O log registrou `Key file ".../oauth-public.key" permissions are not correct` com modo `777`. O lint do front falhou com `EACCES` em `node_modules`, diretório `root:root` modo `755`.
- **por que é um problema:** o `chmod -R ugo+rwx storage` deixa as chaves Passport ilegíveis para o OAuth, e o limite padrão de 128M impede imprimir as falhas. O install do front roda como uid 1000 e não grava num diretório de root.
- **resolvido como:** `locav/sandbox/project.sh` devolve as chaves OAuth para modo `600` depois do chmod e depois de gerá-las. O Pest do sandbox sobe com `memory_limit=2G`. `lib/tests/run.py` entrega `node_modules` ao usuário do host, via container root, quando o diretório não é gravável. O typecheck do front usa o mesmo ajuste.

## Tests Locav: sem container de app e lint sem node_modules

- **problema:** no LCV-31 o menu Tests saiu `error`. LocavApi procurou `hc-locav-lcv-31-app-1` e o fallback `locav-backend`, e os dois estavam ausentes. O lint do front rodou `bun run lint` em `oven/bun:1` e falhou com `eslint: command not found` (exit 127), porque `node_modules` estava vazio.
- **por que é um problema:** o host-card Locav é `shared-data-only` e não sobe container de aplicação. O gate de regressão não executa Pest nem o lint, e o card não consegue fechar Tests.
- **resolvido como:** `lib/tests/run.py` roda o Pest da Locav no sandbox `tests-<code>-0` quando o container de app não existe, com sync do clone e o cache do banco de teste. O lint instala as dependências com `bun install --frozen-lockfile` antes de `bun run lint`. O typecheck do front faz o mesmo install antes do `tsc`, e o menu Typecheck passa a preferir o bin e o `run.py` do meta do card.

## Coverage Locav: chmod de storage/logs root no host

- **problema:** no LCV-31 o sync falhou com `chmod: changing permissions of '.../storage/logs': Operation not permitted`. O diretório e `laravel.log` pertenciam a `root`, criados pelo container. O job saiu `before_job failed (testing-db-cache / project hook)`.
- **por que é um problema:** o manager roda como o usuário do host e não altera o modo de arquivos `root`. A preparação dos diretórios aborta, e o Pest não mede coverage.
- **resolvido como:** `locav/sandbox/project.sh` cria os diretórios graváveis e aplica o `chmod` de dentro do container, que roda como root.

## Coverage Locav: bootstrap/cache ausente no sandbox

- **problema:** no LCV-31 o `composer install` do sandbox parou em `The /work/LocavApi/bootstrap/cache directory must be present and writable.` O job seguinte saiu `before_job failed (testing-db-cache / project hook)` e o Pest não rodou.
- **por que é um problema:** o sync exclui `bootstrap/cache` e `storage/framework`, e o worktree do sandbox não recria esses diretórios. Coverage e Mutation da Locav não chegam ao Pest.
- **resolvido como:** `locav/sandbox/project.sh` cria `bootstrap/cache`, `storage/framework/*`, `storage/logs` e `storage/app/*` no worktree, com escrita liberada, antes do `composer install`.

## Coverage Locav: stamp do vendor root e chaves Passport ilegíveis

- **problema:** no LCV-31 o `composer install` do sandbox terminou, e o create falhou com `vendor/.workvm-lock-sha: Permission denied`. O `vendor` pertence a `root`. O sync seguinte falhou com `Permission denied` em `storage/oauth-private.key` e `storage/oauth-public.key`, que no clone são `root:root` modo `600`.
- **por que é um problema:** o sandbox fica `failed`, o Pest não roda, e o Coverage marca linhas como descobertas sem medição.
- **resolvido como:** `locav/sandbox/project.sh` grava o stamp pelo container, que é root, e gera as chaves Passport no worktree quando elas faltam. `lib/sandbox/manager.sh` exclui essas duas chaves do rsync quando o processo do host não consegue lê-las.

## Coverage Locav: sandbox sem vendor, pdo_pgsql e PCOV

- **problema:** no LCV-31 o pool criou `cov-lcv-31-0`, mas o create ficou `failed` e o `job run` não gerou id. O cache do banco de teste chama `php artisan migrate:fresh`, e o worktree não tem `vendor` (`Failed opening required '/work/LocavApi/vendor/autoload.php'`). A imagem do `app` era `php:8.3-cli`, sem `pdo_pgsql`, PCOV nem Composer.
- **por que é um problema:** Coverage e Mutation da Locav não chegam ao Pest. O artefato marca linhas como descobertas sem medição.
- **resolvido como:** `locav/sandbox/Dockerfile.app` gera `locav/api-sandbox:latest` com PHP 8.3, `pdo_pgsql`, PCOV, git e Composer. `compose.slim.yml` usa essa imagem no `app` e no `http`. `project.sh` reconstrói a imagem quando o Dockerfile muda e roda `composer install` no worktree do sandbox antes do cache de teste, porque o worktree git não traz `vendor/` e o clone do host pode não tê-lo.

## Coverage Locav: um lote Via caía no serial sem compose

- **problema:** no LCV-31, depois do skip de `SystemService.php`, o Coverage ficou com um lote Via e escolheu `jobs=1 (serial host-card, service=app)`. Saiu `jobs=1 precisa de compose no host-card (locav). Use --jobs auto (sandbox).` e `latest.json` não foi atualizado.
- **por que é um problema:** o host-card Locav é `shared-data-only`, sem compose de aplicação. Qualquer card com um único lote Via, inclusive o último arquivo depois de um skip por sha, não mede coverage.
- **resolvido como:** `bin/workvm-host-card-coverage` usa o pool de sandbox também quando o projeto é `locav` e há um lote, como já fazia a Televisão. `bin/workvm-host-card-mutation` faz o mesmo para Locav com um arquivo, porque o serial tem a mesma ausência de compose. `lib/coverage/ARTIFACT.md` e `locav/prompts/coverage-testing.md` registram o pool com um lote.

## Coverage Locav: teto sandbox `48/2` bloqueava `cov-lcv-*`

- **problema:** no LCV-31 o Coverage criava o pool com `teto de sandboxes atingido (48/2)`, depois `sandbox ausente:cov-lcv-31-0` e `job run sem job id`. O Pest não media e o artefato saía `needs_work` falso (`User.php` linha 23 descoberta).
- **por que é um problema:** o teto da Locav conta sandboxes globais, inclusive `cov-dop-*`, `mut-dop-*` e `cov-tv-*` deixados por outros cards. Coverage e Mutation da Locav não criam slot enquanto esse histórico existir, e o agente recebe linhas “descobertas” de uma medição que não rodou.
- **resolvido como:** `locav/sandbox/project.sh` passa `workvm_sandbox_project_max` para `${WORKVM_SANDBOX_MAX:-0}`, igual à Televisão. `workvm_sandbox_create` usa esse hook, então o default 0 de `workvm_sandbox_default_max` deixava de valer enquanto o plugin devolvia 2. `locav/sandbox/README.md` documenta o teto aberto e o cap explícito.

## Card Spec não gravava o resultado das Actions

- **problema:** `prs.md` trazia `mergeable` e `mergeStateStatus`, mas não o resultado de cada check. No LCV-31, LocavApi#218 aparecia só como `UNSTABLE`, e a correção não via que o job **Unit testing** tinha falhado nem o motivo.
- **por que é um problema:** `UNSTABLE` não diz qual action passou ou falhou. Sem o log no dump, o plano de correção trata o CI vermelho como detalhe de merge e segue sem o finding.
- **resolvido como:** `lib/olie_card_dump.py` lê `statusCheckRollup` de cada PR e grava `### Checks` em `prs.md` (nome, workflow, status, conclusão, URL). Check falho inclui o step e um trecho curto do `--log-failed`, com linhas repetidas removidas. Falha ao buscar checks fica na seção e não aborta o dump. Teste: `lib/olie_card_dump_pr_checks_test.py`.

## Destroy incompleto + host-cards Concluído acumulavam mut/cov/worktree

- **problema:** `destroy` só derrubava slots `mut-/cov-<code>-0..3` e dependia do hook para compose down (Locav não tinha). Sandboxes ad-hoc (`dop1136-reorder`) e redes ficavam. Cards em Concluído sem `finish card`/Destroy ocupavam disco e `*_sb_net` por semanas; acoplar GC ao `open` atrasaria o card errado. Specs e2e privados ficavam `dop-NNNN-*.spec.ts` depois do merge. Menu Destroy / `finish card` pediam teardown manual.
- **por que é um problema:** próximo open/Mutation falha com address pool `fully subnetted`; RAM/disco de cards mortos; GC manual esquecido; filename de teste amarra suite do projeto à branch.
- **resolvido como:** `lib/host-card.sh` — `sandbox_ids_for_code` (mut/cov + ad-hoc por CODE) no close/destroy; destroy faz compose `down -v`, prune de redes, e limpa sandboxes mesmo sem meta. `bin/workvm-host-card-purge-done` + `lib/host_card_purge_done.py` — no login (`project-start`) destrói cards locais em Concluído ≥10d com worktree limpo. `lib/host_card_e2e_strip_code.py` tira o prefixo CODE de `olie-e2e/tests/features/`. Removidos menu **Destroy**, `actions/destroy.sh` e o chat command `finish card` (prompts/gates/host). CLI `destroy` fica para o purge do login.

## Finalize colleague Pass não aprovava os PRs

- **problema:** no colleague Pass o script Finalize commitava, formatava, fazia push, postava Evidência e movia para Validação, mas não rodava `gh pr review --approve`. O prompt `finalize.md` pedia o approve na Phase B, então o agente chamava `gh` e o Auto-review bloqueava (DOP-1139, api-main#762 e olie-fronts#836).
- **por que é um problema:** o fechamento mistura julgamento com I/O de GitHub; o agente não deve escrever no GitHub, e o PR fica sem approve depois do card já estar em Validação.
- **resolvido como:** `lib/pre_qa/run.py` — colleague Pass chama `approve_open_prs` depois do push e antes da Evidência/move (`approved` / `skipped` se já aprovado ou PR próprio / `needs_work` aborta sem mover). Card já em Validação com `review-outcome` pass: re-run só aprova, não move de novo. `pr_approve_outcome` em `plan.py`. Prompts Olie/Locav/Televisão: agente só confirma `approvals`.

## Mutation: `job run sem id` com meta ready + subnet esgotado (warm pools Up)

- **problema:** Mutation DOP-1137 saiu `needs_work` com 7 baselines `job run sem id` / “no Pest summary”. Meta dos slots `mut-dop-1137-0/1` ficava `ready` com app parado; `ensure_running` falhava em `fully subnetted` porque dezenas de `mut-*`/`cov-*` Up de outros cards (KEEP_POOL) prendiam `*_sb_net`. Prune de Exited não liberava. `job run` saía sem job id; o score tratava como baseline sem Pest; arquivos sem `--class` ainda podiam `pass` 100% com baseline infra.
- **por que é um problema:** gate Mutation falso em qualquer card com N warm pools vivos; o agente tende a “corrigir testes” e o mid-run recreate nunca rodava (state continuava ready).
- **resolvido como:** `lib/sandbox/backend-container.sh` — após prune exited, `workvm_sandbox_reclaim_foreign_warm_pools` destrói mut/cov estrangeiros (não `running_job`; prefere slots com container Up) e retenta o `up` (create + ensure; até 4 rounds). Destroy no reclaim: `for` + `id=${line##*|}` + `</dev/null` (while-read no stdin era drenado pelo docker/mysql; `${line#*|}` com chave `live|ts|id` destruía id inválido). `lib/host-card.sh` — mesmo reclaim no `compose_up` do card. `lib/sandbox/job.sh` — ensure fail grava job diagnóstico + `state=failed` (imprime job id). `workvm-host-card-mutation` — recreate+retry em baseline infra; stderr do job não vai para `/dev/null`. `lib/mutation/score.py` — `notes=baseline infra` + agent_action pedindo remesure (não edit de teste). Prompt `mutation-testing.md`. Sessão DOP-1137: reclaim 12 foreign → `mut-dop-1137-0` ready + `job run` ok.

## Host-card: `route:cache` do http envenena Pest (`RouteNotFoundException` em massa)

- **problema:** AUTORUN do `http` faz `route:cache` → `bootstrap/cache/routes-v7.php` no bind mount do worktree. Depois de rebase/rename (ex. `project-funnels.legacy.index` no DOP-1306), o arquivo fica stale. O menu Tests só limpava `config:clear` → ~900 fails com a mesma `Route [… ] not defined` sem regressão de produto.
- **por que é um problema:** gate Tests vermelho em qualquer card cujo tip muda nomes de rota enquanto o cache do boot do `http` permanece; parece falha do card.
- **resolvido como:** `bin/workvm-host-card-pest` e `agent-bridge` fazem `route:clear` junto com `config:clear` antes do Pest; o pest re-aplica `route:cache` no `http` depois (e2e). Comentário em `compose.host-card-shared-data.yml`. Sessão DOP-1306: `route:clear` no card antes de re-rodar Tests.

## Proxy Caddy (`workvm-host-card-proxy`) ficava Up sem card

- **problema:** o proxy DNS compartilhado usava `restart: unless-stopped` e close/stop não o paravam. Ficava em :80 horas depois do último card.
- **por que é um problema:** processo/porta órfãos; parece “projeto ainda rodando”.
- **resolvido como:** `workvm_host_card_proxy_stop` + `maybe_stop_proxy` (total de runtimes Up em todos os projetos = 0) no close/stop/destroy; compose do proxy com `restart: "no"`.

## Televisão e2e: container por card (não `televisao-*-e2e` fixo)

- **problema:** `televisao-front-e2e` / `televisao-meet-front-e2e` tinham `container_name` fixo e subiam fora do compose do card. Close/stop do card não os derrubava; N cards brigavam pelo mesmo runner/URL.
- **por que é um problema:** e2e órfão após close; nome “por projeto” enganava; Tests/MCP apontavam para um único container compartilhado.
- **resolvido como:** `televisao/sandbox/compose.e2e-host.yml` no `COMPOSE_PROJECT_NAME` do card (`hc-<id>-televisao-*-e2e-1`); ensure retira os nomes fixos; `run.py`/`run.sh` usam `E2E_COMPOSE_PROJECT` + service; MCP pointer por card. Login mantém o `docker-compose.yml` com `container_name` só para `project-start`.

## Stop/Close: shared data só parava com 1 meta.json (quase nunca)

- **problema:** close contava `meta.json` no disco para decidir se parava `hc-*-data`. Close/Stop preservam meta, então N cards fechados deixavam MySQL/Redis/Pg (olie/locav/televisao) ligados. O menu Stop nem chamava essa lógica.
- **por que é um problema:** RAM/CPU do shared data com 0 cards em uso; atrito ao “fechar o dia” / último card do projeto.
- **resolvido como:** `workvm_host_card_count_running_project_runtimes` (stacks `hc-*` Up + mut/cov dos códigos; exclude do card que acabou de parar). `maybe_stop_shared_data` no close/stop/destroy; Stop do manager → `workvm-host-card stop`; Televisão também `docker compose stop` dos e2e de projeto.

## Close: mut/cov + Exited prendiam subnet; open falhava `fully subnetted`

- **problema:** `workvm-host-card close` só fazia `compose stop` e não destruía o warm pool mut/cov do código. Containers Exited do card e `sb-mut/cov-*` Up continuavam prendendo `*_sb_net`/`*_hc_net`. Open do próximo card (ex. DOP-1139) falhava: `all predefined address pools have been fully subnetted`. O prune de redes ociosas existia só no caminho do sandbox, não no ensure do host-card.
- **por que é um problema:** fechar um card (menu Close) não liberava o pool de bridges do Docker; N cards + pools Mutation/Coverage esgotavam o default address pool e bloqueavam open/ensure.
- **resolvido como:** `close` passa a `compose down --remove-orphans` (sem `-v`), chama `workvm_host_card_sandbox_prewarm_cancel` (destroy mut/cov do código) e prune agressivo. Prune compartilhado em `lib/docker-stale-network.sh` (Exited de `hc-*`/`sb-mut|cov-*` + redes `*_sb_net`/`*_hc_net`). Ensure Olie/Televisão usa `workvm_host_card_compose_up` (prune + retry se subnetted). Sessão: destroy dos sandboxes TV-289 + rm de redes órfãs.

## Mutation: baseline 0-byte por pool de subnet Docker esgotado

- **problema:** Mutation DOP-1306 saiu `needs_work` com 3 baselines vazias (`StepAssistant*` / `ToolAnnotations`). `job run` no `mut-dop-1306-0` falhava: `all predefined address pools have been fully subnetted`. Apps `sb-*-app` **Exited** ainda prendiam `*_sb_net`; o prune só removia rede com `len Containers=0`, então o ensure_running não liberava espaço. Log 0-byte: `copy_sb_job_log` truncava o dest sem job id.
- **por que é um problema:** gate Mutation falso em qualquer card com muitos pools KEEP_POOL + containers exited; parece falha de teste/infra genérica.
- **resolvido como:** `lib/sandbox/backend-container.sh` — `prune_exited_sandbox_apps` + prune de redes; `ensure_running` chama prune, e em subnetted faz prune com `MIN_AGE=0` + retry; remove `ensure_running` duplicado. `workvm-host-card-mutation` grava diagnóstico se job id vazio. Sessão: destroy/recreate pool `mut-dop-1306-*` após prune.

## Coverage/Mutation/Gap: `develop` local atrasado inflava o change-set

- **problema:** depois do rebase em `origin/develop`, Coverage (e Mutation/Gap que reusam `change_set_paths`) listava ~170 `app/**` de outros PRs; o card DOP-1306 só mudava ~18. O `develop` local do worktree ficava dezenas de commits atrás do remoto. Recidiva no DOP-1298 (Gap/Coverage ~197 `app/` vs ~74 em `origin/develop...HEAD`) após `merge develop into` no tip da feature.
- **por que é um problema:** `git_merge_base_ref` preferia o branch local `develop` a `origin/develop`. `develop...HEAD` virava “tudo que entrou no remoto desde o tip velho” + o card → `needs_work` falso em billing/studio/etc.
- **resolvido como:** `lib/coverage/score.py` — preferir `origin/<name>` antes do local; regressão em `score_test.py`. Mutation/Gap já importam essa função. Na sessão: `git branch -f develop origin/develop` no api-main do card e re-rodar Gap → Coverage.

## Colleague review lia tip local velho após rebase do autor

- **problema:** no DOP-1298 o autor rebaseou; o clone do card ficava `ahead N, behind M` vs `origin/feature/…`. Ensure/Open só logava “já em $branch” e não realinhava. Colleague review lia commits pré-rebase; o revisor queria develop→apagar branch→baixar de novo.
- **por que é um problema:** review do tip errado; atrito manual de checkout; `skip-worktree` ainda atrapalhava trocar de branch.
- **resolvido como:** `workvm_host_card_checkout_card_branch` faz `checkout -B` para `origin/<branch>` quando o tip diverge (prepare/reapply skip-worktree; stash se dirty). Prompts `colleague-review` (+ core) olie/locav/televisão + `host.md`: sync to origin before review; Open/ensure basta — sem develop→delete.

## Checkout no api-main bloqueado por skip-worktree (status limpo)

- **problema:** no host-card, `git checkout` / SCM do Cursor no `api-main` falhava com *local changes would be overwritten*, mas `git status` dizia limpo. Culpados: `AGENTS.md` (stub multi-root) e `RouteServiceProvider.php` (rate-limiters e2e) com `skip-worktree`.
- **por que é um problema:** o bit esconde a sujeira; o Git ainda recusa trocar de branch quando o arquivo no disco ≠ index e a outra branch mexe nele. Tirar o bit à mão a cada troca é atrito em todo card.
- **resolvido como:** `workvm_mcp_prepare_repo_pull` restaura **todos** os paths S (não só mcp/`.env.testing`); `workvm_reapply_skip_worktree_repo` reaplica AGENTS/alwaysApply, stub MCP e rate-limiters; `workvm_pull_repo` reaplica após merge; `bin/workvm-host-card-git` faz prepare→`/usr/bin/git`→reapply em checkout/switch/pull/…; bind do `.code-workspace` seta `git.path` nesse wrapper. Nota em `meta-repo.mdc`.

## Colleague Fail: gate sweep antes do Corrigir (pacote completo)

- **problema:** no Core Fail a review ia direto a Corrigir só com achados de produto; Gap/Coverage/Mutation/Tests/Typecheck ficavam para a próxima volta → ciclo “acho um erro → Corrigir → acho o próximo”.
- **por que é um problema:** o autor corrige às cegas de gate debt; cada QA/CR queima uma ida a Corrigir por camada (produto, depois coverage, depois mutation…).
- **resolvido como:** `colleague-review.md` §3a + `gates.md` (olie/locav/televisão) — no Corrigir branch, **antes** de `fail`/Finalize, orquestrar Gap→Coverage→Mutation→Tests→Typecheck (front-only: Tests→Typecheck); **coletar** `needs_work`/Tests to add no pacote **Testes esperados** (revisor não implementa nesse branch); skip de gate permitido; saída continua **`Pode rodar o script Finalize`** (script posta Evidência/move).

## Colleague Fail: não pedir “rode Finalize” / MCP de Evidência

- **problema:** no Fail da colleague review (TV-289) o agente pedia “rode manager Finalize” e/ou reaprovação de `save-media` para findings/Evidência, em vez de só gravar `review-outcome.json` + `finalize-evidence.md` e encerrar.
- **por que é um problema:** quem posta Evidência e move para Corrigir é o **script** Finalize; pedir menu/MCP no chat vira atrito (Auto-review Ask) e contradiz o contrato author/colleague já no `ARTIFACT.md`.
- **resolvido como:** `colleague-review.md` + `finalize.md` + `gates.md` em **olie / locav / televisão** — saída Pass/Fail = arquivos + scoreboard + frase **`Pode rodar o script Finalize`** (igual Phase A); proíbe “rode Finalize”; findings MCP best-effort (skip não bloqueia); template Televisão volta a `{{ code }}`. (Gate menus no Fail = entrada seguinte deste histórico, não “pedir Finalize”.)

## Finalize colleague: Evidência via `finalize-evidence.md` (não MCP na review)

- **problema:** no colleague Pass/Fail o script Finalize só movia o card e **não** lia/`save-media` de `finalize-evidence.md`. Prompts (TV/Olie) diziam “Evidence (`evidence.md`)” e `finalize.md` ainda pedia “post evidence” depois do artefato — o agente chamava `save-media` na review (Auto-review Ask) ou a Evidência sumia no Fail→Corrigir (TV-289).
- **por que é um problema:** contrato “agente só texto; Finalize posta” (já do author) quebrava em QA/CR; atrito de permissão; Corrigir sem tabela de evidência.
- **resolvido como:** `lib/pre_qa/run.py` — colleague exige `finalize-evidence.md`, posta **antes** do move; `evidence_handoff_blocker` em `plan.py`; prompts **olie / locav / televisão** (`colleague-review` no mesmo nível, `evidence`, `finalize`, `card-context`) + `ARTIFACT.md` — escrever arquivo, nunca `save-media` para Evidência na paste. Template volta a `{{ code }}`.

## Production-review: agente monta o cenário no gui1 (não espera pronto)

- **problema:** a revisão Blocked quando não achava funil/card/automação já prontos no gui1 (ex.: cascata de 2 hops + assign), em vez de criar o mínimo para provar o card.
- **por que é um problema:** gui1 é tenant de teste; esperar cenário pré-pronto vira Blocked falso e atrasa o Pass/Fail real do comportamento.
- **resolvido como:** `production-review.md` ganha **Setup (you own the scenario)** + plano de setup no Plan; Blocked só para login/deploy/impossibilidade de criar superfície. Notas em `host.md`, `card-context.md` (Caderno = o que provar + hints), `implementation.md`, `workflow.md`. Allow do browser em `.cursor/permissions.json` cobre criar/configurar funil/etapa/automação (não só mover card). Template volta a `{{ code }}`.

## Production-review: Auto-review pedia OK a cada clique de move no gui1

- **problema:** na revisão em `gui1.olie.ai` o Auto-review bloqueava browser click/CDP que movia card de etapa (ou preenchia formulário) e exigia `requestSmartModeApproval` a cada ação — o `permissions.json` pedia Ask em “qualquer management write”, e o classificador tratava a UI do gui1 como o mesmo risco do MCP `move-project-to-funnel-step`.
- **por que é um problema:** gui1 é o frame de teste da revisão de produção; o atrito multiplica confirmações e atrasa (ou bloqueia) a verificação. O Ask continua necessário para writes MCP no board Dev (DOP).
- **resolvido como:** allow explícito de browser em `https://gui1.olie.ai` + block restrito a tools MCP olie-flow-ai (board); nota em `workflow-policy/host.md` e `production-review.md`. Fonte `.cursor/permissions.json` → promover com `workvm_apply_cursor_permissions` / próximo `project-start`.

## Televisão: pull de `preview` abortava por `.env.testing` com skip-worktree

- **problema:** ao abrir um card (TV-289) o Sync/Cursor fazia `git pull --tags origin preview` em `televisao-api` e abortava: *local changes to `.env.testing` would be overwritten by merge*. `git status` parecia limpo.
- **por que é um problema:** o clone compartilhado ficava atrás do `preview` (ensure/`workvm_pull_repo` só avisava); o bit `skip-worktree` escondia patch local (ex. `BROADCAST_CONNECTION=log`) e o remoto também mudava o arquivo (ex. `FACE_*`). Mesma família do stub MCP.
- **resolvido como:** `workvm_mcp_prepare_repo_pull` também restaura `.env.testing` + tira skip-worktree antes do merge; `workvm_host_card_ensure_clones` chama isso nos `CLONE_REPOS` após clone/pull (Cursor SCM limpo no open). Nota em `televisao/prompts/workflow-policy/host.md`: não marcar skip-worktree em `.env.testing` — Pest usa compose/`phpunit`/bridge.

## Production review: plano de critérios + deploy + evidência

- **problema:** `production-review.md` pedia “primary + edges” sem checklist; a evidência de produção não tinha template; Pass podia sair de happy-path local/gui1 sem provar o critério do card nem que o deploy estava no ar.
- **por que é um problema:** revisão de produção virava “abriu e parece ok”; cards API/estado (ex. logs `interrupted`) passavam sem superfície observável; Fail/Blocked misturavam lag de deploy com bug de produto.
- **resolvido como:** prompts Olie/Locav/Televisão exigem plano 3–7 critérios no chat antes do browser, gate de deploy (merged≠live → Blocked), regra de superfície UI vs API/state, e template de evidência por critério em `workflow-policy/evidence.md`. `{{ code }}` permanece no template (não gravar CODE no arquivo).

## Production review: Caderno + workflow + credenciais fora do prompt

- **problema:** o plano 3–7 era inventado pelo revisor; o `workflow.md` não apontava a ordem; senhas do gui1 viviam em `production-review.md` (paste/histórico).
- **por que é um problema:** critérios divergiam do que o autor entregou; índice do dia omitia o contrato novo; senha vazava em diff/chat.
- **resolvido como:** `implementation.md` / `correction.md` gravam Caderno **Como validar em produção**; `workflow.md` cita plan → deploy → evidence; contas em `~/.config/environment.d/olie-gui1.conf` (`OLIE_GUI1_*`), documentado no README do `environment.d` e em `host.md` — prompt só referencia o conf.

## Production review: melhorias adiadas (não implementar sem dor)

Após plano + deploy gate + evidência + Caderno + credenciais em env (2026-12-09). **Não** entram no prompt agora. Reavaliar só se a dor voltar; ordem se doer: sessão → API smoke → bounce.

**Só se doer de novo**

| Ponto | O que é | Quando considerar |
| --- | --- | --- |
| Sessão gui1 estável | storageState / login renovado por humano para pular reCAPTCHA em toda revisão | Login/captcha come mais tempo que o plano em várias revisões seguidas |
| Bounce no production-review | Trazer a triade de bounce pós-produção (hoje no colleague) para a revisão em gui1 | 2ª revisão de produção “passa no feliz” ignorando mídia do retorno de Corrigir |
| Smoke de API sem UI | Chamada autenticada só-leitura na API de produção quando não há tela | Vários cards API-only ficam Blocked sem superfície observável no gui1 |

**Não fazer agora** (overkill; aumentam ferramenta/processo sem fechar o buraco já resolvido)

| Ponto | O que é | Por que adiar |
| --- | --- | --- |
| Playwright em gui1 | Suite automatizada contra `gui1.olie.ai` | Dados reais, captcha, flakiness; e2e privado já cobre local |
| Staging espelho | Ambiente quase-produção só para validar antes do gui1 | Custo de infra + drift; funil já tem Validação + colleague + gui1 |
| axe | Gate automatizado de acessibilidade no browser | UX rows manuais bastam; a11y não é critério pedido na revisão de produção |
| Segundo frame de teste | Outro tenant além do gui1 para o agente “quebrar” | Dobra contas/URL; evidência canônica continua gui1 |
| Template de evidência maior | Mais seções (screenshots obrigatórios, browsers, UX completa) | Infla paste; plano 3–7 + tabela por critério já fecham o veredito |

## Finalize: abortar cedo se faltar Evidência (não commit/push/move)

- **problema:** no DOP-1306 o Finalize author saía `needs_work` por falta de `finalize-evidence.md`, mas já tinha commitado, pushado, editado o PR, preenchido forms e movido o card para QA/CR.
- **por que é um problema:** card em QA/CR incompleto; re-run caía no handoff colleague sem `review-outcome` e não postava a Evidência; Phase B via artefato mentiroso (quase tudo feito com status vermelho).
- **resolvido como:** `author_handoff_blocker` / preflight no author path **antes** de commit; não move/checklist se media/resolve/audit falhar depois; repair em QA/CR só quando o `latest.json` anterior era author `needs_work` por evidence. Testes em `plan_test.py`.

## Gap/Coverage: falso `skip_no_backend` com tip da feature já mergeada

- **problema:** no DOP-1318 (e qualquer card cuja PR já entrou em `develop`/`preview` enquanto o checkout do card ainda está na tip da feature), o Gap saía `skip_no_backend` com `app_files[]`/`tests[]` vazios. O fallback “merged tip” fazia `git log --merges --grep=CODE` só a partir de `HEAD`; o merge vive no branch de integração como **filho** do tip, então não aparecia.
- **por que é um problema:** colleague review / Coverage / Mutation tratavam o card como “sem backend” e podiam ir a Validação sem medir o diff real (mesmo padrão de atrito do falso skip do DOP-1139, outra causa).
- **resolvido como:** `lib/coverage/score.py` — `_merges_for_code` procura merges com CODE em `HEAD` **e** no tip de integração (`develop`/`preview`/… via `git_merge_base_ref`). Mutation reusa o mesmo `change_set_paths`. Regressão: `lib/coverage/score_test.py`.

## Finalize Televisão: Format e Scribe em commits separados

- **problema:** o Format já tinha commit próprio, mas o Scribe (`scribe:generate` + `.scribe` / `resources/views/scribe`) ia no commit de comportamento — ou no Format, porque `index.blade.php` é `.php`.
- **por que é um problema:** review/evidência `A..B` inchava com ruído de docs; reviewers pediam commits limpos (TV-41).
- **resolvido como:** `bin/workvm-host-card-scribe` + `lib/scribe/` — Finalize Televisão, após Format, gera e commita só saída Scribe (`docs: regenerate Scribe`). Product commit e Format excluem paths Scribe. Prompts: agente anota, não gera.

## Finalize: agente só texto; script Resolve/audit/forms/Evidência

- **problema:** após o menu Finalize, o agente ainda fazia `gh` Resolve, `gh pr comment`, `set-form-answers` e `save-media` (Phase B). Além disso, o form PR Locav/TV (`Pull Request (front/back)`) vivia em `forms_from_project_funnel` e o script só lia `forms_from_project_funnel_steps` → `written: skipped`.
- **por que é um problema:** atrito e drift de permissões (Auto-review); handoff incompleto sem form; o contrato “Finalize mecânico / agente julga” quebrava.
- **resolvido como:** `write_split_pr_forms` usa `funnel_form_targets` (funnel + steps + loose); script posta `finalize-evidence.md` / `finalize-decisions.md`, `finalize-audit.json` (`gh pr comment`), Resolve threads ao sair de Corrigir; prompts olie/locav/televisão + `ARTIFACT.md` / `evidence.md` / `card-context` — Phase A só escreve arquivos; Phase B só confirma o artefato.

## Finalize/Format Televisão: `hc-…-app-1` parado (serviço é `backend`)

- **problema:** Finalize do TV-41 comitou API/front mas parou no Format com `container parado: hc-televisao-tv-41-app-1` → sem push/PR tip. O bin `workvm-host-card-format` hardcodava `app-1`; compose Televisão só sobe `backend`.
- **por que é um problema:** handoff Author→QA/CR incompleto em todo card TV; commits ficam `ahead` locais; atrito repetido (mesmo padrão Coverage/Pest).
- **resolvido como:** Format usa `workvm_host_card_php_compose_service` (`backend` TV, `app` demais); `actions/format.sh` faz `prefer_meta` do bin (como pre-qa/Tests).

## Tests Televisão: Pest paralelo 429 em rotas públicas (`throttle:6,1`)

- **problema:** gate Tests no TV-41 (e qualquer card TV) falhava ~17× com HTTP 429 em Lead/Complaint/DoctorSignUp. Rotas `public/*` usam `throttle:6,1`; o compose host-card injeta `CACHE_STORE=redis` no `backend`, e o `CACHE_STORE=array` do `phpunit.xml` **não** vence env já setado (sem `force="true"`). Pest `--parallel` (12 processos) compartilha o mesmo bucket Redis por IP → estoura o limite.
- **por que é um problema:** atrito em todo Tests Televisão; parece falha de produto/card; PasswordPolicy já documentava o mesmo e desligava middleware à mão — não escala.
- **resolvido como:** `lib/tests/run.py` `_pest_argv_compose` passa `-e CACHE_STORE=array` no `docker exec` (TV/Locav); sandbox TV `testing-db-cache` força `CACHE_STORE=array` no `phpunit.xml`; nota em `televisao/prompts/workflow-policy/host.md`. Serve do card continua em Redis.

## Coverage: diff só Scribe/docblock falhava in-scope / ratchet

- **problema:** SupportChatController (TV-41) mudou só `@response` Scribe; Pest expande uncovered `70..253` (inclui comentários) ∩ hunks de docblock → `needs_work` pedindo cobrir linhas 82..83 etc.; com ledger prev 100% o ratchet ainda exigia File raw 100% via MarkRead (~43%).
- **por que é um problema:** gate Coverage impossível em PR de documentação de API; agente tenta “cobrir” comentários.
- **resolvido como:** `lib/coverage/score.py` — `executable_php_lines` filtra blank/docblock dos hunks e do in-scope; diff sem linha executável → `pass` sem ratchet. Prefer-meta do card já usa este score.

## Coverage Televisão: teto sandbox `65/2` bloqueava `cov-tv-*`

- **problema:** após forçar warm pool no Coverage TV, o create falhava com `teto de sandboxes atingido (65/2)` → `sandbox ausente: cov-tv-41-0` → Pest não media e o artefato saía `needs_work` falso.
- **por que é um problema:** o teto default 2 da Televisão conta sandboxes **globais** (dezenas de `cov-dop-*`/`mut-dop-*`); Coverage/Mutation TV nunca criam slot no jarvis com histórico Olie.
- **resolvido como:** `televisao/sandbox/project.sh` default `WORKVM_SANDBOX_MAX=0` (igual Olie); `workvm_sandbox_default_max` também 0 para `televisao|locav`; README TV atualizado. Cap opcional continua via env.

## Coverage Televisão: `service "app" is not running` (backend + PCOV)

- **problema:** Coverage do TV-41 (auto, 1 lote Via → `jobs=1 serial host-card`) falhou com `service "app" is not running`. O compose Televisão sobe `backend` (`hc-…-backend-1`), sem serviço `app`; a imagem host-card também não tem PCOV/Xdebug.
- **por que é um problema:** todo Coverage Televisão com um único lote Via quebra no manager; gate sem `latest.json`; ensure “sem app” re-subia o stack à toa e o `exec app` continuava falhando.
- **resolvido como:** `workvm_host_card_php_compose_service` (TV=`backend`, senão `app`) em `ensure_stack_running` + Pest/Coverage serial; Coverage Televisão com N=1 força warm pool sandbox (`televisao/api-sandbox` + PCOV) em vez do host-card. Nota em `lib/coverage/ARTIFACT.md`.

## Gap: Televisão `api-main ausente` (worktree sem clone)

- **problema:** Gap do TV-41 falhava no seed com `api-main ausente: …/worktree/televisao-api`. O bin montava o path só via `meta.api_worktree` / `worktree/<repo>` e caía no worktree vazio; Televisão monta o clone compartilhado em `$GIT_ROOT/televisao/televisao-api`.
- **por que é um problema:** todo card Televisão (e Locav sem worktree) quebra o Gap no manager; handoff `test-gap-analysis` sem `latest.json`; atrito em todo gate pós-validation.
- **resolvido como:** `bin/workvm-host-card-gap` passa a usar `workvm_host_card_resolve_api_main` (já faz fallback `televisao-api` / `LocavApi` no live), igual Coverage/Mutation; `actions/gap.sh` faz `prefer_meta` do bin (como Coverage); nota em `lib/gap/ARTIFACT.md`.

## Host-card Televisão/Locav: workspace sem clones (meta_repo do outro card)

- **problema:** open do TV-41 a partir do card Olie (DOP-1306) gravou `meta.workspace` em `…/olie-dop-1306/worktree/git/televisao/televisao-tv-41.code-workspace` com só `televisao-*-e2e` + `git`. Sem `televisao-api` / `televisao-front` (nem meet).
- **por que é um problema:** Explorer/SCM do card Televisão (e Locav/opbed no mesmo padrão) abrem sem os repos de produto; correction/implementation não editam API/front; atrito em todo open de projeto shared-clone quando o bin/`lib` veio de outro host-card (`prefer_meta` / `BASH_SOURCE` → `workvm_host_card_meta_repo`).
- **resolvido como:** `write_workspace` / `workspace_src` preferem template e **dest** em `$GIT_ROOT/<project>/<id>.code-workspace` e checam existência dos clones sob o live (não sob o meta do script). `bind_workspace_worktree` (não-olie) resolve shared em `$GIT_ROOT/<project>`; `*-e2e` prefere `worktree/git/<project>/` do card. Teste `lib/host_card_workspace_shared_test.sh`; nota em `televisao/prompts/workflow-policy/host.md`.

## Finalize: menu Televisão/Locav rejeitado pelo bin (só olie) + stage Em andamento

- **problema:** `actions/pre-qa.sh` lista `olie|locav|televisao`, mas `bin/workvm-host-card-pre-qa` exigia `--project olie` e hardcodava `…/git/olie/cards`. TV-16 → exit imediato, sem `pre-qa/televisao/tv-16/`. Depois do bin, dry-run ainda `blocked` com `Finalize does not move from stage unknown`: `plan._AUTHOR_STAGES` / `_STAGE_PREFERENCE` só tinham Olie (`Em progresso`), e `move_card` verificava etapa com funil Olie. No apply, commitou o front e parou no Format: `workvm-host-card-format` não fazia fallback de `api_worktree` → `repositório PHP do card não encontrado` → push nunca rodava (`ahead 1` local).
- **por que é um problema:** Finalize do manager é morto para Locav/Televisão; handoff autor→QA/CR não fecha mesmo com Typecheck/Tests verdes; tip do PR fica atrás do commit local.
- **resolvido como:** bin pre-qa aceita os três; `cards-root` = `worktree/git/<project>/cards`; sem `api_worktree` no meta, L/TV usam `GIT_ROOT/<project>`. `plan.py` reconhece `Em andamento` / `Revisão de produção`; `move_card(..., host_project=)` usa `dev_funnel.load` no verify; `create` com `commits_ahead==0` vira skip; `actions/pre-qa.sh` faz `prefer_meta` do bin; **Format** usa o mesmo fallback de `api_worktree` (sem PHP no change-set → exit 0 → Finalize segue ao push); testes em `plan_test.py`.

## Card Spec / correction: conflito de merge só no chat (TV-16)

- **problema:** o Card Spec gravava reviews/threads em `prs.md`, mas **não** o `mergeable`/`mergeStateStatus` do GitHub. O plano de correção do TV-16 ignorou “arrumar conflito do front” do `media.md` e, sem comentários humanos, não teria visto o PR `#118` `CONFLICTING`.
- **por que é um problema:** Finalize/QA com PR sujo vs base; finding operacional some se o chat não repetir; falso “pronto” com threads `resolvido`.
- **resolvido como:** `lib/olie_card_dump.py` dumpa `mergeable` + `mergeStateStatus` e marca `**merge conflict: yes**` em `CONFLICTING`/`DIRTY`; `correction.md` + `card-context` (olie/locav/televisão) tratam isso (e chat de conflito) como finding obrigatório §0–§2; teste `lib/olie_card_dump_pr_merge_test.py`.

## E2E TV-16: seed reset não apagava support_chat (morphOne morto)

- **problema:** com workers=1, `support-chat.01-tv-16` ainda falhava em `#support-chat-empty` — a UI mostrava thread OPEN com mensagens de runs anteriores. `seed-support-chat-reset.sh` usava `$clinic->supportChat()`; a relation compilava `where support_chats.id is null` (legado `support_chat_id`), então o purge no-op e `/mine` ainda achava o row por `supportable_*`.
- **por que é um problema:** TV-16/TV-41 create-on-first-message nunca fica verde no gate após o 1º run.
- **resolvido como:** purge por `supportable_type`+`supportable_id` (forceDelete reads/messages/chats). TV-201: regex do botão aceita “da consulta” no copy atual.

## Tests Televisão: e2e w6 cruzava support-chat (inbox)

- **problema:** com DNS/seed ok, o gate ainda falhava TV-16/TV-41: o inbox do super mostrava `e2e-clinic-reopen-…` de outro spec em paralelo em vez da mensagem do teste. Menu default `E2E_WORKERS=6` no mesmo DB/clínica.
- **por que é um problema:** falso-negativo de produto; suite privada compartilhada não é isolada por worker.
- **resolvido como:** default serial `E2E_WORKERS=1` (depois subiu para **8** com purge `supportable_*` no seed); `run_e2e_tv` usa `WORKVM_TV_E2E_WORKERS` / `E2E_WORKERS` / default do menu.

## Tests Televisão: e2e em :port vs API DNS (CORS / login timeout)

- **problema:** com DB seeded e `run.sh` ok, o Tests ainda falhava ~38 specs (`waitForResponse` `/users/login`, auth smoke). `E2E_BASE_URL` era `http://127.0.0.1:24901` enquanto o Next do card chama `http://api.<slug>.olie.localhost/api/` → cross-origin.
- **por que é um problema:** gate vermelho sem regressão do card; parece flaky de produto.
- **resolvido como:** `_tv_e2e_urls` e ensure e2e preferem `front_dns`/`api_dns`; recreate do container se `E2E_BASE_URL` divergir.

## Host-card Televisão: DB do card sem `db:seed` (e2e Doctor missing)

- **problema:** `run.sh` do Tests morria no 1º seed (`No query results for model [Doctor]`); `User::count()=0` no `hc-…-backend-1`. O `setup.sh` do produto só faz `db:seed` na 1ª vez (`storage/app/.docker_initialized` no clone live compartilhado); o card tem DB namespaced novo e herda a flag → migrate sem users.
- **por que é um problema:** todo card Televisão novo falha o gate e2e/MCP sem regressão de código.
- **resolvido como:** `workvm_host_card_televisao_ensure_db_seed` após wait API no ensure; `ensure_tv_db_seed` no Tests antes do `run.sh` — se `User::count()==0`, `php artisan db:seed --force`.

## Tests Televisão: e2e sem seeds (`run.sh`)

- **problema:** com o container Playwright no ar, o Tests TV ainda falhava ~38 specs (`E2E_SUPPORT_CHAT_ISOLATION_MARKER is required`, checkout/join/TV-189 IDs, auth timeouts). O runner fazia `docker exec … playwright test` e pulava o `./run.sh` que gera os seeds e passa `E2E_*` + `--project=chromium`.
- **por que é um problema:** gate `needs_work` sem regressão do card; parece falha de produto em todo front alterado.
- **resolvido como:** `run_e2e_tv` invoca `./run.sh` com `E2E_BASE_URL`/`E2E_API_URL` do card, `E2E_API_CONTAINER=hc-<id>-backend-1`, `E2E_SKIP_COMPOSE=1`; `run.sh` respeita skip e reencaminha `E2E_BASE_URL`/`E2E_API_URL` no `compose exec`. `run_logged` aceita `env`/`cwd`.

## Tests Televisão: container e2e ausente (host-card)

- **problema:** no TV-16 o Tests passou Biome no front e fechou `error`: `container e2e ausente (televisao-front-e2e)`. O ensure do host-card subia só API/front; o Playwright (`E2E_COMPOSE_DIRS`) só subia no `project-start` de login (URLs :3000/:8000), não no card (`port_base`).
- **por que é um problema:** todo card Televisão com front alterado falha o gate sem regressão de código; MCP Playwright também fica sem container ou aponta para o stack errado.
- **resolvido como:** `workvm_host_card_televisao_ensure_e2e` no ensure hook (compose up com portas do card); `ensure_tv_e2e_container` no `lib/tests/run.py` se ainda ausente; `restart: "no"` no compose e2e (evita órfão após stop, como olie-e2e); exec `-u pwuser`.

## Tests/Typecheck: Televisão `clone ausente` (live GIT_ROOT)

- **problema:** após aceitar `--project televisao`, o Tests do TV-16 fechava em ~1 s com `status: empty` e todos os repos `skipped: clone ausente no card`. O card só tem `worktree/git` (meta); produto e e2e do workspace estão em `~/git/televisao/*`.
- **por que é um problema:** gate falso-vazio em todo card Televisão (e Locav sem worktree): parece Tests verde/rápido sem Biome/Pest/Playwright; Typecheck teria o mesmo path.
- **resolvido como:** `resolve_repo_dir` em `lib/tests/run.py` (Typecheck importa) — worktree do card, senão `$GIT_ROOT/<project>/<repo>` (mesmo padrão `workvm_host_card_resolve_api_main`); e2e TV prefere live `E2E_COMPOSE_DIRS`; `changed_paths` não herda dirty do meta-pai em árvores só com `package.json`. Teste `lib/tests/resolve_repo_test.py`; nota em `ARTIFACT.md`.

## Tests/Typecheck: bins só olie rejeitavam Locav/Televisão

- **problema:** menu Tests em Televisão/TV-16 chamava o bin do meta do card com `--project televisao`, mas `bin/workvm-host-card-tests` (e `workvm-host-card-typecheck`) exigiam `project == olie` e saíam com `uso: --project olie --code <CODE>` antes de qualquer suite. Sem `latest.json`.
- **por que é um problema:** atrito em todo card L/T após implementation-validation: o manager lista os três projetos e o Python (`lib/tests` / `lib/typecheck`) já tem runners, mas o wrapper bash ainda bloqueava — parece “Tests não rodou”.
- **resolvido como:** bins aceitam `olie|locav|televisao` (mesmo padrão Prepare/Gap); usage aponta artefato `tests|typecheck/<project>/<code>/`. Runners Python já cobriam L/T.

## Prepare/Gap: menu e bin só olie quebravam contexto Locav/Televisão

- **problema:** com host-card Televisão aberto, Prepare ainda mostrava “Select project” (só `olie` no menu). `menu_auto_answer` exige o projeto do contexto na lista. O bin `workvm-host-card-prepare` e o runner rejeitavam `--project` ≠ olie; Gap tinha o mesmo menu/bin olie-only. Catálogo Prepare hardcodava Em progresso (Olie), não Em andamento (L/T).
- **por que é um problema:** atrito em todo card L/T: contexto no título do manager mas a ação pedia escolha; Prepare não rodava no TV-16.
- **resolvido como:** `actions/prepare.sh` + `gap.sh` listam `olie|locav|televisao`; bins e `lib/prepare/run.py` aceitam os três; `lib/prepare/plan.py` usa `dev_funnel.load` (Em progresso vs Em andamento); Gap resolve `api-main`/`LocavApi`/`televisao-api` + cards por projeto; testes em `plan_test.py`.

## Card Spec: dump UPPER vs sibling minúsculo (tv-16 / TV-16)

- **problema:** Card Spec gravava `televisao/cards/TV-16/` (project.md, media.md, notebook/, prs.md), mas skills de mídia e prompts substituídos apontavam `cards/tv-16/` só com `*.md` de análise. O correction parava em “Spec incompleto” mesmo com dump OK. Templates `correction.md` / `implementation.md` Olie+TV chegaram a commit com `tv-16` / `dop-1306` no lugar de `{{ code }}`.
- **por que é um problema:** atrito em todo card cujo código mistura case (Open/tsv minúsculo, dump UPPER); agente pede Card Spec de novo; mídia e dump ficam em pastas gêmeas.
- **resolvido como:** `workvm_host_card_coalesce_card_spec_case` após dump (refresh/open + menu Card Spec) move o sibling minúsculo para UPPER; rule `host-card-card-spec-case.mdc`; `card-context` Olie/L/T + correction/implementation exigem UPPER + resolve case-insensitive; skills image/video UPPERCASE `CARD_CODE`; templates restaurados a `{{ code }}`; teste `lib/host_card_spec_case_test.sh`.

## Card Spec: catálogo de funil por projeto (Locav/Televisão)

- **problema:** `olie_card_dump.py` validava `funnel_steps` só contra `olie_dev_funnel` (Dev - Olie Principal, ids 1448–1455). Card Spec / open dump de Televisão (ex. TV-16 em QA/CR `4151`) ou Locav falhava com `is not in Dev - Olie Principal catalog`. O menu passava `--project` só no path; o bash não encaminhava `--project` ao Python.
- **por que é um problema:** todo Card Spec Locav/Televisão quebrava; correction/implementation paravam em “Spec ausente”; Prepare/Open avisavam dump falho e o agente pedia Card Spec de novo.
- **resolvido como:** `lib/televisao_dev_funnel.py` (funil 728) + `lib/locav_dev_funnel.py` (funil 333) + `lib/dev_funnel.load(project)`; dump/`workvm-olie-card-dump`/`actions/card-spec.sh` passam `--project` até o slim; docs form 762 só no catálogo Olie. Teste `lib/dev_funnel_test.py`.

## Locav/Televisão alinhados ao pipeline Finalize/Tests/Typecheck da Olie

- **problema:** prompts, policy e menus de Locav/Televisão ficaram atrás da Olie (pre-qa/pest-parallel, colleague sem classes, Tests/Typecheck só olie, sandbox Locav sem flock/chave on-disk).
- **por que é um problema:** o manager já listava os três projetos em Finalize/Gap/Coverage/Mutation, mas o agente ainda rodava Pest no chat e o handoff não batia com Finalize/Typecheck; atrito e gates inconsistentes entre boards.
- **resolvido como:** runners `lib/tests` + `lib/typecheck` + menus para locav/televisao; prompts `finalize.md` / `tests-parallel.md` / `typecheck.md` (aposentados `pre-qa.md` / `pest-parallel.md`); colleague coordinator+core com finding classes; workflow-policy portada; Locav shared-data `flock` + testing-db-cache on-disk + `ORCHESTRATION.md`; overlay content-language + LocavApi `mcp.json`.

Problema resolvido entra aqui.

## Finalize colleague: setar Revisor antes do move

- **problema:** no DOP-1143 o Finalize colleague Pass commitou/pushou, mas o move QA/CR→Validação falhou com `outgoing_restrictions`. O filtro **Atribuir o revisor** (8665) exige o campo **Revisor** (form 254 / edge 1463); o script não preenchia. O agente teve que setar à mão na Phase B.
- **por que é um problema:** todo colleague Pass (e Fail→Corrigir / 8664) trava em `needs_work` mesmo com tip e gates ok; a mensagem genérica “Fill incoming forms” não aponta o Revisor.
- **resolvido como:** `ensure_board_revisor` em `lib/pre_qa/mgmt.py` (me-tool + `set-form-answers-tool`); `move_card(..., ensure_revisor=True)` no handoff Olie para Validação/Corrigir; constantes em `olie_dev_funnel.py`; testes em `plan_test.py`; notas em `ARTIFACT.md`, `finalize.md`, `workflow-policy/board.md`.

## Finalize author + colleague: commit + Format + push

- **problema:** no handoff pós-`colleague-review.md`, o manager **Finalize** em QA/CR só lia `review-outcome.json` e movia Pass→Validação / Fail→Corrigir. WIP do reviewer (testes/`simple_fix`) e o Pint ficavam staged no clone; o tip do PR não atualizava. Em `correction.md` o contrato Author (commit + Format separado) não estava explícito — parecia outro fluxo.
- **por que é um problema:** Validação/aprovação olhava um PR sem o trabalho da review; correção/implementação deixavam o agente inseguro se o Finalize commitaria; tip do PR atrasava.
- **resolvido como:** `lib/pre_qa/run.py` — colleague **Pass** e author (**Em progresso** / **Corrigir** = `implementation` + `correction`): `finalize-commits.json` → commit dirty → Format (commit próprio) → `push_repos` → (author: PR create/edit + move QA/CR; colleague Pass: move Validação). Fail colleague/production continuam move-only. Docs: `ARTIFACT.md`, `finalize.md`, `colleague-review.md`, `correction.md`.

## Manager Tests: Cursor fecha todas as janelas (cgroup + RAM)

- **problema:** ao rodar **Tests** no `manager.sh` (terminal integrado do Cursor), no meio do e2e (Playwright) **todas** as janelas do Cursor fechavam; o gate ficava sem `latest.json` (e2e parado a meio, ex. 111/219).
- **por que é um problema:** o runner vivia no cgroup `app-cursor-*.scope`. Pest (`min(nproc,22)`) + `E2E_WORKERS=12` (Chromium×N) + Cursor multi-janela (+ outro card em Coverage/Mutation) estourava memória; o Electron morria e levava o `docker exec playwright` junto. Não era `closewindow` do meta.
- **resolvido como:** `actions/tests.sh` (1) lança `workvm-host-card-tests` via `systemd-run --user` (unit `workvm-pcm-tests-<project>-<code>`, fora do cgroup do Cursor — se o IDE cair o gate segue); (2) caps do menu quando unset: `E2E_WORKERS=6`, `WORKVM_HOST_CARD_PEST_PROCESSES=12` (override livre; `WORKVM_TESTS_FOREGROUND=1` volta ao foreground). Nota em `olie/prompts/workflow-policy/host.md` + atrito em `stop-on-broken-tooling.mdc`. Log: `…/tests/<project>/<code>/manager-run.log`.

## Host-card: Pest 429 vs e2e (LOGIN_/MAGIC_LINK_=10000 no `app`)

- **problema:** ensure/patch sobe `LOGIN_THROTTLE_PER_MINUTE`/`MAGIC_LINK_*=10000` no compose e o RateLimiter lê `env(..., 10000)`. O serviço `app` (Pest) herdava o mesmo → `LoginIdentifyTest` / `MagicLinkControllerTest` esperavam 429 e recebiam 200 (3 fails no gate Tests). Multiplicar containers `http` não ajuda.
- **por que é um problema:** api-main vermelho no manager sem regressão de produto; parece falha do card.
- **resolvido como:** defaults do patch = produto (8/10); env 10000 **só no `http`**; `workvm-host-card-pest` / `agent-bridge` forçam `-e LOGIN_=8` / `MAGIC_=10`. Patch “already patched” corrige default antigo 10000→8/10.

## Host-card: e2e OS-561 `project_model_not_found` sob suite cheia

- **problema:** sob full suite w8, `os-561` “option on” falhava com `getE2EProjectFunnels failed: project_model_not_found` (retry do Playwright não bastava — o helper lançava na 1ª 404). Spec sozinho passava.
- **por que é um problema:** 1 fail + retries alongam wall (~5.8m vs TIMINGS ~3m40s).
- **resolvido como:** `getE2EProjectFunnels` retenta `project_model_not_found`/404; poll OS-561 20s→45s.

## Host-card: medição — `http` NÃO satura sob e2e w8 (skip multi-API)

- **problema:** hipótese “API satura → subir N containers http”. Bench DOP-1139 sob subset e2e w8: FPM pool max **17/32**, CPU pico **~288%** de 800%, `get-auth-user` under load p50 **122ms** / p95 **249ms**. Idle ×48 p50 ~212ms.
- **por que é um problema:** multi-http atrás do Caddy compartilha MySQL/Redis, complica ensure, e não ataca Pest 429 nem flakes OS-561.
- **resolvido como:** **não** escalar réplicas. Manter 1× http (8 cpu, max_children 32). Wall residual = flakes/retries, não fila FPM. Ver `olie/sandbox/TIMINGS.md`.

## Host-card: Caddyfile sem `*.{slug}` (e2e isolado 200 vazio / wall ~15 min)

- **problema:** o gerador em `lib/host-card-proxy.sh` já emitia `http://*.{slug}.olie.localhost`, mas o Caddyfile live em `~/.local/share/workvm/host-cards/proxy/` ficou só com `api.` + `devframe.`. Frames isolados (`e2e….dop-1139.olie.localhost`) recebiam **HTTP 200 com corpo 0** (Caddy sem reverse_proxy) → Playwright `/auth` em branco → timeout 20s × retries → wall ~15 min / 5.8m com dezenas de fails; `devframe` e a API (nginx+FPM) continuavam rápidos. `proxy_probe` antigo só testava `devframe` e passava.
- **por que é um problema:** gate Tests e2e vermelho/lento sem regressão de produto; parece “API ok, e2e lento”. Qualquer ensure/reload que reescreva o Caddyfile a partir de um writer velho (ou deixe um arquivo stale) quebra todos os cards com isolated fixtures.
- **resolvido como:** sessão — `workvm_host_card_proxy_write_caddyfile` + `caddy reload` (wildcards de volta). Durável — `workvm_host_card_proxy_assert_caddyfile_wildcards` após cada write (falha se faltar `*.{slug}` por card com `api.`); `proxy_probe` exige corpo não-vazio em `e2e-hc-probe.{slug}.olie.localhost/auth`. Nota em `olie/prompts/workflow-policy/host.md` + atrito em `stop-on-broken-tooling.mdc`.

## Host-card: `http` volta a `php -S` (e2e ~15 min)

- **problema:** suite e2e w8 ~15 min / dezenas de fails; API ×48 ~0,9–2 s. O container `http` rodava `php -S` (1 thread) apesar do slim/meta pedirem nginx+FPM. Causa: `prefer_meta` no ensure usava rel `git/olie/…` (meta_worktree já é `…/worktree/git`) → nunca achava o clone → `compose.yaml` do card ficava com slim antigo/`php -S`.
- **por que é um problema:** wall e2e 4× o TIMINGS (~3m40s); retries por fila de request.
- **resolvido como:** ensure `prefer_meta` sem prefixo `git/`; `compose.host-card-shared-data.yml` força `entrypoint`/`command` nginx+`/init` e limpa `user:`.

## Host-card: `config:cache` do http envenena Pest (`api_*_test_N` Access denied)

- **problema:** com AUTORUN `config:cache` no `http`, `bootstrap/cache/config.php` no bind mount fica com `DB_DATABASE=api_<slug>`. O menu Tests passa `-e DB_DATABASE=testing_*`, mas o cache vence → ParaTest faz `DROP DATABASE api_*_test_N` → Access denied (sandbox) e milhares de `QueryException` em ~30 s. No mesmo episódio, `prefer_meta_file` usava rel `git/olie/…` mas `meta_worktree` já é `…/worktree/git` → nunca achava o clone; ensure/reopen copiava compose stale do `~/git` (OPcache off).
- **por que é um problema:** gate Tests vermelho no api-main sem falha de código; e2e volta a ficar lento após reboot/ensure.
- **resolvido como:** `bin/workvm-host-card-pest` e `agent-bridge` fazem `php artisan config:clear` antes do Pest; o pest re-aplica `config:cache` no `http` depois (e2e). Comentário em `compose.host-card-shared-data.yml`. `prefer_meta` / `run_hook` / `add` / `workvm-host-card-tests` usam rel sem prefixo `git/`.

## Host-card: E2E_AUTH_TOKEN sem aspas quebra Pest (`source .env`)

- **problema:** ensure minta Sanctum `id|hash` em `compose/.env` sem aspas. O menu Tests chama `workvm-host-card-pest`, que faz `source .env` no compose dir; o `|` vira pipe → `command not found` e exit 127 em ~0,2 s (api-main “não roda”).
- **por que é um problema:** gate Tests fica vermelho no Pest sem suite; parece falha do card.
- **resolvido como:** `olie/sandbox/host-card-ensure.sh` grava `E2E_AUTH_TOKEN='…'` / `E2E_USER_ID='…'` (aspas simples). Sessão: requotar o `.env` do card já aberto.

## Host-card: http cpus 8 + APP_DEBUG=false + config/route cache

- **problema:** com `E2E_WORKERS=16` o `http` batia ~600% (teto de 6 CPUs); API avg ~0,7–0,8 s e 34 fails; wall não ganhava vs w8 verde.
- **por que é um problema:** mais workers sem headroom de FPM só gera flake; `APP_DEBUG` e Config/Routes sem cache encarecem cada request.
- **resolvido como:** `compose.host-card-shared-data.yml` — `cpus: 8.0`, `APP_DEBUG=false`, `AUTORUN_ENABLED=true` + `AUTORUN_LARAVEL_MIGRATION=false` (serversideup `optimize`/config+route cache no boot). Sem Octane.

## Host-card: OPcache no http (gargalo pós-FPM)

- **problema:** com nginx+php-fpm e 8 workers e2e, a API ainda saturava CPU; `get-auth-user` ×48 → avg ~1,3 s / max ~2,3 s.
- **por que é um problema:** cada SPA dispara dezenas de requests; sem OPcache o FPM recompila Laravel a cada hit e a fila volta a parecer timeout.
- **resolvido como:** `PHP_OPCACHE_ENABLE=1` (+ `VALIDATE_TIMESTAMPS=1` p/ bind mount) em `olie/sandbox/compose.slim.yml` e `compose.host-card-shared-data.yml`; no host-card, `MAX_CHILDREN=32` / start 8 / http **6 cpu / 3g**. Bench pós-change: avg ~0,33 s / max ~0,60 s (~4×).

## Host-card: http nginx+php-fpm (tira php -S)

- **problema:** `http` do slim usava `php -S` (1 request). E2E paralelo enfileirava e `waitForResponse` estourava; Docker sem cpus/mem não ajudava.
- **por que é um problema:** gate Tests lento/falso-negativo sem mexer no api-main.
- **resolvido como:** `compose.slim.yml` `http` usa entrypoint/Cmd da imagem (`/init` → nginx :8080 + php-fpm, `PHP_FPM_PM_MAX_CHILDREN=20`). `compose.host-card-shared-data.yml` sobe mem/cpus do http. `E2E_WORKERS` default 6 de novo.

## Host-card: e2e default E2E_WORKERS=1 (timeout por paralelismo) — supersedido

- **problema:** com 6 workers + `php -S`, search ~23–28+ s → timeout 30 s.
- **por que é um problema:** fails falsos.
- **resolvido como:** paliativo `E2E_WORKERS=1`; causa raiz era `php -S` (ver entrada nginx+php-fpm acima).

## Host-card: Tests e2e default full (reverte smoke)

- **problema:** default `E2E_SUITE=smoke` (~30) no menu Tests; o gate precisa da suite inteira (~218).
- **por que é um problema:** smoke não fecha o mesmo gate; quem espera “todos” vê só o pack curto.
- **resolvido como:** `lib/tests/run.py` — default `full` de novo; `E2E_SUITE=smoke` continua opt-in.

## Host-card: e2e wall (storageState + MailHog + Caddy wildcard)

- **problema:** suite ~218 testes ~5 min só nos primeiros 50; isolated specs `EAI_AGAIN olie-mailhog` / MailHog via Caddy 200 vazio; VerifyEmail na fila Redis sem Horizon; create frame `reverb` DNS; frames isolados sem rota Caddy; login reinjetado por teste.
- **por que é um problema:** gate Tests; timeouts 15–30 s inflam wall; isolated suite inutilizável no jarvis.
- **resolvido como (meta `git/`):** `E2E_WORKERS=6`; `olie-hc-mailhog` em `compose.host-data.yml` + `MAIL_*`/`QUEUE_CONNECTION=sync`/`BROADCAST_CONNECTION=log` no shared-data; `E2E_MAIL_INTERNAL=http://127.0.0.1:8025`; Caddy `*.{slug}.olie.localhost` em `host-card-proxy.sh`; Playwright setup → `test-results/.auth/user.json` + projects `chromium`/`chromium-auth`; fixture isolated worker-scoped; `E2E_SUITE=smoke|full` em `lib/tests/run.py`. TIMINGS 2026-12-07.

## Host-card: e2e paralelo lento (identify 429 + CPU)

- **problema:** suite Playwright no jarvis ~30 min; 40/218 depois 30/218 em ~2 min com 8 workers. Fail: e-mail + Continuar, password nunca aparece. Diag: `POST /login/identify` → `429` (`throttle:magic-link` 10/min/IP). Retry que esperava `wait_seconds` (30–60 s) **piorou** o wall. `frames.rate_limit_per_minute` só afeta `throttle:api`. Alterar `RouteServiceProvider` no api-main **não** pode ir no PR do produto.
- **por que é um problema:** gate Tests; mais workers → mais 429; parece serial.
- **resolvido como (só meta `git/`):** `host-card-patch-api-rate-limiters.py` remenda login/magic-link no worktree + `skip-worktree` (ensure). Compose: `LOGIN_*`/`MAGIC_LINK_*=10000`. Ensure minta `E2E_AUTH_TOKEN`/`E2E_USER_ID` (`loginAsE2EUser` pula identify). `auth.ts`: identify wait + retry 429 com sleep **cap 3 s**. Landing `describe.skip`; `E2E_WORKERS=8`; sem teto CPU no e2e.

## Host-card: e2e EAI_AGAIN olie-api-main / 429 / landing SPA

- **problema:** no DOP-1139, após o proxy Caddy subir, o gate Tests ainda falhava ~96 e2e: `getaddrinfo EAI_AGAIN olie-api-main`, `429 too_many_requests`, timeouts em `landing-page.*.olie.localhost`. Helpers defaultavam `E2E_API_INTERNAL=http://olie-api-main:8080` + Host `api.olie.localhost` (docker-workspace); o e2e do jarvis é `network_mode: host` via Caddy `api.{slug}.olie.localhost`. Landing Nuxt não sobe no ensure. `throttle:api` (default 160/min por user/IP) estoura na suite paralela no mesmo IP do host.
- **por que é um problema:** parece regressão do card; api-main/fronts verdes. Re-run sem corrigir env/Host/throttle repete vermelho.
- **resolvido como:** `compose.e2e-host.yml` — `E2E_API_INTERNAL`/`E2E_API_HOST`/`E2E_APP_HOST` no DNS do card, `E2E_SKIP_LANDING=1`, `E2E_WORKERS` default 2. Helpers `api-env.ts` + `isolated-user` / `integration-connection` derivam Host da URL. `auth.smoke` landing describe faz skip com `E2E_SKIP_LANDING`; management auth alinhado ao login email-first (DOP-1226 / `data-testid`). `host-card-ensure` após migrate/seed seta `frames.rate_limit_per_minute=10000`. Nota em `workflow-policy/host.md`. Recreate `olie-e2e` no card após puxar o compose.

## Host-card: proxy Caddy down / Caddyfile-as-directory (e2e ERR_CONNECTION_REFUSED)

- **problema:** no DOP-1139 o gate Tests (e2e) falhou em massa com `ERR_CONNECTION_REFUSED` em `devframe.{slug}.olie.localhost` / `api.{slug}.olie.localhost` enquanto as portas do card (`port_base` / `+1`) respondiam. O container `workvm-host-card-proxy` estava `Exited`; em `~/.local/share/workvm/host-cards/proxy/` o path `Caddyfile` era um **diretório** root-owned (Docker cria dir quando o arquivo de volume não existe no 1º mount). `ensure` engolia falha do proxy (`|| log portas diretas`) e o e2e (`network_mode: host` + `E2E_*` DNS) continuava apontando para :80 morto.
- **por que é um problema:** parece regressão do card; é infra compartilhada. Todo card com front/e2e depende do Caddy em :80. Re-run de Tests sem subir o proxy só repete o recusado.
- **resolvido como:** `lib/host-card-proxy.sh` — `workvm_host_card_proxy_fix_caddyfile_path` remove Caddyfile-dir e faz `chown` do dir `proxy/` via alpine se root-owned; `proxy_rm_stale_container` remove Exited antes do `compose up`; ensure verifica container Up; `proxy_probe` curl no DNS do card. `olie/sandbox/host-card-ensure.sh` faz retry + ERROR explícito se o proxy cair (não só “use portas diretas”). Nota em `olie/prompts/workflow-policy/host.md` + atrito em `stop-on-broken-tooling.mdc`. Nesta sessão: repair + `proxy_ensure` → front `devframe.dop-1139.olie.localhost` HTTP 200.

## Prompt health: write só no git/ do workspace, nunca bare ~/git

- **problema:** no stop de tooling o agente editava bare `~/git` (HISTORICO/rules/prompts/bin) sem esperar o comando; `host-card-meta-repo-path.mdc` estava sem frontmatter `alwaysApply`, então a rule de path não entrava no chat do card.
- **por que é um problema:** atrito e permissão “fora do workspace” em todo card; solução durável ia para o checkout live em vez do clone `git/` do card.
- **resolvido como:** frontmatter `alwaysApply: true` restaurado em `host-card-meta-repo-path.mdc`; `stop-on-broken-tooling.mdc` exige diagnóstico só no chat até o comando, define write targets (`resolva` = zero meta; `documente` / `resolva permanentemente` = meta do workspace/`git/`, nunca bare `~/git`); `workflow-policy/tools.md` + `gates.md` (Olie/Locav/Televisão) alinhados.

## Prepare: Revisão de produção também inicia a execução

- **problema:** Prepare em Revisão de produção (Olie/Locav/Televisão) saía com `none` — não iniciava o timer.
- **por que é um problema:** o fluxo natural (Prepare → production-review) ficava sem execução, igual o buraco que QA/CR já tinha resolvido.
- **resolvido como:** `execute_steps` inclui a etapa canônica por funil (`Revisão produção` / `Revisão de produção` / `Revisão em Produção`); board.md, layout e testes alinhados. Corrigir no board.md deixa de pedir segundo Prepare (já era `move_and_execute`).

## Prepare: Corrigir também inicia a execução

- **problema:** Prepare em Corrigir só movia para Em progresso e pedia um segundo Prepare para o timer.
- **por que é um problema:** o fluxo natural (Corrigir → Prepare → prompt) ficava sem execução até lembrar de rodar de novo.
- **resolvido como:** `plan` trata Corrigir como `move_and_execute` (igual Não iniciado): move + `start-project-execution-tool` no mesmo Prepare.

## Prepare: Card Spec logo em seguida

- **problema:** depois do Prepare (etapa/timer/assignee) ainda era preciso abrir Card Spec no menu (ou confiar no dump do Open) antes do prompt ler `cards/<CODE>/`.
- **por que é um problema:** um passo a mais no fluxo natural; dump velho no worktree do card se o Open foi antigo ou o Caderno mudou.
- **resolvido como:** `bin/workvm-host-card-prepare` chama `workvm_host_card_refresh_card_spec` após o runner (mesmo destino do Open/menu). Falha do dump só avisa; o exit do Prepare permanece. Menu Card Spec continua para refresh manual.

## Tests: workers Pest com stamp e 0 project_funnels (DOP-1138)

- **problema:** no DOP-1138 o gate Tests falhou em `PopulateProjectFunnelsTest` (0 funnels) e `ProjectQueryingFunnelAnswerPoolSortTest` (reject de `[edge,funnel]` não disparava: edge/funnel ambos id `1` sem seed de funnels). Só `testing_*_test_1` tinha funnels; workers 2–22 tinham schema+`devframe`+stamp==FR e **0** `project_funnels`. Tip igual a um pass anterior no mesmo dia.
- **por que é um problema:** parece regressão do card (funnel/status); é infra. `parallel_import` carimbava stamp sem `seed_ok`; clone dos workers preferia cache gzip mesmo com base saudável → stamp mentiroso e suite flaky.
- **resolvido como:** `olie/sandbox/host-card-pest-db.sh` — stamp só após `seed_ok`+`migrations_ok`; com base ok, clone via dump-in-container da base (cache gzip só se este warm rebuildou a base desse dump); retry da base se o lote do cache falhar; sweep final apaga stamp sem funnels. Warm do DOP-1138 reclona workers.

## Host-card: agent-docker Pest sem env de teste / container errado / race do prewarm

- **problema:** no DOP-1306 o Shell ficou sandboxed (sem `docker.sock`) mesmo com `all`; o agente tentava `docker exec olie-api-main` / `agent-docker --container web` (inexistentes no card) e, com `--container app`, rodava Pest sem `DB_DATABASE=testing_*` / com `PEST_TIA_LOCALLY=1`, ou no meio do `pest-db-prewarm` → `ERROR 1050 Table 'admins' already exists` no load do FastRefresh.
- **por que é um problema:** atrito em todo card com silent sandbox; `workvm-host-card-pest` já fazia env+flock, mas `agent-docker` (caminho quando o sock some) só injetava `DB_DATABASE` e não esperava o prewarm; CLAUDE/`project.md` ainda citam `olie-api-main`.
- **resolvido como:** `bin/workvm-host-card-agent-bridge` — para `artisan test`/Pest: defaults iguais ao `workvm-host-card-pest` (`APP_ENV=testing`, `PEST_TIA_LOCALLY=0`, `MANAGEMENT_URL`, `RECAPTCHA_SECRET`, `TMPDIR`, `DB_DATABASE` do `meta.json`), `flock` em `pest-db-prewarm.lock` antes do exec, remap `web`/`olie-api-main` → `app` quando `project=olie`. Docs: `olie/prompts/workflow-policy/host.md`, `.cursor/rules/stop-on-broken-tooling.mdc`. Reiniciar o user service `workvm-host-card-agent-bridge` após puxar o bin no host (`~/git`).

## Finalize: CaptainHook rejeita scope com hífen no api-main

- **problema:** no DOP-1302 (e antes) o agente gravava `feat(project-funnel): …` em `finalize-commits.json`; o Finalize fazia `git add` e o CaptainHook/Ramsey (`scopeCase: lower`) rejeitava o commit — working tree ficava staged e o artefato `needs_work` com mensagem truncada.
- **por que é um problema:** re-run do menu parece “não commitou”; o agente repetia scope kebab-case porque o prompt só pedia “conventional commit”.
- **resolvido como:** `olie/prompts/finalize.md` exige scope `[a-z]+` no api-main; `lib/pre_qa/plan.py` valida isso **antes** do `git add`; `agent_actions` cita o erro do repo; `ARTIFACT.md` + teste em `plan_test.py`.

## Tests: prewarm existia mas o 1º Pest ainda clonava ~21 workers

- **problema:** no DOP-1302 o ensure prewarmou `testing_dop_1302` + 22 workers (`16:13`→`16:17`), mas o Tests das `17:03` ainda fez `gunzip cache → 21 workers` (~3 min) sem drift de checksum/schema na base.
- **por que é um problema:** o prewarm parecia inútil; o gate parecia “travado” de novo só com warning mysql; a decisão de reuse lia `api-main/storage/app/migration-checksum_*.txt`, que some entre open e Tests (`storage/app` é gitignore `*` / efêmero no worktree).
- **resolvido como:** `olie/sandbox/host-card-pest-db.sh` — stamps duráveis em `<card_dir>/pest-db-stamps/`; dual-write para `storage/app` (FastRefresh); warm/prewarm passam `stamp_dir`; log `reuse=N` / `stamp_missing|seed|migrations|…` quando clona. `seed_ok` também exige ≥1 `project_funnels` no DEVELOPMENT_FRAME (dump incompleto sem FrameDataSeeder). Docs: `olie/sandbox/ORCHESTRATION.md`, `TIMINGS.md`.

## Host-card: prewarm também do pool mut-* no open/ensure

- **problema:** no DOP-1302 a 1ª Mutation pagou ~3 min de `mut-*-missing — recreate` apesar do Coverage já ter pool quente; o prewarm do ensure só criava `cov-<code>-i`.
- **por que é um problema:** Coverage e Mutation usam pools separados (`cov-*` ≠ `mut-*`); aquecer só Coverage deixava a 1ª Mutation sempre fria (~metade do wall do gate).
- **resolvido como:** `bin/workvm-host-card-sandbox-prewarm` cria `cov-*` **e** `mut-*` (mesmo `N`, default 2+2); `already-ready` exige ambos; `workvm_host_card_sandbox_prewarm_cancel` destrói `mut-*` junto com `cov-*`. Docs em ORCHESTRATION/README.

## Prepare: Não iniciado → Em progresso + execução

- **problema:** Prepare em 'Não iniciado' saía com exit 2 (`não age`); o card ficava sem assignee, sem move e sem timer até alguém mexer na UI ou o prompt antigo mover.
- **por que é um problema:** começar um card DOP pelo menu Prepare (fluxo natural) não preparava nada; só Corrigir/Em progresso/QA/CR agiam.
- **resolvido como:** `plan` ganha `move_and_execute` para 'Não iniciado' — assignee se vazio, move para Em progresso e `start-project-execution-tool` no mesmo Prepare. (Corrigir passou a fazer o mesmo depois; ver entrada acima.)

## Tests: clone MySQL ×22 no warm (~5 min) saiu do caminho crítico

- **problema:** no DOP-1301 o manager Tests gastou ~293 s (~69% do wall) em `pest-db: dump testing_* → 22 workers` antes do Pest (~132 s). A base já estava ok; faltavam os workers.
- **por que é um problema:** o gate parecia “travado” só com warning de senha mysql; re-run quente era rápido, mas o 1º Tests após open sempre pagava o clone.
- **resolvido como:** ensure dispara `bin/workvm-host-card-pest-db-prewarm` (background + `pest-db-prewarm.lock`); `workvm-host-card-pest` espera o flock e só completa faltantes. Clone a frio: preferir gunzip do testing-db-cache; senão mysqldump dentro de `olie-hc-mysql`; imports paralelos default 8 (`WORKVM_HOST_CARD_PEST_CLONE_JOBS`). Opt-out `WORKVM_HOST_CARD_PEST_DB_PREWARM=0`.

## Mutation: dedupe por FQCN + Via hygiene no Coverage

- **problema:** no DOP-1301 o Coverage sujou Create/Save/Patch/Reorder/StepChange com `use FunnelController` só para Via; a Mutation remutou a mesma classe ~6× (~390–460 mutantes/run) → ~22 min wall (`olie/sandbox/TIMINGS.md`).
- **por que é um problema:** warm pool / `--covered-only` / 1 `--class` não evitam N jobs dirty × classe gorda; `--covered-only` ≠ filtro in-scope (R7).
- **resolvido como:** (1) higiene Via no Coverage — só o `*Test.php` do card (prompts Olie/Locav/Televisão); limpeza no api-main do DOP-1301. (2) `workvm-host-card-mutation`: cache `mutate/_by_class/<FQCN>.log` + `flock`, jobs ordenados pelo maior Via primeiro; `lib/mutation/ARTIFACT.md` documenta.

## Prepare: preenche 'atribuído a' quando vazio

- **problema:** Prepare movia/iniciava execução com o card só com `creator`; 'atribuído a' ficava vazio até alguém preencher na UI ou o Finalize tentar o move Em progresso → QA/CR (filtro 8663).
- **por que é um problema:** o timer rodava sem responsável no board; o Finalize depois falhava em `outgoing_restrictions` e o agente tinha que atribuir à mão.
- **resolvido como:** `ensure_board_assignee` saiu de `lib/pre_qa/run.py` para `lib/pre_qa/mgmt.py` (shared). Prepare chama antes do move e do `start-project-execution-tool`: se não há assignee, `me-tool` + `edit-project-tool` atribui o usuário autenticado; se a atribuição falhar, Prepare para. Já preenchido → segue sem alterar.

## Host-card: prewarm do pool cov-* no open/ensure

- **problema:** Coverage frio (DOP-1300) ~92 s wall, ~84 s (~91%) em create+DB+sync; Pest ~2,5 s (`olie/sandbox/TIMINGS.md`). O gate só reutilizava slots se já existissem.
- **por que é um problema:** o tempo de implementação cobria o bootstrap, mas o open não aproveitava — o primeiro Coverage/Mutation sempre pagava create completo.
- **resolvido como:** `bin/workvm-host-card-sandbox-prewarm` + kick no fim do `ensure` (open chama ensure). Com API no worktree: create paralelo `cov-<code>-0..N-1` (`N=2`, override `WORKVM_HOST_CARD_PREWARM_JOBS`), `--from-commit`, **sem sync**; flock + pidfile; destroy cancela PID e derruba `cov-*`. Skip front-only / sem artisan / `WORKVM_HOST_CARD_PREWARM=0`. Docs em ORCHESTRATION/README.

## Finalize: PR sem assignees/reviewers no GitHub

- **problema:** no DOP-1300 o Finalize criou https://github.com/olie-ai/api-main/pull/776 sem assignees nem review requests. `WORKVM_PR_ASSIGNEE` / `WORKVM_PR_REVIEWERS` e `github-logins.json` não existiam; o script só anotava `agent_actions` e seguia.
- **por que é um problema:** validation/`pr-packaging` espera people sensatos; o handoff do #747 (assignee=autor, reviewer=viniciusrvcruz) não se repetia; o agente tinha que editar o PR à mão.
- **resolvido como:** `assignee_github_hints` / `reviewers_from_config` em `lib/pre_qa/plan.py` — env → mapa board → `~/.config/workvm/pr-defaults.json` → assignee fallback `@me`. `create_or_edit_pr` sempre aplica people via `gh pr edit --add-assignee/--add-reviewer` (create e reuse). Overlay versionado em `.config/workvm/` (reviewers Olie: `viniciusrvcruz`, `GuiHSilva`).

## Finalize: move Em progresso → QA/CR sem assignee

- **problema:** no DOP-1300 o Finalize commitou, abriu PR, preencheu docs e checklist, mas o move falhou com `outgoing_restrictions` — filtro 8663 exige `assignee is_not_null`; só havia `creator`.
- **por que é um problema:** artefato `needs_work` com o mecânico quase todo feito; o agente tinha que atribuir à mão e remoção do card.
- **resolvido como:** `lib/pre_qa` — antes do move autor→QA/CR, se não houver assignee, `me-tool` + `edit-project-tool` atribui o usuário autenticado; retry uma vez se o erro ainda citar o filtro de assignee.

## Menu Format removido (Finalize formata)

- **problema:** o menu tinha **Format** e **Finalize**; o Finalize já roda o style commit (`workvm-host-card-format`) sozinho, e o fluxo pedia Format à mão antes.
- **por que é um problema:** passo duplicado no manager; prompts ainda mandavam “rode Format” depois do Typecheck.
- **resolvido como:** `Format` sai de `manager.sh` (o `actions/format.sh` permanece para o Finalize). `typecheck.md` / `workflow.md` / `host.md` apontam só para Finalize.

## Host-card: PHPStan `storage/phpstan` ainda sujava o Source Control

- **problema:** `CLONE_GIT_EXCLUDES` (`/storage/phpstan/`) só era aplicado no `project-setup` / `project-start` da base `~/git/olie/api-main`. O clone do host-card (e bases que nunca rodaram start depois do conf) ficavam sem a linha em `.git/info/exclude`; o Typecheck do manager gerava untracked `storage/phpstan/`. Mesmo com exclude, o cache ficava no disco e aparecia no Explorer / abas do Cursor.
- **por que é um problema:** todo card com Typecheck poluía o git status e a UI; o exclude da base às vezes nem existia (start não reaplicado), e `seal_clone` no resume do clone não refrescaava o exclude.
- **resolvido como:** `workvm_host_card_apply_clone_git_excludes` no ensure (lê `project.conf`, aplica na base e em `worktree/<basename>`); resume de clone chama `seal_clone` de novo; `workvm_git_exclude_add` usa `--absolute-git-dir` (path relativo `.git` gravava o exclude no CWD do caller, não no clone). Typecheck apaga `storage/phpstan` após o analyse; o `.code-workspace` do card ganha `files.exclude` / `search.exclude` / `files.watcherExclude` para `**/storage/phpstan`.

## Coverage: breakdown de wall-clock no meta-repo

- **problema:** o manager Coverage do DOP-1300 levou ~92 s; no chat parecia “Pest lento”, mas o Duration era ~2,5 s.
- **por que é um problema:** benches soltos no HISTORICO / chat não viram série; o próximo card redescobre que ~90% é bootstrap (pool frio, import DB, sync).
- **resolvido como:** log append-only em `olie/sandbox/TIMINGS.md` (primeira entrada: Coverage DOP-1300 pool frio, 2 jobs). Layout aponta o path. Medições futuras no topo do arquivo.

## Card DB cache: chave com caminho absoluto nunca reaproveitava o dump

- **problema:** `workvm_olie_card_db_cache_key` (`olie/sandbox/card-db-cache.sh`) passava caminhos absolutos do worktree para `sha256sum`, e a saída inclui o path. O mesmo conteúdo em outro card gerava outra chave. No DOP-1300, `database/` do worktree e do clone `~/git/olie/api-main` eram idênticos e o HEAD também; as chaves saíram `9f552666…` × `7e44acdc…`. Além disso, `database/schema/mysql-schema.sql` (carregado pelo migrate antes das migrations) não entrava no hash.
- **por que é um problema:** todo card novo pagava ~390s de `migrate --seed`, mesmo no mesmo tip de um card que já tinha dump pronto (os 12 dumps só batiam com o próprio card que os gerou). Um schema alterado sem migration nova reaproveitava dump defasado sem aviso.
- **resolvido como:** a chave é calculada com `cd` no api-main e caminhos relativos, sobre `database/{migrations,seeders,factories,schema}` (`*.php` e `*.sql`). Validado: worktree do DOP-1300, clone e cópia em `/tmp` dão a mesma chave; alterar um seeder, o schema ou uma migration gera chave nova. Os 12 dumps antigos (chave absoluta, em `~/.local/share/workvm/cache/olie-card-db/`) ficaram órfãos; a primeira abertura de cada tip após a mudança é miss. Limitação: seeders que importam código de `app/` (9 deles usam `App\Models`/`App\Services`) não têm `app/` no hash, então uma mudança só em `app/` pode mudar o seed sem trocar a chave. Não há reaproveitamento de dump de tip anterior com `migrate --force`, porque seeders novos não rodariam.

## Finalize commita, formata e move a etapa certa

- **problema:** o Finalize só criava PR, marcava checklist e movia para QA/CR. O commit, o Pint e a saída de review ficavam no chat. O menu ainda perguntava Apply ou dry-run, e só listava o Olie.
- **por que é um problema:** o mesmo handoff era feito duas vezes, uma no agente e outra no script, e a correção abria PR mesmo com um aberto. Locav e Televisão não passavam pelo menu.
- **resolvido como:** o agente grava `finalize-commits.json`, `pr-bodies.json` (Locav/Televisão) e `review-outcome.json`. O script lê, recusa mensagem que não é conventional commit, commita, roda o Format em commit separado, cria PR só sem um aberto, marca o checklist do Olie só quando cria PR, e move: autor → QA/CR, review pass/fail → Validação/Corrigir/Concluído. O menu lista olie, locav e televisao e não pergunta o modo. Contrato em `lib/pre_qa/ARTIFACT.md`.

## Cobertura com medição vazia virava pedido de teste

- **problema:** o Coverage do DOP-1183 saiu `needs_work` com 0% em todos os arquivos e `agent_action` pedindo testes para linhas já cobertas (inclusive o `use` da linha 5). Os cinco `pest/batch-N.log` estavam com 0 byte: o Pest nunca rodou. Três causas: (1) `workvm_coverage_copy_sb_job_log` terminava com `[ -f ] && cat`; sob o `set -e` herdado, o subshell morria antes de gravar `# exit=`; (2) o pool `cov-dop-1183-*` falhava ao criar com `all predefined address pools have been fully subnetted`, porque cada sandbox guarda o próprio `<project>_sb_net` e o host esgotou as sub-redes do Docker; (3) o driver engolia o erro de criação com `|| true`.
- **por que é um problema:** o agente ia escrever testes contra uma medição que não existiu, e o ledger recebia linhas falsas. A falha parecia cobertura real.
- **resolvido como:** `lib/coverage/score.py` ganhou `measurement_error`: se algum batch com Via não tem `# exit=` no log, o artefato sai `status: error` com o campo `error`, `agent_action` vai `null` e o ledger não é gravado. `bin/workvm-host-card-coverage` deixou de matar o subshell na cópia do log e avisa quando o pool não fica pronto ou o `job run` não devolve id. `lib/sandbox/backend-container.sh` ganhou `workvm_sandbox_container_prune_unused_networks`, chamado antes do `compose up`: remove `*_sb_net` sem container e com mais de 10 min (`WORKVM_SANDBOX_NET_MIN_AGE_S`); redes em uso ou recentes não são tocadas. `olie/prompts/coverage-testing.md` e `lib/coverage/ARTIFACT.md`: `error` não implementa nada e pede Coverage de novo. Atenção: o driver prefere a cópia de `score.py` do worktree do card (`workvm_host_card_prefer_meta_file`), então a correção precisa estar nos dois lugares até o card ser reaberto.

## Som ao terminar job do menu

- **problema:** Prepare, Gap, Coverage, Mutation, Tests, Test Changed, Typecheck, Format e Finalize terminavam em silêncio. O resumo ficava na tela esperando Enter.
- **por que é um problema:** Coverage e Mutation levam minutos. Sem um aviso sonoro, o fim passa batido.
- **resolvido como:** `manager_done_sound` em `lib/terminal.sh` toca o som `complete` do freedesktop (`canberra-gtk-play`, senão `pw-play` em `complete.oga`) assim que o comando volta. Não precisa de arquivo novo. `MANAGER_DONE_SOUND=0` desliga. `MANAGER_DONE_SOUND_FILE` troca o som. Voltar no menu sem rodar o job não toca.

## Typecheck no menu, prompt só corrige

- **problema:** PHPStan, `vue-tsc` e `tsc` rodavam dentro do prompt. O resultado não ficava num arquivo que outro passe pudesse ler.
- **por que é um problema:** checar tipo não gera código e gasta token. Sem artefato, o conserto misturava a medição com a edição.
- **resolvido como:** menu **Typecheck** (depois de **Tests**) + `bin/workvm-host-card-typecheck`. PHPStan no `app/` do api-main, `vue-tsc` no management/cockpit/backoffice/landing, `tsc` no websocket. Grava `typecheck/olie/<code>/latest.json`. `olie/prompts/typecheck.md` corrige só finding `in_changeset` e não roda o checador. Erro fora do change-set não derruba o gate. O `pre-qa-docs.json` espera Tests e Typecheck verdes.

## Format no menu, prompt não formata

- **problema:** o commit só de Pint/PHP CS Fixer ainda era instrução do prompt (`finalize.md` / pre-QA). O agente rodava o formatador e podia misturar o diff no commit de comportamento.
- **por que é um problema:** formatar não gera código e gasta token. O diff de estilo no mesmo commit do comportamento estraga a faixa `A..B` da evidência.
- **resolvido como:** menu **Format** + `bin/workvm-host-card-format`. Pint se o repo não tem `.php-cs-fixer.php`; PHP CS Fixer se tem. Formata o PHP do change-set no container `hc-<id>-app-1` e commita só arquivos que estavam limpos (`style: format PHP with Pint` ou `style: format PHP with PHP CS Fixer`). Arquivo já sujo fica no working tree. Os prompts mandam não formatar.

## Prepare antes do prompt

- **problema:** o paste de correção movia Corrigir → Em progresso, e o timer da execução ficava para o chat ou para o Job.
- **por que é um problema:** o prompt misturava preparação do card com o trabalho. Em progresso e QA/CR começavam sem o play do projeto.
- **resolvido como:** menu **Prepare** (primeiro item) + `bin/workvm-host-card-prepare`. Corrigir só move para Em progresso; Em progresso e QA/CR chamam `start-project-execution-tool` na etapa atual. Outra etapa sai sem agir. `correction.md` não move mais. O chat continua sem iniciar execução.

## Finalize no lugar do pre-qa

- **problema:** o handoff se chamava pre-qa e só empurrava o card do autor para QA/CR. Colleague review e revisão de produção moviam o funil dentro do próprio julgamento.
- **por que é um problema:** o nome descrevia uma etapa, não o ato de fechar a etapa atual. O move ficava espalhado, e "está tudo certo" não era o gatilho único para a próxima etapa.
- **resolvido como:** `olie/prompts/finalize.md` substitui `pre-qa.md`. O review só registra o veredito. `finalize` aplica a saída: implementação/correção → QA/CR (menu **Finalize**, mesmo motor `lib/pre_qa`, artefato ainda em `pre-qa/`); colleague Pass → Validação; colleague Fail → Corrigir; produção Pass → Concluído e destroy; produção Fail → Corrigir. Reviewer-fix e Blocked não movem. Locav e Televisão continuam com `pre-qa.md`.

## Sync de prompt no site do Opbed saiu

- **problema:** editar um prompt em `olie`/`locav`/`televisao`/`opbed` obrigava o agente a regravar `config.prompts` na API do Opbed (`opbed-prompts.mdc`, token em `opbed.conf`).
- **por que é um problema:** o git já é a cópia que o agente lê. O PUT falhava sem o token e o passo existia só para manter o site alinhado, o que não vai mais ser usado.
- **resolvido como:** a rule `opbed-prompts.mdc` foi apagada, junto com a linha no `layout.mdc`, no índice de `.cursor/README.md` e a seção do token no `environment.d/README.md`. Prompt muda só no Markdown do meta-repo. Entradas antigas deste arquivo que citam o sync descrevem o que foi feito na época.

## Prompts de geração rodavam Pint e PHPStan

- **problema:** `implementation.md` só dizia “No Pint unless asked” e apontava o Pre-QA. `correction.md` e `colleague-review` não falavam de formatador nem de checagem de tipos. O commit só de Pint estava numa linha do `host.md`: “formatting-only commit if needed”.
- **por que é um problema:** o passe que deveria escrever código parava para formatar e para rodar PHPStan/`vue-tsc`. O “unless asked” e o “if needed” deixavam o agente misturar o diff do Pint no commit de comportamento, ou gastar o turno em ferramenta que não gera.
- **resolvido como:** `implementation.md`, `correction.md`, `colleague-review.md` e `colleague-review-core.md` mandam gerar e proíbem formatador (Pint, Prettier, php-cs-fixer, `eslint --fix`) e checador de tipos (PHPStan, `vue-tsc`, `tsc`). O Pint em PHP tocado, e o commit separado quando ele muda arquivo, ficam só no `pre-qa.md`, com a regra em `workflow-policy/host.md` **Formatting**. A faixa `A..B` da evidência exclui esse commit. `correction.md` voltou a `{{ code }}` (estava gravado `dop-1136`).

## Host-card: branch do card não era achada na base, clone caía em develop sem aviso

- **problema:** o `open` do DOP-1139 deixou a api-main do card em `develop`, mesmo com a PR na branch `feature/DOP-1139-step-restrictions`. A base `~/git/olie/api-main` tinha refspec de uma branch só (`+refs/heads/develop:refs/remotes/origin/develop`), então `fetch origin` nunca trazia a branch do card e `workvm_host_card_resolve_card_branch` não achava nada. O clone caía em HEAD sem erro, só com a linha "sem branch … clone em HEAD" no log.
- **por que é um problema:** o Gap do manager mediu o `develop` (tip `b639aca0`) e saiu `skip_no_backend`, com 20 arquivos de backend na PR. Um falso "sem backend" passa de gate a gate e o card poderia ir para Validação sem ser medido.
- **resolvido como:** `lib/host-card.sh` — helper `workvm_host_card_fetch_base` faz `fetch origin` com refspec explícito `+refs/heads/*:refs/remotes/origin/*`, sem mudar a config da base. Usado no `clone_repo` e no `checkout_api_card_branch`. Teste isolado com remoto bare e base de branch única: o `lib` antigo cai em `develop`, o novo entra na branch do card; card sem branch correspondente continua em HEAD.

## Host-card: clone meta do card ficava em detached HEAD, não em `main`

- **problema:** `workvm_host_card_ensure_meta_clone` criava o `worktree/git` com `checkout --detach` no HEAD do `~/git` ao vivo, e o sync alinhava por `reset --hard FETCH_HEAD`. A janela do card abria o meta sem branch.
- **por que é um problema:** o push do card ia por refspec (`HEAD:<branch-viva>`) e cada commit ficava solto, sem branch; a regra `host-card-meta-repo-path` tinha que explicar esse caminho especial em todo card.
- **resolvido como:** `lib/host-card.sh` — o clone sai em `main` e o sync (`workvm_host_card_sync_meta_clone`) faz `fetch` local da `main` viva e `checkout -f -B main FETCH_HEAD` (sem hooks do `~/git`, `core.hooksPath=/dev/null`). Clone legado em detached volta para `main` no próximo open/ensure. Push do card: `git push origin main`. Teste isolado com `~/git` simulado: clone novo, avanço da main, legado detached, live em outra branch, tracked dirty + untracked, idempotência e hooks.

## Card Spec do menu não chegava na janela do card

- **problema:** `actions/card-spec.sh` gravava o dump em `~/git/<project>/cards` e chamava `workvm_host_card_mirror_card_spec`, função removida de `lib/host-card.sh`. A chamada tinha `|| true`, então o erro sumia. O `open` já gravava direto no `worktree/git` do card.
- **por que é um problema:** rodar Card Spec no menu atualizava o clone vivo e a janela do card continuava no dump anterior (DOP-1136: o comentário novo do PR foi para `~/git/olie/cards` e não apareceu no workspace).
- **resolvido como:** o menu, com o host-card aberto, grava no mesmo `worktree/git/<project>/cards` do `open`. Sem card aberto, continua em `~/git`. A chamada da função removida saiu.

## Host-card: terminal do Cursor abria em `api-main`, não onde roda o manager

- **problema:** a janela do card (multi-root) abria o terminal integrado na primeira pasta do `.code-workspace` (`api-main`). O `manager.sh` e as `actions/` ficam no meta worktree (`worktree/git`), então rodar o manager ali exigia `cd` manual e digitar o comando.
- **por que é um problema:** atrito em todo card, em toda máquina; um atalho no `~/.bashrc` resolveria só neste computador e sumiria ao trocar de máquina.
- **resolvido como:** `workvm_host_card_bind_workspace_worktree` (`lib/host-card.sh`) grava no `.code-workspace`, quando o meta worktree está entre os folders: `terminal.integrated.cwd = "${workspaceFolder:git}"` e a tarefa `Project Card Manager` (`./manager.sh`, `runOn: folderOpen`, painel dedicado), assim o menu já abre com a janela. Só a tarefa com esse label é gerida; outras do workspace ficam. Sem meta worktree, as duas chaves são removidas. Vale para qualquer máquina e card novo; card já aberto pega quando o workspace é regerado (Open). O Cursor pergunta uma vez por workspace se permite tarefas automáticas; `"task.allowAutomaticTasks": "on"` nas settings do usuário evita a pergunta.

## Host-card ensure: Auto-review aprova Shell sem elevar `all`

- **problema:** no colleague review (DOP-1257) o agente pedia `required_permissions: ["all"]` (e `request_smart_mode_approval`); o Shell rodava mesmo assim no sandbox padrão — `Permission denied` em `~/.cursor/mcp.json`, `/var/run/docker.sock` ausente enquanto `dockerd` estava vivo, DNS/`FETCH_HEAD` falsos. O ensure abortava no merge MCP antes do compose.
- **por que é um problema:** o allow do Auto-review para `workvm-host-card` auto-aprovava o tool call sem desligar o sandbox; o agente parava o dispatcher achando host quebrado (ou loopava ensure inútil). Stack do card ficava down.
- **resolvido como:** (1) `permissions.json` — tira ensure/sandbox do allow genérico; **block** pede approval de unrestricted/`all` (não auto-run sandboxed). (2) resume soft-fail de MCP/CLONE quando `~/.cursor/mcp.json` já tem servers / `:47331` escuta; exit `75` + `WORKVM_AGENT_SANDBOX=1` se hook falha com sock oculto e dockerd vivo. (3) bridge: `bin/workvm-host-card-agent-bridge` + unit systemd + `agent-ensure` / `install-agent-bridge` — pedido em `worktree/git/.workvm-agent-ensure-request.json` (gravável no sandbox). (4) `workflow-policy` / `stop-on-broken-tooling`: se o footer do Shell ainda diz SANDBOXING após `all`, usar bridge ou approval card — não chmod/DNS.

## Host-card: prompts em `~/git` pediam permissão (Olie/Locav/Televisão)

- **problema:** no host-card o agente editava `~/git/olie/prompts/…` (e equivalentes Locav/Televisão); esse path não é root do `.code-workspace` (o meta está em `…/worktree/git`) → Cursor pedia approve “fora do workspace”.
- **por que é um problema:** atrito em todo ajuste de prompt/HISTORICO/overlay; o usuário tem que aprovar edições que deveriam ser locais ao card.
- **resolvido como:** rule `host-card-meta-repo-path.mdc` (`alwaysApply`) — escrever só em `git/olie|locav|televisao/…` do workspace; nota em `olie`/`locav`/`televisao` `workflow-policy` (Host card / Prompt templates). Mesmo padrão do `host-card-e2e-path` para e2e.

## `get-project-media-tool`: sempre `filter: "default"`

- **problema:** o default da tool é `filter: "content"`, que lista só mensagens/arquivos de usuário e omite logs de sistema (movimentação no funil: de onde saiu / para onde foi).
- **por que é um problema:** no colleague review do DOP-1257 o agente viu o chat e o vídeo, mas não a trilha de etapas; tratou o card como primeiro QA/CR e deu Pass sem perceber que já tinha ido a Validação/produção e voltado porque o fix não resolveu.
- **resolvido como:** regra **Project media** em `olie/prompts/workflow-policy.md` — chamar sempre com `filter: "default"`. Cross-refs nos passos de mídia de `colleague-review.md`, `colleague-review-core.md`, `implementation.md`, `correction.md`, `production-review.md`. Skills de image/video analysis no overlay alinhadas.

## Colleague review: bounce pós-produção / merge

- **problema:** cards que já passaram Validação/Revisão produção/Concluído (PR mergeado, deploy feito) e voltam para Corrigir/QA/CR eram revisados como primeiro colleague pass (happy path local → Pass).
- **por que é um problema:** a evidência que importa é a regressão pós-deploy e o caminho no funil nos logs; “não consegui reproduzir” do autor vira pedido de tentativa, não Pass; sucesso só no host-card não apaga vídeo de produção.
- **resolvido como:** **Return from production / merged bounce** em `workflow-policy.md`; bootstrap do `colleague-review.md` classifica `bounce` a partir dos logs (`filter: "default"`); `colleague-review-core.md` exige reproduzir o cenário do bounce e Fail se a evidência pós-deploy continuar válida; scoreboard com campo Bounce.

## Colleague review: “não consegui reproduzir” virava Pass

- **problema:** no DOP-1257 (e de novo na mesma review) o autor escreveu que não conseguiu reproduzir e deixou o card em QA/CR pra o revisor tentar; o agente Pass-ou / ignorou o comentário mesmo com as regras de bounce já no prompt.
- **por que é um problema:** handoff explícito de reprodução era lido como “bug sumiu”; produção/vídeo pós-deploy ficava sem resposta; o usuário tinha que corrigir o veredito à mão.
- **resolvido como:** HARD RULE **Author “não consegui reproduzir” / leave-in-QA handoff** em `workflow-policy.md` (tabela PT/EN + Forbidden); bootstrap do `colleague-review.md` força `bounce=yes` + quote no packet e recusa Pass sem a tríade; `colleague-review-core.md` gate antes de Pass + anti-Pass checklist; scoreboard campo Author reproduce-handoff.

## Prompt health: resolva / documente / resolva permanentemente

- **problema:** atritos repetidos entre cards (tooling/VM); o agente resolvia no silêncio ou só pedia “arrume a tool”, e a solução não ficava para o próximo card.
- **por que é um problema:** tempo de card gasto em problema já visto; HISTORICO/rules não alimentavam o fluxo.
- **resolvido como:** rule `stop-on-broken-tooling.mdc` + `workflow-policy` (Olie/Locav/Televisão) — no stop, diagnosticar, checar HISTORICO, e esperar `resolva` | `documente` | `resolva permanentemente`.

## Host-card: e2e fora do workspace pedia permissão

- **problema:** prompts apontavam `~/git/olie/olie-e2e`; no host-card essa pasta não é root do `.code-workspace` (só o worktree `…/worktree/git/olie/olie-e2e`) → create de spec pedia approve “fora do workspace”.
- **por que é um problema:** fricção a cada card sem e2e; risco de gravar no meta shared em vez do worktree do card.
- **resolvido como:** path resolution em `workflow-policy` + prompts/overlay; ensure escreve rule `host-card-e2e-path.mdc` no meta/e2e do card (exclude local).

## Host-card Olie: workspace vazio no resume (Explorer/SCM)

- **problema:** `write_workspace` no ensure reescrevia o stub com `folders: []`; com a janela já aberta o Cursor hot-reloada o vazio; `bind_workspace_worktree` preenchia o disco depois e o ensure só focava → Explorer/SCM sem repos (ex. DOP-1276).
- **por que é um problema:** card “aberto” sem worktrees na UI; parece isolamento quebrado.
- **resolvido como:** stub só se o `.code-workspace` ainda não existe; bind continua sendo a escrita de folders; se folders ainda estiver vazio com janela aberta, ensure reabre.

## Host-card destroy: não fecha a janela Cursor

- **problema:** `finish card` / `destroy` chamava `workvm_close_cursor_workspace` no fim do teardown; o agent ainda estava na janela do card → diálogo “prompts running”.
- **por que é um problema:** confirmação manual e chat interrompido no finalize.
- **resolvido como:** destroy não fecha Cursor; imprime `close_cursor=manual` + hint para o usuário fechar à mão; chat command em `workflow-policy.md`.

## Host-card Olie: MySQL/Redis/Mongo compartilhados

- **problema:** cada card subia mysql+redis+mongo próprios (slim) — N cards × 3 serviços no jarvis.
- **por que é um problema:** RAM/CPU; isolamento real só precisava de database/prefixo.
- **resolvido como (teste, sem commit):** `compose.host-data.yml` (mysql:8.4, mongo:5, redis-stack como `docker-workspace`) + `compose.host-card-shared-data.yml`; ensure provisiona `api_<slug>` / `testing_<slug>*`; destroy só DROP do card; stack `hc-olie-data` permanece.

## Host-card ensure: não fechar janela já aberta

- **problema:** `ensure` (colleague review passo 0) sempre `close` + reopen do `.code-workspace` por causa do hack SCM; no meio do review a janela/chat do card caía.
- **por que é um problema:** o dispatcher morre ou o usuário vê a janela fechando em loop.
- **resolvido como:** se a janela do card já está aberta, ensure só **foca**; close+SCM+reopen fica no `workvm-host-card open`. Prompts: `OPEN_CURSOR=0` quando o chat já é a janela do card.

## Host-card: worktree por repo (Olie)

- **problema:** isolamento do card misturava worktree só do `api-main`, clones shared no workspace e pasta `api-main (shared)` para o SCM — frágil e confuso.
- **por que é um problema:** edição/SCM no path errado; sujeira do meta-repo shared vaza entre janelas; remendo de UI virava arquitetura.
- **resolvido como (Olie, sem commit de teste):** `prepare_olie_isolation` — worktree de todos os `CLONE_REPOS` + meta `worktree/git`; reflink/rsync de `vendor` e `node_modules`; workspace só esses paths; compose `SB_FRONTS` / `SB_E2E` no worktree do card. Fases seguintes (repos prováveis; polir heavy) em `host-cards-no-vm.md` §4.

## Prompt `correction`: force-push antes da verificação

- **problema:** `olie/prompts/correction.md` §4 mandava `git push --force-with-lease` logo após o rebase terminar, e só depois retomar findings/TDD/verificação.
- **por que é um problema:** o tip do PR era publicado sem checar se a resolução de conflito (e o resto da correção) estava correta; falhas só apareciam depois do push.
- **resolvido como:** §4/§11 — após o rebase local, plano/findings/testes primeiro; force-push é o **último** write remoto da passada. Sync do texto no Opbed `config.prompts`.

## Meta-repo `~/git`: SCM listava só clones (ex. Televisão)

- **problema:** janela do folder `~/git` no Source Control mostrava `televisao-*` (e outros clones) e não o meta-repo.
- **por que é um problema:** chat/edição no meta-repo; SCM poluído e o `git` da raiz some da lista.
- **resolvido como:** `~/git/.vscode/settings.json` com `git.autoRepositoryDetection: false` + `repositoryScanIgnoredFolders` dos produtos; state SCM do folder com `visible` só `~/git`.

## Host-card: SCM sem `api-main` (worktree órfão)

- **problema:** Explorer ok (conflito); Source Control sem `api-main`. Ignore do shared piorava; sem o repo pai o Git abria o worktree (`kind: worktree`) e o painel omitia.
- **por que é um problema:** rebase/UU invisíveis no SCM.
- **resolvido como:** (1) Sem meta-repo `..` no `.code-workspace` do card (+ pasta `prompts/`). (2) **Não** `git.ignoredRepositories` no shared. (3) Incluir pasta `api-main (shared)` → `~/git/olie/api-main` para o pai existir no SCM; editar o 1º `api-main` (worktree). (4) `git.detectWorktrees: false` para não puxar worktrees de outros cards. (5) `ensure_scm_repos_visible` no open.

## Host-card: `open` foca o workspace do card (não o meta-repo)

- **problema:** `ensure` com a janela do card já aberta fazia skip; o usuário ficava no chat/`~/git` e não via rebase/conflitos no worktree.
- **por que é um problema:** correção/colleague edita `…/host-cards/…/worktree/api-main` enquanto a UI mostra o clone ou o meta-repo.
- **resolvido como:** `workvm_focus_cursor_workspace` + ensure/open focam a janela existente; CLI `workvm-host-card open`; chat command `open PROJECT CODE` nas workflow-policy. Hyprland 0.56: focus via `hl.dsp.focus({ window = "address:…" })` (o `focuswindow` antigo quebra como o `closewindow`).

## Mutation: discovery R7 (por que o wall ainda é alto)

- **problema:** mesmo com `--class` scoped / warm pool / R1–R6, o mutate ainda domina o colleague review (~54 min no DOP-1281).
- **por que é um problema:** risco de gastar mais prompts “otimizando discovery” sem ganho.
- **resolvido como:** bench DOP-1183 (`/tmp/dop1183-r7-mutate-discovery`): wall ≈ **~0,3s/mutante** quente; class gorda coberta (`AutomationRunInstance`) ~48s / 134 mutantes; multi-`--class` **quebrado** (3→0 files, 2→1 file) → obriga 1 class por run; `--covered-only` ≠ filtro in-scope (Pest ainda avalia todos os covered da class). **Sem** fix de prompt/CLI — alavanca real seria filtro por linha no Pest (upstream). Nota nos prompts mutation + ORCHESTRATION.

## Mutation: retry de deadlock/baseline flake + watchdog

- **problema:** deadlock MySQL (`model_has_permissions`) / baseline flaky derrubava o shard; mutate sem exit prendia o slot do warm pool.
- **por que é um problema:** Blocked cedo ou dreno parado (DOP-1281); wall do colleague review sobe sem progresso no ledger.
- **resolvido como:** prompts mutation (Olie/Locav/Televisão) — **1** retry automático no mesmo slot para flake/deadlock antes de Blocked; ORCHESTRATION — watchdog 15 min baseline / 45 min mutate (libera slot). Sem mudar schema do app.

## Mutation: quoting canônico de `--class` no `job run`

- **problema:** exemplos com `App\\Foo` dentro de aspas simples faziam o Pest receber `\\` literal → `0 Mutations for 0 Files`.
- **por que é um problema:** mutate “vazio” e re-runs; DOP-1281 reportou o escape no `job run`.
- **resolvido como:** prompts Olie/Locav/Televisão + ORCHESTRATION — forma canônica `'--class=App\Foo'` (um `\`); tabela do que quebra. Smoke argv: quoted `\\` → duplo; quoted `\` → certo; unquoted `\` → bash come.

## Coverage: lote por Via test (não 1 Pest por `app/`)

- **problema:** `correct coverages` / dispatcher rodava um `pest --coverage` por arquivo `app/`; o mesmo Via era repetido.
- **por que é um problema:** wall do measure sobe linear com o número de `app/` mesmo quando um relatório já lista todos.
- **resolvido como:** prompts Olie/Locav/Televisão + ORCHESTRATION — batch por Via; um coverage fecha o lote; pool `N = min(lotes, 4)`. Bench DOP-1183 (quente): 5/1 Via ~34s→~6s; 8/2 Vias ~53s→~13s.

## Change-set: feature já mergeada (`develop...HEAD` vazio)

- **problema:** com a branch já em `develop`, `develop...HEAD` vinha vazio; gap/mutation/coverage improvisavam ou pulavam backend.
- **por que é um problema:** colleague review do DOP-1281 montou a lista à mão via commits `DOP-XXXX`; risco de gate “no backend” falso.
- **resolvido como:** receita **Backend change-set** em `workflow-policy` (Olie/Locav/Televisão) + ponteiros nos gates: dirty → three-dot → merge `M^1...M^2` / `--grep=<CODE>` (pula sync “merge develop into”). Smoke DOP-1281: three-dot 0 → union ≈ 49 paths.

## Sandbox: `--from-commit` tip do card (não bare create)

- **problema:** `workvm-sandbox create` sem tip usava `HEAD` do clone (`develop`); coverage/mutation rodavam no SHA errado e recriavam.
- **por que é um problema:** bench DOP-1183 bare → `0b2c8f77` develop vs tip card `4cdc921c`; recreate ≈ +58s wall + risco de mutate no commit errado (DOP-1281).
- **resolvido como:** prompts Olie/Televisão + `ORCHESTRATION` obrigam `--from-commit <tip do api worktree do card>`; create nu proibido.

## Sandbox: strip `KEY=` vazio no `.env` (META_GRAPH_URL=)

- **problema:** `.env` do card com `META_GRAPH_URL=` (e outras `KEY=`) ia para o sandbox; `env()` via como setado → `graph_url` `''` em vez do default Meta.
- **por que é um problema:** baselines Pest vermelhas no colleague review; minutos de strip manual (DOP-1281 ~2 min + re-runs).
- **resolvido como:** `sed` em `workvm_sandbox_olie_write_env` remove `^[A-Z][A-Z0-9_]*=\s*$` só na cópia do sandbox. Bench DOP-1183: before fail (`''` vs `https://graph.facebook.com`, ~96s); after 1ª baseline verde sem intervenção.

## Host-card: olie-e2e não fica Up com o card morto

- **problema:** `olie-e2e` tinha `restart: unless-stopped`; após reboot/kill do Docker o app ficava Exited e o e2e voltava sozinho.
- **por que é um problema:** RAM e Playwright MCP apontando para card sem stack; “finalizei o card” sem `destroy` deixava e2e vivo.
- **resolvido como:** `restart: "no"` em `compose.e2e-host.yml`; `workvm_host_card_olie_stop_orphan_e2e` no ensure (para e2e Up com app down); recreate do e2e se o container antigo ainda tiver `unless-stopped`.

## Mutation/coverage: warm pool 2–4 (não 1 sandbox por arquivo)

- **problema:** o dreno criava um sandbox (ou job) por `*Test.php` / `app/` file; com N grande o wall não caía e o shard pesado sofria contenção.
- **por que é um problema:** create+rsync e CPU/IO compartilhados; no jarvis, 8 mutates frios juntos alongam o pior arquivo sem encurtar o lote.
- **resolvido como:** regra **warm pool** em `olie` (`mutation-testing` / `coverage-testing` / `sandbox/ORCHESTRATION.md` + README), espelho Televisão/Locav: `N = min(restantes, 4)`, **`2`** se RAM apertada; reusar slot (rsync dirty); não abrir um por arquivo só porque o change-set é grande. Bench DOP-1258 (8 arquivos, tip `cc57e847`): pools **2/4/6/8** ≈ **387–406s** wall; pool 8 piorou Endpoint (~349s vs ~178s).

## Mutation ledger `sha:`: skip só para retries neste meta-repo

- **problema:** dava para ler o skip por `sha:` como se o autor do card stampasse no handoff e a 1ª colleague review viesse quente.
- **por que é um problema:** `mutation-ledger.md` é privado deste meta-repo; outros devs da empresa não têm o arquivo — a 1ª review de card de colega continua fria.
- **resolvido como:** nota **Personal ledger only** em `olie|locav|televisao/prompts/mutation-testing.md`: skip = retries seus (2ª review / try again / outro chat) com tip igual. Bench DOP-1258 (3 arquivos stampados): skip ~70 ms vs cold remutate parede ~29 s (~400×; cold sem create de sandbox).

## Mutation: `--class` por teste, não o pool inteiro do change-set

- **problema:** `mutation-testing` mandava passar **todas** as FQCN `app/` do change-set em **cada** `*Test.php`; com `--covered-only` classes só tocadas de passagem ainda geravam mutate longo (ex. CloudConnector +171s num teste de templates).
- **por que é um problema:** a descoberta do colleague review (1ª onda) fica no teto do pior shard; pool largo × N testes paga wall-clock sem fechar survivors úteis.
- **resolvido como:** escopo **per-test** em `olie|locav|televisao/prompts/mutation-testing.md` (+ nota em `olie/sandbox/ORCHESTRATION.md`): pool do change-set → filtrar FQCN que o teste exercita (`use` + drivers HTTP/jobs). Bench DOP-1281 no host-card: `ChannelMessageTemplatesTest` full 21 classes ~657s vs scoped 8 ~416s (**~1.6×**); leve ~4.7×.

## Colleague review: gap/mutation/coverage → reviewer-fix, não Corrigir

- **problema:** o outcome do colleague review mandava mover para 'Corrigir' se gap, mutation ou coverage reportassem trabalho — mesmo com o core Pass — e ainda gravava esses resultados no conteúdo do projeto.
- **por que é um problema:** o revisor fecha esses três gates no próprio chat; bounce e nota no card só fazem sentido quando há fail de produto/aceitação (fora desses três).
- **resolvido como:** **Colleague review outcome** (Olie/Locav/Televisão): Corrigir só se o colleague core (ou outro fail fora de gap/mutation/coverage) falhar; gap/mutation/coverage sozinhos → QA/CR + reviewer-fix no chat (`add` / `to correct` / `correct mutations` / `correct coverages` / `try again`), **sem** escrever no projeto. Só cola gap/mutation/coverage no card quando o bounce for por fail fora desses gates. `colleague-review`, `workflow`, `test-gap-analysis`, `mutation-testing` alinhados.

## Correction: plano deve ler comentários dos PRs do card

- **problema:** o correction montava o plano só com o texto do card/retorno e podia omitir threads de review do GitHub (ou listá-los e não fechar o lote).
- **por que é um problema:** findings line-level ficam de fora do triage; o revisor vê pendência que o plano “não viu”.
- **resolvido como:** em `olie`/`locav`/`televisao` `prompts/correction.md` §Analyze — obrigatório carregar review threads de cada PR do formulário/conteúdo **antes** do plano; se houver comentários, entram no triage como qualquer finding; o plano lista PRs checados e threads.

## Correction: marcar thread do PR como Resolved

- **problema:** `correction.md` fechava o trabalho sem marcar “Resolve conversation” nos comentários de review do PR; o código já estava corrigido e o revisor ainda via threads abertas.
- **por que é um problema:** parecer de pendência falsa e retrabalho de “ainda não resolveu o comentário”.
- **resolvido como:** §Resolve GitHub PR review threads + critério de conclusão em `olie`/`locav`/`televisao` `prompts/correction.md` — só resolve o thread depois que **todos** os pontos daquele comentário estão feitos (MCP ou `gh` GraphQL `resolveReviewThread`); reporta threads resolvidos e os que ficaram abertos.

## Own-card: drain paralelo por padrão

- **problema:** no handoff próprio, coverage/mutation avançavam com `next coverage` / `next mutation` (um arquivo por paste); N arquivos = N pastes + wall-clock serial, enquanto o colleague dispatcher já drenava em paralelo.
- **por que é um problema:** bench DOP-1258 (3 arquivos, create+mutate+destroy): sequencial ~472s vs paralelo ~230s (~2×); ainda sem a espera humana entre pastes.
- **resolvido como:** default own-card = `correct coverages` / `correct mutations` ao abrir o prompt (Olie/Locav/Televisão); `next *` fica opt-in. `workflow-policy` + `olie/sandbox/ORCHESTRATION.md` alinhados.

## Mutation/coverage: ledger por SHA (file@blob)

- **problema:** o budget de re-run evitava repetir no mesmo chat, mas entre chats/colleague o dispatcher ainda reabria sandbox + mutate/coverage no mesmo tip já fechado no ledger (path-only ou “card pass”).
- **por que é um problema:** 2º pass em arquivos já `100%`/`equivalent` pagava create+mutate+destroy de novo (bench DOP-1258: 3 arquivos → ~227s wall paralelo).
- **resolvido como:** stamp `sha:<fp>` nas Notes via `bin/workvm-ledger-sha.sh` (blobs do teste + `--class` prod / do `app/` no coverage); skip cross-chat só com Result done **e** fingerprint igual; sem `sha:` → re-roda uma vez e carimba. Prompts mutation/coverage + workflow-policy (Olie/Locav/Televisão). Bench after: skip dos 3 arquivos em ≪1s (sem sandbox).

## Mutation/coverage: orçamento de re-run (equivalent cedo)

- **problema:** no colleague review o agente re-rodava `pest --mutate` / `--coverage` “para confirmar” ou sem assert novo; no jarvis isso repetia o mesmo score (ex. SafeUrlGuard 54.65% ×4) e queimava minutos por arquivo.
- **por que é um problema:** wall-clock do gate era dominado por re-medida inútil, não por fechar in-scope/+1pp.
- **resolvido como:** seção **Re-run budget** em `mutation-testing.md` e re-measure budget em `coverage-testing.md` (Olie, Locav, Televisão) + nota em `workflow-policy.md`: classificar killable vs `equivalent` após 1 reporte; re-rodar só após mudança real de teste (≤1 re-mutate por `--class`); proibido re-medir árvore inalterada. Bench local DOP-1258: ~200s (4×) → ~23s (1×) no mesmo score. Depois: tabela **Expensive re-run budget** em `workflow-policy` + bullets nos triggers `colleague-review`(+core), `pest-parallel`, `test-gap-analysis`, `implementation-validation`, `pre-qa`, `production-review`, `correction` nos três produtos.

## Host-card ensure: worktree api-main na branch do card

- **problema:** `open olie DOP-…` criava o worktree em detached HEAD/`develop`; a janela Cursor não mostrava os arquivos já commitados na `feature/DOP-…`.
- **por que é um problema:** reopen/colleague review dependia de checkout manual (ou do prompt de implementation) só para ver o diff do card.
- **resolvido como:** `workvm_host_card_prepare_api_isolation` recebe o código; resolve branch local/`origin` pelo nome (contém o código) e faz checkout só no worktree do card (`lib/host-card.sh`); hook Olie passa `$code`. Sem branch → HEAD/develop como antes.

## Olie sandbox: sem teto de 3

- **problema:** colleague mutation/coverage enfileiravam após 3 sandboxes (`WORKVM_SANDBOX_MAX` default 3), mesmo no jarvis com host-card.
- **por que é um problema:** N `*Test.php` viravam fila artificial; o usuário pediu paralelismo sem o limite de 3.
- **resolvido como:** default Olie `0` (= sem teto) em `olie/sandbox/project.sh` + `lib/sandbox/manager.sh` (só bloqueia se `max > 0`); docs/prompts alinhados; cap opcional `WORKVM_SANDBOX_MAX=N`.

## Host-card Opbed: ensure só abria Cursor

- **problema:** `workvm-host-card ensure --project opbed` clonava repos e abria a janela, sem compose — o board/API não subiam no jarvis.
- **por que é um problema:** “open opbed” ficava igual a abrir workspace vazio; Olie/Televisão já tinham hook de stack.
- **resolvido como:** `opbed/sandbox/compose.host.yml` + `host-card-ensure.sh` / `host-card-destroy.sh` (pgsql + backend + front, portas `port_base`, DNS Caddy, sem cloudflared).

## Host-card ensure: PermissionError em ~/.cursor/mcp.json no chat

- **problema:** `workvm-host-card ensure` no colleague review / prompts falhava com `PermissionError: … ~/.cursor/mcp.json` (e avisos falsos de DNS/`gh`/`docker.sock`); o agente pedia chmod/DNS/`gh auth` ao usuário ou parava o dispatcher como “tooling broken”.
- **por que é um problema:** o arquivo já era `fabricio` `600` e o host (jarvis) está ok com shell `all`; a falha era o sandbox do Shell no Cursor. Retry sem `all` (ou parar sem approval card) repetia o erro; o stack do card já estava ok no host.
- **resolvido como:** bullet **Shell permissions** + **Sandbox symptom cluster** em `olie|locav|televisao/prompts/workflow-policy.md` (primeiro `ensure` já com `all`; se Auto-review bloquear → approval card, não chmod); exceção no `colleague-review.md` Olie; allow em `.cursor/permissions.json`; mensagem em `lib/cursor.sh` (`workvm_apply_mcp`); nota em `host-cards-no-vm.md`.

## Host-card Pest: teto de 22 processes no jarvis

- **problema:** `workvm-host-card-pest` usava `nproc` (24 no jarvis); com `--processes` 23 ou 24 o Paratest matava workers com SIGSEGV (exit 139) e a suite abortava sem contagem.
- **por que é um problema:** o gate `pest-parallel` ficava vermelho por infra, não por regressão; retry manual com menos workers era ad hoc.
- **resolvido como:** default `min(nproc, 22)` em `bin/workvm-host-card-pest` (2026-11-16; 22 completou a suite). Override `WORKVM_HOST_CARD_PEST_PROCESSES`. Documentado em `olie/prompts/pest-parallel.md`, `host-cards-no-vm.md` §6, `layout.mdc`.

## Gap analysis: comando `add` para fechar testes faltantes

- **problema:** depois de **Tests to add**, o handoff misturava implementação de testes com `to correct` (validação / Needs code fixes); não havia frase curta só para gravar os testes recomendados pelo gap.
- **por que é um problema:** o autor pedia algo tipo “add” e o agente não tinha contrato; ou usava `to correct` e a intenção ficava ambígua.
- **resolvido como:** comando **`add`** em `olie/prompts/workflow-policy.md` (Chat commands) + `test-gap-analysis.md`: implementa só a lista título+descrição daquele pass, depois `try again` no gap. `to correct` fica para validation / Pest parallel.

## Host-cards sem WorkVM (jarvis)

- **problema:** cada card virava domain libvirt; N cards × N projetos no host de 32 GiB não cabiam (OS + Hyprland + Cursor + compose por guest). Pest `-p` em dois cards no mesmo clone/vendor corrompia a suite; MySQL default no host (24 threads) engasgava.
- **por que é um problema:** custo de VM por card e colisão de porta/DB/DNS; dual Pest inválido; suite travava ou falhava em massa.
- **resolvido como:** `bin/workvm-host-card` + `lib/host-card.sh` / proxy Caddy (`*.olie.localhost`); compose slim+front+MySQL tmpfs (`compose.mysql-host.yml`); worktree `api-main` + vendor rsync **por card**; triggers nos prompts Olie/Locav/Televisão. Contrato: `host-cards-no-vm.md`.

## Checklist manual Olie → prompts

- **problema:** o checklist antigo (planejamento de impactos, loop front `frame_id`/permissão/i18n, limpeza de comentários de debug, triage de correção) vivia só na cabeça; os prompts cobriam parte disso e deixavam gaps.
- **por que é um problema:** o agente planejava sem forçar meios/requests/telas; validação de tenant focava no backend; pre-QA só tirava `console`; correção absorvia achados fora de escopo sem freio.
- **resolvido como:** reforço pontual em `implementation` (§4.3 + §8), `implementation-validation` (`multitenancy`/`front-back`), `pre-qa` (comentários de debug + sem regressão visual), `correction` (triage in-scope/simple/out-of-scope + stop se >3 findings novos). Sync `config.prompts` no Opbed. Sem prompt novo de checklist. O mesmo espelho em Locav (`project_id` 4) e Televisão (`project_id` 6), trocando `frame_id`/`pt-br` por ownership/`autorizacao` do produto; sync Opbed nos dois.

## PRs extras sem campo de formulário → conteúdo do card

- **problema:** Televisão (e o mesmo padrão em Locav/Olie) tem mais repositórios com PR do que campos **Pull Request (front)/(back)**; meet/outros PRs ficavam só no relatório do chat.
- **por que é um problema:** o board não mostra o link; revisor e autor perdem o PR sem campo dedicado.
- **resolvido como:** `workflow-policy` + `pre-qa` (Olie/Locav/Televisão): form quando o label casa; senão append dos URLs no conteúdo do projeto via `edit-project-tool` (sem inventar campo). Sincronizado em `config.prompts` no Opbed.

## Own-card handoff: coverage antes do pre-QA

- **problema:** depois do mutation o handoff próprio recomendava `pre-qa.md`; `coverage-testing.md` existia mas era opcional e não bloqueava `next prompt`.
- **por que é um problema:** o autor pedia coverage no fluxo de correction e o agente saltava para PRs; a medição de linhas do diff ficava fora da cadeia.
- **resolvido como:** cadeia own-card = gap → mutation → **coverage** → pre-QA. Mutation recomenda `coverage-testing.md`; coverage ganha stack gate (como mutation) e só então recomenda `pre-qa.md`. Cross-refs: `correction`, `implementation-validation`, `workflow`, `workflow-policy`, `pre-qa`, `README`, ledgers.

## Own-card mutation: `correct mutations` (drain paralelo)

- **problema:** no handoff próprio, o stack de mutation só avançava com `next mutation` (um `*Test.php` por paste); N arquivos restantes viravam N pastes e wall-clock, enquanto o colleague dispatcher já drenava em paralelo com sandbox por arquivo.
- **por que é um problema:** o autor esperava fechar o ledger antes do pre-QA e a sessão virava fila manual; a infra (`workvm-sandbox`) já existia mas o contrato do chat não tinha frase para o drain.
- **resolvido como:** comando **`correct mutations`** em `olie/prompts/mutation-testing.md` + `workflow-policy` (Chat commands): um sandbox `--profile mutation` e um subagent por arquivo restante; o pai agrega `mutation-ledger.md` e respeita `WORKVM_SANDBOX_MAX`. `next mutation` continua o caminho de um arquivo. Cross-refs: README, workflow, implementation-validation, pre-qa, correction, `olie/sandbox/ORCHESTRATION.md`.

## Pre-QA: restrições do step antes de mover para QA/CR

- **problema:** o agente tentava `move-project-to-funnel-step` para QA/CR e tomava `incoming_restrictions` (ex.: rádio Postman do form do step ainda vazio), depois preenchia e movia de novo.
- **por que é um problema:** falha evitável no handoff; parece prompt-health / tooling quebrado quando é só gate de formulário do destino.
- **resolvido como:** `workflow-policy` (**Moving a card**) e `pre-qa.md` Phase 5 exigem responder as restrições / forms do step de destino **antes** da move; só então mover e verificar o estágio.

## E2E privado: não citar no card, repo ou Caderno

- **problema:** agentes citavam `olie-e2e` / Playwright do meta-repo (e o equivalente da Televisão) em conteúdo do projeto Olie, PR de empresa e Caderno; esses specs são só do dono da WorkVM.
- **por que é um problema:** o board e os remotes da empresa apontam para uma suite que outros desenvolvedores não têm; ruído e expectativa falsa de cobertura compartilhada.
- **resolvido como:** política **Private E2E suites** em `olie/prompts/workflow-policy.md` (+ `project` / `implementation` / `pre-qa` / `correction` / `colleague-review-core`); Televisão alinhada em `Running Playwright`; Locav documentado como exceção (Cypress nativo em `locav-front`). Uso local e commit no meta-repo continuam; citação pública não.

## Gap analysis no handoff próprio: lista só no chat

- **problema:** `test-gap-analysis` no fluxo de implementação (após `implementation.md` / validation) gravava lacunas no conteúdo do card Olie; o autor ainda ia fechar os testes antes do pre-QA/PR, e o card ficava com lista provisória.
- **por que é um problema:** ruído no board e no conteúdo do projeto; a lacuna já seria resolvida no mesmo handoff.
- **resolvido como:** em Olie, Televisão e Locav, handoff próprio lista título+descrição só no chat Cursor; colleague review continua gravando no conteúdo do card. Prompts: `test-gap-analysis.md`, `workflow.md`, `workflow-policy.md`, `README.md`.

## Caderno/forum: MCP notebook no lugar do helper HTTP

- **problema:** `workflow-policy` mandava ler fórum via `workvm-olie-management-read.sh` (`get-forum` / threads TipTap) e dizia que não havia tool MCP; o agente parava no proxy sandbox ou pedía OK de token. As tools MCP já existiam com o nome **notebook** (Caderno).
- **por que é um problema:** preferência MCP→HTTP quebrava; a listagem de “todos os fóruns/subfóruns” parecia ausente porque o nome mudou (`get-notebook-tool` = árvore `pages` + `children`).
- **resolvido como:** `workflow-policy` (Televisão / Locav / Olie), cross-refs dos prompts, `meta-repo` / `layout` e cabeçalho do helper: Caderno via `get-notebook-tool` + `read-notebook-page-tool`; helper HTTP só sob MCP auth.

## Auto-review: `permissions.json` no fluxo pull → vm-setup → project-setup

- **problema:** o Auto-review lia `~/.cursor/permissions.json`, mas o fonte versionado em `~/git/.cursor/permissions.json` não era copiado no `pull-meta` / `vm-setup` / `project-setup` (só o MCP ia para user-level). VM nova ou após pull ficava com Auto-review velho ou ausente. No sandbox do agente Cursor, `~/git/.cursor` ainda pode ficar bind-montado RO e o worktree stale.
- **por que é um problema:** rules/prompts novos do meta-repo entravam no workspace, mas leituras GitHub/MCP/fórum/checklist continuavam pedindo OK; o fluxo documentado de “baixar e rodar setup” não bastava; `git status` sujava com diff falso.
- **resolvido como:** `workvm_apply_cursor_permissions` em `lib/cursor.sh` lê o blob `HEAD:.cursor/permissions.json` (não o disco RO) e escreve `~/.cursor/permissions.json`; chamado em `bin/pull-meta.sh`, `vm-setup.sh`, `project-setup.sh` e `lib/project-start.sh`. Fonte canônico permanece no meta-repo.


## Olie sandbox slim (isolamento mutation/Pest)

- **problema:** o dispatcher do colleague-review Olie rodava core + gap + mutation em paralelo na Card VM; Pest/mutation compartilhavam MySQL `testing` e chegaram a deixar `api_main` sem schema (`frames` missing) — review DOP-1165 Blocked.
- **por que é um problema:** a orquestração já dizia exclusive → sandbox, mas `olie/sandbox/` só tinha o contrato; sem compose slim o agente caía no `docker exec olie-api-main`.
- **resolvido como:** `olie/sandbox/project.sh` + `compose.slim.yml` + `Dockerfile.app` (PCOV) + `mysql-init`; prompts (`colleague-review`, `mutation-testing`, `test-gap-analysis`, `workflow-policy`) **obrigam** `workvm-sandbox --project olie` para Pest/mutation em paralelo; gap no dispatcher fica só leitura. Mesma CLI da Televisão. `vendor` via bind-mount `SB_API_VENDOR` (symlink absoluto no host não resolve no container).

## Funnel catalog: não cair em `get-available-steps` com MCP ok

- **problema:** o agente já tinha `index-project-funnels-tool` (ou um `[]` de `search` estreito) e ainda abria `curl`/`get-available-steps` “por precaução”, gerando prompt de token e violando a preferência MCP.
- **por que é um problema:** leitura coberta pelo MCP vira HTTP autenticado; `[]` no filtro é tratado como MCP morto.
- **resolvido como:** `workflow-policy` (Televisão / Locav / Olie) e `televisao/prompts/colleague-review.md` reforçam hard ban: empty filter ≠ down; retry unfiltered; HTTP só com `needsAuth`/401 no próprio index.

## Colleague review: um paste dispara core + gap + mutation em paralelo

- **problema:** `colleague-review.md` era o miolo da review e, com backend, ainda pedia pastes seguintes (`test-gap-analysis` → `mutation-testing` → N× `next mutation`). O wall-clock e a espera humana entre pastes dominavam o QA/CR (Televisão e Olie).
- **por que é um problema:** o revisor colava três (ou mais) prompts; o funil ficava em QA/CR entre pastes; a economia prevista em `ORCHESTRATION.md` não existia no texto que o agente executa.
- **resolvido como:** nos dois produtos, `colleague-review.md` virou **dispatcher** (bootstrap → Task paralelo → scoreboard → **Colleague review outcome**). O miolo foi para `colleague-review-core.md`. Gap e mutation ganharam **dispatcher mode** (sem `next prompt`; mutation drena todos os `*Test.php` restantes). `workflow-policy` / `workflow` / README / `ORCHESTRATION.md` alinhados (`televisao/sandbox/`, `olie/sandbox/`). Shard Docker Olie: ver entrada **Olie sandbox slim** acima.

## Sandbox Manager (piloto Televisão + contrato Olie)

- **problema:** no mesmo Card, testes / mutation / e2e compartilhavam um compose, DB, Redis e worktree; operação destrutiva em um passo afetava os outros. O colleague stack ainda exigia pastes sequenciais, o que alongava o wall-clock.
- **por que é um problema:** não dava para rodar mutation e e2e em paralelo com isolamento real sem clonar outra WorkVM (cara em RAM no host de 32 GiB); mutation serializada por arquivo desperdiçava a guest ociosa.
- **resolvido como:** `bin/workvm-sandbox` + `lib/sandbox/` (backend container; VM stub). Piloto Televisão em `televisao/sandbox/`; Olie em `olie/sandbox/` (compose slim + `project.sh` + PCOV). Contrato: `*/sandbox/ORCHESTRATION.md`. Selftest: `bin/workvm-sandbox-selftest.sh`. Dispatcher colleague já paralelo; exclusive Pest/mutation Olie **deve** usar sandbox (não `olie-api-main` na Card VM).

## Pre-QA: commitlint / CaptainHook antes do PR (OS-556)

- **problema:** o card OS-556 voltou de Validação para Corrigir porque o CI do `olie-fronts` falhou em **Lint commit messages** (`subject-full-stop`: subject com `.` no fim). O lint de produto estava verde; a §4.2 do `pre-qa.md` só pedia “seguir a convenção” sem rodar o validador.
- **por que é um problema:** o card já tinha sido aprovado e avançado; o retorno automático por CI de mensagem gasta sprint e mascara entrega pronta.
- **resolvido como:** `olie/prompts/pre-qa.md` §4.2 exige `yarn commitlint` (front, espelhando `.github/workflows/ci.yml` + husky) e CaptainHook `hook:commit-msg` (api-main, espelhando `conventional-commits.yml` + `captainhook.json` com `descriptionEndMark: ""`) no range do PR **antes** da Phase 4, e confirma o check verde no GitHub depois do push.

## Modelo genérica `archlinux` → `base-dev`

- **problema:** a domain genérica (Arch + Hyprland + Docker) se chamava `archlinux`, nome de distro, não de papel.
- **por que é um problema:** scripts/docs e o hábito mental misturam “é Arch” com “é a modelo de onde nascem olie/televisao”.
- **resolvido como:** `virsh domrename archlinux base-dev` (`qemu:///system`). Disco pode continuar `archlinux.qcow2` até `sudo -E bin/workvm-rename-base-dev-disk.sh`. Projetos/cards já clonados não mudam de nome.

## UFW no host: forward libvirt preso em NIC antiga (`enp7s0`)

- **problema:** na VM `televisao`, `vm-setup.sh` / `pacman -Sy` dava timeout em todos os mirrors BR (`core.db` / `extra.db`). Ping para a internet na guest funcionava; TCP 443 não.
- **por que é um problema:** o sintoma parece mirror morto ou rede da guest. `televisao` é clone da modelo `base-dev` (na época `archlinux`), então a primeira hipótese era disco/imagem da modelo. Não era: o bloqueio estava no **host**. Qualquer WorkVM na `default` (NAT/`virbr0`) quebrava igual — `olie`, cards, etc.
- **resolvido como:** no host, UFW tinha `DEFAULT_FORWARD_POLICY=DROP` e a rota `ufw route allow in on virbr0 out on enp7s0`. A NIC viva passou a ser `enp6s0`; `enp7s0` sumiu. ICMP still passava (`ufw-before-forward` libera echo-request); TCP ia para a policy DROP. Ajuste: `ufw route delete … enp7s0` + `ufw route allow in on virbr0 out on enp6s0` (v4 e v6). Detalhe operacional em `host-setup.md`.

## Prompt `{{ code }}` não vai no commit do meta-repo

- **problema:** o agente (ou o paste manual no editor) substituía `{{ code }}` pelo código do card (ex. `DOP-1262`) dentro de `*/prompts/*.md` e podia subir isso no `git push` do meta-repo; no host-card a sujeira aparece em todas as janelas (meta-repo compartilhado).
- **por que é um problema:** o arquivo versionado deixa de ser template paste-ready; o próximo card herda um código errado.
- **resolvido como:** rule `prompt-templates-hands-off.mdc` + chat commands (`colleague review CODE` / `run prompt NAME CODE`) — o agente lê o template, substitui só na memória e executa; `bin/workvm-paste-prompt` opcional (clipboard); dirty → `git checkout --` antes do commit. Worktree de `~/git` por card **não** é a solução (peso e risco de commit no lugar errado).

## Colleague QA/CR: Validação/Revisado só depois de gap + mutation (Olie / Locav / Televisão)

- **problema:** na Olie (e Locav) o colleague paste aprovava PRs e avançava o funil, só *recomendando* `test-gap-analysis` + `mutation-testing` depois. A Televisão já tinha o gate; Olie/Locav divergiam.
- **por que é um problema:** o card saía de QA/CR sem os gates de teste; findings de gap/mutation chegavam tarde e o loop de correção quebrava.
- **resolvido como:** nos três produtos, com backend (Locav: também front no gap), ficar em QA/CR; aprovar/mover ('Validação' Olie; 'Revisado' Locav/TV) ou 'Corrigir' só depois do stack (ou skip explícito). `mutation-testing.md` no fim do stack colleague aplica o outcome combinado, não `pre-qa.md`.

## Clone dos CLONE_REPOS via gh (sem chave SSH)

- **problema:** `project-setup` clonava com `git clone` nas URLs `git@github.com:…` do `project.conf`. VM nova precisava de chave SSH só para baixar os repos.
- **por que é um problema:** o pre-QA já exige `gh auth login`; configurar SSH era atrito extra na WorkVM.
- **resolvido como:** `workvm_clone_repo` usa `gh repo clone` (HTTPS + `gh auth setup-git`) quando `gh auth status` ok; senão cai no `git clone` antigo. Clones já existentes com origin SSH passam para HTTPS no setup/login. `CLONE_REPOS` continua com URL SSH (slug é derivado).

## Super+E não abre o gerenciador de arquivos

- **problema:** Super+E chamava `dolphin`, mas o `vm-setup` não instalava o pacote. O bind falhava em silêncio.
- **por que é um problema:** a WorkVM fica sem explorador de arquivos pelo atalho do Hyprland.
- **resolvido como:** `setup_apps` instala `dolphin` (já era o `fileManager` no `hyprland.lua`).

## Super+R: hyprlauncher some de novo no virtio (sem virgl)

- **problema:** Super+R chamava `hyprlauncher-virtio.sh`; o processo abria e segfaultava. Sem UI.
- **por que é um problema:** a WorkVM fica sem menu de apps depois do `vm-setup`.
- **resolvido como:** a GPU do guest está `virtio_gpu` com `-virgl`. O compositor anunciava dmabuf FP16 (`AB4H`) e o hyprtoolkit escolhia esse formato; `CREATE_DUMB` no card falha com EINVAL. Mantém o preload render→card e no `hyprland.lua` liga `render.use_fp16 = 0` + `quirks.skip_non_kms_dmabuf_formats = true` para o menu ficar em XR24/AR24.

## Prompt `test-gap-analysis` antes da mutation (Olie / Locav / Televisão)

- **problema:** mutation endurecia testes existentes, mas gaps de requisito do card (casos de uso sem teste) só apareciam por acaso; Locav ainda tinha front sem passo de análise.
- **por que é um problema:** regressões do card passavam no mutate se ninguém escreveu o cenário; o autor não recebia lista clara do que faltava cobrir.
- **resolvido como:** `test-gap-analysis.md` nos três produtos, **antes** de `mutation-testing.md`. Televisão/Olie: só backend. Locav: backend + frontend (Cypress). Encadeado em workflow, colleague-review, implementation-validation e READMEs; gaps vão para o conteúdo do card e contam no outcome de QA/CR.

## Auto-review: leitura Olie (token + curl) sem card de permissão

- **problema:** o classificador Auto-review bloqueava `source ~/.config/environment.d` + `curl` Bearer mesmo em leituras (`get-forum`, threads, project GET); o agente pedia OK a cada card. Prompts Locav/Olie ainda mandavam curl inline para fórum e search.
- **por que é um problema:** atrito no colleague review / fórum; ordem de ferramenta divergia entre produtos.
- **resolvido como:** `.cursor/permissions.json` + helper só de fórum; **Tool preference** (MCP → `gh` → curl) em `televisao`/`locav`/`olie` `workflow-policy.md` e nota em `meta-repo.mdc`. Locav fórum passou ao helper. pre-QA cria PR com `gh` primeiro (exceção documentada).

## Catálogo de funil: MCP `index-project-funnels-tool`, não HTTP `get-available-steps`

- **problema:** para resolver 'Revisado' / etapas ao vivo, o agente caía em `curl` + `get-available-steps` e o Auto-review pedia permissão numa leitura.
- **por que é um problema:** atrito no colleague review / mutation outcome; o MCP já expõe steps e `funnel_status`.
- **resolvido como:** `workflow-policy` (Televisão, Locav, Olie) e `colleague-review` (TV/Locav) mandam `index-project-funnels-tool` primeiro; HTTP só se MCP estiver `needsAuth`/401.

## Televisão: workdir do backend é `/srv`, não `/var/www/html`

- **problema:** prompts e o MCP Boost da Televisão usavam `docker exec -w /var/www/html televisao-backend`; nesse container `/var/www/html` está vazio e o app monta em `/srv`. No merge MCP, o restore do stub ainda trazia o `mcp.json` do git da empresa (sem `-w`/env) e apagava o env do overlay.
- **por que é um problema:** mutation-testing (e qualquer passo PHP do prompt) falhava ao achar `vendor/bin/pest`/composer; o Boost no Cursor também rodava no workdir errado.
- **resolvido como:** prompts `televisao/prompts/{project,mutation-testing,implementation,correction,pre-qa}.md` e overlay `televisao-api/cursor/mcp.json` usam `/srv`; `workvm_apply_mcp` / `wrap_docker_mcp` faz `setdefault` de `WORKVM_DOCKER_MCP_WORKDIR=/srv` quando o container é `televisao-backend`.

## Colleague review: e2e do revisor só na Televisão (e Olie)

- **problema:** `televisao` `colleague-review.md` reprovava o card se a branch do autor não tinha Playwright; o revisor não criava os specs. Locav chegou a ser alinhado por engano ao mesmo modelo.
- **por que é um problema:** e2e da Televisão vive no meta-repo (não vai no clone da empresa); o autor não entrega isso. Locav Cypress está embutido em `locav-front` — aí quem escreve e2e é o autor na própria branch.
- **resolvido como:** Televisão (como Olie): revisor cria/estende `televisao-*-e2e` em `main` do `~/git`; falta de e2e do autor não é fail. Locav: autor cria Cypress em `cypress/e2e`; na review só se confere — missing coverage é fail; o revisor não adiciona specs.

## Colleague QA/CR: Corrigir só depois de review + mutation

- **problema:** `colleague-review.md` mandava mover o card para 'Corrigir' no fail antes de rodar `mutation-testing.md` quando o backend mudava.
- **por que é um problema:** o autor perdia a janela de mutation na branch ainda em QA/CR; o funil já pedia correção sem o segundo gate.
- **resolvido como:** outcome em `workflow-policy.md` / `colleague-review.md` / `workflow.md` / `mutation-testing.md`: com backend, ficar em QA/CR até os dois gates; mover para 'Corrigir' só se pelo menos um reprovar; pass completo só então vira 'Revisado'.

## Revisão de card dos colegas: mutation, comentários no card e aprovação/merge

- **problema:** a revisão de card do time só tinha dois caminhos (voltar para recuar ou avançar), mas o resultado não cobria a sequência completa: não havia instrução de recomendar `mutation-testing` depois que o backend é tocado, nem destino para registrar os comentários do que deve ser arrumado (ficavam no PR), nem o que fazer com aprovação/merge e status do funil.
- **por que é um problema:** o handoff para o tech lead e o merge final dependiam de regras informais; o autor recebia correções dispersas e o funil não refletia o resultado da revisão.
- **resolvido como:** `olie/prompts/colleague-review.md`, `locav/prompts/colleague-review.md` e `televisao/prompts/colleague-review.md` ganham a seção **Outcome** (fechamento em dois caminhos), a recomendação de `mutation-testing.md` quando o backend mudou, gravação dos comentários de correção no conteúdo do card, menção ao responsável ('atribuído a') no report e, no aprovação, marcação do PR aprovado (`pull_request_review_write`, event `APPROVE`), merge de todos quando todos passaram e mudança do status do funil para 'Revisado' (Olie move o card para 'Validação'; senão para 'corrigir'). `workflow.md` e `workflow-policy.md` dos três projetos documentam o fluxo completo do colleague review.

## OpenCode na guest sem MCP GitHub

- **problema:** `workvm-opencode.sh` só copiava `~/.cursor/mcp.json`; o GitHub no Cursor é plugin e não aparecia no OpenCode. Com `{env:GITHUB_PERSONAL_ACCESS_TOKEN}`, o OpenCode substituía var ausente por `""` e o remote respondia `400 Authorization header is badly formatted`
- **por que é um problema:** PRs/issues no agente local sumiam; o 400 parecia falha do MCP; o próximo run do script apagava config manual
- **resolvido como:** o script grava o PAT em `~/.config/opencode/github-pat` (`gh auth token` ou o env) e injeta `mcp.servers.github` com `Authorization: Bearer {file:github-pat}` e `oauth: false`

## project-setup usava meta-repo velho (MCP Boost atrás do remoto)

- **problema:** `./project-setup.sh` aplicava overlay/MCP do `~/git` local sem `git pull`; a VM Televisão rodava setup e ainda via `workvm-docker-mcp: waiting…` no stderr (script antigo)
- **por que é um problema:** o usuário achava que setup = última versão; o pull só rodava no próximo login (`workvm-git-pull.service`)
- **resolvido como:** `project-setup.sh` começa com `workvm_pull_repo` `--ff-only` na `main` do meta-repo; depois re-source de `lib/common.sh` e segue overlay/MCP

## Pull do meta-repo falhava por stub MCP com skip-worktree

- **problema:** `workvm_apply_mcp` deixa `.cursor/mcp.json` stub (`mcpServers: {}`) + `skip-worktree`; `git status` limpo, mas `git pull --ff-only` abortava se o remoto mudasse esses arquivos. `git checkout` ainda falhava com `Device or resource busy` com o Cursor com o arquivo aberto
- **por que é um problema:** login (`pull-meta.sh`) e pull manual do meta-repo ficavam atrás do `origin/main` até intervenção
- **resolvido como:** `workvm_mcp_prepare_repo_pull` restaura os stubs versionados antes do merge (escrita no mesmo inode, sem unlink); `workvm_pull_repo` chama isso; o `project-start` reaplica os stubs depois

## MCP Boost/Playwright falhava no login (compose ainda subindo)

- **problema:** no login o Cursor conectava `laravel-boost` / Playwright via `docker exec` antes do `olie-api-main` (e dos e2e) estarem `running`; o MCP ficava `failed` e não reconectava sozinho
- **por que é um problema:** Boost e Playwright sumiam da sessão até reload manual, em todo boot em que o Cursor abria cedo (autostart/restauração)
- **resolvido como:** `bin/workvm-docker-mcp.sh` espera o container (até 180s) e só então faz `docker exec -i`; `workvm_apply_mcp` reescreve qualquer server `docker exec` para esse wrapper; overlays olie (Boost + Playwright) e mcp.json dos e2e da televisão apontam para o script. O wait é silencioso no stderr — um `echo` de “waiting” fazia o Cursor marcar `[error]` e cancelar (`Client closed`) no meio da espera. Playwright ainda quebrava depois: `@latest` exige chrome-for-testing e sandbox; `bin/workvm-playwright-mcp.sh` usa o Chromium de `/ms-playwright` com `--headless --no-sandbox`. Televisão: overlay `televisao-api/cursor/mcp.json` + `WORKVM_DOCKER_MCP_WORKDIR=/var/www/html` no Boost (`televisao-backend`)

## Mutation testing liberava pre-QA com stack incompleto

- **problema:** depois de um arquivo no ledger, `next prompt` (ou o fechamento do paste) podia recomendar `pre-qa.md` enquanto ainda faltavam `*Test.php` do diff no `mutation-ledger.md`
- **por que é um problema:** o gate pessoal de mutação era pulado; o handoff seguia sem fechar o stack
- **resolvido como:** `mutation-testing.md` bloqueia `next prompt` → pre-QA até o ledger cobrir o change set; comando `next mutation` documentado em `workflow-policy.md` / README / pre-qa / validation para o próximo arquivo

## PHPStan sujava o Source Control do api-main

- **problema:** `vendor/bin/phpstan analyse` grava em `olie/api-main/storage/phpstan/` e o `.gitignore` da empresa não cobre esse path
- **por que é um problema:** a pasta aparece como untracked no Cursor/git status e polui o stage do card
- **resolvido como:** `CLONE_GIT_EXCLUDES` no `olie/project.conf` + `workvm_apply_clone_git_excludes` em `project-setup` e `project-start` grava `/storage/phpstan/` em `.git/info/exclude` do clone (local; sem mudar o remoto)

## Correction não apontava para implementation-validation

- **problema:** `olie/prompts/correction.md` e `locav/prompts/correction.md` terminavam sem next paste; só o `workflow.md` dizia o handoff
- **por que é um problema:** depois da correção o agente parava sem recomendar `implementation-validation.md`; o usuário tinha que lembrar ou colar à mão
- **resolvido como:** ambos os `correction.md` passam a indicar `implementation-validation.md` no completion (como o mapa do workflow); pre-QA/board validation só depois

## Agente mexia no repositório docs da Olie

- **problema:** correção/planos tratavam `olie-ai/docs` (`~/git/olie/docs`) como repo do card (rebase, conflito OpenAPI, PR)
- **por que é um problema:** docs.olie.ai não é entrega de card; rebase/PR ali gera conflito e atrito fora do produto
- **resolvido como:** rule `olie-docs-hands-off.mdc` (alwaysApply), seção em `olie/prompts/workflow-policy.md`, exclusão explícita em `correction.md` §4–5, linha em `layout.mdc`; agente aborta rebase acidental nesse clone

## Correção não obrigava revisar mídia do card

- **problema:** `correction.md` só dizia para ler análises já gravadas e não reanalisar; o agente podia montar o plano só com texto do retorno
- **por que é um problema:** screenshot e screencast do revisor ficavam fora do diagnóstico; faltava evidência visual no plano
- **resolvido como:** olie/locav/televisao `correction.md` ganham § Card media review — listar mídia via MCP, analisar a que ainda não tem `.md` (skills + fallback de vídeo), citar o media id no plano; nunca postar no conteúdo do projeto. O mesmo bloco entra em `implementation.md`, `colleague-review.md` e `production-review.md` (antes do plano, do veredito QA/CR e dos checks de produção)

## Conversão de vídeo parava quando o vid2agent estava fora

- **problema:** as skills `*-project-video-conversion` mandavam parar (ou só reportar blocker) quando `10.0.2.2:18080` não respondia
- **por que é um problema:** screencast do card ficava sem markdown reutilizável e a correção/implementação seguia sem a evidência do vídeo
- **resolvido como:** API continua preferida; se inacessível, o agente analisa localmente (ffprobe/ffmpeg + frames), grava o mesmo `cards/{CARD}/{MEDIA}.md` no schema fixo do vid2agent, com proveniência `agent-local`, sem instalar o stack na guest nem postar no conteúdo do projeto

## Pre-QA não subia o meta-repo em `main`

- **problema:** e2e, `cards/`, ledger e prompts mudavam em `~/git` no pre-QA e ficavam só locais; o remoto `main` não recebia
- **por que é um problema:** outra VM ou login com pull do meta-repo não via o trabalho do card; ledger e specs sumiam do remoto
- **resolvido como:** `pre-qa.md` (olie, televisao, locav) ganha §4.3 — commit e `git push` direto em `main` do meta-repo (sem PR), só com paths do card; stubs/secrets fora

## Comandos curtos no chat de develop (next prompt / try again / to correct)

- **problema:** depois de um prompt, o usuário tinha que colar o próximo arquivo inteiro, ou explicar de novo para retomar ou corrigir falhas da validation
- **por que é um problema:** atrito e resposta inconsistente entre sessões
- **resolvido como:** `workflow-policy.md` define `next prompt`, `try again` e `to correct`; `implementation.md` e `implementation-validation.md` reconhecem os três (`next` de checklist continua separado). O mesmo fluxo (mutation após validation se backend + comandos) foi aplicado em `televisao/prompts/` e `locav/prompts/` (`televisao-api` / `LocavApi`)

## Validation ia direto para pre-QA sem mutation no backend

- **problema:** depois de `implementation-validation.md`, o fluxo sempre apontava para `pre-qa.md`, mesmo quando o card mudava `api-main`
- **por que é um problema:** o mutation testing pessoal ficava fora da ordem do card e o backend ia para QA/CR sem essa passada
- **resolvido como:** validation recomenda `mutation-testing.md` só se o diff local tocou `api-main`, e depois `pre-qa.md`; sem backend, segue direto para pre-QA. `workflow.md`, `README.md`, `pre-qa.md` e `mutation-testing.md` alinhados

## Correção com conflito parava sem force-push da branch

- **problema:** `olie/prompts/correction.md` mandava iniciar o rebase, deixar o conflito com o usuário e parar. Depois da resolução, o agente não tinha ordem de atualizar o remoto
- **por que é um problema:** o PR ficava no tip antigo; o `git push` normal falha após rebase e o revisor continua vendo conflito
- **resolvido como:** o prompt manda, após o usuário resolver, confirmar o rebase limpo e fazer `git push --force-with-lease` na branch do card/PR antes de seguir o resto da correção

## Meta-repo só fazia fetch no login

- **problema:** `workvm-git-pull.service` rodava `git fetch` em `~/git`; o working tree ficava velho até um pull manual
- **por que é um problema:** overlays, prompts e scripts do meta-repo não entravam na VM no login
- **resolvido como:** `bin/pull-meta.sh` chama `workvm_pull_repo` (`fetch` + `merge --ff-only`). Divergência ou rede só avisam; a sessão sobe igual

## Revisão de produção resolvia o reCAPTCHA sozinha

- **problema:** no login de `gui1.olie.ai` o desafio de imagens aparecia e o agente clicava nos quadros até passar
- **por que é um problema:** a revisão atrasava muito antes de testar o card
- **resolvido como:** `olie/prompts/production-review.md` manda parar, destrancar o browser e pedir ao usuário para resolver o desafio. O teste segue depois que o login entra no app

## A VM da Olie não clona o repositório docs

- **problema:** `project.conf` não listava `olie-ai/docs`. O `project-setup.sh` não criava `olie/docs`
- **por que é um problema:** card que altera o guia (ex. DOP-1233, PR 9) não tem o clone nesta VM
- **resolvido como:** `CLONE_REPOS` ganha `git@github.com:olie-ai/docs.git` em `olie/docs`, branch `main`. O workspace abre essa pasta junto com os outros clones

## `vm-setup` pede um pacote que o mirror já apagou

- **problema:** `pacman -S docker-buildx` baixava `docker-buildx-0.38.0-1` e os mirrors respondiam 404. O arquivo no mirror era `0.38.1-1`
- **por que é um problema:** o sync local (`/var/lib/pacman/sync`, aqui de 17 de outubro) ainda citava o nome antigo. O script não atualizava o banco, a transação abortava e o Docker ficava sem buildx
- **resolvido como:** `setup_base` roda `pacman -Sy` antes do primeiro `-S`. O resto do script instala o nome que o mirror publica agora

## Relato e revisão de produção sem o preview hospedado

- **problema:** card com relato, e a revisão de produção, não tinham URL nem conta do preview em `dashboard.enterscience.com.br`. O agente ficava no localhost ou parava sem credencial
- **por que é um problema:** o problema relatado está nesse preview; o localhost não reproduz
- **resolvido como:** `implementation.md` manda reproduzir o relato nesse dashboard e no Meet, com as duas contas de teste. `production-review.md` testa no mesmo host. A senha fica no prompt e fora do relatório

## `.cursor` do boilerplate-next some do stage no próximo login

- **problema:** o `project-start` reescreve `.mdc` com `alwaysApply: true` e marca `skip-worktree`
- **por que é um problema:** o `.cursor` deste boilerplate é para subir no git do clone. O próximo arquivo, ou a próxima edição dessas rules, não aparece no stage
- **resolvido como:** `CURSOR_CLONE_PATCH=0` em `boilerplate-next/project.conf`. O patch dos outros projetos continua. `workvm-local-agents.mdc` segue no exclude local

## Prompt da Televisão parava em `needsAuth` com o MCP autenticado

- **problema:** o card `tv-35` parava antes de carregar. O desktop mostrava `olie-flow-ai` autenticado; o agente lia `needsAuth` e não usava a HTTP de management
- **por que é um problema:** Olie e Locav já tratam esse status como **MCP auth** e seguem. O prompt da Televisão ainda mandava parar e tratar como premissa quebrada
- **resolvido como:** a mesma exceção entrou nos prompts da Televisão e em `workflow-policy.md`. `needsAuth` com o desktop autenticado não para o card: o agente usa o proxy local ou a HTTP de management

## Prompt via `needsAuth` com o MCP já autenticado no desktop

- **problema:** o Cursor desktop e o request do MCP diziam que `olie-flow-ai` estava autenticado; o agente do prompt parava em `needsAuth` e pedia `mcp_auth`
- **por que é um problema:** `api.olie.ai` publica descoberta OAuth, o Cursor ignora o Bearer do `mcp.json`, e o login interativo não existe nesse agente. O card (ex. `tv-35`) não carrega
- **resolvido como:** o merge aponta `olie-flow-ai` para `127.0.0.1:47331`. O proxy responde 404 na descoberta e encaminha `/mcp/management` com `OLIE_FLOW_AI_MCP_TOKEN`. O workflow manda seguir por aí, ou pela HTTP de management, sem pedir login de novo

## `docker compose up` do Next não instala

- **problema:** o `project-start` sobe o compose, o build avisa que o plugin buildx não existe, cai no builder clássico e para no `RUN --mount` do `Dockerfile.dev`
- **por que é um problema:** o `npm ci` não roda. O login segue com "docker compose failed" e a porta 3000 não sobe
- **resolvido como:** `vm-setup.sh` instala `docker-buildx` junto com `docker` e `docker-compose`. O Compose volta a usar BuildKit, que é o que o `RUN --mount` do guia Docker exige

## Projeto boilerplate-next em `boilerplate-next/`

- **problema:** o clone `fabriciogferreira/boilerplate-next` existia em `boilerplate-next/boilerplate-next/`, mas o meta-repo não tinha `project.conf`
- **por que é um problema:** o `project-setup.sh` não lista projeto por nome no script; descobre pasta com `project.conf`. Sem isso o menu não oferece o Next, o login não faz fetch nem abre o workspace
- **resolvido como:** definição em `boilerplate-next/` (`project.conf`, workspace), clone fora do git, branch `main`, `COMPOSE_FILE=compose.yaml`. Sem `post-clone.sh`: não há `.env` nem bootstrap. Produção do compose ficou no profile `prod` para o `docker compose up -d` do login subir só `nextjs-dev` (os dois publicam a porta 3000). Escolhas do container: `DECISIONS.md` no clone

## Prompt do card era colado à mão no Opbed

- **problema:** mudar `olie/prompts`, `locav/prompts` ou `televisao/prompts` não mudava o site. O texto tinha de ser copiado e salvo em produção
- **por que é um problema:** o arquivo e o Opbed divergem, e o paste do card usa a cópia velha
- **resolvido como:** o `PUT /api/user/1` regrava só `config.prompts`, com o `config` inteiro em volta. Olie fica na empresa 1. Locav e Televisão ficam nos projetos 4 e 6, porque a API aceita um dono só. A rule `opbed-prompts.mdc` manda repetir isso no próximo create, update ou delete. O token fica em `~/.config/environment.d/opbed.conf`

## Chat da Olie, Locav e Televisão abria a execução do card

- **problema:** os prompts mandavam o agente fazer `POST …/project-executions` ao começar implementação, correção ou revisão
- **por que é um problema:** a página `/job` do Opbed já dispara essa execução. O chat abria outra
- **resolvido como:** Olie, Locav e Televisão não chamam mais esse request. A política diz para seguir o card sem esperar a execução. Quem envia é o `/job`

## Análise de mídia da Televisão iria para o conteúdo do card

- **problema:** imagem e vídeo do card da Televisão não tinham skill. Sem ela, a análise entra no conteúdo do projeto
- **por que é um problema:** o texto da mídia polui o card, e a correção analisa de novo
- **resolvido como:** `televisao-project-image-analysis` e `televisao-project-video-conversion` no overlay dos quatro clones. O Markdown vai para `~/git/televisao/cards/{CARD_CODE}/{MEDIA_ID}.md` e é commitado neste meta-repo, como na Olie. Não usa `save-media-tool`

## Televisão sem prompts de card

- **problema:** o trabalho no board da Televisão não tinha texto para colar no agente. Os da Locav cobrem o mesmo funil, com outros nomes de etapa e outro stack
- **por que é um problema:** cada card reexplica ordem, PR e revisão, e o agente segue Cypress e portas da Locav
- **resolvido como:** `televisao/prompts/` copia o conjunto da Locav com as etapas deste board ('Não Iniciado', 'Revisão de produção', e as demais). Playwright fica nos e2e do meta-repo. Os quatro clones e o `televisao-backend` substituem LocavApi e o front. O id da etapa continua ao vivo, sem número fixo

## Televisão em 1 vCPU

- **problema:** a domain `televisao` estava em 1 vCPU. No primeiro minuto da subida o load foi ~3,7
- **por que é um problema:** compose, Cursor e browser ficam na fila nesse núcleo
- **resolvido como:** `<vcpu>4</vcpu>` em `televisao/config-vm.xml`. O 9 continua só na Olie, a guest mais pesada. Aplicar com a VM parada: `bin/apply-config-vm.sh televisao`

## Televisão fica em 8 GiB

- **problema:** a domain `televisao` em 8 GiB, com compose + Cursor IDE + uma aba, mostrava ~2,6 GiB available e ~54 MiB de swap na subida. Parecia pouco
- **por que é um problema:** aumentar sem medida tira RAM do host de 32 GiB
- **resolvido como:** `televisao/config-vm.xml` permanece em 8 GiB. O available cobre a carga medida; o swap da subida não pede mais memória

## Login da VM abria Cursor e Brave

- **problema:** ao subir a VM o `project-start` abria o Cursor e o Brave
- **por que é um problema:** o trabalho passou a ser pelo site; a janela e o browser na VM só ocupam a sessão
- **resolvido como:** o login chama o `project-start` sem abrir os dois. A instalação do projeto passa `WORKVM_OPEN_APPS=1` e abre, para conferir o que subiu

## A fila do Job não disparava a execução do board

- **problema:** marcar os cards gravava a ordem, mas ninguém mandava o request de execução
- **por que é um problema:** o board continua sem mostrar o card, e o exemplo do request já estava no workflow
- **resolvido como:** o botão Executar manda o `POST …/project-executions` do `workflow-policy.md`, um card por vez, pelo tempo de 'Tempo que eu acho', e só então abre o próximo

## A ordem da execução no board só existia no prompt

- **problema:** os códigos e a ordem da execução visível tinham que ser colados no chat
- **por que é um problema:** cada conversa pedia a lista de novo, e o Job já é onde os cards estão
- **resolvido como:** no Job, o checkbox grava `config.board_executions` na ordem marcada. O prompt lê essa lista e não pede os códigos

## Revisão de produção ainda abria o EsOlie

- **problema:** o prompt de production review verificava `https://esolie.olie.ai/overview`
- **por que é um problema:** o que vale para o card é o frame gui1, e sem login a página não mostra o produto
- **resolvido como:** a revisão entra em `https://gui1.olie.ai/auth/login` no frame gui1. A senha fica só em `olie/prompts/production-review.md`

## Vários cards na VM e uma execução visível no board

- **problema:** as VMs permitem trabalhar vários cards ao mesmo tempo, e o board da Olie mostra uma execução por vez
- **por que é um problema:** abrir duas execuções ao mesmo tempo aparece para a equipe como dois cards em execução
- **resolvido como:** o usuário avisa a equipe quais códigos vai pegar. Neste chat, os códigos informados só recebem o request de execução, em sequência, cada um pelo tempo de 'Tempo que eu acho'. O trabalho nos cards segue em paralelo nas VMs

## Card não tem como desligar a VM sem apagar o clone

- **problema:** o card só ligava a VM ou a apagava junto com o disco
- **por que é um problema:** pausar o trabalho destruía o clone, e deixar ligado ocupava o host
- **resolvido como:** o botão Pausar manda `shutdown` no clone `projeto-codigo`. A domain e o disco ficam. O Conectar seguinte liga a mesma VM

## Chat do card junta o home com ~/git

- **problema:** o `cursor-agent` respondia `Workspace directory does not exist: /home/fabricio/~/git`
- **por que é um problema:** o card manda o workspace `~/git` e a mensagem não abre o repositório
- **resolvido como:** o turno troca `~/` por `$HOME` antes do `--workspace`. O caminho que chega no CLI é absoluto

## Mensagem do card não acha o comando agent

- **problema:** `POST /api/work-vm/turn` respondia `bash: line 1: agent: command not found`
- **por que é um problema:** o SSH da VM já funciona, mas o chat chama o CLI `agent`. A VM só tem o aplicativo `cursor` (`cursor-bin`), que não inclui esse comando
- **resolvido como:** o comando é `cursor-agent`, do pacote AUR `cursor-cli` (`yay -S cursor-cli`). O turno instala esse pacote quando o comando falta. `vm-setup.sh` instala junto com o `cursor-bin`. Sem login e sem `~/.config/workvm/cursor-api-key`, a resposta diz isso em vez de `Not logged in`

## Mensagem do card estoura o SSH da VM

- **problema:** `POST /api/work-vm/turn` respondia `ssh: connect to host 192.168.122.1 port 22947: Connection timed out`
- **por que é um problema:** o chat do card sai do site no Coolify. Esse IP e essa porta só existem na rede da libvirt, então a mensagem não chega na VM
- **resolvido como:** o site grava o turno em `users.config.work_vm_commands` (`action=turn`) e o agente no host faz o SSH do guest com a chave que já lê os MCPs. O `agent` roda lá, e a resposta volta pelo mesmo pedido

## Apagar a VM no site espera três minutos e diz que o host não respondeu

- **problema:** `POST /api/work-vm/drop` ficava até o prazo (180s) e voltava `O host não respondeu o pedido da VM`, com `name` e `ip` nulos
- **por que é um problema:** o host já tinha apagado a VM no mesmo segundo e publicado o resultado. O card tratava isso como falha e o id do pedido era reutilizado, então a consulta seguinte não achava a resposta
- **resolvido como:** o resultado fica numa cópia (cache) que a consulta lê se a lista em `users.config` perder a linha. O id não recua (`work_vm_command_seq`). A primeira consulta é imediata e não reaproveita um 404 cacheado. Criar ou apagar a VM passa na frente da leitura de MCPs

## Lista de MCPs da VM falha às vezes

- **problema:** `POST /api/work-vm/mcps` às vezes voltava `O host não respondeu o pedido da VM`
- **por que é um problema:** a lista some no card mesmo com a VM no ar. Um GET falho encerrava a espera, e um clone em andamento segurava a leitura
- **resolvido como:** o site insiste na consulta até o prazo. Um pedido de MCP que ficou `running` sem o agente devolver resultado voltava a ser `pending` na busca seguinte, senão o card esperava esse pedido até desistir. O agente no host lê MCPs enquanto o clone roda

## Card em produção não cria a VM no host

- **problema:** criar ou apagar um card em opbed.com fazia SSH para `fabricio@192.168.122.1` e a conexão estourava
- **por que é um problema:** esse endereço só existe na rede da libvirt. O site no Coolify não alcança o host, então a VM não nasce e o delete também falha
- **resolvido como:** o site grava o pedido em `users.config.work_vm_commands` quando a porta 22 do host não responde. Não há tabela: isso não é dado do produto. `bin/workvm-card-agent.py` no host busca o pedido e roda o script local, inclusive a lista de MCPs da VM. O token fica em `~/.config/workvm/agent.conf`. Dentro da VM o SSH direto continua

## Plano do Cursor acaba e a VM fica sem agente

- **problema:** o chat do Cursor para quando o plano acaba. O OpenCode não lê `~/.cursor/mcp.json`, então modelo local e MCP não entram juntos
- **por que é um problema:** a VM já tem o merge de MCP do login e a RTX no host, e mesmo assim não há um comando que ligue os dois
- **resolvido como:** `bin/workvm-opencode.sh` roda dentro da guest. Instala o OpenCode 2, grava `~/.config/opencode/opencode.json` com o Ollama em `10.0.2.2:11435` (`qwen3.8-4b`) e traduz os MCP do Cursor (`${env:}` vira `{env:}`). Não sobe o Ollama nem copia token

## Opbed no teto genérico de RAM/vCPU

- **problema:** a domain `opbed` ficava em 8 GiB e 1 vCPU. A Olie, com a mesma carga (compose, Cursor, browser), está em 12 GiB e 9 vCPU
- **por que é um problema:** a guest troca e o host não sabe o teto certo desse projeto
- **resolvido como:** `opbed/config-vm.xml` com o mesmo teto da Olie. `apply-config-vm.sh` só lê nome, RAM e vCPU

## Hook do vid2agent não roda na subida seguinte

- **problema:** a `vid2agent-code` foi religada e `10.0.2.2:18080` voltou a recusar conexão. O Ollama, que já estava no host, continuou
- **por que é um problema:** o libvirt 12.8 só lê `/etc/libvirt/hooks/qemu`. O symlink tinha ficado em `~/.config/libvirt/hooks/qemu`, então o `virtqemud` não chamou o script. O `setsid` de dentro do hook também falha quando o libvirt é o líder de sessão
- **resolvido como:** o script vai para `/etc/libvirt/hooks/qemu` e usa `nohup`. O `virtqemud` precisa reiniciar uma vez para reler a lista de hooks. O forward desta VM foi recolocado na hora (`127.0.0.1:18080` → guest `:80`)

## vid2agent-code sobe sem API nem Ollama

- **problema:** o forward `127.0.0.1:18080` e o Ollama em `127.0.0.1:11434` dependiam de um hook só no host. Esse arquivo sumiu. A VM `vid2agent-code` ficava running e as outras tomavam connection refused em `10.0.2.2`
- **por que é um problema:** a conversão de vídeo do card falha mesmo com a VM ligada; o agente baixa o MP4 e para no `curl`
- **resolvido como:** `bin/workvm-libvirt-qemu-hook.sh` é o hook da sessão (`~/.config/libvirt/hooks/qemu`). Ele chama o hostname e `bin/workvm-vid2agent-hook.sh`. Na subida, restore e reconnect, o script reaplica o `hostfwd` para a porta 80 da guest e sobe `ollama serve` se o binário existir. Na descida, mata só o Ollama que ele mesmo subiu. Não instala Ollama nem `vulkan-radeon`. Sai 0: hook com erro aborta o start e mata a guest no reconnect

## `php artisan test -p` recusa `--parallel` na VM Olie

- **problema:** `php artisan test -p` respondia `Unknown option "--parallel"`. No computador dos colegas o mesmo comando roda
- **por que é um problema:** o pre-QA pede a suíte em paralelo e para quando o runner não sobe
- **resolvido como:** o `composer install` do `olie/post-clone.sh` usa `--no-plugins`, então o plugin do Pest não grava `vendor/pest-plugins.json`. Sem esse arquivo o Pest não carrega o plugin de paralelismo e o PHPUnit rejeita a opção. O post-clone agora roda `composer pest:dump-plugins` depois do install. Nesta VM o arquivo foi gerado; `php artisan test -p` passou (19 testes, 9 processos)

## `.cursor` do Locav aparecia no Source Control

- **problema:** o overlay copia skills para `.cursor` nos clones do Locav, e essa pasta surgia como arquivo novo no Git
- **por que é um problema:** o remoto da Olie já ignora `.cursor`. O do Locav não, e uma mudança no `.gitignore` de lá não pode ser enviada. O ignore feito à mão em `.git/info/exclude` sumia num clone novo
- **resolvido como:** `workvm_sync_overlay_repo` grava `/.cursor` no exclude do clone sempre que o overlay é aplicado (`project-setup` e login)

## Pre-QA do Locav parava no checklist 'Pull request created'

- **problema:** o pre-QA pedia marcar 'Pull request created' no funil antes de mover o card para QA/CR
- **por que é um problema:** o funil Dev - Locav não tem checklist de etapa. Esse item só existe na Olie, e o handoff ficava parado
- **resolvido como:** a instrução saiu de `locav/prompts/pre-qa.md`, `validation.md` e `workflow.md`. O prompt da Olie continua marcando o item

## Locav sem o teto de RAM/vCPU da Olie

- **problema:** só a Olie tinha `config-vm.xml` (12 GiB / 9 vCPU). A Locav sobe a mesma carga (compose, Cursor, browser) e ficava no teto genérico da domain
- **por que é um problema:** a guest troca e o host não sabe o teto certo desse projeto
- **resolvido como:** `locav/config-vm.xml` com o mesmo teto. O script só lê nome, RAM e vCPU; disco, UUID e MAC da Olie não entram. Ainda não aplicado no host

## Projeto sem card não tem para quem mandar o prompt

- **problema:** o chat e o envio de prompt só existem no card, e o card clona `projeto-codigo`. Um projeto como o Opbed não cria card, então nenhuma VM sobe e o prompt do projeto não sai
- **por que é um problema:** o prompt fica só na tela; a VM que já existe com o nome do projeto não recebe
- **resolvido como:** o projeto tem chat e botão de enviar no prompt. `bin/workvm-open-project-vm.sh` só liga essa domain e publica o SSH. Não clona

## Chat do card entra na VM errada e a chave é recusada

- **problema:** o chat fazia `ssh fabricio@10.0.2.15`. Toda VM em rede user tem esse endereço, e a partir do container do site ele é a própria VM do Opbed. A chave oferecida era a do host, que o guest não autoriza
- **por que é um problema:** o prompt não chega na VM do card; a resposta é `Permission denied`
- **resolvido como:** VM com NIC `user` ganha `hostfwd` de uma porta alta no host (`192.168.122.1`) para o sshd do guest. O chat usa essa porta e a chave `workvm_ed25519`, separada da chave do host libvirt. O endereço `10.0.2.15` deixa de ser aceito como IP do card

## Apagar o card deixa a VM clone no host

- **problema:** o delete do card só tirava o card do config. A domain `projeto-codigo` continuava ligada, com disco
- **por que é um problema:** concluir o card não libera RAM nem disco no host
- **resolvido como:** `bin/workvm-drop-card-vm.sh` desliga e faz `undefine --remove-all-storage` só do clone. O nome tem de ser `modelo-código`, e um disco compartilhado com a modelo aborta. O site chama isso por SSH ao apagar o card e só então remove o card. Se o clone ainda estava sendo criado, um segundo drop roda quando o clone termina. Criar o card de novo com o mesmo nome tira essa marca, senão o clone novo era apagado no fim

## hyprlauncher morre de novo no virtio

- **problema:** Super+R abre o hyprlauncher, o GBM pede `DRM_IOCTL_MODE_CREATE_DUMB` no render node e o virtio responde EPERM. O processo leva segfault
- **por que é um problema:** a VM fica sem menu de aplicativos
- **resolvido como:** `bin/hyprlauncher-virtio.sh` compila `lib/virtio-dri-primary.c` e redireciona o open do render node para o nó primário (`/dev/dri/by-path/*-card`), onde o mesmo ioctl funciona. O `hyprland.lua` chama esse script

## Flameshot não captura no Hyprland

- **problema:** print no Wayland não abre; o compositor não entrega a tela sem o portal, e a janela do Flameshot cai fora do monitor
- **por que é um problema:** a VM fica sem screenshot
- **resolvido como:** `vm-setup` instala `flameshot`, `xdg-desktop-portal`, `xdg-desktop-portal-hyprland` e `xdg-desktop-portal-gtk`. O portal 1.22 não exporta Screenshot sem o impl de Access, que só o backend gtk traz. O `HDMI-A-5` virtual (640x480) faz o `grim` travar na captura cheia; o `hyprland.lua` desliga essa saída. A window rule fixa a janela em DP-1. PrtSc dispara `flameshot gui`. O Flameshot 14 não lê `useGrimAdapter` nem `disabledGrimWarning`; esse ini saiu

## Chat do card recebe connection refused

- **problema:** enviar o prompt fazia `ssh` para a VM do card e a porta 22 recusava a conexão
- **por que é um problema:** o turno nem começa; o `agent` não roda
- **resolvido como:** o Arch instala o OpenSSH com o `sshd` desligado. O login (`project-start`), o script do guest agent e o hook de hostname passam a ligar o `sshd` e a autorizar `lib/workvm_ed25519.pub`. O site usa `~/.ssh/workvm_ed25519`, não a chave do GitHub

## Atalhos de grupo e workspace estouram o teclado

- **problema:** cada ação de grupo ou workspace 01–99 precisava de um acorde longo, e o overlay do Hyprland só tinha os binds de exemplo
- **por que é um problema:** a VM fica sem hjkl para grupos e sem picker de workspace; o `vm-setup` copia esse `hyprland.lua`
- **resolvido como:** submaps no `.config/hypr/hyprland.lua` (grupos em SUPER+G, fechar workspace, mover janelas do workspace, picker 01–99 em SUPER+P). O pseudo de exemplo saiu do SUPER+P

## vm-setup usa hyprland do extra (não hyprland-git)

- **problema:** `setup_apps` instalava `hyprland-git` (AUR); numa VM com `hyprland` do extra (ou o contrário) o pacman conflita e o setup morre
- **por que é um problema:** bootstrap da VM para no compositor; AUR demora e quebra com `--noconfirm` no conflito
- **resolvido como:** `setup_apps` instala `hyprland` do extra. Se ainda houver `hyprland-git`, remove antes e segue com `pacman -S --needed hyprland`

## vm-setup reinicia só na primeira execução

- **problema:** depois do `vm-setup` o SDDM autologin e o Hyprland só valem no próximo boot, e o operador esquecia de reiniciar
- **por que é um problema:** a VM “pronta” ainda estava no TTY sem sessão gráfica; o próximo passo (`project-setup`) ficava confuso
- **resolvido como:** ao terminar com sucesso, se não existir `~/.config/workvm/vm-setup-booted`, grava o marker e chama `sudo reboot` (não `systemctl reboot` — polkit nega sem askpass). Reexecuções do script não reiniciam

## Super+R ainda instala fuzzel

- **problema:** o bind do menu já era `hyprlauncher`, mas o `setup_apps` ainda instalava `fuzzel` e o comentário dizia que o Super+R era ele
- **por que é um problema:** VM nova ganha o launcher que o Hyprland não abre, e o comentário mente sobre o atalho
- **resolvido como:** `setup_apps` instala `hyprlauncher` e deixa de instalar `fuzzel`. O `fuzzel` foi o substituto enquanto o hyprtoolkit quebrava no Virtio (GBM)

## Card novo não ganha VM

- **problema:** cadastrar o card no site não procura nem liga a VM `nomeDoProjeto-código`
- **por que é um problema:** o clone fica manual no host, e o card abre sem máquina
- **resolvido como:** `bin/workvm-ensure-card-vm.sh` no host liga a domain se ela existe; senão clona a VM do projeto (desligada) e dá start. O site chama isso por SSH em `fabricio@192.168.122.1` ao salvar o card

## Hostname da VM continua jarvis-vm depois do rename

- **problema:** ao clonar um card o nome da domain vira `nomeDoProjeto-dop-24`, mas o sistema continua `jarvis-vm`
- **por que é um problema:** o site só vê esse hostname e o IP; as VMs parecem iguais
- **resolvido como:** `vm-setup.sh` liga `qemu-guest-agent` e `avahi-daemon`. VM já existente roda `bin/workvm-install-guest-agent.sh` uma vez. O hook do host chama `bin/workvm-set-guest-hostname.sh` em `started`/`restore` (tenta `qemu:///system` e `qemu:///session`) e o agente roda `hostnamectl`. O Avahi publica o nome novo na rede da libvirt

## Locav não converte imagem e vídeo do card

- **problema:** o prompt da Locav só dizia onde salvar a análise; não havia skill no overlay
- **por que é um problema:** o agente não analisa a imagem nem chama o vid2agent, e na correção o texto da mídia não existe
- **resolvido como:** as mesmas skills da Olie, com destino `~/git/locav/cards/`, em `locav/overlay/` (`LocavApi` e `locav-front`). Áudio continua só na regra de não postar a análise, como na Olie

## Login do use-url-query não sobe o compose

- **problema:** depois do reboot `docker ps` vinha vazio
- **por que é um problema:** o clone tem `docker-compose.yml` (bun), mas o `project.conf` não setava `COMPOSE_DIR`, então o `project-start` pulava o Docker
- **resolvido como:** `COMPOSE_DIR` aponta para o clone; o arquivo default já é `docker-compose.yml`. Sem `WAIT_URL`: o serviço não escuta HTTP

## Setup de use-url-query aborta em CHROMIUM_URLS

- **problema:** `project-setup.sh use-url-query` morria em `lib/cursor.sh` com `CHROMIUM_URLS: unbound variable`
- **por que é um problema:** o conf da biblioteca não declara browser; com `set -u` a rule do projeto ativo não grava e o `workvm.service` não habilita
- **resolvido como:** a rule só lê o array se ele existir; o setup zera `CHROMIUM_URLS` antes do `source`, como o `project-start.sh` já fazia

## Projeto use-url-query em `use-url-query/`

- **problema:** WorkVM sem definição para o pacote `fabriciogferreira/use-url-query` (`main`)
- **por que é um problema:** sem `project.conf` o `project-setup` não clona nem abre o workspace
- **resolvido como:** pasta `use-url-query/` com clone em `use-url-query/use-url-query`; pós-clone vazio. O compose do clone entra no login via `COMPOSE_DIR`

## apply-config-vm não redefine a domain inteira

- **problema:** `virsh define` de `olie/config-vm.xml` falhava porque a domain viva tem outro UUID; o script seguia e imprimia ok com a RAM/vCPU antigas
- **por que é um problema:** o teto novo não entra, e o log mente
- **resolvido como:** com a guest `shut off`, só `setmaxmem` / `setmem` / `setvcpus`; falha de `virsh` encerra sem ok. UUID e MAC da domain ficam como estão

## Olie WorkVM: teto de 9 vCPU

- **problema:** a guest `olie` estava em 4 vCPU; o teto é o que limita o paralelismo, não uma reserva no host
- **por que é um problema:** compose, front e Cursor da Olie são a carga mais pesada e ficavam abaixo do que o host aguenta com uma VM só
- **resolvido como:** `<vcpu>9</vcpu>` em `olie/config-vm.xml`; aplicar com a VM parada via `bin/apply-config-vm.sh olie`

## Clone no primeiro boot da VM clonada, antes do DNS

- **problema:** o autologin abre o menu do `project-setup` e o `git clone` morre com `Could not resolve hostname github.com: Temporary failure in name resolution`
- **por que é um problema:** a VM nova não clona o projeto. A frase de access rights do git parece permissão de SSH; abrir o Cursor e rodar de novo só funciona porque o DHCP já subiu
- **resolvido como:** `workvm_clone_project_repos` espera o DNS de `github.com` (até 60s) antes do clone. Se já resolve, segue na hora. O fetch do login continua só avisando

## MCP Olie só em olie / locav / televisao

- **problema:** `workvm_apply_mcp` mesclava **todos** os `mcps/*.json` no login; VM de opbed/etc. ganhava `olie-flow-ai` mesmo sem `MCP=`
- **por que é um problema:** token/tools do board Olie em projeto que não usa; contexto e risco à toa
- **resolvido como:** merge só de `mcps/<MCP>.json` quando o conf declara; `MCP=olie` recusado fora de olie, locav e televisao

## Mutation testing pessoal, arquivo a arquivo

- **problema:** o tech lead apontou testes que continuam verdes se o comportamento mudar; mutation testing do Pest mostra isso, mas a Olie não adota essa prática no `api-main`
- **por que é um problema:** colocar `covers()`, PCOV ou job de CI no remoto da empresa impõe um fluxo que o time não pediu; sem um registro, cada sessão recomeça do zero
- **resolvido como:** prompt `olie/prompts/mutation-testing.md` prepara PCOV e o cache de plugins só no container, muta um `*Test.php` por colagem (`--covered-only`, sem `covers()`), e empilha o resultado em `olie/prompts/mutation-ledger.md` no meta-repo

## Checklist 'Pull request created' via toggle-funnel-checklist

- **problema:** pre-QA pedia marcar 'Pull request created' no QA/CR, mas o MCP devolvia `project_checklists` vazio
- **por que é um problema:** handoff incompleto; item fica desmarcado na UI
- **resolvido como:** HTTP `POST /api/management/toggle-funnel-checklist` com `OLIE_MANAGEMENT_TOKEN`, `project_id` e `step_checklist_id` vivos; documentado em `workflow-policy.md` e Phase 5 do `pre-qa.md`

## GitHub: pre-QA via `gh`, não MCP

- **problema:** GitHub MCP (`create_pull_request`) abria form deferral (às vezes invisível) e não setava assignee/label de forma confiável; PAT no `environment.d` + MCP `github-direct` ainda falhava sem scope `read:org`
- **por que é um problema:** handoff QA/CR incompleto; agente parado no create PR
- **resolvido como:** `github-cli` no `vm-setup.sh`; Phase 4 do `olie/prompts/pre-qa.md` (e nota no Locav) usa `gh pr create` / `gh pr edit`; removido `mcps/github.json`; auth com `gh auth login` (não PAT no environment.d para GitHub)

## Olie WorkVM: RAM 8 → 10 → 12 GiB (config versionada)

- **problema:** guest `olie` com 8 GiB já usava ~1.8 GiB de swap sob carga (compose + Cursor + browser); o XML da domain não estava no git (`olie/*` no ignore); com 10 GiB ainda restava ~0.7 GiB de swap e pouco margem para Postman/DBeaver
- **por que é um problema:** swap = lag; sem XML versionado não dá para distribuir RAM/CPU por projeto de forma repetível
- **resolvido como:** `olie/config-vm.xml` alinhado à domain real `olie` (não `olie-dop-1206`); **12 GiB** / 4 vCPU; `bin/apply-config-vm.sh` resolve domain pelo `<name>` ou pelo id do projeto e aplica só com a guest `shut off`

## Tokens Olie: MCP ≠ management HTTP

- **problema:** prompts usavam `OLIE_FLOW_AI_TOKEN` no MCP e nas requests `/api/management/...`; o PAT do MCP não tem `management:access`
- **por que é um problema:** project-execution / move de card falhavam com 403 mesmo com MCP ok
- **resolvido como:** `OLIE_FLOW_AI_MCP_TOKEN` só no MCP; `OLIE_MANAGEMENT_TOKEN` nas requests HTTP; docs em `environment.d/README.md` e `workflow-policy.md`

## URL de produção nos prompts Olie (EsOlie)

- **problema:** 'Revisão de Produção' pedia “identificar a URL” sem fixar onde testar
- **por que é um problema:** agente/local confundem `*.olie.localhost` com evidência de produção
- **resolvido como:** URL canônica **https://esolie.olie.ai/overview** em `olie/prompts/production-review.md`, `workflow-policy.md` e `workflow.md`

## Cursor/browser não abrem no login (workvm + RemainAfterExit)

- **problema:** no boot o `workvm.service` logava `opening Cursor workspace` / `done`, mas o Cursor não aparecia (sem sessão em `~/.config/Cursor/logs`); só abria depois de `project-setup` na sessão gráfica
- **por que é um problema:** a VM sobe compose e MCP, mas o workspace Olie não abre; o “start de novo” no Hyprland era no-op
- **resolvido como:** (1) `DISPLAY` deixa de ser `:0` fixo — detecta socket X11 (`:1` no Hyprland) e define `DBUS_SESSION_BUS_ADDRESS` + `ELECTRON_OZONE_PLATFORM_HINT=wayland`; (2) espera Wayland exige `hyprctl monitors` quando há hyprctl; (3) `hyprland.start` faz `systemctl --user restart workvm.service` (não `start`); (4) open Cursor/browser idempotente no restart

## Projeto Locav em `locav/`

- **problema:** WorkVM sem definição para Locav (LocavApi + LocavFront em `preview`)
- **por que é um problema:** sem `project.conf` o `project-setup` não clona, não sobe compose nem abre o workspace
- **resolvido como:** pasta `locav/` com clones em `LocavApi` + `locav-front` (nome exigido pelo mount do compose); branch `preview`; pós-clone copia `example.env`

## Prompts Locav em `locav/prompts/`

- **problema:** Locav no board OlieFlowAi sem prompts de card/workday versionados
- **por que é um problema:** o ciclo (implement → validate → pre-qa → QA/CR) existia só em `olie/prompts/`; colar prompts da Olie quebrava paths e stack
- **resolvido como:** cópia adaptada em `locav/prompts/` (Bun/Sail/Cypress); `MCP=olie` no `project.conf`; labels do funil Locav ('Em andamento', 'Corrigir', 'Revisão em Produção', …); IDs numéricos resolvidos no funil vivo (não hard-coded)

## Locav: composer/migrate no start.hook (não no post-clone)

- **problema:** compose subia sem `vendor/`; PHP entrava em FATAL e `/api/hello` estourava o wait; bootstrap era manual
- **por que é um problema:** toda VM Locav nova pedia `composer install` à mão; Cursor abria com API morta
- **resolvido como:** `locav/start.hook.sh` (`workvm_project_after_compose`) faz composer+migrate+seed+passport no primeiro boot; `project-start.sh` roda o hook **antes** do WAIT_URL

## App launcher: fuzzel (hyprlauncher ainda quebra no Virtio)

- **problema:** Super+R chamava `hyprlauncher`; na WorkVM (Virtio GPU) o hyprtoolkit/aquamarine falha EGL, cai em `kms_swrast`, não aloca GBM e segfaulta
- **por que é um problema:** menu de apps inútil no guest; bind “certo” no papel, crash na prática
- **resolvido como:** `local menu = "fuzzel"` + `fuzzel` no `setup_apps`; `hyprlauncher` continua instalado para quando a GPU do guest permitir

## Projeto Olie em `olie/` (saiu de `projects/olie`)

- **problema:** definição Olie em `projects/olie/` e clones em `olie/` — dois lugares
- **por que é um problema:** hop de caminho; pasta `projects/` duplicava o conceito de produto
- **resolvido como:** `project.conf`, compose, overlay, e2e movidos para `olie/`; `workvm_list_project_ids` / `workvm_project_dir` aceitam pasta na raiz do meta-repo; workspace paths relativos a `olie/`

## Projeto Opbed em `opbed/` (saiu de `projects/opbed`)

- **problema:** definição em `projects/opbed/` e clones já em `opbed/`
- **por que é um problema:** mesmo hop de caminho do Olie
- **resolvido como:** `project.conf`, `post-clone.sh`, workspace movidos para `opbed/`; clones `opbed-backend` / `opbed-frontend` continuam fora do meta-repo

## Projeto Televisão em `televisao/` (saiu de `projects/televisao`)

- **problema:** definição e e2e em `projects/televisao/` e clones já em `televisao/`
- **por que é um problema:** mesmo hop de caminho do Olie/Opbed
- **resolvido como:** `project.conf`, `post-clone.sh`, workspace e suítes e2e movidos para `televisao/`; clones `televisao-api` / `front` / `meet-*` continuam fora do meta-repo

## Projeto da-o-play em `da-o-play/` (saiu de `projects/` + `musicians-app/`)

- **problema:** definição em `projects/da-o-play-api/` e clone em `musicians-app/da-o-play-api/`
- **por que é um problema:** hop de caminho; pasta `musicians-app/` só existia pelo layout antigo do MCP
- **resolvido como:** pasta do produto `da-o-play/`; clone em `da-o-play/da-o-play-api/` (fora do meta-repo); `musicians-app/` removido

## Projeto boilerplate-laravel em `boilerplate-laravel/` (saiu de `projects/`)

- **problema:** definição em `projects/boilerplate-laravel/` e clone já em `boilerplate-laravel/boilerplate-laravel/`
- **por que é um problema:** mesmo hop de caminho dos outros ids
- **resolvido como:** `project.conf`, `post-clone.sh`, workspace movidos para `boilerplate-laravel/`; clone continua fora do meta-repo

## Implementation move 'Não iniciado' → 'Em progresso'

- **problema:** `implementation.md` não movia o card; o move ficava manual ou só no `workflow.md`
- **por que é um problema:** paste de implementation sozinho deixava o card em 'Não iniciado'
- **resolvido como:** § Update the Card Stage em `implementation.md` (espelha correction); procedimento HTTP/MCP compartilhado em `workflow-policy.md` (hoje: `OLIE_MANAGEMENT_TOKEN` + UUID do MCP; sem hard-code de step_id/token)

## Implementation validation separado do validation de board

- **problema:** `validation.md` exigia PRs/forms/QA/CR logo após o implementation, quando ainda não existiam
- **por que é um problema:** validação prematura falhava ou misturava handoff com review de código
- **resolvido como:** `implementation-validation.md` (só código) → `pre-qa.md` (commits/PRs/forms) → depois board `validation.md`; workflow atualizado

## Project execution ao começar a trabalhar no card

- **problema:** o board não registrava execução (implementação, correção, review colega, revisão de produção)
- **por que é um problema:** ninguém vê que você está ativo naquele step; fluxo divergia do UI
- **resolvido como:** `POST …/projects/{id}/project-executions` documentado em `workflow-policy.md`; chamado após o move (ou no início do review) em implementation, correction, colleague-review e production-review

## Prompts: falha/demora de tooling = sinal para melhorar o prompt

- **problema:** agente engolia MCP/request/timeout e seguia; o atrito não voltava para o texto do prompt
- **por que é um problema:** o prompt continua errado; o workaround vira o caminho normal
- **resolvido como:** `olie/prompts/workflow-policy.md` + `project.md`; prompts vid2agent; `check-prompts.sh` exige o contrato

## Projeto vid2agent-code em `vid2agent-code/` (saiu de `projects/`; fim de `projects/`)

- **problema:** definição em `projects/vid2agent-code/` enquanto prompts e clone já estavam em `vid2agent-code/`
- **por que é um problema:** último hop de caminho; pasta `projects/` sem ids
- **resolvido como:** `project.conf`, `post-clone.sh`, workspace movidos para `vid2agent-code/`; `projects/` removido do meta-repo

## Prompts Olie / vid2agent na pasta do produto

- **problema:** prompts de produto ficavam sob `prompts/<…>/`, longe de `olie/` e `vid2agent-code/`; pasta global com `agent.md`/`clone-repos.md` nunca usados
- **por que é um problema:** hop de caminho; artefatos espalhados; pasta morta
- **resolvido como:** `olie/prompts/` e `vid2agent-code/prompts/` no meta-repo; `prompts/` removida; `check-prompts.sh` valida essas pastas

## Análise de mídia não vai no conteúdo do projeto Olie

- **problema:** skills de imagem/vídeo postavam a análise de volta no card (`save-media-tool`)
- **por que é um problema:** tech lead pediu que análise de imagem, vídeo e áudio **não** entre no conteúdo do projeto
- **resolvido como:** skills analisam localmente e gravam em `~/git/olie/cards/{CARD_CODE}/{MEDIA_ID}.md` (reuso na correção, sem reanalisar); proibido `save-media-tool` para isso (`project.md`, content-language, correction/implementation)

## Cache local de análise de mídia por card

- **problema:** sem postar no card, voltar o card para 'Em progresso' faria o agente reanalisar imagem/vídeo
- **por que é um problema:** custo de tempo/VLM e resultado inconsistente entre passes
- **resolvido como:** um `.md` por media id em `olie/cards/{código}/{mediaId}.md`, **versionado no meta-repo** (`.gitignore` libera só esses `.md` + `olie/README.md`; clones continuam fora); skill lê o arquivo se existir

## Ollama/VLM na RX 580 (host)

- **problema:** VLM do vid2agent competia (ou ocupava) a RTX 5060; a RX 580 estava no `vfio-pci` (OSX) e blacklisted no host
- **por que é um problema:** 8 GB da 5060 ficavam amarrados ao VLM; passthrough/blacklist impediam usar a 580 no Linux
- **resolvido como:** liberar 580 do vfio (`host-rx580-for-ollama.sh`), `amdgpu` + `vulkan-radeon`; drop-in Ollama com `CUDA_VISIBLE_DEVICES=` e `VK_ICD_FILENAMES` só `radeon_icd.json`. Smoke: modelo na 580, NVIDIA ~idle. OSX passthrough da 580 fica em backup `.osx-passthrough.bak`

Formato:

```
problema: o que acontecia
por que é um problema: o custo
resolvido como: o que foi feito e por que dessa forma
```

## Workspace Olie vazio: `Unable to resolve workspace folder`

- **problema:** no login o Cursor abria roots `~/.config/olie/*` vazios; hover: `Unable to resolve workspace folder`
- **por que é um problema:** os clones existem em `~/git/olie/`, mas a janela não enxergava nenhum repo do produto
- **resolvido como:** `project-start` faz `pwd -P` em `current/` antes de sourcar o `project.conf`, e `workvm_open_cursor` passa `realpath` do `.code-workspace`. Os `../../olie/...` passam a resolver a partir de `~/git/projects/olie`, não de `~/.config/workvm/current`

## Validação de card sem prompt

- **problema:** o estágio 'validação' existia no `workflow.md`, mas não havia prompt com a régua (cinco critérios + revisores)
- **por que é um problema:** cada pedido de validação improvisava o que olhar; multitenancy e advogado-do-diabo não entravam por padrão
- **resolvido como:** `olie/prompts/validation.md` (+ referência no `workflow.md`; pasta movida de `prompts/enterscience/olie/`)

## `project-setup olie` morria no re-seed

- **problema:** `./project-setup.sh olie` falhava com OOM (256M) e `frame_max_limit_exceeded` no `FrameDataSeeder`
- **por que é um problema:** o `post-clone` sempre rodava `migrate --seed`; com frames já no MySQL o seeder repovoava tudo e o setup inteiro saía com exit 255
- **resolvido como:** seed só se não existir frame; re-run faz só `migrate --force`. No seed fresco, `memory_limit=1G`

## Pasta `workvm/` em volta de bin, lib, projects e systemd

- **problema:** `bin`, `lib`, `projects` e `systemd` ficavam dentro de `workvm/`
- **por que é um problema:** essa pasta existia para ser a raiz do Cursor. A janela já abre `~/git`, e o nível extra só alongava caminho
- **resolvido como:** as quatro pastas subiram para a raiz. `~/.config/workvm` e `workvm.service` continuam: são o projeto ativo nesta máquina, não um diretório do repo

## Docker do projeto não sobe após reboot

- **problema:** depois do login gráfico só o `cloudflared` voltava; backend/frontend/pgsql ficavam `Exited`; Cursor não abria
- **por que é um problema:** `workvm.service` faz o `docker compose up` e abre o Cursor, mas estava em `WantedBy=graphical-session.target`. SDDM + `start-hyprland` nunca ativam esse target. Tentativa de `systemctl --user start graphical-session.target` no Hyprland falha: o unit tem `RefuseManualStart`. O cloudflared tem `restart: unless-stopped`; os outros do compose têm `restart: no`
- **resolvido como:** `WantedBy=default.target` nos units WorkVM (sobe com a sessão do usuário). `project-start.sh` já espera Wayland. No `hyprland.start`, `systemctl --user start workvm.service` como rede de segurança com Wayland no ar

## Token literal no mcp.json do e2e quebrava o MCP

- **problema:** `olie-flow-ai` no Cursor dava 401; `~/.cursor/mcp.json` ficava com Bearer antigo
- **por que é um problema:** o merge do login restaura o `.cursor/mcp.json` do e2e e ele sobrescrevia `mcps/olie.json` (`${env:…}`) com um token commitado
- **resolvido como:** e2e só declara `playwright`; `olie-flow-ai` vem de `mcps/olie.json` + `OLIE_FLOW_AI_MCP_TOKEN` em `environment.d`

## Marker `mcp.workvm-user` do e2e aparecia no git

- **problema:** `projects/*/…/.cursor/mcp.workvm-user` ficava `??` no Source Control
- **por que é um problema:** o exclude usava `.cursor/mcp.workvm-user` (raiz do repo). No e2e o path é sob `projects/`, e `!projects/**` reabre tudo
- **resolvido como:** ignore versionado `projects/**/.cursor/mcp.workvm-user`; o stub passa a excluir pelo path relativo ao repo

## MCP de projeto começa desligado no Cursor

- **problema:** os `.cursor/mcp.json` dos roots (clones, e2e) abriam desligados; era preciso ligar à mão nas settings
- **por que é um problema:** opt-in de project MCP é por workspace e por hash da config — no multi-root e após mudança no arquivo o toggle some. Uma VM = um projeto, então o custo de tools extras no contexto é baixo
- **resolvido como:** no login, `workvm_apply_mcp` junta `mcps/<MCP>.json` + `.cursor/mcp.json` dos clones/e2e em `~/.cursor/mcp.json` (user-level, sem esse opt-in). Fontes versionados são relidos a cada subida. Nos de projeto fica stub local (`mcp.workvm-user`, `skip-worktree`) porque, com o mesmo nome, o Cursor prefere o de projeto — se ele estiver desligado, ganha do global

## MCP em pasta com `mcp.json`

- **problema:** cada MCP era `mcps/<nome>/mcp.json`
- **por que é um problema:** o arquivo não dizia com o que conecta, e a pasta em volta não acrescentava nada
- **resolvido como:** o arquivo fica na raiz de `mcps/` e o nome é o destino (`olie.json`). O setup/login promove para `~/.cursor/mcp.json` (antes ia só para `~/git/.cursor/mcp.json`)

## MCP dentro de `workvm/`

- **problema:** a definição do MCP ficava em `workvm/mcp/`
- **por que é um problema:** não é script da VM. Misturava com `bin` e `lib` uma pasta que vários projetos só nomeiam
- **resolvido como:** foi para `~/git/mcps/<nome>/`. O `project.conf` continua dizendo o nome, e o setup copia para `~/git/.cursor/mcp.json`

## `workvm/.cursor` e um `start.sh` por projeto

- **problema:** a janela abre `~/git`, mas as rules e a skill ficavam em `workvm/.cursor`, que essa raiz não carrega. Cada projeto ainda tinha um `start.sh` que era o mesmo symlink
- **por que é um problema:** o agente não via como a VM opera nem qual projeto está setado, e a pasta repetia um arquivo sem conteúdo próprio
- **resolvido como:** `meta-repo.mdc` e a skill `sync-git-dotconfig` foram para `~/git/.cursor`. O projeto ativo passa a ser gravado em `.cursor/rules/workvm-project.mdc`. O login chama `workvm/lib/project-start.sh` com o diretório de `current`

## Projetos aninhados só para compartilhar MCP

- **problema:** `olie` e `televisao` moravam em `workvm/projects/olie-ai/` porque o Cursor só lia o MCP da pasta-grupo. `da-o-play-api` ficava em `musicians-app/` pelo mesmo motivo
- **por que é um problema:** cada projeto novo virava pasta dentro de pasta, e a janela abria a empresa só para achar o `mcp.json`
- **resolvido como:** a definição foi para `workvm/mcp/<nome>/mcp.json` (sem token). O `project.conf` só diz `MCP=olie`. No setup e no login a cópia vai para `~/git/.cursor/mcp.json`, a raiz que o Cursor já abre. Os projetos ficaram planos (`olie`, `televisao`, `da-o-play-api`)

## Cursor abre só o workspace do projeto

- **problema:** o login abria `workspace.code-workspace` com a empresa, `workvm/` e os clones. O meta-repo `~/git` (prompts, rules da raiz) ficava fora dessa janela
- **por que é um problema:** para trabalhar no projeto setado era preciso outra janela neste repositório. O agente do app não via o prompt nem o histórico daqui
- **resolvido como:** a pasta `workvm` do workspace virou a raiz `~/git`. O `start.sh` continua abrindo o workspace do projeto setado, e essa janela inclui este repo. Empresa e clones seguem como roots, para o MCP e o `.cursor` de cada um

## Looking Glass e Sunshine no meta-repo

- **problema:** o repo versionava o vídeo da VM: kvmfr, attach na domain, Sunshine no guest e o encaminhamento de portas
- **por que é um problema:** esse caminho não vai ser usado agora. Quem abre o script segue um setup que fica para outro dia
- **resolvido como:** saíram `host-looking-glass-kvmfr-setup.sh`, `vm-looking-glass-kvmfr-attach.sh`, `guest-looking-glass-setup.sh`, `guest-sunshine-setup.sh` e `vm-sunshine-ports.sh`

## Seis `start.sh` ainda iguais

- **problema:** depois de extrair a subida, cada `start.sh` repetia o mesmo laço até achar `project-start.sh`. Só o comentário mudava
- **por que é um problema:** um ajuste nesse laço tinha de ser copiado nos seis. O login gráfico chama `current/start.sh`, então o arquivo precisava continuar existindo em cada projeto
- **resolvido como:** `start.sh` virou symlink para `workvm/lib/project-start.sh`. Sem argumento, o script usa o diretório de quem foi chamado (`pwd -P` resolve o symlink `current/`). Clones, compose e e2e continuam no `project.conf`

## Overlay em `files/` separado do projeto

- **problema:** `files/olie/` era uma árvore paralela a `workvm/projects/olie-ai/olie`. Os dois descreviam o mesmo projeto
- **por que é um problema:** o delta de Cursor ficava longe do `project.conf`, do compose e do e2e. Quem mexia num não via o outro
- **resolvido como:** o overlay foi para `workvm/projects/olie-ai/olie/overlay/`. A pasta se chama `cursor/` e só na cópia para `~/git/olie/` vira `.cursor`, para o workspace que abre `workvm/` não carregar essas rules de produto. `files/` saiu

## SR-IOV da iGPU versionado no meta-repo

- **problema:** o setup da VF da iGPU estava no repo: scripts de host e guest, bind vfio, drop-in do Limine, unit systemd e `workvm/docs/igpu-sriov.md`
- **por que é um problema:** essa implementação não é o caminho desta VM agora. Quem abre o doc ou o script segue um setup que ainda não vai ser usado
- **resolvido como:** esses arquivos saíram. Looking Glass (kvmfr) e Sunshine ficam. O SR-IOV volta quando for a hora de implementar de novo

## Listas `TASKS.md` e `tasks.md` vazias

- **problema:** as duas listas estavam com todos os itens marcados e só apontavam uma para a outra
- **por que é um problema:** o agente abria um backlog encerrado para achar o que fazer. O relato já está em `HISTORICO.md`
- **resolvido como:** os dois arquivos saíram. O que foi feito continua neste histórico

## Pós-clone Laravel copiado

- **problema:** `boilerplate-laravel/post-clone.sh` e `vid2agent-code/post-clone.sh` repetiam o mesmo bootstrap: `.env`, UID do volume e `compose.dev.yaml`
- **por que é um problema:** um ajuste no migrate ou no `.env` ficava num projeto e o outro seguia quebrando do jeito antigo
- **resolvido como:** o corpo foi para `workvm/lib/laravel-post-clone.sh`, que recebe o caminho do app. Cada `post-clone.sh` só acha o helper e passa o diretório do clone. O migrate sobe `postgres` e `redis` antes, porque o artisan precisa resolver o host `postgres` na rede do compose

## `common.sh` com git, Cursor e sessão juntos

- **problema:** `workvm/lib/common.sh` tinha cerca de 860 linhas misturando clone, patch de Cursor, Docker, Wayland e merge de JSON
- **por que é um problema:** achar uma função exigia ler o arquivo inteiro. Uma mudança de fetch passava pelo código que abre o browser
- **resolvido como:** o corpo foi para `git.sh`, `cursor.sh` e `session.sh`. `common.sh` só dá `source` nos três, na mesma ordem, então quem já carregava `common.sh` continua vendo as mesmas funções. `workvm_discover_repo_root` segue procurando `common.sh` para achar a raiz do meta-repo

## Sem shellcheck nos scripts

- **problema:** os `*.sh` não passavam por checagem. Com `set -u`, um array que o `project.conf` não declara derruba a subida, e o log do compose omitia `COMPOSE_FILE` mesmo quando o conf definia
- **por que é um problema:** o login gráfico roda `start.sh`. Um array vazio ou um `-f` faltando só aparece quando a sessão já subiu, e cada projeto logava o compose de um jeito
- **resolvido como:** `workvm/bin/check.sh` roda shellcheck nos scripts versionados e, com stubs, sobe `workvm_project_start` sem Docker nem Cursor. O conf sem arrays não pode estourar; o log tem de citar `-f` quando `COMPOSE_FILE` existe; o e2e não herda esse arquivo. `vm-setup.sh` instala o `shellcheck`. Os avisos que o check já pegava (variável morta, `A && B || C`, `export` com comando) foram corrigidos no próprio script

## E2E dentro das pastas de clone

- **problema:** `olie/olie-e2e` e `televisao/*-e2e` só entravam no git porque o `.gitignore` reabria `olie/` e `televisao/` no meio de um repo que ignora o resto dos clones
- **por que é um problema:** esses testes não podem ir para o remoto da empresa. Foram feitos aqui para o card ser verificado no browser sem passar a mão. Do jeito antigo, o caminho parecia clone de produto e o ignore precisava de uma exceção só para eles
- **resolvido como:** as três suítes foram para `workvm/projects/olie-ai/olie/olie-e2e` e `workvm/projects/olie-ai/televisao/*-e2e`, que já são versionados com o meta-repo. As exceções `!olie/` e `!televisao/` saíram. Compose, workspace, prompts e a rule do `olie-fronts` apontam para o caminho novo. `.env` das suítes continua fora do git

## Skills do Laravel Boost dentro de `files/olie/`

- **problema:** `files/olie/api-main/.cursor/skills/` versionava `laravel-best-practices`, Horizon, Pest, Octane e as outras skills do Boost
- **por que é um problema:** o README do api-main manda regenerar isso com `boost:update`. O overlay é aplicado com `rsync` por cima do clone, então a cópia congelada aqui diverge da que o Boost gera
- **resolvido como:** essas pastas saíram do overlay. Ficam as rules Olie, as skills `olie-project-*`, o `mcp.json` e o README. O Boost volta a existir só depois de `boost:update` no clone

## Workspace com `/home/fabricio/git`

- **problema:** os `workspace.code-workspace` apontavam para `/home/fabricio/git/...`
- **por que é um problema:** outro usuário ou outro `GIT_ROOT` abre a janela e as pastas não existem
- **resolvido como:** cada `path` ficou relativo ao próprio arquivo `.code-workspace`. O Cursor resolve a partir dali, então `workvm` e os clones acompanham o meta-repo sem gravar o home

## Duas tabelas do que cada pasta faz

- **problema:** `layout.mdc`, `workvm/.cursor/rules/meta-repo.mdc` e o `README.md` repetiam a lista de pastas e scripts
- **por que é um problema:** um caminho muda num arquivo e o outro fica velho. O agente segue a cópia errada
- **resolvido como:** a tabela caminho → problema ficou só em `layout.mdc`. `meta-repo.mdc` guarda o como (projeto ativo, workspace, patch de clones, token do MCP) e aponta para o mapa, sem copiá-lo. O `README.md` também só aponta. Cada rule abre dizendo o que não repetir

## `tasks.md` e `TASKS.md` ao mesmo tempo

- **problema:** `tasks.md` era uma segunda lista, com tudo marcado, e citava `workvm/projects/olie` e `workvm/projects/televisao`
- **por que é um problema:** esses diretórios não existem mais (hoje `olie-ai/olie` e `olie-ai/televisao`). Quem abre o arquivo acha caminho velho ou trata checklist concluído como trabalho aberto
- **resolvido como:** `tasks.md` ficou só como checklist encerrado, com uma linha no topo para `TASKS.md` e `HISTORICO.md`, e os dois caminhos corrigidos. Item novo entra em `TASKS.md`; o porquê de cada um resolvido entra em `HISTORICO.md`

## Nome e e-mail dentro do `vm-setup.sh`

- **problema:** `vm-setup.sh` trazia o usuário da VM e o e-mail do git como valor padrão. `host-looking-glass-kvmfr-setup.sh` repetia o mesmo usuário quando não havia `SUDO_USER`
- **por que é um problema:** o nome fica no histórico do git, e outra máquina não reusa o script sem editar código
- **resolvido como:** a identidade foi para `vm.local.conf`, que o git ignora. O versionado é `vm.local.conf.example`, só com as chaves. `workvm_load_vm_local` lê o arquivo; variável já exportada no ambiente não é sobrescrita. O kvmfr usa `SUDO_USER` como dono de `/dev/kvmfr0` e só cai no conf se o script rodar como root sem sudo

## Looking Glass em `/dev/shm`

- **problema:** `vm-looking-glass-attach.sh` gravava IVSHMEM em `/dev/shm/looking-glass`, e `workvm/host/tmpfiles.d/10-looking-glass.conf` criava esse arquivo. No mesmo host, `vm-looking-glass-kvmfr-attach.sh` apagava esse shmem da domain
- **por que é um problema:** com a VF da iGPU, o QEMU falha com `vfio: DMA mapping failed` e a VM não sobe. Dois scripts faziam a mesma coisa de jeitos incompatíveis
- **resolvido como:** o script de shmem e o tmpfiles que criava `/dev/shm/looking-glass` foram apagados, não marcados como obsoletos. O caminho que fica é kvmfr (`host-looking-glass-kvmfr-setup.sh` + `vm-looking-glass-kvmfr-attach.sh`, client em `/dev/kvmfr0`). O attach kvmfr continua removendo um `<shmem name='looking-glass'>` que já esteja na domain, porque uma VM antiga pode ter sido configurada pelo script removido. `guest-looking-glass-setup.sh` e `workvm/docs/igpu-sriov.md` apontam só para kvmfr

## Seis `start.sh` iguais

- **problema:** cada projeto em `workvm/projects/` tinha o próprio `start.sh` com a mesma subida (achar o repo, fetch, overlay, Wayland, compose, Cursor, browser). Televisão ainda copiava um laço de compose de e2e
- **por que é um problema:** um ajuste (timeout, compose opcional, env do MCP) precisava ser repetido nos seis arquivos e algum ficava para trás
- **resolvido como:** a sequência foi para `workvm/lib/project-start.sh`. O `start.sh` de cada projeto só localiza esse arquivo e chama `workvm_project_start`. Clones, URLs, `COMPOSE_DIR` e `E2E_COMPOSE_DIRS` continuam no `project.conf` — a diferença é dado, não código. O e2e sobe sem herdar `COMPOSE_FILE` do app (`compose.dev.yaml` não existe na pasta do Playwright). `~/.config/environment.d` segue garantido dentro de `workvm_open_cursor`, então a chamada extra que só a Televisão fazia saiu

## Senha ao instalar

- **problema:** ficar digitando senha na VM para instalar pacote
- **por que é um problema:** perde tempo a cada `sudo`
- **resolvido como:** `setup_passwordless` em `vm-setup.sh` grava `/etc/sudoers.d/<usuário>` com `NOPASSWD: ALL`. O sudoers vem antes do resto do setup para o próprio script não pedir senha de novo

## Senha do usuário

- **problema:** a VM pedia a senha do usuário
- **por que é um problema:** perde tempo no login e no setup
- **resolvido como:** o mesmo `setup_passwordless` roda `passwd -d`. Senha vazia, não outra senha gravada no repo

## Copiar do host para a VM

- **problema:** texto copiado no host não cola na VM
- **por que é um problema:** perde tempo redigitando entre host e guest
- **resolvido como:** `setup_clipboard` instala `spice-vdagentd` e o binário `wayland-vdagent`. O agente clássico do SPICE não cola no Hyprland (Wayland), então o autostart em `.config/hypr/hyprland.lua` sobe `/usr/local/bin/wayland-vdagent` e o serviço de usuário `spice-vdagent` fica mascarado

## Tela de login

- **problema:** toda vez que a VM liga aparece o login
- **por que é um problema:** perde tempo antes de começar a trabalhar
- **resolvido como:** `setup_autologin` grava `/etc/sddm.conf.d/autologin.conf` (`User`, `Session=hyprland`, `Relogin=true`) e liga o SDDM. Depende da senha vazia; sem isso o autologin para no greeter

## Clonar os repositórios

- **problema:** criar pasta e clonar cada repo do GitHub na mão
- **por que é um problema:** cada VM nova repete os mesmos clones e a branch errada quebra o compose
- **resolvido como:** `workvm/projects/<id>/project.conf` lista `CLONE_REPOS` (`url`, caminho, branch). `project-setup.sh` chama `workvm_clone_project_repos`. A lista fica no projeto, não espalhada no script

## Cursor e browser ao ligar a VM

- **problema:** ao iniciar a VM os repos não abrem no Cursor e o browser não abre
- **por que é um problema:** o dia começa montando o ambiente na mão
- **resolvido como:** `project-setup.sh` aponta `~/.config/workvm/current` para o projeto e liga `workvm.service`. No login gráfico o service roda `current/start.sh`, que abre o workspace e o Chromium. O service espera a sessão gráfica porque, sem Wayland, o Cursor abre no vazio

## Local reCAPTCHA (browser + e2e)

- **problema:** em `APP_ENV=local` o secret real rejeita o token fake do Playwright (`Token inválido`), e a site key de development ainda abre desafio do Google no browser do agente — comentar PHP/`getToken()` era tentador e arriscava commit
- **por que é um problema:** e2e e login no Cursor param no captcha; bypass em código suja o diff e foge do prompt
- **resolvido como:** par de teste público do Google só em env — `RECAPTCHA_SECRET` no `.env` do `api-main` (backup em `~/.config/workvm/`) e, para UI, `VITE_APP_RECAPTCHA_SITE_KEY` em `packages/management/.env.development.local` (exclude local); documentado em `olie/prompts/implementation.md` §7; proibido comentar validação

## Host-card Televisão navegável (TV-16)

- **problema:** `ensure` do Televisão subia só o compose slim (`php -S` em `~/git/televisao`); `/` e `/up` davam 404 e não havia front
- **por que é um problema:** o caso 2 do experimento (card no jarvis sem WorkVM) parecia “não está rodando” ao abrir no browser
- **resolvido como:** `compose.host.yml` + `Dockerfile.host-api` (pgsql/redis/Laravel/Next namespaced); ensure escreve DNS `api|devframe.{slug}.olie.localhost`; slim fica só para Pest/sandbox

## Pest no host-card Olie (DNS slug + reCAPTCHA)

- **problema:** suite paralela no DOP-1183 falhava 3 testes: URLs com `*.dop-1183.olie.localhost` e `SubmitPublicForm` sem `invalid_token`; re-runs seguintes caíam em massa (`testing_test_*` sem tables)
- **por que é um problema:** o ensure injeta `MANAGEMENT_URL` com slug (browser multi-card) e o secret reCAPTCHA de teste do Google (login local); `--recreate-databases` esvazia o MySQL mas o checksum do FastRefreshDatabase faz pular `migrate:fresh`
- **resolvido como:** `bin/workvm-host-card-pest` força no `exec` o env da WorkVM (`MANAGEMENT_URL=http://{subdomain}.olie.localhost`, `DB_DATABASE=testing`, secret que rejeita token fake) e apaga `storage/app/migration-checksum_*.txt` antes do Pest

## Host-card sem olie-flow-ai (colleague review)

- **problema:** no jarvis o colleague review parava em “olie-flow-ai MCP is unavailable”; na WorkVM o board carregava
- **por que é um problema:** host-card não passa pelo `project-start` — sem merge em `~/.cursor/mcp.json` nem proxy `:47331` o agente não fala com o card
- **resolvido como:** `workvm_host_card_ensure_olie_mcp` no ensure (olie/locav/televisão com `MCP=olie`): mesmo caminho da VM (`workvm_apply_mcp` + `workvm_sync_olie_mcp_proxy`)

## Host-card sem Laravel Boost MCP

- **problema:** `~/.cursor/mcp.json` no jarvis só tinha `olie-flow-ai` + playwright; Boost não aparecia
- **por que é um problema:** a VM aplica `overlay/` (mcp.json do api-main → `olie-api-main`) no login; host-card não aplicava overlay e o container do card é `hc-olie-*-app-1`
- **resolvido como:** ensure aplica overlay + merge; `bin/workvm-host-card-boost-mcp.sh` aponta Boost ao container do card ativo (`host-card-boost-container`)

## finish card fecha a janela Cursor

- **problema:** `finish card` / `destroy` limpava compose e estado, mas a janela do card ficava aberta
- **por que é um problema:** N janelas mortas no Hyprland depois de revisar vários cards
- **resolvido como:** `workvm_close_cursor_workspace` fecha só a janela cujo título tem `olie-dop-… (Workspace)` (class Cursor)

## finish card + Hyprland 0.56 não fecha o Cursor

- **problema:** `hyprctl dispatch closewindow address:…` falha no Hyprland 0.56 (config Lua); a mensagem era `falha ao fechar Cursor` e a janela ficava
- **por que é um problema:** finalize card não limpa a janela; tentar `hl.dsp.window.close()` sem `window=` fecha a ativa (ou outras)
- **resolvido como:** `hyprctl dispatch 'hl.dsp.window.close({ window = "address:…" })'` só para addresses batidos pelo título do card; sem fallback sem `window=`

## finish card não pergunta Concluído

- **problema:** `finish card` / `finalize card` perguntava se movia o board para Concluído
- **por que é um problema:** o comando é só teardown local (sandbox + janela); o funil é outro pedido
- **resolvido como:** policy Olie/Locav/Televisão — destroy sem ask/move de board

## pest-parallel / ensure “resetava” o workspace

- **problema:** ao rodar `pest-parallel.md`, a janela Cursor parecia resetar
- **por que é um problema:** o prompt manda `ensure`, que reescrevia o `.code-workspace` e abria `--new-window` de novo
- **resolvido como:** só grava o workspace se o JSON mudou; `workvm_open_cursor` não reabre se a janela do card já existe (Hyprland); pest-parallel pode pular ensure se o stack já está up

## Workspace do card apontava clone, não o worktree

- **problema:** janela host-card listava `~/git/olie/api-main`, mas o compose usa o worktree em `~/.local/share/workvm/host-cards/...`; editar o worktree pedia permissão (fora do workspace)
- **por que é um problema:** implementação no card vira “Ask every Write”; ou o agente edita o clone e o container não vê
- **resolvido como:** após o ensure hook, `workvm_host_card_bind_workspace_worktree` troca a pasta `api-main` do `.code-workspace` pelo path absoluto do worktree

## ensure host-card falha no proxy MCP (start-limit)

- **problema:** `workvm-host-card ensure` saía 1 em `workvm_sync_olie_mcp_proxy` com `start-limit-hit` / Address already in use, mesmo com `:47331` já ouvindo
- **por que é um problema:** correction/colleague param no ensure; o proxy manual ou restart repetido deixa a unit failed
- **resolvido como:** se a porta já responde → OK; senão `reset-failed` + start; fallback `nohup` do script

## finish card devolve clones para develop

- **problema:** depois do destroy, `api-main` / `olie-fronts` (e outros CLONE_REPOS) ficavam na feature do review
- **por que é um problema:** o próximo card / workspace compartilhado herdava branch e diffs errados
- **resolvido como:** `workvm_host_card_restore_clone_bases` no destroy (stash se dirty → checkout da branch do `project.conf`; pula `olie/docs`)

## Host-card Playwright MCP em Connecting…

- **problema:** Playwright ficava em Connecting… no Cursor do jarvis
- **por que é um problema:** o merge apontava `workvm-playwright-mcp.sh` → container `olie-e2e`, que a WorkVM sobe no compose e o host-card não
- **resolvido como (1º):** wrapper Chromium + npx no host (paliativo)
- **resolvido como (atual):** ensure sobe `olie-e2e` por card (`compose.e2e-host.yml`, `network_mode: host`, `E2E_*` → `*.{slug}.olie.localhost`); `workvm-host-card-playwright-mcp.sh` faz `docker exec` nesse container (pointer `host-card-e2e-container`), igual à WorkVM

## Host-card Cursor abria o explorer no Televisão

- **problema:** ensure Olie abria janela com o workspace certo, mas o explorer mostrava `televisao/` (e outros produtos) sob o meta-repo
- **por que é um problema:** o root `git` → `~/git` lista todos os projetos; só reordenar pastas não esconde os irmãos
- **resolvido como:** clones primeiro + meta-repo por último; `files.exclude` + `git.repositoryScanIgnoredFolders` + `git.ignoredRepositories` nos clones dos outros produtos (SCM ainda listava `televisao-*` sob `~/git`); limpa `treeViewState` ao reabrir

---

<!-- Entradas só do experimento host-cards-no-vm (merge 515e3f3); o histórico do main é preservado acima. -->

## Manager: Tests / Test Changed em todos os repos do card (Olie)

- **problema:** o gate de testes era só o Pest do `api-main`. Card que mexia em `olie-fronts`, `backoffice`, `landing`, `websocket` ou nos specs e2e chegava no Pre-QA sem nenhum teste/lint desses repos, e o handoff saía "verde".
- **por que é um problema:** regressão de front/e2e só aparecia depois do PR; e o agente gravava o `pre-qa-docs.json` achando que estava tudo validado.
- **resolvido como:** `Pest` virou **Tests** e `Pest Changed` virou **Test Changed** (`actions/tests.sh [--changed]`, `bin/workvm-host-card-tests`, `lib/tests/run.py`). Para cada repo que o card alterou (commits vs base + staged + unstaged + untracked) roda o runner: Pest no api-main, `yarn lint`/`.test.mjs` no olie-fronts, `pnpm typecheck`+`lint` no backoffice, `pnpm typecheck`+`lint`+vitest no landing, `npm run lint` no websocket, Playwright no olie-e2e (só com front alterado ou spec alterado; sem o container `front`, vira `error`, não `skipped`). Node roda em container efêmero com o uid do host (arquivo root quebraria o destroy) e cache em `~/.cache/workvm-tests`. Lint/typecheck contam como teste nos repos sem suíte. O artefato (`tests/olie/<code>/latest.json`, `repos[]`) só fecha `pass` com todos verdes; `changed.json` nunca fecha o gate. O agente só grava o `pre-qa-docs.json` com tudo verde (`tests-parallel.md`, que substitui `pest-parallel.md`) e o Pre-QA lê o gate `tests`. Isso também resolve o card sem backend: o "i run" vem do Tests. Base `origin/<branch>` (o clone do card não tem `develop` local; o Pest Changed antigo exigia). Só Olie; locav/televisao ainda não têm runners. Teste isolado com repos git temporários + docker/pest falsos (10 cenários); `corepack`/pnpm como não-root validado no `node:22-alpine`. Os runners reais (yarn/pnpm/npm install + lint, Playwright no card) não foram executados de ponta a ponta.

## Pre-QA: uma execução só (docs no "i run" do Pest)

- **problema:** o Pre-QA pedia "API docs update (Postman)?" com `unknown (agent)`. Essa opção pulava o docs, e o agente só gravava `pre-qa-docs.json` no fim da implementação. Resultado: rodar o Pre-QA duas vezes.
- **por que é um problema:** atrito em todo card; o usuário precisava lembrar de rodar de novo depois do agente.
- **resolvido como:** a pergunta saiu do menu. Quem decide o docs é o agente, no "i run" depois do Pest full com `pass` (`olie/prompts/pest-parallel.md`), e ele grava `pre-qa-docs.json` com o diff final (`implementation.md`, seção Pre-QA docs). `actions/pre-qa.sh` bloqueia com aviso se o arquivo não existir, em vez de pular o docs. Resultado: o Pre-QA roda uma vez. Sem backend, o arquivo sai logo após o checklist.

## Manager: banner com o card antes de rodar

- **problema:** o console mostrava o comando, mas não deixava claro em qual card/projeto ele ia rodar (o contexto automático torna isso menos visível).
- **por que é um problema:** rodar Pest/Gap/Destroy no card errado sem perceber.
- **resolvido como:** `manager_banner PROJECT CODE` em `lib/terminal.sh` imprime um bloco `=== Olie DOP-1182 ===` (card) ou `=== opbed ===` (projeto sem card) logo antes da execução, depois das confirmações (Close/Stop/Destroy), para que o banner não seja apagado pelo `clear` do menu. Vale para Gap, Pest, Pest Changed, Coverage, Mutation, Pre-QA, Card Spec, Open, Close, Stop e Destroy.

## Manager: ações usam o card do contexto (cwd)

- **problema:** Gap/Pest/Coverage/Mutation/Pre-QA/Card Spec/Close/Stop/Destroy pediam "Select project" + "Select card" toda vez, mesmo com o manager aberto dentro do card (ex.: olie/DOP-1877) ou do opbed.
- **por que é um problema:** repetição em todo comando e risco de rodar no card errado, já que o card em que se trabalha é óbvio pelo diretório.
- **resolvido como:** `lib/manager-context.sh` lê o cwd; se estiver sob `~/.local/share/workvm/host-cards/<project>/<id>/`, pega project/code do `meta.json` e exporta `MANAGER_CONTEXT_PROJECT/CODE` (e registra o card em `cards.tsv` se foi aberto fora do manager). O `menu` de `lib/terminal.sh` responde sozinho os menus `Select project` / `Select card` quando o contexto está entre as opções; assim nenhuma ação precisou mudar. Se a ação não lista o projeto (Pest só tem olie), o menu aparece normalmente. Confirmações de Close/Stop/Destroy continuam (No é o padrão). Open ignora o contexto (serve para abrir outro card). O título do manager mostra o contexto. Desligar: `MANAGER_CONTEXT=off ~/git/manager.sh`.

## Host-card: Card Spec no `open` (espelho restaurado)

- **problema:** `actions/card-spec.sh` chamava `workvm_host_card_mirror_card_spec`, mas a função tinha sumido de `lib/host-card.sh` (removida em `5e0f6ce`, 28/11), junto com as chamadas do `ensure`/`open`. A chamada tinha `|| true`, então falhava em silêncio: a janela do card só via README/project/media, sem `notebook/` nem `*.json` (gitignored).
- **por que é um problema:** atrito em todo card: o agente parava em “Card Spec incompleto” ou pedia MCP de novo para reconstruir a spec.
- **resolvido como:** `workvm_host_card_mirror_card_spec` restaurada (rsync `~/git/<project>/cards/<CODE>` → `worktree/git/<project>/cards/<CODE>`, sem `--delete`). Nova `workvm_host_card_refresh_card_spec` roda `bin/workvm-olie-card-dump` e depois o espelho, e é chamada no `open` antes de abrir o Cursor (só olie/locav/televisao). Falha do dump vira aviso com exit code e o open segue com o último dump. Teste isolado com dump falso: espelho inclui arquivos gitignored, dump falho não derruba o open, projetos sem funil não chamam o dump. Card Spec continua no menu principal do `manager.sh`, logo antes de Exit, para rodar à mão (o manager não tem projeto ativo, então o seletor do próprio action lista só olie/locav/televisão). O open também roda o dump para esses três.

## Host-card: clones do card em vez de `git worktree`

- **problema:** cada repo do card era um `git worktree` do clone vivo em `~/git/<project>/…`. Git prende uma branch a um único checkout: a base não podia estar na branch do card, e sem branch o card caía em `--detach` no HEAD. O `.git` do worktree apontava para o clone vivo (fora do container), e `destroy` precisava de `worktree remove` + `prune` com órfãos quando falhava.
- **por que é um problema:** atrito em todo card (branch "já em outro worktree", checkout falhando, base presa em branch de card); a janela do card ficava amarrada ao estado do clone vivo.
- **resolvido como:** `lib/host-card.sh` — `workvm_host_card_clone_repo` faz `git clone --local` da base (objetos por hardlink, disco barato), troca `origin` pela URL real (push/pull normais) e copia `info/exclude` e as `origin/*` da base (local, sem rede). Branch do card: local do clone → local da base (só não deu push) → `origin/<branch>`. Meta: `ensure_meta_clone` (detached no HEAD vivo; sync por `fetch` local + `reset`). Destroy com `remove_repo_dir`: worktree legado sai via `worktree remove`, clone via `rm -rf`. Caminhos `worktree/<repo>` não mudaram (workspace, compose e bins seguem iguais). Teste isolado com remoto bare: branch local-only e remota-only, sujeira da base não vaza, push chega no remoto, resume preserva trabalho, legado sem órfão.

## Mutation/Pest: `app` docker "unhealthy" (HEALTHCHECK nginx vs sleep infinity)

- **problema:** containers `sb-mut-*-app` e `hc-*-app` (CLI `sleep infinity`, sem HTTP) herdavam o HEALTHCHECK da imagem `olie/api-main-sandbox` (curl `localhost:${NGINX_HTTP_PORT}`). Docker marcava **unhealthy** o tempo todo. No chat, `i run` sem artefato novo + `docker ps` unhealthy era lido como Mutation/infra quebrada; o pool sandbox estava `idle` e `job run` CLI ok.
- **por que é um problema:** atrito em todo card Mutation/Coverage/Pest — falso positivo de stop-on-broken-tooling; agente remedia o artefato antigo ou pede `resolva` à toa.
- **resolvido como:** `olie/sandbox/compose.slim.yml` — `healthcheck: disable: true` no serviço `app`; no `http` (php -S :8080) HEALTHCHECK próprio `curl 127.0.0.1:8080`. `mutation-testing.md` exige confirmar `measured_at`/novo `YYYYMMDD-*` após `i run`. Recreate dos slots/app aplica o compose.

## Mutation warm pool: baseline vazia / getTestFrame null (devframe)

- **problema:** Mutation `mut-<code>-i` com `KEEP_POOL=1` gerava baseline 0-byte ou `getTestFrame() on null`. Causas em cadeia: (1) `testing-db-cache` tratava key hit + tabelas como saudável mesmo sem `frames.subdomain=devframe` (FastRefresh re-seed sem `DEVELOPMENT_FRAME` no compose slim / `.env` do sandbox → OlieDev com subdomain `""`); (2) slots em `state=failed` ainda recebiam job → `não aceita job` e log vazio; (3) `score.py` caía em “No mutate logs” em vez de apontar baseline/infra.
- **por que é um problema:** gate Mutation `needs_work` em todo card cujo pool esquentou com seed sujo ou create falhou; parece regressão de produto (getTestFrame), é infra. Host-card Pest passava (warm com seed_ok).
- **resolvido como:** `olie/sandbox/testing-db-cache.sh` — `seed_ok` (tester + `devframe`) força reimport; build com `-e DEVELOPMENT_FRAME=devframe` e valida o scratch; apply pós-import sem seed → **invalida o `.sql.gz` e rebuild 1×** (senão hit eterno em dump envenenado). `compose.slim.yml` + `write_env` + patch `phpunit` injetam `DEVELOPMENT_FRAME=devframe`. `bin/workvm-host-card-mutation` — prefer-meta do `workvm-sandbox`, drop de slots não-ready, recreate de `failed`, baseline explícita se recusar job. `lib/mutation/score.py` — baseline vazia / sem summary Pest → `blocked` com nota de infra. Sessão DOP-1137: dump `299e6463…` regenerado; pool `mut-dop-1137-0..3` ready; smoke `FunnelStepCrudTest` 80 passed.

## Pest warm: stamp==FastRefresh com schema short (sender_ref)

- **problema:** `workvm_olie_host_card_pest_warm` tratava stamp FastRefresh + seed (`tester@olie.ai`) como prova de schema saudável. O dump do testing-db-cache já tinha `medias.sender_ref` (464 migrations), mas a base/workers do card ficavam com 461 rows e **sem** a coluna; o warm não reimportava. Pest paralelo → `Unknown column 'sender_ref'` em massa (Channel/Media/Push). Contagem estrita `rows == *.php` ainda falhava no dump bom (DB 465 com migration removida do repo, disco 464) e o rebuild via `ensure_dump` quebrava no host-card (`workvm_sandbox_container_compose` / `workvm_sandbox_log` ausentes).
- **por que é um problema:** gate Pest vermelho em todo card cujo DB ficou atrás do dump/cache (rebase, import parcial, worker stamp==FR com schema velho que pulava clone). Parece bug de produto; é infra.
- **resolvido como:** sonda **disk ⊆ DB** (cada `*.php` do worktree em `migrations`; rows a mais no dump ok). Após import, exige seed **e** essa cobertura; dump incompleto → apaga e `ensure_dump` de novo. No warm do host-card, stub de `workvm_sandbox_log` + `workvm_sandbox_container_compose` apontando ao compose do card para o build não depender de sandbox_id. Se a base rebuildou, **reclona todos** os workers. `olie/sandbox/host-card-pest-db.sh`.

## Mutation/Coverage: medição usa meta worktree do card (não só ~/git)

- **problema:** manager/bins bootstrap em `$HOME/git`; `SCORE_PY`/`SHA_BIN` vinham do `ROOT` do bin. Agente edita só `…/host-cards/<project>/<id>/worktree/git` → fix de `score.py` (ou do próprio bin) no card não valia na próxima Mutation/Coverage até sync/pull do live.
- **por que é um problema:** atrito em todo card; HISTORICO antigo pedia “precisa estar no ~/git live”; viola a regra de escrever só no worktree.
- **resolvido como:** `workvm_host_card_meta_worktree` + `workvm_host_card_prefer_meta_file` em `lib/host-card.sh`. Bins `workvm-host-card-mutation` / `coverage` rebindam `SCORE_PY`/`SHA_BIN` para o worktree do card após `--project`/`--code`. Actions do manager preferem o bin em `worktree/git/bin/…` (via `bash -c` + helper). Bootstrap live ainda precisa da **lógica** prefer-meta uma vez (commit+`git -C ~/git pull --ff-only`, ou sync pontual desses paths); daí em diante editar `score.py` só no worktree basta. Artefatos continuam em XDG `project-card-manager/`.

## Mutation score: baseline “blocked” com suite verde (log `FAILED`)

- **problema:** `lib/mutation/score.py` marcava baseline `blocked` quando o log continha `FAILED` (ex.: automação `"status":"failed"`) e o Pest só imprimia `Tests: N passed` (sem `PASS`/`OK` em maiúsculas).
- **por que é um problema:** `FireProjectStepMovedAutomationTest` (e qualquer suite que logue FAILED) pulava o mutate no artefato mesmo com exit 0; falso `needs_work` / `blocked`.
- **resolvido como:** heurística passa a tratar `Tests: N passed` como verde; só bloqueia se Pest reporta `failed` ou se não há evidência de suite verde. Arquivo: `lib/mutation/score.py`. Com prefer-meta (entrada acima), o worktree do card é a fonte na medição — não precisa copiar o score para o live.

## Host-card Pest warm: checksum drift após rebase (schema stale)

- **problema:** `workvm_olie_host_card_pest_warm` só olhava seed (`tester@olie.ai`);
  após rebase com migrations novas (`push_subscriptions`, coluna `push`) o DB
  ainda tinha seed, então o warm **carimbava** o FastRefresh checksum novo no
  schema velho. Pest via `--parallel` sem `--recreate-databases` pulava
  migrate:fresh → `Table … doesn't exist` / `Unknown column 'push'`.
- **por que é um problema:** gate Pest vermelho em todo card que rebaseia
  develop com migrations (DOP-1138); parece falha de produto, é infra.
- **resolvido como:** warm compara stamp × FastRefresh atual; drift ou seed
  ausente → rebuild via testing-db-cache (ensure_dump se miss) + reclone
  workers; nunca carimba checksum novo em schema não reconstruído.
  `olie/sandbox/host-card-pest-db.sh`.

## Silent sandbox: Mutation `equivalent` não grava XDG ledger

- **problema:** ao aceitar mutantes `equivalent`, o agente escrevia
  `~/.local/share/project-card-manager/ledgers/*/mutation-ledger.md` pelo Shell;
  o footer continuava SANDBOXING (mesmo com `all`) → `Permission denied`.
- **por que é um problema:** Mutation re-media os mesmos arquivos (`fail` em vez
  de `skip_sha`); atrito em todo card que fecha com equivalents (DOP-1138).
- **resolvido como:** bridge ganhou pedidos **host** allowlisted
  (`ledger-upsert` → `bin/workvm-host-card-ledger-upsert` +
  `lib/ledger/upsert_rows.py`); CLI
  `workvm-host-card agent-host --project … --code … -- ledger-upsert …`;
  prompts Mutation/host/stop-on-broken-tooling apontam para o bridge (nunca
  `Path.write` XDG). Reiniciar o unit após meta pull:
  `workvm-host-card install-agent-bridge`.

## Testing DB cache: miss silencioso → Pest frio no Coverage

- **problema:** `testing-db-cache` só no `after_up`; miss/build falhava em soft-fail; `sync` mudava mtime e o FastRefresh migrava de novo; DB com tabelas de chave antiga não reimportava.
- **por que é um problema:** Coverage/Mutation em pool quente pagavam ~84s de migrate/seed por lote (MySQL mal saturava); dois cards em paralelo pioravam.
- **resolvido como:** ensure em `after_up` + `after_sync` + `before_job`; chave igual → dump hit, senão rebuild com flock; reimport se `applied/<db>.key` ≠ chave; restamp sempre; falha propaga (hooks sem `|| true`). Mesmo padrão replicado em Locav/Televisão (`pg_dump`, soft-fail removido).

## Manager Close: stop card + Cursor + shared se último

- **problema:** Stop só dava `compose stop` e deixava a janela Cursor e o `hc-*-data` ligados; Destroy apagava meta/worktree demais para “só fechar o dia”.
- **por que é um problema:** RAM do shared data e janelas órfãs com 0 cards em uso.
- **resolvido como:** `workvm-host-card close` + menu **Close**: derruba o stack do card, `workvm_close_cursor_workspace`, e para o `hc-*-data` quando ninguém mais do projeto precisa. Meta/worktree ficam (Open retoma). **Evoluções:** compose down + destroy mut/cov (subnets); shared baseado em runtimes Up (não meta.json) — ver entradas “Close: mut/cov…” e “Stop/Close: shared data…”.

## Mutation/Coverage manager: Locav + Televisão (warm pool)

- **problema:** `--jobs auto` e menus Mutation/Coverage do manager eram olie-only; L/T mediam no chat (`correct mutations` / sandboxes manuais) e o score usava só `develop...HEAD` (L/T usam `preview`).
- **por que é um problema:** wall-clock e tokens assimétricos vs Olie; change-set vazio em Locav/TV; Locav sandbox com `working_dir=/work` quebrava `php artisan` (API em `/work/LocavApi`).
- **resolvido como:** menus + bins aceitam `olie|locav|televisao`; `workvm_host_card_resolve_api_main` + sync `--repo` (`api-main`/`LocavApi`/`televisao-api`); default jobs 4 (olie) / 2 (L/T); score tenta `develop|preview|main|master`; compose Locav `working_dir=/work/LocavApi`; prompts L/T = “You do not measure” como Olie.

## Coverage: warm pool por lote Via (default do manager)

- **problema:** `workvm-host-card-coverage` media serial no host-card (`pest --coverage` um lote Via atrás do outro); o ORCHESTRATION já descrevia pool `N=min(lotes,4)` só no dreno/chat.
- **por que é um problema:** change-set com vários lotes Via soma wall ~N×; Mutation já era warm-pool e Coverage ficava o gargalo assimétrico.
- **resolvido como:** default `--jobs auto` = pool `cov-<code>-i` (profile mutation/PCOV, separado de `mut-*`), um lote Via por slot, `KEEP_POOL=1`; scoring/`batch-N.log` inalterados. Escape: `--jobs 1`. Env: `WORKVM_COVERAGE_JOBS`, `WORKVM_COVERAGE_KEEP_POOL`, `WORKVM_COVERAGE_SANDBOX_IDS`.

## Mutation: warm pool por arquivo (default do manager)

- **problema:** `workvm-host-card-mutation` media serial no host-card; `pest --mutate --parallel` (Pest) deixa tudo UNCOVERED; dreno por arquivo em sandboxes existia só no ORCHESTRATION/chat.
- **por que é um problema:** change-set com vários `*Test.php` demora ~N× wall; agente/manager ficam bloqueados.
- **resolvido como:** default `--jobs auto` = pool `mut-<code>-i` (min(restantes,4)), um arquivo por slot, `KEEP_POOL=1` entre medições; `after_sync`/`before_job` re-patcham `phpunit` `testing_sb_*`; jobs com `PEST_TIA_LOCALLY=0`. Bench DOP-1136: serial 191s → warm parallel 58s (~3.3×); frio sem patch 338s (evitar). Escape: `--jobs 1`.

## Shared-data: `network … not found` no open do card

- **problema:** `televisao-hc-pgsql`/`redis` (e pares em outros projetos) ficavam com NetworkID de uma bridge `hc-*-data` já apagada/recriada; `docker compose up` só tentava startar o container e falhava com `network <id> not found`.
- **por que é um problema:** open/ensure do card morria na etapa shared data; atrito recorrente após prune/recreate de rede ou reboot parcial do Docker.
- **resolvido como:** `workvm_host_card_heal_stale_network_endpoints` remove o container órfão antes do `up` (volumes intactos); wired em todos os `*/sandbox/host-card-shared-data.sh`. Sessão TV-16: recreate manual dos containers + re-open.

## Card/sandbox stack: `network … not found` no compose up (app)

- **problema:** depois de recreate da bridge `${COMPOSE_PROJECT_NAME}_sb_net` (ou attach a `hc-*-data` recriada), containers do card (`hc-*-app-1`, http, front, e2e) e do sandbox (`sb-mut-*-app-1`) guardavam NetworkID velho; `compose up` só dava start → `network <id> not found`. Heal existia só no shared-data, não no ensure/sandbox create. DOP-1138: shared-data ok, falha no up do app.
- **por que é um problema:** open do card e create do pool Mutation/Coverage quebram após prune/recreate de rede mesmo com volumes/DB intactos; atrito em todo card.
- **resolvido como:** `lib/docker-stale-network.sh` (`workvm_docker_heal_compose_stack_networks`) remove containers com endpoint órfão em `${pname}_sb_net` + shared nets; wrappers em `host-card.sh`; chamado antes do `compose up` em `*/sandbox/host-card-ensure.sh` (olie/tv/opbed/bl/fg/uuq) e em `lib/sandbox/backend-container.sh`. Sessão: rm `hc-olie-dop-1138-app-1` + re-open.

## Host-card api-main: sem `git` / pint --dirty no container

- **problema:** no `app` do host-card, `git` não existia (ou o worktree apontava `gitdir:` absoluto do clone que não estava montado); `vendor/bin/pint --dirty` e TIA falhavam.
- **por que é um problema:** atrito em todo card (Pint, Mutation, agent-docker); `Dockerfile.app` já instalava git, mas o ensure reusava `olie/api-main-sandbox:latest` velha e o compose só montava o worktree.
- **resolvido como:** ensure/rebuild da sandbox quando `Dockerfile.app` muda (label `workvm.dockerfile.sha`) ou falta o binário; `SB_API_GIT` monta `~/git/olie/api-main/.git` no mesmo path absoluto em `compose.slim.yml` (app + http); ensure/sandbox `.env` grava `SB_API_GIT`.

## fabriciogferreira Open: wait eterno por volume node_modules velho

- **problema:** host-card `fabriciogferreira` subia o container mas ficava em “aguardando Next…”; `curl` via HTTP 500 (`Module not found: react-hook-form` / `@hookform/resolvers`).
- **por que é um problema:** o volume Docker `*_frontend_node_modules` já tinha `next`, então o entrypoint pulava `npm ci`; deps novas do lock não entravam e o wait (`curl -fsS`) não aceita 500 (~6 min).
- **resolvido como:** `compose.host.yml` compara sha do `package-lock.json` com stamp em `node_modules/.hc-package-lock-sha` e re-roda `npm ci` quando diverge (mesmo padrão em `use-url-query`); wait falha cedo se o log já mostra `Module not found`. Sessão atual: recreate do volume + re-open.

## Pre-QA commitlint: captainhook sem container (cwd ≠ worktree)

- **problema:** `workvm-host-card-captainhook` só resolvia o app via `cwd`/`WORKVM_HOST_CARD_APP`; o Pre-QA setava `WORKVM_HOST_CARD_API_MAIN` mas o bin ignorava, e o manager roda fora do worktree → `no running app container` e commitlint falso-vermelho (mensagem já validada no commit).
- **por que é um problema:** Apply bloqueava PR/form URL em todo card com commits no api-main mesmo com `hc-*-app-1` no ar.
- **resolvido como:** bin deriva `hc-<id>-app-1` de `WORKVM_HOST_CARD_API_MAIN` (e de `WORKVM_HOST_CARD_ID`); Pre-QA também seta `WORKVM_HOST_CARD_ID` + `cwd=api-main`.

## Pre-QA: label `feature` inexistente no api-main

- **problema:** `label_from_branch` mapeava `feature/*` → label GitHub `feature`; `gh pr create --label feature` falhava (`'feature' not found`) e o Apply ficava `needs_work` sem URL de PR (card DOP-1138 já movido a QA/CR).
- **por que é um problema:** todo card `feature/*` no api-main (só tem `enhancement`/`bug`/…) quebrava o handoff mecânico.
- **resolvido como:** mapear `feature`/`feat` → `enhancement`, `bugfix`/`fix` → `bug`, `docs` → `documentation`; se o label ainda falhar com "not found", retry do `gh pr create` sem label.

## Pest Changed: vários `*Test.php` → Too many arguments path

- **problema:** `actions/pest-changed.sh` passa N paths para `workvm-host-card-pest` → `php artisan test --parallel`; Collision/ParaTest só aceitam um argumento `path`.
- **por que é um problema:** Pest Changed falhava em todo card com >1 `*Test.php` no diff (`Too many arguments, expected arguments "path"`), sem rodar os testes.
- **resolvido como:** com 2+ paths, o wrapper chama `vendor/bin/pest` **sem** `--parallel`/`--processes` (pest serial aceita vários arquivos); 0–1 path continua em `artisan test` com parallel.

## Mutation: `GetFunnelStatus` ⊂ `GetFunnelStatusTool` no --class scope

- **problema:** `scoped_classes_for_test` usava `base in text`, então `GetFunnelStatus` casava dentro de `GetFunnelStatusTool` e o MCP test puxava serviços/controllers HTTP; os `*CrudTest` ficavam sem `--class`.
- **por que é um problema:** Mutation falhava com centenas de UNTESTED no MCP e 0 mutações nos CRUD que de fato exercitam HTTP.
- **resolvido como:** match por word-boundary no basename; CRUD passam a `use` Controllers/Requests/Resources/Services do change-set.

## Coverage: Pest omite 100% e Via MCP×Crud fantasma

- **problema:** a tabela texto do `pest --coverage` **não lista** arquivos com 100%; batches paralelos listam a mesma classe a 0% (autoload sem execução). O merge por max via só o 0%. Além disso `FunnelStatus` ⊂ `IndexFunnelStatusesTool` ligava MCP tools a `*CrudTest`.
- **por que é um problema:** controllers/requests/resources/serviços já cobertos falhavam como 0%; o agente reescrevia testes em vão.
- **resolvido como:** score por batch só com vias relacionadas; ausência no batch relacionado = 100%; MCP app files não fuzzy-matcham `*CrudTest` sem menção explícita.

## Gap / Card Spec: case `dop-1138` vs `DOP-1138`

- **problema:** Gap falhava com `card_spec_missing` apontando `olie/cards/dop-1138` enquanto o Card Spec gravava em `DOP-1138` (UPPERCASE). `cards.tsv` podia guardar o código como o Open recebeu (minúsculo).
- **por que é um problema:** `test-gap-analysis` bloqueava em todo card aberto com case diferente do dump; Pre-QA também não achava `pre-qa-docs.json`.
- **resolvido como:** `workvm_host_card_resolve_spec_dir` (case-insensitive + prefer UPPER) em Gap; `actions/gap.sh` e `open.sh` canonicalizam UPPER para olie/locav/televisao; `load_pre_qa_docs` resolve o dir case-insensitive.

## Ledgers fora do git + card-context/pre-qa no chão

- **problema:** tabelas de pass (~115 KiB Olie + TV) ainda viviam em `prompts/ledgers/`; `card-context.md` ×3 (~13–15 KiB) e `pre-qa` Olie (~4.8 KiB) eram o próximo degrau após o platô dos triggers.
- **por que é um problema:** SCM/ruído no meta; attach acidental; policy/pre-qa ainda acima do útil.
- **resolvido como:** dados em `~/.local/share/project-card-manager/ledgers/{olie,locav,televisao}/`; bins Mutation/Coverage apontam XDG (seed header se ausente); stubs + README no git; `card-context` Olie/L/T ~2–3 KiB; `pre-qa` Olie no nível L/T (manager Apply intacto).

## Locav/Televisão: parity do slim Olie

- **problema:** L/T ainda tinham colleague/production/pre-qa/mutation/coverage/host/gates gordos e ledger TV no path de paste.
- **por que é um problema:** o platô Olie não valia nos outros funis EnterScience.
- **resolvido como:** triggers + host/gates + pre-qa + mutation/coverage enxutos; TV ledgers em `prompts/ledgers/` (depois movidos para XDG — entrada acima); anti-`@` nos índices. Depois: manager Mutation/Coverage também em L/T (entrada no topo).

## Colleague / production-review no platô

- **problema:** `colleague-review(-core)` e `production-review` ainda tinham ~6–12 KiB de prosa (MCP-auth, media, bounce) depois do slim de implement/correction.
- **por que é um problema:** pastes de QA/CR e produção gastavam o mesmo piso que o develop já tinha cortado.
- **resolvido como:** três prompts reescritos curtos (~40–50 linhas); contratos (Card Spec, bounce, gui1, e2e privado, evidência) mantidos; anti-`@` policy/ledger.

## Ledgers stub + policy host/gates/evidence enxutos

- **problema:** `mutation-ledger`/`coverage-ledger` (~50–70KiB) e módulos `host`/`gates`/`evidence` (~12–14KiB) entravam no contexto se o agente `@`-colasse ou lessse o monólito.
- **por que é um problema:** o ROI do slim de implementation sumia no paste de coverage/mutation ou ao abrir policy inteira.
- **resolvido como:** tabelas em `olie/prompts/ledgers/`; stubs no path antigo; bins upsert no data path; host/gates/evidence reescritos curtos; pastes proíbem `@` ledger/policy tree — `Read` um módulo.

## `.cursor` rules: menos alwaysApply

- **problema:** 13 rules alwaysApply (~layout 12KiB + meta-repo 7KiB) entravam em todo chat do meta/host-card.
- **por que é um problema:** tokens fixos sem relação com a tarefa (implementar card ≠ mapa de pastas).
- **resolvido como:** `layout` / `meta-repo` / recaptcha / funnel-steps / e2e-path → `alwaysApply: false` + globs; alwaysApply só guards curtos (purpose, stop-on-broken, host-card path/open, hands-off, commit-push).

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

## Merge commitado com marcadores de conflito (host-card / `open` quebrado)

- **problema:** o merge `515e3f3` (`experiment/host-cards-no-vm` → `main`) entrou com marcadores `<<<<<<< HEAD` / `=======` / `>>>>>>>` não resolvidos em 20 arquivos rastreados (`lib/host-card.sh` com 183 marcadores, `bin/workvm-host-card`, `bin/workvm-host-card-agent-bridge`, rules, `HISTORICO.md` e prompts de Olie/Locav/Televisão). Ao abrir um card o terminal mostrava `lib/host-card.sh: line 1: syntax error near unexpected token '<<<'` e `Failed to open card.`
- **por que é um problema:** `workvm-host-card` (open, ensure, destroy, list e todas as ações de card) não carregava `lib/host-card.sh`. `git status` ficava limpo, então o erro só aparecia no host, não no diff de trabalho.
- **causa:** as duas branches criaram os mesmos arquivos a partir de uma base onde eles não existiam (add/add). O `main` tinha 8 commits próprios (ex.: `ed1ac98` ensure wrapper + agent-bridge) e o experimento tinha 162 (refatoração sem VM). O Git não consegue mesclar sozinho.
- **resolvido como:** (1) código (`lib/host-card.sh`, `bin/workvm-host-card*`, `systemd/workvm-host-card-agent-bridge.service`, `.cursor/permissions.json`, rules `host-card-*`, `layout.mdc`, `stop-on-broken-tooling.mdc`) pelo lado do experimento, que é o contrato no-VM aceito em `host-cards-no-vm.md`; o `ed1ac98` continua no histórico. (2) prompts Olie/Locav/Televisão pela base modular do experimento, com o que só existia no `main` portado: regra HARD de "não consegui reproduzir" (handoff, não Pass), recusa de Pass sem triad, bounce na scoreboard, aviso de host-card em Locav/Televisão. (3) `HISTORICO.md`: união, sem perder entradas de nenhum lado (o merge com base apagaria 161 entradas do `main`). (4) ledgers de Televisão ficam como stub do experimento (linhas vivem no XDG); as linhas TV-16 do `main` seguem no commit `d0b274a`, sem migração para o XDG. (5) `bin/check.sh` aborta com mensagem clara se houver marcador de conflito commitado.

## olie-e2e: EACCES ao limpar test-results (suite não rodava)

- **problema:** `npx playwright test` no container `olie-e2e` falhava antes de qualquer teste com `EACCES: permission denied, rmdir '/app/test-results'`.
- **por que é um problema:** o gate Tests (e2e) não executava nenhum spec. O container roda como `pwuser` (uid 1000), `/app` é `root:root 755`, e `test-results`/`playwright-report` são bind mounts (`run.sh`). O Playwright apaga o `outputDir` inteiro antes do run; apagar um ponto de montagem falha, e o pai `/app` não é gravável.
- **resolvido como:** `olie-e2e/playwright.config.ts` passou `outputDir: 'test-results/artifacts'` e o reporter HTML para `playwright-report/html`. O Playwright só apaga subpastas dentro dos mounts (gravadas pelo pwuser). Validado: um spec (`auth.smoke`) passou da limpeza e gravou os artifacts em `test-results/artifacts`. As falhas que sobraram são `ERR_CONNECTION_REFUSED` em `landing-page.olie.localhost` (serviço da landing fora da stack), não mais EACCES.

## Mutation bloqueado: testing-db-cache falhava no before_job (cache key via git do meta-repo)

- **problema:** Mutation/Coverage com pool `mut-<code>-N` falhava em 0s nos três slots com `before_job failed (testing-db-cache / project hook)`. Log: `testing-db-cache: ERROR cache key falhou (git tree migrations/seeders?)`. Resultado: `blocked` nos três baselines, sem nenhum teste rodado.
- **por que é um problema:** o hook `workvm_sandbox_project_before_job` chama `workvm_olie_testing_db_cache_ensure_for_sandbox`, que calcula a chave com `git -C <sandbox>/api-main rev-parse HEAD:database/migrations`. O worktree do sandbox é cópia sem `.git`, dentro de `~/git/olie/.sandboxes/`. O git sobe a árvore e lê o meta-repo (`c72ae51`), onde `database/migrations` não existe. A chave volta vazia e o hook recusa o job. Qualquer card com Mutation/Coverage em pool ficava travado.
- **resolvido como:** `olie/sandbox/testing-db-cache.sh` passou a calcular a chave pelo conteúdo em disco (sha256 de `database/migrations/*.php` em ordem fixa + sha256 de cada seeder da closure do `TestingDatabaseSeeder`, `missing` se não existir). Não depende de `.git`, então vale para o sandbox e para o worktree do card. Mesmo conteúdo → mesma chave (validado: chave do sandbox = chave do worktree do card). A chave muda uma vez, então o primeiro job depois do fix faz rebuild do dump (~70s+ de migrate/seed).

## Mutation/Coverage bloqueado: shared data Olie "não ficou healthy a tempo" (containers `<hash>_olie-hc-*`)

- **problema:** Mutation no DOP-1136 caía duas vezes com `pool mut-<code>-* sem slots ready/idle`: os quatro slots ficavam `failed` com `shared data não ficou healthy a tempo`. O log também mostrava `host-card-shared-data.sh: workvm_host_card_heal_stale_network_endpoints: command not found`. No `docker ps`, mysql e redis estavam vivos e healthy, mas com nome `fd83c83ebf5b_olie-hc-mysql` / `aca79585c43b_olie-hc-redis`.
- **por que é um problema:** três defeitos somados travavam qualquer card Olie com pool. (1) O `.env` do `hc-olie-data` gravava `SB_HOST_DATA_INIT`/`SB_HOST_DATA_REDIS_CONF` com o path do meta que rodou o ensure; como o open roda de `~/git` e Coverage/Mutation rodam do `worktree/git` do card, cada alternância mudava o config-hash e recriava mysql/redis (o mongo, sem esse bind, nunca recriava). (2) Os slots do warm pool chamam o ensure em paralelo; o recreate concorrente falhava com `removal … already in progress` e deixava o container renomeado `<hash>_<nome>`, que o compose ainda reconhece pelo label mas `docker exec olie-hc-mysql` não acha, então o wait de healthy nunca passava. (3) No contexto sandbox (`*/sandbox/project.sh`), o shared-data é carregado sem `lib/host-card.sh`, então o heal de rede nunca rodava ("command not found").
- **resolvido como:** `olie/sandbox/host-card-shared-data.sh` copia `host-data-init/` e `redis-stack.conf` para `_shared-data/` e aponta o `.env` para essas cópias (config-hash estável, independente do meta), e serializa cp/.env/heal/`compose up` com `flock` em `_shared-data/.ensure.lock`. `lib/docker-stale-network.sh` ganhou `workvm_docker_heal_renamed_containers` (devolve o nome canônico via `docker rename`, sem downtime), chamado dentro do heal de rede, e passou a definir os wrappers `workvm_host_card_heal_*` (antes só em `host-card.sh`). Os cinco `*/sandbox/host-card-shared-data.sh` fazem source desse lib quando o wrapper não existe. Validado: o ensure em contexto sandbox renomeou os dois órfãos, recriou mysql/redis uma vez com os paths estáveis e a segunda chamada ficou só em `Running`. A troca de path recria mysql/redis uma única vez (volumes nomeados preservam os dados).

## Mutation: `pest --mutate --parallel` dentro de cada slot (score falso com `--processes` e workers frios)

- **problema:** no warm pool, o `--mutate` de cada `--class` rodava serial e era ~97% do wall da Mutation. Ligar `pest --mutate --parallel --processes=2` deu 95/95 "tested" (100%) em 4s. Corrigido isso, a nota ainda inflava (86%, 98%, 97% contra 81% serial) com timeouts e mortes falsas.
- **por que é um problema:** score falso aprova teste fraco no gate; e sem paralelo a etapa mais lenta do card ficava sem ganho.
- **causa:** (1) `pest-plugin-mutate` v4.0.1 remove `--parallel` dos argumentos dos filhos (`ParallelOption::remove()=true`) mas mantém `--processes` (`ProcessesOption::remove()=false`); o filho sai com `Unknown option "--processes"` (exit 2) e o plugin conta todo exit≠0 como mutante morto. (2) O baseline do mutate roda um único arquivo, então o ParaTest só prepara `_test_1`; o 1º filho com token 2..N migra+seeda (~72s) e o timeout por mutante é `baseline+max(5s,20%)` (~10s). Morto no meio do schema load, o DB fica sem a tabela `migrations`; o `migrate:fresh` do Laravel só faz `db:wipe` se essa tabela existe, então recarrega o dump por cima e falha para sempre (`Table 'admins' already exists`) → cada filho daquele token vira "tested". (3) Com 1.5 vCPU por slot, 2 processos não ganham tempo e geram timeouts (timeout = morto). (4) Com `PARATEST=1` o `DB_DATABASE` forçado no `phpunit.xml` não é aplicado; os filhos só acertam `testing_sb_*` porque herdam o env do processo pai. Não é o TIA (`PEST_TIA_LOCALLY=0`, sem `graph.json`, igual com `--no-tia`).
- **resolvido como:** `bin/workvm-host-card-mutation` roda `pest --parallel --mutate` com `OMP_NUM_THREADS=N` (o `CpuCoreCounter` usa `nproc`, que respeita essa env), nunca `--processes`. `N = floor(cpus do slot)-1`, teto `WORKVM_MUTATION_PROCESSES` (3); slot com <2 vCPU fica serial. O job exporta `WORKVM_SANDBOX_PARALLEL_WORKERS=N` e `olie/sandbox/testing-db-cache.sh` importa o dump em `testing_sb_*_test_1..N` (mesmo critério de chave/seed do DB principal; DB pela metade sem keyfile é recriado) e carimba o checksum do FastRefresh de cada um. `before_job` cria `/tmp/pest-hc` (o ParaTest aborta sem ele). Perfil `mutation` foi para 4 vCPU (`WORKVM_SANDBOX_MUTATION_CPUS`); afeta também o pool `cov-*`. Pool antigo de 1.5 vCPU precisa ser destruído para ganhar. Validado no DOP-1136 (slot recriado, workers frios): `UpdateProjectFunnel` 130s → 46s e `ReorderProjectFunnels` 31s → 13s de mutate, com os mesmos sobreviventes e a mesma nota do serial (81,05% e 84,75%). Custo: o 1º job de cada slot importa os N workers uma vez (~75s).

## Coverage: arquivo marcado 0% por casamento de sufixo de classe (DOP-1136)

- **problema:** o gate de Coverage reportou `app/Http/Requests/ProjectFunnelRequest.php` com 0% e linhas não cobertas (5, 7..9, 13..20...), mesmo com `UpdateProjectFunnelTest` (75 passed) executando a request. O agente foi mandado cobrir linhas que já estavam cobertas.
- **por que é um problema:** o agente escrevia testes para um falso negativo e o card ficava em `needs_work` sem motivo real. Pior, o agente perdia tempo investigando código correto.
- **resolvido como:** `lib/coverage/score.py`, `lookup_coverage`, o último fallback casava `k.endswith(class_name)`. `StoreProjectFunnelRequest` termina com `ProjectFunnelRequest`, então pegava a linha de outro arquivo. O casamento agora usa `_same_tail`, que exige fronteira de caminho ou namespace (`key == tail` ou `key` termina com `/tail`, com `\` normalizado para `/`). Validado nos logs reais do batch-3 (`ProjectFunnelRequest` → sem linha, 100%), batch-2 (linha real 75%), batch-3 (`StoreProjectFunnelRequest` → própria linha) e batch-12 (`GetProjectFunnel` → 0% real, pois o índice não é exercitado pelas Vias do arquivo).

## Host-card: stack do card não volta após reinício do Docker (`service "app" is not running`)

- **problema:** depois de o Docker parar ou reiniciar, `hc-olie-<code>-app-1`, `olie-hc-mysql` e `olie-hc-redis` ficavam `Exited` e nada os subia. O `workvm-host-card-pest` falhava com `service "app" is not running`. Só o `olie-hc-mongo` voltava, porque tem `restart: unless-stopped`.
- **por que é um problema:** o card fica inoperante sem ninguém perceber. Os wrappers de teste e cobertura assumem o stack de pé e só descobrem quando o `exec` falha, e o gate de Coverage ainda vira `needs_work` com um erro de infra, parecido com falha de teste.
- **causa:** o `app` do card e o shared data (`compose.host-card-shared-data.yml`) não têm política de restart (`no`). Só o `ensure` (`open`/`ensure`) os sobe de novo. Por isso o defeito some ao rodar o `ensure` manualmente e volta depois de um reinício do daemon.
- **resolvido como:** `lib/host-card.sh` ganhou `workvm_host_card_ensure_stack_running`. Ela verifica com `docker compose ps --status running app` e, se o app não estiver rodando, chama `workvm_host_card_ensure` (idempotente, faz `resumed=1` quando o stack já existe). `bin/workvm-host-card-pest` chama essa função antes do `exec`. Não mudei `restart:` dos containers de propósito: `unless-stopped` no card deixaria cada card de pé após reboot, e o e2e já foi desligado por esse motivo (ver acima). Validado: stack do DOP-1136 parado foi subido pelo `ensure` (mysql e redis `healthy` em ~8s, app `Up`).

## Sandbox: container parado após reinício do Docker (`FastRefresh checksum falhou após import`)

- **problema:** o `dockerd` reiniciou às 09:27 (04/12) e todos os `sb-*-app-1` ficaram `Exited (255)`, com `restart=no`. `workvm-sandbox status` seguia `idle`. Cada batch de coverage falhava em `before_job failed (testing-db-cache / project hook)` com `ERROR FastRefresh checksum falhou após import`, e o `sync` também falhava. O Pest nunca rodava.
- **por que é um problema:** o pool de coverage/mutation gastava wall-clock e não media nada. Com o scorer antigo isso virava `pass` (ver entrada abaixo).
- **causa:** o meta do sandbox não reflete o estado real do container, e nenhum caminho (`job run`, `sync`) religava o stack. O checksum do FastRefresh roda `php` dentro do container, que estava parado.
- **resolvido como:** `lib/sandbox/backend-container.sh` ganhou `workvm_sandbox_container_ensure_running`. Ela checa `compose ps -q --status running <service>`; se vazio, faz o heal de redes e `compose up -d --remove-orphans` com o profile do meta. O heal de redes saiu de `create` para `workvm_sandbox_container_heal_networks`, usado por `create` e `ensure`. `ensure` roda em `lib/sandbox/job.sh` antes do hook `before_job` e em `lib/sandbox/manager.sh` antes do hook pós-sync. Não mudamos a restart policy, pelo mesmo motivo do host-card: `unless-stopped` faria todos os cards subirem após reboot. Validado: `job run` em sandbox parado → `service app parado → compose up` → `ensure ok` → exit 0; `sync` em sandbox parado → `sync ok`; pool de coverage com 23/23 batches medidas.

## Coverage: batch que não chegou ao Pest virava 100% (falso `pass`)

- **problema:** com o sandbox quebrado (entrada acima), as 22 batches falharam antes do Pest. O scorer deu `pass` com 37 arquivos em 100% e gravou 100% no ledger (`--update-ledger`).
- **por que é um problema:** a regra "arquivo ausente no relatório = 100%" só vale quando o Pest rodou. Sem isso o gate de coverage aprova código sem medição.
- **causa:** `write_artifact_from_runs` (`lib/coverage/score.py`) tratava toda batch relacionada como medida, inclusive as que morreram antes do Pest.
- **resolvido como:** `pest_report_measured()` exige a linha `Total: N %` do relatório do Pest no log da batch. Só batches medidas contam para o 100% por ausência e para o merge global. Arquivo sem medição fica `fail`, com a mensagem "No Pest coverage report covers …". Validado offline (sem `--update-ledger`): run quebrado → 0 pass / 37 fail; run serial real → 33 pass / 4 fail, igual ao medido antes.
- **pendente (resolvido):** o ledger só recebe linhas `pass` (`update_ledger_rows`), então as linhas envenenadas pelo run falso não se corrigiam sozinhas. Ver a entrada "Ledger de coverage: reparo de linhas envenenadas" abaixo.

## Ledger de coverage: reparo de linhas envenenadas e bridge com cópia antiga (DOP-1136)

- **problema:** o run falso de 10:01 (04/12) gravou `FunnelController.php`, `ProjectFunnel.php` e `UsageService.php` em 100% no ledger de coverage. Como `update_ledger_rows` só grava linhas `pass`, essas linhas nunca se corrigiam e o alvo do ratchet ficava em 100%, impossível de atingir sem cobrir o legado. Para reparar, o `ledger-upsert` só tinha o schema de 3 colunas: aplicado ao ledger de coverage (7 colunas) reescreveria as linhas truncadas.
- **por que é um problema:** o gate de coverage ficava travado num alvo falso, e o próximo reparo manual era uma escrita direta no XDG (proibida no sandbox).
- **causa:** (1) `lib/ledger/upsert_rows.py` não tinha modo para o schema de coverage. (2) O bridge `agent-host` executa `~/git/lib/ledger/upsert_rows.py` (o `ROOT` dele é o meta instalado), não a cópia do worktree. Mudanças do card em `lib/`/`bin/` só chegam ao bridge depois de sincronizadas para `~/git`. A primeira tentativa do reparo falhou com `--rows-file is required` (versão antiga), sem gravar nada.
- **resolvido como:** `lib/ledger/upsert_rows.py` ganhou `--kind coverage --set-raw FILE=PCT [--measured-at "YYYY-MM-DD HH:MM -03"] [--note TEXTO]`. Altera só `Last measured`, `File raw` e, se houver, acrescenta a nota à coluna Notes. Valida o formato do percentual e aborta sem gravar se alguma linha não existir. `--rows-file` com `--kind coverage` passou a ser recusado, porque reescreveria as linhas de 7 colunas. O patch do worktree foi aplicado em `~/git` (mesmo commit `1de92db`, sem commit). O reparo foi feito por `workvm-host-card agent-host --project olie --code DOP-1136 -- ledger-upsert --set-raw …`: 3 linhas mudaram para 50.0% / 57.8% / 60.0% medidas em `2026-12-04 10:08 -03`. Revalidado com o scorer offline sobre o run `20261204-101858`: os alvos viram 51 / 58.8 / 61, e os três arquivos ficam `fail` pelos motivos reais (+1 ponto de ratchet), não por alvo de 100%.

## Coverage: rerun do mesmo código reprovava o ratchet (DOP-1136)

- **problema:** depois de um pool que passou e gravou o valor no ledger (`--update-ledger`), um rerun com o mesmo código exigia +1 de novo (ex.: FunnelController 52.0% → alvo 53.0%).
- **por que é um problema:** o gate não era idempotente. O card nunca fechava e o agente ficava cobrindo +1 a cada rodada.
- **causa:** `load_ledger` (`lib/coverage/score.py`) calculava `done` comparando o campo In-scope com `100%`. O writer grava `100.0%`, então `done` era sempre falso e o `skip_sha` nunca disparava para linhas novas.
- **resolvido como:** `done` agora aceita `n/a` ou qualquer valor ≥ 100 (via `parse_pct`). Com sha igual ao da linha e In-scope 100%, o arquivo vira `skip_sha` e não sobe o baseline. Validado: o plan offline marcou FunnelController, UsageService e ProjectFunnel como `skip_sha`, e o pool virou `pass` (38 `skip_sha`, 0 medidos no rerun).
- **limitação:** o sha é só do arquivo do app. Mudança só em teste não invalida o skip, então a medição anterior continua valendo até o arquivo do app mudar.
- **pendente:** `~/git/lib/coverage/score.py` ainda não tem esse fix (sync não feito).

## Coverage: métodos mortos do ProjectFunnel removidos (DOP-1136)

- **problema:** o Pint reformatou `AnalyseMainRules`, `setProjectOnStep` e `unlinkProject`. As linhas entraram no diff e o In-scope de `ProjectFunnel.php` caiu para 40%, reprovando o gate.
- **por que é um problema:** os três métodos não têm chamadores no `api-main` e usam `$project->funnel`, relação que não existe em `Project`. Testar esse código fixaria um erro, e o gate reprovava por linhas que não são do card.
- **resolvido como:** remoção dos três métodos (decisão do usuário). `ProjectFunnel.php` passou a 100% no ledger.

## Coverage: testes para FunnelController, ProjectFunnel e UsageService (DOP-1136)

- **problema:** o ratchet reprovava por +1 ponto em FunnelController (50.0 → alvo 51.0), ProjectFunnel (57.8 → 58.8) e UsageService (60.0 → 61.0).
- **resolvido como:** testes em `FunnelControllerTest` (PATCH com merge, prefixo, template, anexos, área de negócio, `sensation_amount` e `allow_execution` de step), `ProjectFunnelRepresentationTest` (helpers do modelo) e `ProjectFunnelUsageCounterTest` (limite atingido, seat cap de role type, tipo de objeto inválido). Medição por statements (clover) do batch-11: 52.04%, 62.22% e 74.29%.
- **Pint:** `--dirty` reformatou também `AvailableModelParams.php` e `GetProjectFunnelsTest.php`, que estavam fora do diff. Foram revertidos com `git checkout`.
