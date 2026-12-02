# Histórico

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
- **resolvido como:** `workvm-host-card close` + menu **Close**: `compose stop` do card, `workvm_close_cursor_workspace`, e se `count(meta.json)==1` no projeto → `docker compose stop` do `hc-*-data`. Meta/worktree ficam (Open retoma).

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