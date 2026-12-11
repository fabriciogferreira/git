# Shards de Tests, Mutation e Coverage em várias máquinas

Este plano existe porque Mutation, Coverage e Tests (feature e e2e) são o trecho mais longo de implementar, corrigir e revisar um card. A ideia é repartir esse trabalho entre o jarvis e os outros computadores da mesa, sem implementar nada ainda.

Estado: aberto. Nada disto está no manager.

O plano fica **fechado** quando a seção **Computadores** estiver preenchida e o sistema das executoras estiver confirmado. P3, P4 e P5 e S1 a S11 já foram aceitas. A medição de tempo (R9) fica na checklist do passo 1. O status fechado quer dizer que o desenho está decidido, não que os passos já foram executados.

## Veredito

A ideia é possível.

O ganho real aparece quando cada máquina executa o próprio stack (Docker, banco de teste, API e front do card) sobre uma cópia congelada do código. Mandar só o comando para o outro computador, deixando PHP, MySQL e o browser no jarvis, não soma a CPU da mesa.

O wall-clock de uma corrida passa a ser o da máquina mais lenta, mais o tempo de copiar o snapshot e de juntar os artefatos. Hoje o manager **Tests** roda os repos alterados em sequência (`lib/tests/run.py`, `run_repos`): Pest do backend, lints dos fronts e, por último, Playwright. No Olie, Pest paralelo da suíte fica na casa de ~2 min quando os bancos dos workers já estão aquecidos, e o clone dos bancos chegou a ~5 min no DOP-1301 (`olie/sandbox/TIMINGS.md`). A suíte e2e completa ficou em ~3 min 40 s no DOP-1139 depois do ajuste de OPcache/FPM. Mutation de um change-set gordo chegou a ~6–22 min. Coverage quente pode ficar em dezenas de segundos; o custo frio é bootstrap de sandbox.

Separar Pest e e2e em máquinas diferentes corta a soma desses dois. Fatiar a mesma suíte entre máquinas corta o trecho que ainda domina depois dessa separação.

O resultado só vale se a cópia for do estado que o gate mede hoje: commits do card em relação à base, mais staged, unstaged e untracked. Tip limpo no remoto não representa o card em edição.

## Como o processo funciona hoje

| Gate | O que mede | Onde roda | Paralelismo atual |
| --- | --- | --- | --- |
| Tests | Suíte de cada repo que o card alterou | Host-card no jarvis | Pest com vários processos na mesma máquina; Playwright com `E2E_WORKERS`; repos um depois do outro |
| Mutation | `pest --mutate` dos `*Test.php` do change-set | Warm pool de sandboxes no jarvis | Um arquivo por slot; pool padrão 4 no Olie |
| Coverage | `pest --coverage` dos arquivos `app/` do change-set | Warm pool separado no jarvis | Um lote Via por slot |

Os três gravam `latest.json` em `~/.local/share/project-card-manager/`. O agente lê esse artefato. Ledger de pass fica no XDG local, com skip por `sha:` do conteúdo (`bin/workvm-ledger-sha.sh`), inclusive arquivo sujo via `git hash-object`.

O e2e do host-card depende do stack local: Caddy em `*.{slug}.olie.localhost`, API, front, MailHog e token mintado no ensure. Playwright usa `fullyParallel: true`. Alguns specs dirigem o próprio login (`AUTH_DRIVEN_SPECS`) e o projeto `chromium` depende do setup de `storageState`.

CI do api-main já parte a suíte em 4 shards. Isso equilibra por fatia fixa no runner remoto, sobre código já publicado. O gate local mede a árvore de trabalho do card.

Patches locais com `skip-worktree` (stub de AGENTS, rate-limiters do host-card, `.env.testing`) fazem parte do ambiente que o teste enxerga. A cópia para outra máquina precisa levar esse conteúdo de disco, não só o que o `git status` mostra.

## Desenho proposto

Uma máquina é a coordenadora: o jarvis, onde o card está aberto e onde o agente edita.

As outras máquinas da mesa são executoras. Cada uma recebe um snapshot, sobe o stack isolado daquele job e devolve resultado.

Fluxo de uma corrida:

1. A coordenadora calcula o plano (o que o gate rodaria hoje) e o fingerprint do snapshot.
2. Copia para cada executora o snapshot necessário, por `rsync` sobre SSH na LAN.
3. Cada executora roda só a fatia atribuída, no próprio Docker.
4. A executora devolve logs, status, durações e falhas. Não devolve código-fonte.
5. A coordenadora monta o mesmo `latest.json` de hoje e só então atualiza o ledger, se o fingerprint ainda for o da árvore atual.

Se a divisão ainda não estiver ligada, a corrida fica no jarvis, como hoje. Se a divisão estiver ligada e a conexão com a executora falhar, o comando para e avisa qual máquina falhou e por quê. Não cai no jarvis sozinho: o aviso existe para o problema de conexão ser resolvido.

A atribuição inicial pode seguir o exemplo: feature/Pest do backend numa máquina, e2e noutra, e o jarvis fica com o que sobrar ou com a fatia mais pesada. Depois da primeira medição, a atribuição passa a seguir o tempo previsto, não o nome da suíte.

