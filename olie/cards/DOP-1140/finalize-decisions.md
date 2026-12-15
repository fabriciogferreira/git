### Decisões — 1º Correção

| decisão | opções | escolha | motivo |
| --- | --- | --- | --- |
| Semântica da tela vs `execute()` REST | Manter regras frouxas do `persist*`; alinhar aos `execute()` | Alinhar aos `execute()` (núcleo compartilhado) | Review bloqueante: uma regra só (etiqueta em uso, duplicata, `sort_config`, restrição same-funnel) |
| Como unificar sem aninhar Gate/txn | Todo `persist*` chama `execute()` cru; núcleo compartilhado chamado por ambos | Núcleo compartilhado (`createTag`/`assertNotInUse`/`assertUsable`/`resolveTarget*`/`saveWithUniqueness`/`fillConfigurationStep`) | `execute()` é a fachada REST; o monólito da tela continua orquestrando o batch |
| Envelope de etiqueta duplicada | Manter `repeated_tags_are_not_allowed`; adotar `validation_errors` do `execute` | `validation_errors` | Mesma regra do REST; toast genérico do front já cobre |
| Front produto neste card | Ajuste mínimo no management; só asserts e2e | Só suite privada e2e; zero mudança no olie-fronts | Front mínimo operacional; troca de rotas fica no DOP-1291 |
| Orquestração que pode diferir | Forçar 1:1 com REST em omissão/PATCH/`objects_above_limit`; manter orquestração da tela se explícita | Manter omissão no payload, batch e limites do plano | Review: diferença de orquestração ok se testada; regra de negócio não |
