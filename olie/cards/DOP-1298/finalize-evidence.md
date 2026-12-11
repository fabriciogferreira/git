### Evidência — 1º Revisão produção

**Deploy:** confirmado em gui1 — sim (como: GET aninhado de checklists respondeu 200 com resource estável; o bundle de produção contém o rótulo “Listar checklists da etapa”; o agente executou `index-step-checklists-tool`)
**Setup criado:** etapas `pr-dop-1298-etapa-a` e `pr-dop-1298-etapa-b` no funil de teste `pr-DOP-1183-cascade` (criação de funil novo bloqueada pelo limite do plano); itens `pr-dop-1298-alpha`, `pr-dop-1298-beta` e `pr-dop-1298-gamma` na etapa A; item `pr-dop-1298-etapa-b-item` na etapa B; card `pr-dop-1298-card` (`P-10442`) na etapa A; agente temporário `pr-dop-1298-checklists`

| critério | URL/área | ação | esperado | observado | resultado |
| --- | --- | --- | --- | --- | --- |
| Listar checklists da etapa | gui1 funil + GET checklists | listar itens da etapa A | lista na ordem, resource com id, name, info, funnel_step_id, required, order | lista ordenada com esses campos; modal mostrou gamma, alpha e beta-edit | ok |
| Criar sem reenviar o funil | GET/POST checklists + modal | criar itens isolados | item novo entra e os demais da etapa e da etapa B permanecem | três itens na etapa A e o item da etapa B permaneceram; badge 3 e 1 no formulário | ok |
| Editar parcialmente | PATCH checklist + card | alterar só o nome de beta | nome muda; info, required e order ficam | nome virou pr-dop-1298-beta-edit; info-beta, required false e order 2 mantidos; card mostrou o nome novo | ok |
| Reordenar | PATCH reorder + modal/card | reordenar gamma, alpha, beta-edit | nova ordem persiste; reorder incompleto é rejeitado | ordem ficou gamma, alpha, beta-edit no modal e no card; reorder incompleto retornou 422 e a ordem não mudou | ok |
| Excluir de forma explícita | DELETE checklist + card/modal | excluir só gamma | só o item excluído some; os outros e a etapa B ficam | gamma sumiu do card e do modal; alpha e beta-edit ficaram; item da etapa B permaneceu | ok |
| Isolamento | rotas aninhadas | checklist de outra etapa, etapa de outro funil e GET de item | 404 no cruzamento; sem show de item | PATCH em outra etapa e DELETE de item de outra etapa deram 404; etapa de outro funil deu 404; GET de item deu 405 | ok |
| Agente e rótulos | agente de IA + bundle gui1 | listar checklists pelo agente e conferir rótulo | agente lista os mesmos itens; front expõe o rótulo da tool | agente chamou index-step-checklists-tool e devolveu gamma, alpha e beta-edit com o mesmo resource; bundle contém “Listar checklists da etapa” | ok |