A divisão só começa depois do mínimo de duração. Enquanto o comando ainda cabe no jarvis, ele roda local, como hoje.

Unidade de trabalho:

| Gate | Unidade | Observação |
| --- | --- | --- |
| Tests / Pest | arquivo `*Test.php`, ou a suíte inteira enquanto ela couber numa máquina e o e2e for para outra | Cada máquina usa o próprio banco `testing` |
| Tests / e2e | arquivo de spec | Specs seriais e o setup de auth ficam juntos na mesma máquina. `--shard=i/n` do Playwright reparte por quantidade, não por tempo medido |
| Tests / lint e unit de front | o repo inteiro | Costuma ser curto; só sai do jarvis se a medição mostrar ganho |
| Mutation | um `*Test.php` do change-set, respeitando o dedupe por FQCN | A mesma classe não muta duas vezes na mesma medição |
| Coverage | um lote Via | Juntar relatórios na coordenadora, com a mesma regra de score de hoje |

## Cenários

### Cenário 1 — sem edições no card

Resolvido.

Árvore limpa ainda não é só o commit: o host-card tem patches locais, `.env`, vendor e `node_modules`. Para o teste, o snapshot inclui o conteúdo efetivo dos arquivos que o runner lê.

Sem edição durante a corrida, a cópia no início basta. As executoras rodam em diretórios próprios. O resultado volta como artefato. Nada disso altera a árvore do jarvis.

Ainda assim a executora precisa do runtime (imagens, banco, e2e). Código igual nas duas máquinas não executa o gate sozinho.

### Cenário 2 — com edições no card

Resolvido.

A sincronização das edições é uma cópia de arquivos da coordenadora para a executora, no disparo do job. Entram arquivos modificados, staged, untracked que fazem parte da árvore de trabalho, e remoções (`rsync --delete` no diretório do snapshot).

Não usa `git push` nem `git pull`, nem para o GitHub nem entre as máquinas. Commit intermediário sujaria o histórico, não levaria o não commitado e dependeria de publicar WIP.

A cópia é de mão única: jarvis → executora. O snapshot fica congelado até o fim daquela corrida. Edição nova no jarvis durante o job não entra no meio do teste; essa corrida fica marcada com o fingerprint de quando saiu. Se a árvore do jarvis já não bate com esse fingerprint no retorno, o resultado não fecha o gate e a medição precisa ser refeita.

`vendor` e `node_modules` ficam na executora e só são refeitos quando o lockfile do snapshot muda. Isso evita copiar centenas de megabytes a cada corrida.

### Cenário 3 — o outro computador também editou

Resolvido, com a premissa de um único escritor.

A árvore que vale é a do jarvis. A executora mede e não edita produto. Arquivo que a executora gravar por conta própria (cache, `test-results`, coverage, log) volta só como artefato, ou fica lá.

Edição de código encontrada na executora não é trazida para o computador 1. A corrida daquela máquina é recusada, a cópia local fica guardada ao lado, e o usuário decide. Trazer automaticamente misturaria medição com autoria e poderia sobrescrever o que o agente acabou de mudar no card.

Se a intenção for editar o card nas duas máquinas, isso deixa de ser este desenho. Ver questões em aberto.

### Cenário 4 — os dois editaram ao mesmo tempo

Resolvido no mesmo modelo de um escritor.

Edição simultânea de código nas duas máquinas é conflito, não merge. A coordenadora não aplica a versão da executora. Mantém a árvore do jarvis, preserva a cópia divergente da executora e para aquela fatia.

Edição no jarvis enquanto a fatia roda não é conflito de merge: é snapshot vencido. O resultado não vale para o gate.

Duas corridas do mesmo card ao mesmo tempo usam snapshots e diretórios separados. A segunda não escreve por cima da primeira. O `latest.json` só aceita a corrida cujo fingerprint ainda é o da árvore.

## Questões resolvidas

### A sincronização pode ser push e pull?

Não. Regra dada: a sincronização de modificações não pode ser feita por push e pull.

Como resolver: `rsync` por SSH na rede local, da coordenadora para um diretório de snapshot da executora. Git continua sendo o histórico do card no jarvis. A executora não commita e não publica.

### Qual métrica nivela o tempo entre os shards?

O próprio tempo de parede, como proposto. Quantidade de testes envelhece: a suíte cresce, um arquivo novo pode ser lento, e um shard pode ficar em 20 min enquanto outro termina em 2 min.

Como resolver:

- Guardar a duração de cada unidade (arquivo, spec, lote Via) por máquina.
- Atualizar com média móvel, para uma falha lenta isolada não redesenhar a fila inteira.
- Na próxima corrida, colocar a unidade mais longa na máquina cuja carga prevista está menor.
- Peso da máquina vem de uma calibração curta, porque os computadores da mesa não precisam ter a mesma CPU.
- O ajuste acontece entre corridas. Migrar um teste no meio da execução custa mais do que esperar o shard acabar.
- Sem histórico, a primeira divisão usa a heurística por tipo de suíte e, dentro da suíte, reparte em rodízio. A corrida seguinte já usa tempo medido.

O tempo gravado é o da execução naquela máquina, incluindo o custo local do shard. O tempo de cópia entra no wall da corrida, mas não vira duração da unidade.

### Criar variável de ambiente para a margem de erro?

