### Decisões — 4º Correção

| decisão | opções | escolha | motivo |
| --- | --- | --- | --- |
| Unicidade e alvo no save da tela | Revalidar todos os itens reenviados; revalidar só item novo ou campo alterado | Revalidar só o novo ou alterado | Dado legado que a tela antiga aceitava precisa continuar salvando; `execute()` REST permanece estrito |
| Bloqueio de etapa de outro funil | Recusar sempre; recusar só bloqueio novo e manter o legado reenviado | Recusar o novo e manter o legado reenviado | Alinha a regra nova ao REST sem impedir save de funil que já tinha o bloqueio |
| i18n de `validation_errors` / chave morta | Traduzir agora; deixar para DOP-1291 | DOP-1291 | O card seguinte troca a UI para REST aninhado; aqui o front fica no mínimo operacional |
