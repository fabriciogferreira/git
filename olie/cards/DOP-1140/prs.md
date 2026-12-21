# PRs do card

_Dumped at 2026-12-21T09:12:36-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/api-main#789

- title: DOP-1140: api-main handoff
- state: `OPEN`
- reviewDecision: `CHANGES_REQUESTED`
- branch: `feature/DOP-1140-funnel-config-unified-api`
- url: https://github.com/olie-ai/api-main/pull/789
- mergeable: `MERGEABLE`
- mergeStateStatus: `BLOCKED`

### Checks

- **lint-commits** · workflow `Conventional Commits` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50190695335/job/154786959583

- **tests (shard 1/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50190695315/job/154786959948

- **tests (shard 2/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50190695315/job/154786959807

- **tests (shard 3/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50190695315/job/154786959889

- **tests (shard 4/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50190695315/job/154786959801

- **run-phpstan** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50190695315/job/154786959447

- **complete-tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50190695315/job/154792513518

- **security/snyk (guilherme22001)** · workflow `—` · status `SUCCESS` · conclusion `SUCCESS`
  - url: https://app.snyk.io/org/guilherme22001/pr-checks/ff7bbad1-df38-4b85-b37e-5dbd6d83f7cf

### Reviews

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-12-15T12:28:13Z · review `6351019880`
- local: `resolvido` — 3º: assertShape no persist (sort_config []/malformado); asserts de etiqueta preservada; front mapeia funnel_*_in_use

Segue a revisão bloqueante sobre o que conversamos: O refactor ficou bem testado, mas a tela ainda não passa pelo execute() da API. Os persistConfiguration* repetem as regras do controller antigo, então tela e API continuam divergindo (etiqueta em uso, sort_config, etiqueta duplicada, restrição de outro funil). O objetivo do card é uma regra só. Ajusta para a tela chamar os mesmos execute(). Onde o comportamento precisar ser diferente, deixa explícito e testado.

O mesmo serve para as lógicas que for necessário alterar o comportamento ja escrito nas service, se precisar alterar minimamente o front para seguir o mesmo comportamento, ok. Lembre-se que vamos mexer mais nessa questão do front no próximo card que vc assumiu, então, aqui no front é o mínimo operacional.

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-12-21T11:58:07Z · review `6439704147`
- local: `resolvido` — 4º: save legado sem revalidar item inalterado; bloqueio/anexo/recriar etiqueta alinhados; i18n fora (DOP-1291)

## Revalidação (head 74db51df) — ainda precisa de correção

As 4 divergências do review anterior foram alinhadas: etiqueta/status em uso, `sort_config`, etiqueta duplicada e alvo de restrição em outro funil. Os cores compartilhados entre `execute()` e o persist da tela resolvem o "uma regra só" nesses pontos. Tenancy ok e CI verde.

### Bloqueante: dado legado pode impedir o funil de salvar pela tela

A cada save, a tela revalida unicidade e alvos de **todos** os itens reenviados no payload, inclusive os que não mudaram:
- `UpdateFunnelStatus::persistConfigurationStatus` → `saveWithUniqueness`
- `UpdateFunnelTag::saveWithUniqueness`
- `UpdateFunnelStep::persistConfigurationStep` → `assertUniqueName`
- `resolveTarget*` para toda restrição reenviada. O `MergePartialProjectFunnelPayload` reenvia as existentes, então o save parcial também é afetado.

A tela antiga aceitava esses dados, então eles podem existir em produção:
- **Status:** `funnel_statuses` não tem índice único e a tela não checava. Status apagado e recriado com mesmo nome/cor → como o check usa `withTrashed`, o funil passa a dar 422 em todo save (mensagem em inglês).
- **Etapas:** nomes que diferem só por maiúscula/minúscula ("Contato"/"contato").
- **Etiquetas:** mesmo nome com cor `null` (o índice único deixa NULL repetir).
- **Restrições:** alvo em outro funil do mesmo frame era aceito. Alvo numérico desconhecido era ignorado (`continue`) e agora lança erro.

Correção sugerida: validar unicidade e alvo só quando o item é novo ou o campo mudou (`isDirty('name', 'color')`, alvo alterado). Incluir teste de caracterização "funil com dado legado + salvar sem alterações = 200".

### Não bloqueantes
- `StoreFunnelStepBlocking::persistConfigurationBlockings` (`:41`) aceita etapa de outro funil do mesmo frame. O `execute()` REST já recusa ("must belong to the same funnel"). Alinhar como foi feito nas restrições.
- `StoreFunnelAttachment::persistConfigurationAttachments` (`:44`) faz o `update` sem `frame_id`. Hoje o controller cobre com `exists`, mas o método é público: somar `where('frame_id', FrameContext::getFrameId())`.
- Apagar a etiqueta X e criar outra X idêntica no mesmo save agora falha, porque a antiga só é removida depois da criação da nova.
- A chave i18n `repeated_tags_are_not_allowed` no front (#856) ficou morta. Etiqueta duplicada, `sort_config` e alvo inválido agora caem no modal genérico de `validation_errors`, com mensagens em inglês.

### Threads inline

_nenhuma_

### Comentários gerais

**fabriciogferreira** · 2026-12-15T23:42:21Z · comment `7753617714`

- local: `resolvido` — Auditoria da 2º Correção supersedida pela 3º (Bloqueantes Vinicius)

## Auditoria — review 6351019880

- `persistConfiguration*` agora reutiliza os núcleos compartilhados dos services REST (`create*` / `update*` / `assertNotInUse` / `assertUsable` / `fillConfigurationStep` / same-funnel em restrições), sem aninhar Gate/txn do `execute()` no batch da tela.
- Envelope de duplicata de etiqueta alinhado a `validation_errors` (mesmo toast genérico do front).
- Orquestração da tela (omissão no payload, batch, limites do plano) permanece explícita e coberta por Feature/characterization.
- Sem mudança de produto no olie-fronts neste card; suite privada e e2e baseline atualizados ao contrato.
- Gates: Gap ready, Coverage pass, Mutation pass, Tests pass, Typecheck empty.

**fabriciogferreira** · 2026-12-18T00:16:04Z · comment `7825508875`

- local: `resolvido` — Auditoria da 3º Correção; registro da passada anterior, sem pedido de produto

## Auditoria — 3º Correção (DOP-1140)

- Persist da tela: `assertShape` de `sort_config` alinhado ao `execute()`; rejeita `[]` / payload malformado.
- Etiqueta duplicada: asserts de preservação das tags anteriores (ExecuteAlign + Characterization).
- Mutation in-scope: Coverage / Update / StepRestriction / ExecuteAlign — ledger `pass` / `skip_sha`.
- Front mínimo: mapa `funnel_tag_in_use` / `funnel_status_in_use` + pt-BR.
- Gates: Typecheck pass (PHPStan); Tests e2e **skipped (user)** nesta saída.

## olie-ai/olie-fronts#856

- title: DOP-1140: olie-fronts handoff
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/DOP-1140-funnel-config-unified-api`
- url: https://github.com/olie-ai/olie-fronts/pull/856
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Checks

- **Lint** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/50190718951/job/154787039628

- **Lint commit messages** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/50190718951/job/154787039992

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