Sim. Nome previsto: `WORKVM_SHARD_BALANCE_MARGIN_S`. Padrão: `15`, como proposto.

Como resolver: a margem é o piso. Dois shards estão nivelados quando a diferença entre o mais lento e o mais rápido previsto é menor ou igual a `max(WORKVM_SHARD_BALANCE_MARGIN_S, 10% do shard mais longo)`, ou quando mover a menor unidade não reduz o tempo do mais lento.

Só 15 segundos absolutos fariam o plano oscilar: o bootstrap e a cópia já podem passar disso, e 15 s é ruído perto de Pest, e2e e mutation. O piso de 15 s continua valendo para shards curtos.

### Mandar e2e para outra máquina pode apontar para o stack do jarvis?

Não como desenho principal.

O e2e usa DNS local do card, cookies, seed e o banco daquele stack. Browser remoto contra a API do jarvis deixa CPU, FPM e MySQL no jarvis, e mistura dados se Pest estiver rodando no mesmo banco de aplicação.

Como resolver: a máquina do e2e sobe o próprio stack do card a partir do snapshot, com o mesmo tipo de isolamento que o host-card já usa. Os nomes `*.olie.localhost` resolvem nessa máquina, para o stack local dela.

### O artefato e o ledger mudam de contrato?

Não para o agente.

Como resolver: a coordenadora continua gravando `latest.json` / `latest.md` nos mesmos caminhos. Upsert de ledger fica no jarvis, depois de juntar as fatias. A executora não escreve o ledger XDG do card.

### Máquina desligada ou shard que morre no meio?

Como resolver: a fatia que não voltou não conta como verde. Resultado parcial não fecha Tests, Mutation nem Coverage.

Se a falha for de conexão com uma executora já configurada, o comando para e avisa. Não reexecuta essa fatia no jarvis por conta própria. Depois que a conexão voltar, a corrida pode ser disparada de novo.

Falha de ambiente dentro de uma executora que respondeu continua `error`, igual ao gate atual.

### Quando começar a dividir um comando em shards?

Quando esse comando ficar acima do mínimo de duração em várias corridas seguidas.

Como resolver:

- Mínimo proposto: **30 segundos**, **5 vezes seguidas**.
- Cada comando tem a própria sequência: Tests, Mutation e Coverage.
- A sequência é por projeto, porque a suíte é a mesma entre cards e um card sozinho pode não repetir o gate cinco vezes.
- Uma corrida que termina em 30 segundos ou menos zera a sequência daquele comando.
- Corrida com `error` de ambiente não entra na sequência: a duração longa aí pode ser espera de stack, não trabalho de teste.
- Enquanto a sequência não fechar, o comando roda inteiro no jarvis.
- Na corrida em que a sequência fecha, essa própria corrida já pode ir para shards, se houver executora disponível.
- Depois de ligado, o comando continua em shards enquanto o tempo local estimado ficar acima de 30 segundos. O wall de um shard isolado pode cair abaixo de 30 segundos mesmo com a suíte ainda longa; usar o wall do shard desligaria a divisão e a sequência teria de recomeçar.
- Para desligar, o tempo local estimado precisa ficar em 30 segundos ou menos por 5 corridas seguidas.
- Variáveis previstas: `WORKVM_SHARD_MIN_S` padrão `30`, e `WORKVM_SHARD_MIN_STREAK` padrão `5`.

Test Changed e lint curto tendem a ficar abaixo desse mínimo e permanecem no jarvis.

### Corrida curta vale a viagem?

Não enquanto o comando não passar do mínimo acima.

Como resolver: abaixo de `WORKVM_SHARD_MIN_S`, ou antes de `WORKVM_SHARD_MIN_STREAK` corridas seguidas acima desse mínimo, a corrida fica no jarvis. Se a cópia e a subida do stack na LAN custarem mais que o tempo acima de 30 segundos, dividir pode deixar a corrida mais lenta. Esse custo ainda não foi medido.

### Coverage e Mutation podem ir para outras máquinas junto com Tests?

Sim, no mesmo mecanismo de snapshot e fatia. Continuam sendo ações separadas do manager, como hoje. Rodar Mutation e Coverage ao mesmo tempo que Tests é outra decisão de fluxo e não é necessária para o split funcionar.

## Decisões

### Um escritor só, no jarvis

A árvore editável do card fica no computador onde o card está aberto. As outras máquinas recebem snapshot e devolvem medição.

Por quê: o fluxo é medir, o agente editar no workspace do card, medir de novo. Dois escritores exigem merge de trabalho em andamento, que o gate não precisa para ficar mais rápido.

### Snapshot congelado por corrida

Cada disparo copia o estado daquele instante e amarra o resultado ao fingerprint desse estado.

Por quê: o teste precisa ver um código estável. Sincronizar arquivo ao vivo durante a suíte muda o que está sendo medido.

### Execução replicada, não execução remota no stack do jarvis

Cada executora roda Docker, banco e, no e2e, API e front locais.

Por quê: o objetivo é usar a CPU e a RAM da outra máquina. O jarvis tem 32 GB e já disputa memória entre Pest, Playwright e o Cursor.

### Transporte por cópia de arquivos na LAN

`rsync` sobre SSH, sem push e sem pull.

