### Decisões — 1º Correção

| decisão | opções | escolha | motivo |
| --- | --- | --- | --- |
| Selenium no compose | manter / remover | remover | A aplicação não usa Selenium. |
| Redis e Meilisearch no compose | manter / remover | remover | Não há uso de Redis nem de Meilisearch no sistema. |
| Mailpit no compose | manter / remover | remover | O envio de e-mail passa pelo microserviço, sem Mailpit. |
| Checagem de cache no health | manter / remover | remover | Não há uso de `Cache::` no sistema. |
| Pasta do front no compose | `locav-front` / `LocavFront` | `LocavFront` | O clone do repositório chega como `LocavFront`. |
