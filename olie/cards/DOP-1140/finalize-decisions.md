### Decisões — 3º Correção

| decisão | opções | escolha | motivo |
| --- | --- | --- | --- |
| UX dos slugs `funnel_tag_in_use` / `funnel_status_in_use` | Mapear slugs em `expectedWarning` + pt-BR; só exibir campo humano `error` | Mapear slugs + `request_errors` em pt-BR | Padrão já usado por outros bloqueios de negócio; toast warning estável sem mudar o formulário |
| Validação de forma do `sort_config` na tela | Só `assertUsable`; extrair `assertShape` com as mesmas `rules()` do `execute()` | `assertShape` antes de `assertUsable` em `fillConfigurationStep` | Bloqueante: `[]` e payload malformado devem falhar como no REST |