Por quê: leva arquivo sujo, untracked e apagado, sem criar commit e sem passar pelo remoto da empresa.

### Balancear por tempo medido, com margem configurável

A métrica é a duração. `WORKVM_SHARD_BALANCE_MARGIN_S` padrão 15 é o piso, junto com a folga relativa de 10%.

Por quê: o desequilíbrio que importa é de minutos, e ele muda conforme a suíte cresce. A margem evita realocar trabalho por diferença pequena demais para pagar a troca.

### Aviso quando a conexão falha

Com a divisão ligada, falha de conexão com a executora para o comando e avisa qual máquina falhou e o motivo. O jarvis não assume essa corrida sozinho.

Por quê: cair no jarvis esconde a falha. O aviso deixa o problema de conexão visível para ser resolvido.

Enquanto a divisão não estiver ligada, o comando continua no jarvis, como hoje.

### Primeiro separar suítes independentes; depois fatiar a suíte lenta

Enquanto Pest e e2e forem o par dominante do Tests, um pode ir para outra máquina e o outro ficar. Se depois disso uma suíte ainda for bem mais longa que a margem, essa suíte se parte em unidades com tempo conhecido.

Por quê: mandar “todo o Pest” para uma máquina e “todo o e2e” para outra equilibra só enquanto as duas durações forem parecidas. Com o tempo, uma das duas cresce, e só o corte interno nivela de novo.

### Dividir só depois de 30 segundos por 5 corridas seguidas

Um comando só começa a ir para shards quando fica acima de 30 segundos em 5 corridas seguidas do mesmo projeto. O mínimo e a quantidade de corridas ficam em `WORKVM_SHARD_MIN_S` e `WORKVM_SHARD_MIN_STREAK`.

Por quê: uma corrida lenta isolada pode ser bootstrap, clone de banco ou máquina ocupada. Cinco corridas seguidas mostram que o comando ficou longo de fato. Abaixo disso, copiar o snapshot e subir outro stack custa mais do que esperar o jarvis terminar.

### Specs com dependência ficam na mesma máquina

Setup de autenticação e specs que precisam rodar em série não se espalham entre shards.

Por quê: o Playwright do e2e Olie tem projeto de setup e specs que fazem o próprio login. Separar isso por tempo quebraria a ordem que a suíte já exige.

## Computadores

Esta seção é o inventário que o desenho precisa. Sem ela não dá para escolher a primeira executora, estimar o ganho, nem saber se a máquina aguenta o stack do card.

Preencha um bloco por computador. O jarvis já entra como núcleo, com o que está em `life.md`. Disco livre do jarvis e todos os dados das outras máquinas ficam para você completar.

### O que cada campo serve

| Campo | Para quê |
| --- | --- |
| Nome | Identificar a máquina no aviso, no histórico de duração e no manager |
| Papel | `núcleo` edita o card e dispara os comandos. `executora` só roda a fatia |
| Primeira executora | Qual máquina entra no passo 2, junto com o jarvis |
| Sistema | Os scripts atuais assumem Linux. Outro sistema muda o preparo |
| Arquitetura | `x86_64` ou outra. Imagem e binário nativo dependem disso |
| CPU | Peso da máquina no nivelamento de tempo |
| RAM | Se cabe Pest, e2e, API e front ao mesmo tempo |
| Disco livre | Imagens Docker, dependências e o snapshot do card |
| Docker | Sem Docker a máquina não sobe o stack |
| Usuário SSH | Conta que o jarvis usa para copiar o snapshot e disparar o comando |
| Endereço na LAN | IP ou hostname que o jarvis alcança |
| Ligação | Cabo ou Wi-Fi |
| Fica ligada | Se pode receber shard durante o trabalho |
| SSH já instalado | Se ainda falta servidor SSH nessa máquina |

### jarvis

| Campo | Valor |
| --- | --- |
| Nome | jarvis |
| Papel | núcleo |
| Primeira executora | não |
| Sistema | Linux, Omarchy |
| Arquitetura | x86_64 |
| CPU | Intel Core i7-13700K, 16 núcleos / 24 threads |
| RAM | 32 GB |
| Disco livre | |
| Docker | sim |
| Usuário SSH | |
| Endereço na LAN | |
| Ligação | |
| Fica ligada | sim, durante o trabalho |
| SSH já instalado | |

### Computador 2

| Campo | Valor |
| --- | --- |
| Nome | shard-1 |
| Papel | núcleo |
| Primeira executora | não |
| Sistema | Linux, Arch Linux |
| Arquitetura | x86_64 |
| CPU | Intel Core i9-13900K, 24 núcleos / 32 threads |
| RAM | 32 GB |
| Disco livre | 1tb |
| Docker | sim |
| Usuário SSH | |
| Endereço na LAN | |
| Ligação | |
| Fica ligada | sim, durante o trabalho |
| SSH já instalado | |

Copie o bloco **Computador 2** se houver mais máquinas.

## Respostas das perguntas

### P1. Listar as configurações das outras máquinas?

Sim. A lista fica na seção **Computadores**, com os campos necessários para montar a ideia. Sem isso não dá para estimar o ganho nem o peso de cada máquina.

Os blocos das outras máquinas ainda estão vazios.

