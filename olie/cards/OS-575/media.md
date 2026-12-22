# Media — OS-575

_filter=default · 149 items_

## 01a29e39-6951-7299-b482-dc0fff8c30dc

- at: `2026-12-22T14:48:12.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a29dc5-1b68-730e-8da9-fa31231f12a6

- at: `2026-12-22T12:41:10.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>35</s> para <b>36</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a29da4-93e9-7122-911e-d7d03e0eedae

- at: `2026-12-22T12:05:38.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a29b0d-f47f-7344-90a8-2c38496b8788

- at: `2026-12-22T00:01:52.000000Z`
- by: —
- type: `1`

[[olie-fronts](https://github.com/olie-ai/olie-fronts)] [OS-575 S: Campos de Texto em formulário sendo "limpos"](https://github.com/olie-ai/olie-fronts/pull/855) recebeu uma revisão 

## Validação (head 54f8c038): precisa de correção

O ponto do QA anterior melhorou: ao digitar e trocar de aba do projeto, o aviso apareceu nas 91 tentativas em que o texto entrou no editor. Adicionar etiqueta e voltar de outra aba do navegador mantêm o texto, e não há aviso falso quando nada mudou.

Os dois pontos abaixo foram reproduzidos na tela, 2 de 2 vezes cada.

### Bloqueantes

**1. Marcar um item do checklist apaga o texto não salvo, sem aviso**
- Cenário: aba Formulários, em etapa com checklist. Editar o Markdown sem salvar e marcar um item. O formulário fecha e o texto se perde.
- Causa: `StepChecklists.vue:120` chama `updateProjectHandler(true)`, que zera o projeto em `ProjectDetails.vue` e desmonta o formulário. É o mesmo problema que foi corrigido na etiqueta.
- Pelo código, avançar ou voltar etapa (`ProjectFunnelDetailsSection.vue:78`) faz a mesma chamada. Esse caso não foi testado na tela.
- Correção: usar `false` no checklist. Ao mudar de etapa, confirmar as alterações pendentes antes de mover.

**2. Voltar à aba do navegador com erro na busca das respostas derruba o editor**
- Cenário: editar o Markdown sem salvar, ir para outra aba e voltar com a API respondendo erro. O editor vira alerta. Se a próxima busca der certo, o texto volta, mas trocar de aba do projeto não avisa mais e ele se perde.
- Causa: `v-if="isError"` em `PivotAnswersForm.vue` vale mesmo durante a edição.
- Correção: não trocar o formulário pelo alerta enquanto `isEditing`, e manter o rastreio das alterações.
- Pode ser a causa do relato original do cliente, mas isso não foi comprovado.

### Não bloqueante
- Ao digitar até uns 100 ms depois de abrir a edição, o foco pula para o botão Negrito e algumas teclas se perdem. Focar direto a área de texto resolve.

## 01a29b0d-ebe3-72ca-9410-e150039f04e3

- at: `2026-12-22T00:01:50.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

<u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz> voltando pra correção. Etiqueta e troca de aba ficaram certas, mas testando na tela ainda perde texto em 2 casos:
- Marcar um item do checklist com texto não salvo fecha o formulário e perde tudo, sem aviso
- Voltar pra aba do navegador com a API dando erro troca o editor por um alerta, e depois disso o aviso para de funcionar

Detalhes no review: https://github.com/olie-ai/olie-fronts/pull/855

## 01a29b0d-ea60-70bc-85a7-e1a85519f8f5

- at: `2026-12-22T00:01:50.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a29905-7514-7375-8e68-ff25c0da25f8

- at: `2026-12-21T14:33:21.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a29905-7162-701a-90cc-f95d04195599

- at: `2026-12-21T14:33:20.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a298fc-03f3-7307-9ec3-0626a1617f0a

- at: `2026-12-21T14:23:02.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 79</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a298f1-ae6e-733e-be51-45e6e8999dbd

