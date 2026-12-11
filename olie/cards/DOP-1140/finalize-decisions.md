### Decisões — Implementation

| decisão | opções | escolha | motivo |
| --- | --- | --- | --- |
| Exclusão por omissão no save da tela | Manter a exclusão por omissão no orquestrador; o front passa a enviar exclusões explícitas | Manter a omissão no orquestrador, com exclusões explícitas nos serviços | A tela atual omite itens para excluí-los, e o contrato HTTP precisa permanecer o mesmo. |
| Semântica de exclusão da tela | Preservar forceDelete de etiquetas e status omitidos e o soft delete de etapas omitidas; adotar o soft delete dos serviços novos | Preservar a semântica atual da tela | A refatoração não deve mudar o que a tela já grava. |
| Base da branch do card | Partir só do develop; partir do develop atualizado e incorporar as pontas de DOP-1139 e DOP-1306 | Criar a branch a partir do develop atualizado e incorporar as pontas atuais de feature/DOP-1139-step-restrictions e feature/DOP-1306-manage-step-assistants | O save unificado depende das restrições de etapa e dos assistentes dessas entregas. |