### P2. As outras máquinas são usadas por uma pessoa enquanto o shard roda?

Não. O shard pode usar a máquina inteira, com folga só para o sistema.

### P3. Só o jarvis edita o card?

Aceita.

Sempre só o jarvis edita. Os outros computadores recebem comandos e snapshot, e devolvem resultado. É a arquitetura de núcleo e módulos: o núcleo controla, os módulos executam.

Por quê: se a edição existir nas outras máquinas, mesmo só no começo, os cenários 3 e 4 voltam a precisar de merge. Delegar comando não exige um segundo escritor. O agente e o editor do card ficam no núcleo, que é onde o workspace já está aberto.

### P4. Qual deve ser a conexão?

Aceita.

SSH na LAN, iniciado pelo jarvis. A chave é gerada no jarvis, e a chave pública entra em cada executora. Não reutilizar a chave do GitHub.

O que se reusa do jarvis é o que ele já gera para o card: o snapshot da árvore de trabalho, o estado necessário para rodar e as definições do meta. A executora não monta uma segunda fonte da verdade.

Cabo Ethernet é a conexão preferida entre as máquinas da mesa. Wi-Fi funciona, com mais variação de tempo na cópia. O meio de cada máquina fica no campo **Ligação** da seção **Computadores**.

### P5. A divisão vale só para o manager?

Aceita.

Vale para tudo que possa ser dividido em shards e diminuir tempo. Isso inclui as ações do manager e o colleague review, quando o trabalho for o mesmo gate.

O primeiro passo continua sendo Tests. Um comando entra nessa regra quando for divisível, passar do mínimo de duração e couber numa executora sem compartilhar estado mutável de forma incorreta. Comando curto, ou que não se parte, fica no núcleo.

### Sistema das executoras

Recomendação: instalar Arch Linux mínimo nas outras máquinas, sem desktop. Não usar Alpine.

O mínimo necessário é SSH, rsync, git, bash, Python, Docker e Docker Compose. O usuário que recebe o shard entra no grupo `docker`, como no jarvis. Cursor, Hyprland e browser de desktop não entram.

Por quê: o runtime pesado (PHP, MySQL, Playwright) já vive nas imagens Docker. O host só precisa disparar esses containers e os scripts do meta. Arch usa glibc e o mesmo tipo de sistema do jarvis, então Docker, Compose e os scripts bash se comportam como no núcleo. Alpine é menor, mas usa musl e outro conjunto de pacotes. A economia de disco é pequena perto do tamanho das imagens, e o custo é manter um segundo sistema diferente do jarvis.

Se uma máquina já tiver Linux com Docker, glibc e SSH, ela pode entrar no inventário sem reinstalar. A instalação mínima vale quando a máquina ainda vai ser preparada para este papel.

O preparo está em **Sistema mínimo da executora**.

Aguardando confirmação.

## Sistema mínimo da executora

Esta seção descreve o Arch Linux mínimo das outras máquinas: pacotes, usuários e requisitos do sistema. Vale quando a máquina ainda vai ser preparada para receber shards.

### Sistema

| Requisito | Valor |
| --- | --- |
| Distribuição | Arch Linux, instalação mínima |
| Desktop | nenhum. Sem Hyprland, sem Cursor e sem browser de desktop |
| Arquitetura | a mesma registrada na seção **Computadores**. O esperado é `x86_64` |
| libc | glibc, a da instalação Arch |
| Init | systemd |
| Rede | alcançável pelo jarvis na LAN, por cabo ou Wi-Fi conforme o campo **Ligação** |
| Relógio | sincronizado o bastante para o SSH. A duração de cada fatia é medida na própria máquina |
| Disco | espaço para imagens Docker, dependências, snapshot e bancos do card |
| Atualização | `pacman` da instalação Arch. A executora não precisa acompanhar o desktop do jarvis |

### Pacotes

Instalar com `pacman`:

| Pacote | Para quê |
| --- | --- |
| `base` | sistema mínimo, incluindo `bash` e glibc |
| `openssh` | servidor SSH que o jarvis usa para copiar e disparar o comando |
| `rsync` | receber o snapshot |
| `git` | ler tip, diff e hash dos arquivos do snapshot |
| `python` | scripts do meta que o gate usa |
| `docker` | subir o stack da fatia |
| `docker-compose` | compose do card e dos sandboxes |
| `docker-buildx` | build das imagens locais, como `olie/e2e` e `olie/api-main-sandbox` |
| `curl` | esperar URL do stack e checar se o serviço respondeu |
| `ca-certificates` | pull de imagem por HTTPS |
| `tar` | arquivos que o Docker e o snapshot usam |
| `gzip` | dumps e caches de banco já usados pelo host-card |

`bash`, `coreutils` e `util-linux` vêm com `base`. Não instalar PHP, Node, MySQL, Redis, Mongo nem Chromium no host: esses ficam nas imagens `olie/api-main-sandbox`, `olie/e2e`, `mysql:8.4`, `redis`, `mongo:5`, `mailhog/mailhog` e `node:22`.

### Usuários e grupos

| Conta | Papel |
| --- | --- |
| `root` | só na instalação, para pacotes, serviços e grupo `docker` |
| usuário SSH | conta normal que o jarvis usa. Não rodar o shard como `root` |
| grupo `docker` | o usuário SSH precisa estar nele, para usar `/var/run/docker.sock` |