- at: `2026-12-21T14:11:45.000000Z`
- by: Vinicius Cruz
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/AgrMb9KO5nmfRJWoQNep6FxcLhaGv0IYDPsd-screencast-from-2026-12-21-10-52-59.webm`

## 01a298e6-b30c-71ed-af02-85f657276da4

- at: `2026-12-21T13:59:45.000000Z`
- by: Vinicius Cruz
- type: `1`

- Eu corrigi um problema que acontece no campo de formatação do formulário que acontecia quando eu fazia uma alteração e desfazia ela com ctrl + z, depois de desfeita a alteração o aviso ainda estava aparecendo quando trocava de aba. Agora quando uma alteração é desfeita o aviso não aparece mais
- Fiz uma melhoria de ui adicionando o nome do formulário no aviso e uma melhoria no botão de cancelar do formulário



Sobre o problema encontrado eu não consegui reproduzir, fiz um vídeo tentando reproduzir (obs: essa gravação foi feita antes de ter aplicado a correção do outro problema):

## 01a298ad-dd46-70d8-bff1-080590effe0c

- at: `2026-12-21T12:57:40.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a298ad-dbb8-70a7-8f6d-bef0ab735ae4

- at: `2026-12-21T12:57:40.000000Z`
- by: —
- type: `1`

Campo <b>Revisor</b> alterada de <s>vazio</s> para <b>Fabrício G. Ferreiraa</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a298ad-d9f2-7394-bc7c-db9bdaa9d488

- at: `2026-12-21T12:57:40.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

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

## 01a298ac-c29f-73b3-a59d-bbfaf485f9cd

- at: `2026-12-21T12:56:28.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

QA/CR — pontos encontrados

O texto não salvo no campo Markdown do formulário pode ser perdido ao trocar de aba do projeto.

Como reproduzir:
1. Abrir um projeto, ir em Formulários e editar um campo de texto livre (Markdown).
2. Clicar no editor e começar a digitar logo em seguida, sem esperar.
3. Trocar para outra aba do projeto, por exemplo Caderno.

Esperado: o aviso de respostas não salvas aparece e o usuário permanece no formulário, ou pode salvar, descartar ou continuar editando.

Observado: em várias tentativas a troca de aba ocorre sem aviso e o rascunho some. Se a digitação começa um pouco depois de abrir o editor, o aviso aparece e o rascunho permanece.

O cenário de voltar de outra aba do navegador manteve o texto quando o rascunho ainda era tratado como alteração. Adicionar etiqueta também manteve o rascunho, sem recarregar a tela em skeleton.

O botão Cancelar descarta a edição. O Caderno avisa ao sair com alterações não salvas. O diálogo de respostas não salvas ficou legível no tema claro e no escuro.

Testes esperados

1. Digitar no Markdown imediatamente após abrir a edição e trocar de aba do projeto. Esperado: o aviso de respostas não salvas aparece e o rascunho permanece. Hoje isso falha em parte das tentativas.
2. Fechar o modal do formulário pelo X, pelo Esc ou clicando fora, com respostas alteradas e ainda não salvas. Esperado: o aviso aparece antes de descartar.
3. Alterar uma página do Caderno sem salvar e trocar de aba do projeto. Esperado: o aviso de alterações não salvas aparece; Continuar editando mantém o texto.
4. Editar o Markdown, clicar em Cancelar. Esperado: o rascunho é descartado e o formulário volta à resposta salva.
5. Editar o Markdown sem salvar e clicar em Atualizar nas respostas. Esperado: o rascunho permanece.
6. Voltar de outra aba do navegador com Markdown ainda não salvo. Esperado: o texto permanece.
7. Adicionar uma etiqueta no projeto com Markdown ainda não salvo. Esperado: o texto permanece e a tela não some em skeleton.
8. Reexecutar a suíte de testes do front depois da correção. Esperado: lint e checagem de tipos do management concluem; os testes de formulário, Caderno e aviso de respostas não salvas passam.

