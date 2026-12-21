### Evidência — 1º QA/CR pelo Fabrício G. Ferreiraa

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | falhou (26 failed / 197 passed / 13 skipped; 2 flaky). Troca de aba do Markdown ficou flaky; contraste do aviso não achou o campo na suíte completa |
| tsc | falhou (install do management: EACCES em node_modules; vue-tsc não rodou) |
| lint | falhou (mesmo EACCES; yarn lint não rodou) |
| contraste | ok claro+escuro no diálogo de respostas não salvas |
| feedback | loading ok (etiqueta sem skeleton); erro de API n/a neste fluxo |
| comportamento | falhou (troca de aba do projeto pode sair sem aviso e perder o Markdown não salvo) |
| gap | Tests to add: rascunho imediato; fechar modal; sair do Caderno; Cancelar; Atualizar |
| coverage | n/a (sem backend) |
| mutation | n/a (sem backend) |
| tests | needs_work (front lint error; suíte privada fail) |
| typecheck | error (mesmo EACCES; vue-tsc não rodou) |