O nome do usuário SSH fica no campo **Usuário SSH** da seção **Computadores**. Pode ser o mesmo nome do usuário do jarvis. O UID não precisa ser igual ao do jarvis: o compose do e2e usa o UID e o GID do usuário da própria executora (`HOST_UID` / `HOST_GID`), para os arquivos de resultado pertencerem a essa conta.

Depois de colocar o usuário no grupo `docker`, essa conta precisa entrar de novo na sessão. Sem isso, o grupo ainda não vale e o Docker responde como se a imagem não existisse.

O usuário SSH precisa de home gravável e de um diretório próprio para snapshots, pertencente a ele. O `.env` do card chega com permissão só desse usuário.

`sudo` fica só para quem administra a máquina. O job do shard não deve precisar de `sudo`.

### Serviços e acesso

| Item | Requisito |
| --- | --- |
| `sshd` | habilitado e ativo |
| `docker.service` | habilitado e ativo |
| chave SSH | a pública gerada no jarvis fica em `authorized_keys` do usuário SSH. A chave do GitHub não entra aqui |
| login SSH | por chave. O jarvis inicia a conexão |
| firewall | se estiver ativo, liberar SSH a partir do jarvis |
| Docker | `docker info` funciona como o usuário SSH, sem `sudo` |
| Compose | `docker compose` funciona como o usuário SSH |

### Rede local do stack

O e2e da executora resolve `*.olie.localhost` para o stack da própria máquina, não para o jarvis. O preparo sobe o mesmo tipo de proxy local que o host-card usa, ou equivalente que aponte esses nomes para o stack local.

Portas do card ficam na executora. Não precisam ser as mesmas portas do jarvis, desde que o stack local use as portas que o próprio ensure daquela cópia definir.

### O que a executora não precisa

- Cursor, editor ou sessão gráfica
- usuário de desktop além da conta SSH
- clone de trabalho editável do card
- acesso de escrita à árvore do jarvis
- chave privada do jarvis. Só a chave pública autorizada entra na executora

## Recomendações

### R1. Começar só pelo Tests

Aceita, com o alcance de longo prazo abaixo.

A primeira divisão é Pest numa máquina e e2e noutra, depois que Tests passar do mínimo de 30 segundos por 5 corridas seguidas.

Por quê: hoje esses dois rodam em sequência, e esse é o exemplo dado. Mutation e Coverage entram depois que essa divisão fechar o mesmo `latest.json` que o gate fecha hoje.

A longo prazo, shards valem para tudo que aceite shards e em que a divisão diminua tempo.

### R2. Deixar o stack da executora aquecido

Aceita.

Entre corridas do mesmo card, a executora mantém Docker, banco e, no e2e, API e front.

Por quê: subir o stack a cada shard pode comer o tempo que a divisão economiza. O manager já reaproveita pool quente de Mutation e Coverage pelo mesmo motivo.

É parecido com o jarvis no runtime: o stack do card e o pool quente ficam de pé entre medições, e o snapshot novo substitui o código. A executora não precisa de Cursor nem do editor. O núcleo continua no jarvis.

### R3. Uma executora no primeiro desenho

Aceita. O passo a passo está em **Passos**.

O primeiro corte usa o jarvis e uma outra máquina. Balancear entre várias executoras fica para depois que duas máquinas fecharem o gate juntas.

Por quê: o contrato de snapshot, resultado e aviso de conexão precisa estar certo antes de repartir o tempo entre N máquinas.

### R4. Checar a executora antes de disparar

Aceita em parte.

Antes de copiar o snapshot, conferir se a executora responde, se o Docker está no ar e se há disco. Se a conexão falhar, o comando para e avisa qual máquina falhou e por quê. Não passa a corrida para o jarvis nesse momento.

Por quê: o aviso permite resolver a conexão. Seguir no jarvis esconderia a falha.

### R5. Comando curto continua no jarvis

Aceita.

Mesmo com a divisão já ligada, um comando cuja duração prevista esteja em 30 segundos ou menos continua no jarvis.

Por quê: a sequência de 5 corridas lentas libera a divisão. Ela não manda um lint curto, nem um Mutation pequeno, para outra máquina.

### R6. Histórico de duração no XDG

Aceita.

O histórico de duração das unidades fica no XDG do manager, por projeto e por máquina, fora do git. Os nomes das executoras ficam num arquivo local da máquina, fora do git.

Por quê: a duração muda a cada corrida e não pertence ao histórico do card. O nome da máquina é desta mesa, não do repositório.

### R7. Mandar só o que ainda vai ser medido

Aceita.

O plano remoto é calculado depois do skip por `sha:`. Só o que ainda vai medir entra no snapshot e na fila.

Por quê: Mutation e Coverage já pulam arquivo cujo conteúdo não mudou. Copiar e medir de novo esse arquivo não muda o gate.

### R8. Mostrar máquina e tempo de cada shard

Aceita.

O manager mostra qual máquina rodou cada shard e quanto tempo levou.

Por quê: sem isso, um shard de 20 minutos ao lado de outro de 2 minutos fica invisível, e o nivelamento não tem o que conferir.