## 01a2989d-d910-7039-ba20-8b8b6edceb70

- at: `2026-12-21T12:40:11.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>34</s> para <b>35</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a29376-9a67-70a4-9f8b-aeb8309961b5

- at: `2026-12-20T12:39:13.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>33</s> para <b>34</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a28e4f-5541-7321-a10a-fc580d185caa

- at: `2026-12-19T12:38:13.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>32</s> para <b>33</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a28928-15ba-739f-abf9-86ac8b68642f

- at: `2026-12-18T12:37:15.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>31</s> para <b>32</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a28898-571f-70c0-9199-ff0f50ff1fd9

- at: `2026-12-18T10:00:14.000000Z`
- by: —
- type: `1`

<u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>, este item precisa de atenção pois resta 1 dia para finalizar o sprint atual.

## 01a28431-da9f-716f-a3ae-2279b18b4cd9

- at: `2026-12-17T13:29:49.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a28400-c144-7275-8da4-62da80096ce2

- at: `2026-12-17T12:36:11.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>30</s> para <b>31</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a27fce-8c18-726f-b2d1-2e30a27ff77c

- at: `2026-12-16T17:02:52.000000Z`
- by: Vinicius Cruz
- type: `1`

Não consegui reproduzir o cenário em que alternar entre abas do navegador apaga o texto do campo Markdown. Se acontecer de novo, peço que registrem os passos, o navegador usado e, se possível, um vídeo.

Para reduzir o risco de perda de alterações, formulários e páginas do Caderno agora avisam quando há alterações não salvas e o usuário tenta:

- trocar de aba do projeto ou sair da página;
- fechar o modal de formulários (pelo X, pelo Esc ou clicando fora).

O aviso permite salvar, descartar as alterações ou continuar editando. Ele só aparece se algo foi alterado de fato.

Na edição do formulário, também foi incluído um botão "Cancelar", que descarta a edição e volta às respostas salvas.

Ao recarregar a página ou fechar a aba do navegador, aparece a confirmação nativa do navegador. Ela permite ficar ou sair, mas não oferece a opção de salvar: é uma limitação dos navegadores.

## 01a27f3d-a39b-70f6-8f30-14da51bb8a2d

- at: `2026-12-16T14:24:35.000000Z`
- by: —
- type: `1`

Campo <b>Precisa atualizar a documentação do api-main no Postman?</b> alterada de <s>vazio</s> para <b>Não</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a27f3d-998c-7130-8061-c106215885af

- at: `2026-12-16T14:24:33.000000Z`
- by: —
- type: `1`

Marcado o checklist <b>Pull Request criado</b> da etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a27f3b-86c0-70c6-b8be-2c575d1ef356

- at: `2026-12-16T14:22:17.000000Z`
- by: —
- type: `1`

