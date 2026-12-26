### Decisões — 1º Correção

| decisão | opções | escolha | motivo |
| --- | --- | --- | --- |
| Atualizar a branch com o tip do DOP-1140 antes de corrigir | esperar o merge do #789; ingerir o tip agora | ingerir o tip agora, sem commit | o review pedia o código já corrigido do 1140; o conflito em `SaveProjectFunnelConfigurationCoverageTest.php` manteve os testes dos dois lados |
| Quem só cria funil concluir as rotas REST seguintes | manter só `create`; conceder `view.{id}` e `edit.{id}` ao criador | conceder `view.{id}` e `edit.{id}` ao criador | o POST cria o funil, mas etapas e demais partes exigem `update`; sem isso a criação fica pela metade |