### R9. Medir o custo de copiar e subir o stack

Aceita.

Antes de confiar no mínimo de 30 segundos, medir uma vez quanto custa copiar o snapshot e subir o stack na LAN.

Por quê: se esse custo passar de 30 segundos, um comando pouco acima do mínimo fica mais lento dividido do que no jarvis.

### R10. Segredos provisionados na executora

Aceita.

`.env` do card, token de e2e e o par de teste do reCAPTCHA ficam provisionados em cada executora, sem entrar no git.

Por quê: o stack não sobe sem eles, e o repositório não deve guardar segredo local.

### R11. Um job por vez na executora

Aceita.

Se dois cards pedirem a mesma executora, ela faz um job por vez.

Por quê: dois stacks ao mesmo tempo disputam RAM e disco. A fila evita derrubar os dois jobs. O card que espera permanece na fila; falha de conexão continua sendo aviso, não troca silenciosa para o jarvis.

### R12. Snapshot do diretório que o Tests executa

Aceita.

O snapshot copia o diretório que o Tests realmente executa. No Olie isso é o worktree do card. Em Locav e Televisão, quando o worktree do card não existe, é o clone que o runner já usa como fallback. Na Televisão, inclui o clone ao vivo que o host-card monta.

Por quê: copiar só o layout do Olie deixaria Locav e Televisão medindo árvore diferente da que o gate mede hoje.

## Passos

Cada passo só avança quando a checklist dele estiver feita.

### Passo 1 — inventário e conexão

- [ ] Preencher a seção **Computadores**.
- [ ] Confirmar o sistema das executoras.
- [ ] Preparar cada executora conforme **Sistema mínimo da executora**, ou registrar a que já puder entrar sem reinstalar.
- [ ] Gerar a chave SSH no jarvis e autorizá-la na primeira executora.
- [ ] Confirmar Docker na primeira executora.
- [ ] Preparar imagens, Docker e dependências na primeira executora (S7).
- [ ] Medir o custo de copiar o snapshot e subir o stack (R9).

### Passo 2 — Tests entre o jarvis e uma executora

- [ ] Copiar o snapshot sujo, incluindo arquivo novo e arquivo apagado.
- [ ] Rodar Pest no jarvis e e2e na primeira executora, depois do mínimo de 30 segundos por 5 corridas seguidas (S1).
- [ ] O snapshot leva os scripts do meta do card (S6) e o `.env` do card com acesso restrito (S8).
- [ ] Os logs da fatia voltam junto do `latest.json` (S5).
- [ ] Falha de teste numa fatia não aborta as outras (S4).
- [ ] Resultado com fingerprint diferente do da corrida é recusado (S11).
- [ ] Interromper o comando para as fatias que ainda rodam (S2).
- [ ] Fatia sem progresso além do tempo máximo vira falha de ambiente (S3).
- [ ] Depois do aviso de conexão, dá para disparar de novo ou pedir aquela corrida no jarvis (S9).
- [ ] `WORKVM_SHARDS=0` força a corrida inteira no jarvis (S10).
- [ ] Ver a edição não commitada no Pest e no e2e da cópia.
- [ ] Juntar o resultado no mesmo `latest.json` do gate.
- [ ] Mostrar máquina e tempo de cada shard (R8).
- [ ] Comando previsto em 30 segundos ou menos permanece no jarvis (R5).
- [ ] Falha de conexão avisa e não desvia a corrida para o jarvis (R4).
- [ ] Edição feita na executora não volta para o jarvis, e essa fatia é recusada.
- [ ] Edição no jarvis no meio da corrida impede o `latest.json` de fechar com o resultado antigo.

### Passo 3 — stack aquecido e só o que falta medir

- [ ] A segunda corrida do mesmo card reusa o stack da executora (R2).
- [ ] Lockfile alterado refaz `vendor` ou `node_modules` na executora.
- [ ] Mutation e Coverage, quando entrarem, mandam só o que o `sha:` ainda não deu como verde (R7).

### Passo 4 — partir a suíte que continuar lenta

- [ ] Se Pest ou e2e continuar bem mais longo que a margem, partir essa suíte por tempo medido.
- [ ] Specs de setup e specs seriais ficam na mesma máquina.
- [ ] O nivelamento usa a margem `WORKVM_SHARD_BALANCE_MARGIN_S`.

### Passo 5 — Mutation e Coverage

- [ ] Mutation usa o mesmo snapshot, a mesma executora e o mesmo aviso de conexão.
- [ ] Coverage entra em seguida, no mesmo contrato.
- [ ] O ledger continua sendo atualizado só no jarvis.

### Passo 6 — mais de uma executora

- [ ] Incluir as outras máquinas da seção **Computadores**.
- [ ] Repartir pelo tempo medido e pelo peso de cada máquina.
- [ ] Cada executora faz um job por vez (R11).

### Passo 7 — todo comando divisível que economize tempo

- [ ] Aplicar a mesma regra a qualquer comando que aceite shards e em que a divisão diminua tempo, inclusive no colleague review quando o trabalho for o mesmo gate.
- [ ] Comando que não se parte continua no núcleo.

## Sugestões para fechar o plano

S1 a S11 foram aceitas.

### S1. O jarvis também executa shard

