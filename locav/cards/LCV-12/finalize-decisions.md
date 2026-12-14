### Decisões — Implementation

| decisão | opções | escolha | motivo |
| --- | --- | --- | --- |
| Tipo de `tokenable_id` em `personal_access_tokens` | editar migration antiga create / migration nova forward-only | migration nova (`uuidMorphs`) | LocavApi já está em produção; installs antigos não re-rodam o create. |
| Formato do token na API | cookie SPA Sanctum / Bearer `accessToken` | Bearer `data.token.accessToken` = `plainTextToken` | O front já espera esse shape; só trocamos Passport por Sanctum. |
| Tabelas `oauth_*` do Passport | manter / dropar | dropar via migration nova | Passport sai do projeto; limpeza forward-only sem editar histórico. |