[develop ⬅ bugfix/OS-575-prevent-form-text-loss] [OS-575 S: Campos de Texto em formulário sendo "limpos"](https://github.com/olie-ai/olie-fronts/pull/855) foi aberto no GitHub pelo usuário [@viniciusrvcruz](https://github.com/viniciusrvcruz) no repositório [olie-fronts](https://github.com/olie-ai/olie-fronts)


Conteúdo: N/A

## 01a27f3b-8394-732e-b529-6c69fcd0e8b4

- at: `2026-12-16T14:22:16.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>vazio</s> para <b>|  | prs |
| --- | --- |
| olie-fronts | https://github.com/olie-ai/olie-fronts/pull/855 |</b>. Ação de: Aplicação n8n olietech

## 01a27ed9-8094-70f6-b7d2-a6b8d2ae527c

- at: `2026-12-16T12:35:13.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>29</s> para <b>30</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a279b2-3e62-7328-8eed-ac6180ee5835

- at: `2026-12-15T12:34:14.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>28</s> para <b>29</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a27998-7e42-713b-bc35-7f0b7d273cf1

- at: `2026-12-15T12:06:06.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a2748a-f68a-72cc-9a6d-75fa11877db8

- at: `2026-12-14T12:33:13.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>27</s> para <b>28</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a27463-3253-72a8-a617-05f2d391820a

- at: `2026-12-14T11:49:47.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 78</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a26f63-ac4a-7280-8173-fe58ed695fa6

- at: `2026-12-13T12:32:12.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>26</s> para <b>27</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a26a3c-5f5c-732c-aceb-c6ba6cf3aab0

- at: `2026-12-12T12:31:11.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>25</s> para <b>26</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a26515-28e7-728f-937c-1aaeeaf63dcf

- at: `2026-12-11T12:30:15.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>24</s> para <b>25</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a25fed-d345-72ef-b02c-cce4337fa807

- at: `2026-12-10T12:29:11.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>23</s> para <b>24</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a25ac9-73af-735f-aa89-c38d880a4e9b

- at: `2026-12-09T12:31:21.000000Z`
- by: —
- type: `1`

Desvinculado do grupo <b>[OLIE] Sprint 78</b>. Ação de: Sistema. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a25ac9-7283-7233-a41b-caae2e7f11a3

- at: `2026-12-09T12:31:21.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a25ac9-3070-73d2-8c0c-f03051938db7

- at: `2026-12-09T12:31:04.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a25ac6-8407-71e3-83f7-68de1bee0304

- at: `2026-12-09T12:28:09.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>22</s> para <b>23</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a2559f-4de8-72fd-9f09-2dc12c92fdb4

- at: `2026-12-08T12:27:13.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>21</s> para <b>22</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a25078-03ec-72b4-83de-8c09c13df060

- at: `2026-12-07T12:26:12.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>20</s> para <b>21</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a2505b-d688-70f6-ae8e-ffa10289d9bb

- at: `2026-12-07T11:55:25.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 78</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a24b50-c07e-7258-931c-43e2ac86d7ad

- at: `2026-12-06T12:25:13.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>19</s> para <b>20</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a24629-7c4e-7395-81c3-d5d2c85957fd

- at: `2026-12-05T12:24:13.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>18</s> para <b>19</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a24102-37a2-708b-b601-d8af333bd0b0

- at: `2026-12-04T12:23:14.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>17</s> para <b>18</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a2407f-3790-7204-8b29-6f761c53c60e

- at: `2026-12-04T10:00:08.000000Z`
- by: —
- type: `1`

, este item precisa de atenção pois resta 1 dia para finalizar o sprint atual.

## 01a23bda-ecd9-7378-bb00-1363f0adbf47

- at: `2026-12-03T12:22:12.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>16</s> para <b>17</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a236b3-ab84-72b4-b6e3-ba27933bde60

- at: `2026-12-02T12:21:14.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>15</s> para <b>16</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a2318c-5dd0-7366-98fd-3f64cce1b03c

- at: `2026-12-01T12:20:12.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>14</s> para <b>15</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a22c65-1ba4-7187-abfd-15224b315857

- at: `2026-11-30T12:19:13.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>13</s> para <b>14</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a2273d-d624-7305-a6b8-7b09322615b3

- at: `2026-11-29T12:18:13.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>12</s> para <b>13</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a22216-8c33-70da-ace9-ffe06eaa7e39

- at: `2026-11-28T12:17:12.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>11</s> para <b>12</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a21cef-56f2-72c8-a8b5-a00d665bb7bb

- at: `2026-11-27T12:16:17.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>10</s> para <b>11</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a217c7-f7b9-734b-a1cf-76f1213cd3d0

- at: `2026-11-26T12:15:10.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>9</s> para <b>10</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a212a0-b3a0-72d0-a4d9-70aa4b3bcf16

- at: `2026-11-25T12:14:11.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>8</s> para <b>9</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a20d79-6eb7-7376-b1e7-450dbc6691cc

- at: `2026-11-24T12:13:11.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>7</s> para <b>8</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a20852-29f1-70cd-a6d3-e3275927014d

- at: `2026-11-23T12:12:12.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>6</s> para <b>7</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a20841-5065-710c-b647-0cd287e330cc

- at: `2026-11-23T11:53:47.000000Z`
- by: —
- type: `1`

Campo <b>Branch</b> alterada de <s>vazio</s> para <b>bugfix/OS-575-prevent-form-text-loss</b>. Ação de: Sistema

## 01a20841-4fd5-72f4-b4b1-6998b73ab7e1

- at: `2026-11-23T11:53:47.000000Z`
- by: —
- type: `1`

[Gerador de branch] bugfix/OS-575-prevent-form-text-loss

## 01a20841-2f3c-7015-a80f-f33a35d0917f

- at: `2026-11-23T11:53:39.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 77</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20841-2eba-7343-abc3-643dd9ad10c2

- at: `2026-11-23T11:53:39.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20841-2e52-72f2-b7da-ed2f2cd67844

- at: `2026-11-23T11:53:39.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a20841-2aa8-73ac-9342-cb12433f318e

- at: `2026-11-23T11:53:38.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>3</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a2032a-dce7-7366-b0ae-44f1d0809490

- at: `2026-11-22T12:11:10.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>5</s> para <b>6</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a1fe03-a0c4-7111-b3a2-67dc4765b1a5

- at: `2026-11-21T12:10:13.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>4</s> para <b>5</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a1f8dc-51bb-716f-8edf-d8efcd777799

- at: `2026-11-20T12:09:10.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>3</s> para <b>4</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a1f3b5-10f1-71de-8f5a-3c048eb50492

- at: `2026-11-19T12:08:12.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>2</s> para <b>3</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a1ee8d-c910-712c-8054-5dcf8353fb11

- at: `2026-11-18T12:07:11.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>1</s> para <b>2</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a1e966-877b-7211-97d6-d562097ad4ba

- at: `2026-11-17T12:06:13.000000Z`
- by: —
- type: `1`

Campo <b>Dias em andamento</b> alterada de <s>vazio</s> para <b>1</b>. Ação de: Sistema. Automação: #678 - Olie - Suporte-Em andamento

## 01a1e440-04cc-7382-831b-0b301643bc17

- at: `2026-11-16T12:06:03.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

Este&nbsp;item&nbsp;entrou&nbsp;no&nbsp;funil&nbsp;de&nbsp;desenvolvimento&nbsp;da&nbsp;Olie&nbsp;através&nbsp;de&nbsp;uma&nbsp;solicitação&nbsp;externa,&nbsp;entrada&nbsp;por:&nbsp;Fabrício G. Ferreiraa.&nbsp;O&nbsp;item&nbsp;foi&nbsp;incluído&nbsp;diretamente&nbsp;no&nbsp;backlog,&nbsp;pois&nbsp;será&nbsp;planejado&nbsp;nos&nbsp;próximos&nbsp;sprints.

## 01a1e440-0497-725e-bf75-b1d330e388e6

- at: `2026-11-16T12:06:03.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>. Automação: #465 - Dev - Olie Principal-Backlog

## 01a1e440-0402-7266-b78e-5cc00c9ddf14

- at: `2026-11-16T12:06:03.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Backlog</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>. Automação: #409 - Olie - Suporte-Em andamento

## 01a1e440-0379-7002-b226-532c6a244ac7

- at: `2026-11-16T12:06:02.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>. Automação: #409 - Olie - Suporte-Em andamento

## 01a1e440-0247-739a-ba63-b9bdce11814c

- at: `2026-11-16T12:06:02.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Olie - Suporte</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a1e43f-e759-7298-9665-8f03b41a36aa

- at: `2026-11-16T12:05:55.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

Foi colocado como melhoria, mas é um bug, então coloquei a etiqueta de bug

## 01a1e43f-5b41-73c9-82f4-ac8235ee7122

- at: `2026-11-16T12:05:19.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Bug - Mapeado</b> do funil <b>Olie - Suporte</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a1e43e-bcfe-7182-9765-dc96f34ca329

- at: `2026-11-16T12:04:39.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Classificação</b> do funil <b>Olie - Suporte</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a1e436-f564-71cd-b600-7f1fc74f6667

- at: `2026-11-16T11:56:09.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>65</s> para <b>66</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e3ff-1954-73e3-addd-18b48a1be321

- at: `2026-11-16T10:55:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>64</s> para <b>65</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e3c7-3db5-7240-822d-8ef81c0660ba

- at: `2026-11-16T09:54:07.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>63</s> para <b>64</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e38f-676d-7321-b322-10f225bb0548

- at: `2026-11-16T08:53:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>62</s> para <b>63</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e357-8d30-7041-8c29-b06e806ac19d

- at: `2026-11-16T07:52:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>61</s> para <b>62</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e31f-b14c-72e5-b573-eb7dc53fea77

- at: `2026-11-16T06:51:07.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>60</s> para <b>61</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e2e7-dac8-7208-b018-16a5fddce36c

- at: `2026-11-16T05:50:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>59</s> para <b>60</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e2b0-0222-7060-9ab1-fd13de84dd7f

- at: `2026-11-16T04:49:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>58</s> para <b>59</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e278-2aa9-73df-8b7a-703776e7cbc1

- at: `2026-11-16T03:48:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>57</s> para <b>58</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e240-527d-72fc-8ddd-a503a01035f6

- at: `2026-11-16T02:47:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>56</s> para <b>57</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e208-7a99-7349-8e79-7fd75c68a491

- at: `2026-11-16T01:46:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>55</s> para <b>56</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e1d0-a43c-7198-b208-83f70f9bc24b

- at: `2026-11-16T00:45:09.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>54</s> para <b>55</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e198-cd96-7093-a8b7-2250cfde5fbb

- at: `2026-11-15T23:44:10.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>53</s> para <b>54</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e160-f0b9-7120-ac60-4209900510ca

- at: `2026-11-15T22:43:09.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>52</s> para <b>53</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e129-1960-70b1-b58d-f5f390cae5ba

- at: `2026-11-15T21:42:09.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>51</s> para <b>52</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e0f1-3bf9-721a-97a1-1e7df27ae3a9

- at: `2026-11-15T20:41:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>50</s> para <b>51</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e0b9-6274-7300-a309-36e8ebdfcfc7

- at: `2026-11-15T19:40:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>49</s> para <b>50</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e081-8a0f-71a3-a2ed-5250e6cda127

- at: `2026-11-15T18:39:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>48</s> para <b>49</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e049-b63c-731d-9025-60c72dcb657e

- at: `2026-11-15T17:38:09.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>47</s> para <b>48</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1e011-da38-72b8-adba-01f00440483a

- at: `2026-11-15T16:37:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>46</s> para <b>47</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1dfd9-ff8f-70f4-baa7-d2ed8db38df8

- at: `2026-11-15T15:36:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>45</s> para <b>46</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1dfa2-2640-7131-94d9-5569632b65f8

- at: `2026-11-15T14:35:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>44</s> para <b>45</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1df6a-4c84-7394-9800-9621a605aba2

- at: `2026-11-15T13:34:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>43</s> para <b>44</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1df32-78f5-7384-a30e-dc561d5f1767

- at: `2026-11-15T12:33:09.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>42</s> para <b>43</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1defa-a0cf-7206-983b-2ecb7994bc93

- at: `2026-11-15T11:32:09.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>41</s> para <b>42</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1dec2-c608-73c5-9a40-1fcf4b2e1a5a

- at: `2026-11-15T10:31:09.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>40</s> para <b>41</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1de8a-e9f6-7010-8995-2e21006f3626

- at: `2026-11-15T09:30:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>39</s> para <b>40</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1de53-0f64-7228-b1a8-461e4f359ded

- at: `2026-11-15T08:29:07.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>38</s> para <b>39</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1de1b-39b2-707a-8340-912e0bf84a8b

- at: `2026-11-15T07:28:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>37</s> para <b>38</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1dde3-5c7f-7251-95bd-0172f9bc9886

- at: `2026-11-15T06:27:07.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>36</s> para <b>37</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1ddab-8c18-73a6-9f26-ba32d02f747a

- at: `2026-11-15T05:26:09.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>35</s> para <b>36</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1dd73-acac-709c-88f8-1b1a9bb15e9f

- at: `2026-11-15T04:25:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>34</s> para <b>35</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1dd3b-d656-71d6-b391-97c1bb3a36f9

- at: `2026-11-15T03:24:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>33</s> para <b>34</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1dd03-fcd7-72cb-9511-f6e787f6b996

- at: `2026-11-15T02:23:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>32</s> para <b>33</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1dccc-2314-7101-be6f-68688a5b3610

- at: `2026-11-15T01:22:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>31</s> para <b>32</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1dc94-4bac-73cb-985b-a25eee3f30c3

- at: `2026-11-15T00:21:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>30</s> para <b>31</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1dc5c-6fe7-70db-8b60-e3c752ed9205

- at: `2026-11-14T23:20:07.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>29</s> para <b>30</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1dc24-987d-7044-abe7-9aae7e95ef88

- at: `2026-11-14T22:19:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>28</s> para <b>29</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1dbec-c02d-7236-9109-7a2011fe83c9

- at: `2026-11-14T21:18:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>27</s> para <b>28</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1dbb4-e5fb-70ca-af2f-e3c8654f114f

- at: `2026-11-14T20:17:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>26</s> para <b>27</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1db7d-13bc-701b-a79e-db105e44c2f0

- at: `2026-11-14T19:16:09.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>25</s> para <b>26</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1db45-33c9-70a4-9427-53e83c7419a2

- at: `2026-11-14T18:15:07.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>24</s> para <b>25</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1db0d-5e35-71a5-972f-9a8752da2369

- at: `2026-11-14T17:14:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>23</s> para <b>24</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1dad5-8759-7335-b81d-6614ec850531

- at: `2026-11-14T16:13:09.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>22</s> para <b>23</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1da9d-ab88-7181-aa20-81a2112c583f

- at: `2026-11-14T15:12:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>21</s> para <b>22</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1da65-d277-70e4-9470-e4c45f2e33a7

- at: `2026-11-14T14:11:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>20</s> para <b>21</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1da2d-fbf4-73de-986a-b9d044e786a3

- at: `2026-11-14T13:10:09.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>19</s> para <b>20</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d9f6-214f-7306-9afe-b83019ce18a4

- at: `2026-11-14T12:09:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>18</s> para <b>19</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d9be-44f5-7319-8052-4c05cdbd61e6

- at: `2026-11-14T11:08:07.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>17</s> para <b>18</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d986-6feb-7322-956e-c5cce551ed59

- at: `2026-11-14T10:07:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>16</s> para <b>17</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d94e-9894-71d8-9a82-db644a1f3ac4

- at: `2026-11-14T09:06:09.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>15</s> para <b>16</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d916-c646-70f0-b36b-72bdaf6d2688

- at: `2026-11-14T08:05:10.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>14</s> para <b>15</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d8de-e2b4-729c-9133-4d62f05cfd98

- at: `2026-11-14T07:04:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>13</s> para <b>14</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d8a7-0e97-7357-94ee-3ee36f305ead

- at: `2026-11-14T06:03:09.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>12</s> para <b>13</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d86f-33d7-71b7-ac40-f17e8c15a24b

- at: `2026-11-14T05:02:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>11</s> para <b>12</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d837-5b54-72aa-8bea-f99eb7069427

- at: `2026-11-14T04:01:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>10</s> para <b>11</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d7ff-8d38-7310-8431-ad9387cf84c7

- at: `2026-11-14T03:00:11.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>9</s> para <b>10</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d7c7-a62e-73bf-bf74-898c8b2bdf87

- at: `2026-11-14T01:59:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>8</s> para <b>9</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d78f-ce73-7377-87dc-a9587be49539

- at: `2026-11-14T00:58:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>7</s> para <b>8</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d757-f615-71d9-944f-123dc95c09ad

- at: `2026-11-13T23:57:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>6</s> para <b>7</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d720-1bee-7354-ab10-7ec2bc0c83d3

- at: `2026-11-13T22:56:08.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>5</s> para <b>6</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d6e8-59c6-717d-9e60-53f1408dbe03

- at: `2026-11-13T21:55:13.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>4</s> para <b>5</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d6b0-8569-7183-be85-e1e0f6f43671

- at: `2026-11-13T20:54:15.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>3</s> para <b>4</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d678-a251-708c-9ea4-dd3ac4ba7653

- at: `2026-11-13T19:53:12.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>2</s> para <b>3</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d640-c974-712c-a7b8-dd2a998cf144

- at: `2026-11-13T18:52:12.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>1</s> para <b>2</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d608-ea93-71fb-b36e-5aac6b8ef82e

- at: `2026-11-13T17:51:10.000000Z`
- by: —
- type: `1`

Campo <b>Tempo aguardando classificação</b> alterada de <s>vazio</s> para <b>1</b>. Ação de: Sistema. Automação: #616 - Olie - Suporte-Entrada - MELHORIA

## 01a1d5d1-c8ca-7103-b3d4-c8ba075e81eb

- at: `2026-11-13T16:50:57.000000Z`
- by: Bruno Storti
- type: `1`

O item OS-575 entrou no suporte como report de melhoria, por: Bruno Storti (brunocstorti@gmail.com)

## 01a1d5d1-c88f-70e5-8847-8975f51d67dd

- at: `2026-11-13T16:50:57.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Entrada - MELHORIA</b> do funil <b>Olie - Suporte</b>. Ação de: <u@9f1136ac-08c9-4e41-a48c-80684249feec:Bruno Storti>

## 01a1d5d1-c83d-7103-9ea8-9ee85959286a

- at: `2026-11-13T16:50:57.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Olie - Suporte</b>. Ação de: <u@9f1136ac-08c9-4e41-a48c-80684249feec:Bruno Storti>

## 01a1d5d1-c80e-7291-8e69-b75a010a6e52

- at: `2026-11-13T16:50:57.000000Z`
- by: —
- type: `1`

Descrição:<div><br></div><div>1. Em algumas situações em que está sendo feita uma documentação em componentes de texto livre (md) no Formulário e percorro abas abertas do navegador, quando retorno a aba da Olie onde estava documentando, o texto limpo do componente. Acredito possa vir de algum refresh na tela.

2. A mesma coisa acontece quando adiciona por exemplo uma etiqueta na task, e atualmente é feito um refresh na tela. Se algo ainda não foi salvo no Markdown, também é perdido.

Sugestão: Em qualquer refresh da tela, validar se há conteúdo pendente de persistência, e notificar o usuário.</div>

## 01a1d5d1-c800-730b-803d-3f4d96db8aac

- at: `2026-11-13T16:50:57.000000Z`
- by: —
- type: `1`

Dados do Usuário que Solicitou Suporte:<div><br></div><div>Empresa:</div><div>&nbsp;- ID: 9f07b98e-df5d-4c36-a600-9f77dbb9a9bf</div><div>&nbsp;- Nome: Sifat Sistemas</div><div><br></div><div>Usuário:</div><div>&nbsp;- ID: 9f1136ac-08c9-4e41-a48c-80684249feec</div><div>&nbsp;- Nome: Bruno Storti</div><div>&nbsp;- Rota atual: https://sifat.olie.ai/projects/funnels User Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/157.0.0.0 Safari/537.36</div><div><br></div>