Aceita.

Com uma executora, o jarvis roda uma fatia e a outra máquina roda a outra. No exemplo inicial, Pest fica no jarvis e e2e vai para a primeira executora.

Por quê: se o núcleo só coordenar, a CPU do jarvis fica parada durante a corrida.

### S2. Parar shards quando o comando for interrompido

Aceita.

Se o usuário interromper Tests, Mutation ou Coverage, o núcleo manda parar as fatias que ainda rodam nas executoras.

Por quê: shard órfão continua usando a máquina e pode gravar resultado de uma corrida que já foi cancelada.

### S3. Shard travado tem tempo máximo

Aceita.

Uma fatia sem progresso além do tempo máximo é marcada como falha de ambiente. O tempo máximo segue o tipo de trabalho: o watchdog local de Mutation já usa 15 min para baseline e 45 min para mutate.

Por quê: uma executora travada não pode prender o gate para sempre.

### S4. Falha de teste não aborta as outras fatias

Aceita.

Se uma fatia falhar por teste vermelho, as outras continuam. O núcleo junta todos os resultados antes de gravar `latest.json`.

Por quê: parar na primeira falha esconde o restante e obriga outra corrida longa para ver o que mais quebrou.

### S5. Logs voltam como artefato

Aceita.

A executora devolve logs da fatia. O núcleo guarda esses logs junto do `latest.json`, no mesmo formato que o agente já lê.

Por quê: sem o log, a falha aparece sem o texto que o agente usa para corrigir.

### S6. O snapshot leva os scripts do meta do card

Aceita.

Além do código do produto, o snapshot inclui os scripts do meta que o gate usa naquele card, na revisão que o jarvis está executando.

Por quê: a executora precisa rodar o mesmo comando do manager. Script diferente mede outra coisa.

### S7. Imagens Docker entram no preparo, não em cada corrida

Aceita.

A primeira preparação da executora deixa imagens, Docker e dependências prontos. Cada corrida seguinte copia o snapshot e reusa o que já está instalado.

Por quê: baixar ou construir imagem a cada shard come o tempo que a divisão deveria economizar.

### S8. `.env` do card viaja no snapshot, com acesso restrito

Aceita.

Valores gerados para aquele card, como o `.env` do host-card, entram no snapshot com permissão só do usuário da executora. Segredo que é da máquina continua provisionado na executora, fora do git.

Por quê: o teste lê o `.env` daquele card. Deixar isso só provisionado na máquina não acompanha o card aberto.

### S9. Depois do aviso de conexão, o usuário escolhe o próximo passo

Aceita.

Com a conexão falha, o comando para e avisa. Em seguida o usuário pode corrigir e disparar de novo, ou pedir explicitamente que aquela corrida rode no jarvis.

Por quê: o aviso continua obrigatório. Sem uma saída explícita, uma executora quebrada impede o card de seguir mesmo quando você quiser medir localmente.

### S10. Desligar shards sem desfazer o plano

Aceita.

`WORKVM_SHARDS=0` força a corrida inteira no jarvis, mesmo com a divisão já ligada.

Por quê: na depuração de um gate, às vezes é preciso medir do jeito antigo, sem mudar a configuração das máquinas.

### S11. Resultado com fingerprint diferente é recusado

Aceita.

A executora devolve o fingerprint do snapshot que mediu. Se ele não for o da corrida, o núcleo recusa esse resultado.

Por quê: um resultado atrasado de outra corrida não pode fechar o gate.

## Questões não resolvidas

1. A seção **Computadores** ainda não tem os dados das outras máquinas, nem o disco livre do jarvis. O campo **Ligação** registra se cada uma usa cabo ou Wi-Fi.
2. Confirmar o sistema das executoras: Arch Linux mínimo, sem desktop, em vez de Alpine.
3. O mínimo para começar a dividir está em 30 segundos por 5 corridas seguidas. Ainda falta medir se a cópia e a subida do stack na LAN custam mais do que esse mínimo (R9).

## O que validar antes de implementar

Quando o inventário existir, o mínimo para a ideia se sustentar na mesa é:

- A executora alcança o jarvis por SSH na LAN e tem Docker.
- Uma cópia do snapshot sujo chega igual, incluindo arquivo novo e arquivo apagado.
- Pest numa cópia, com banco próprio, vê a edição não commitada.
- E2E numa cópia sobe API e front locais e vê a mesma edição, inclusive spec em `olie-e2e`.
- Alterar um arquivo na executora não muda o jarvis, e o resultado dessa fatia é recusado.
- Alterar o jarvis no meio da corrida impede o `latest.json` de fechar o gate com o resultado antigo.
- Com a divisão ligada e a executora inacessível, Tests para e avisa a falha de conexão.
- Com a divisão ainda desligada, Tests continua no jarvis.
- Quatro corridas seguidas de Tests acima de 30 segundos ainda rodam inteiras no jarvis. A quinta seguida acima de 30 segundos já pode dividir.
- Uma corrida de Tests em 30 segundos ou menos, no meio da sequência, faz a contagem recomeçar.

Nada disso foi executado neste planejamento. A possibilidade técnica está sustentada pelo fluxo atual; o ganho em minutos só aparece depois dessas medições nas máquinas reais.
