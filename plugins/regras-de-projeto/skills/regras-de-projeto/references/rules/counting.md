# Regras: contagem do avanço

**Para:** ler ao atualizar o avanço de um plano ou do projeto inteiro, ou quando o script não rodar ou não encontrar um
arquivo. Vale direto deste skill: não é copiado para o projeto. O `<PLAN>-PROGRESS.md` guarda só os números e, se
houver, os "Parâmetros do plano" (decisões de contagem que são só dele), pelo modelo de [../documents.md](../documents.md).

## O que cada número quer dizer

O script conta as linhas das tabelas de fase do `<PLAN>.md`, como estão **no fim do dia**. Cada item está em uma situação
só e conta na própria fase, uma vez:

| Situação | Status | Quer dizer |
|---|---|---|
| **Feitos** | `Feito` | Pronto |
| **Pendentes** | `Pendente`, `Em análise`, `Aprovado` | Falta fazer, e já dá para fazer |
| **Bloqueados** | `Bloqueado` | Espera uma decisão ou outro item |
| **Adiados** | `Adiado` | O usuário escolheu deixar para depois |
| **Cancelados** | `Cancelado` | Deixou de ser necessário |

As cinco somam o total, em cada linha do Avanço total e do Avanço por dia, e as variações delas somam a do total. As
outras colunas:

| Coluna | Regra |
|---|---|
| **Itens** ou **Total** | Todos os itens que existem no fim do dia. Cresce quando um item é criado |
| **Em aberto** | Pendentes + Bloqueados: o que falta fazer agora. Não conta os adiados |
| **% resolvido** | (Feitos + Cancelados) ÷ todos os itens, inclusive os adiados, que contam como ainda não feitos |
| **Variação**, entre parênteses | A diferença para a linha anterior: `95 (+2)`, `78% (+1 p.p.)`. Sem ela, nada mudou. Na primeira linha da tabela, só os feitos a têm. Em pontos percentuais, sai dos percentuais já arredondados; na planilha, dos exatos, e pode diferir em até 1 ponto |
| **Fases prontas** | Fases com todos os itens resolvidos, sobre o total de fases: `5/9`. Diminui quando um item novo reabre uma fase |
| **Pendências** | As resolvidas sobre o total da lista do `<PLAN>-PENDING.md`: `56/75`. Uma pendência está resolvida quando todos os itens que a citam estão ([record.md](record.md), "Pendências e pontos em aberto"). O total cresce quando uma nova entra na lista. Sem nenhuma, `0/0` |
| **Revisões** | Entradas do dia no `<PLAN>-HISTORY.md` com "(revisão)" no título ([record.md](record.md)): trabalho em item já feito, que não aparece nas situações |

A planilha não tem regra própria.

## Configurar

**Um plano novo não precisa de configuração.** O script roda direto deste skill, sem cópia no projeto ("Scripts", no
`SKILL.md`), e acha cada plano pela pasta dele (`plans/MIGRATION/MIGRATION.md`). Com o plano criado, rode
`count_progress.py --plan <PLAN> --update` e confira o "Confere", sem avisos: a linha que ele grava, do dia em que o plano
nasce, é o ponto de partida da evolução.

O `<DOCS>progress_config.py` (modelo em [../documents.md](../documents.md), seção 15) só existe quando há algo que não dá
para ver nos arquivos: uma chave abaixo, um plano no formato antigo ou as células da planilha geral. A IA o edita pela
ferramenta de edição, como qualquer arquivo ([item-flow.md](item-flow.md)). As chaves de um plano, em `CONFIGS`:

| Chave | O que é |
|---|---|
| `DIR` | A pasta dos arquivos do plano, relativa a `<DOCS>`, quando não é `plans/<PLAN>`: `"."` para um projeto montado antes das pastas por plano, com os arquivos soltos em `<DOCS>` |
| `PHASE_NAMES` | Nome de cada fase na saída e na planilha; sem ele, vale o título da fase no plano |
| `PENDING_FILE` | O arquivo de pendências, quando não é o `<PLAN>-PENDING.md` (o caminho é relativo à pasta do plano) |
| `OPEN_POINTS_SECTION` | O começo do título da seção dos pontos em aberto dele, quando não é `## Pontos em aberto` |

### Planos no formato antigo

Até 23/12/2026, o Avanço por dia comparava o "Plano inicial" com o "Plano atual". O script reconhece um plano que ainda está
assim pelas colunas da tabela e o conta como antes, até as tabelas serem convertidas na atualização do projeto
([setup.md](setup.md#atualizar-um-projeto-já-montado)). Até lá, o formato não aceita `Adiado`, e a configuração do plano
ainda precisa destas chaves:

| Chave | O que é |
|---|---|
| `INITIAL_ITEMS`, `CREATED_LATER` | Itens do plano no primeiro dia e IDs criados depois (também na lista "Itens criados depois" do PROGRESS.md dele): o denominador fixo do "Plano inicial". Item novo sem o ID aqui faz o script parar |
| `PENDING_SECTION` | O começo do título da seção com a tabela de pendências, quando não é `## Pendências` |
| `DATE_CELL`, `TOTAL_COLUMNS`, `DAILY_COLUMNS` | Opcionais: as células azuis da planilha antiga, preenchida à mão, para a saída do `--read` dizer onde digitar cada valor |

Uma chave que o script não usa mais só gera uma nota na saída: apague-a.

## Ler e atualizar

- **`count_progress.py --plan <PLAN> --read`** (o padrão, se nenhum dos dois for dito): conta, mostra o Avanço total, sugere
  a linha do dia e confere a que já estiver no PROGRESS.md. **Nunca grava.** Use para saber o avanço ou conferir.
- **`count_progress.py --plan <PLAN> --update`**: faz a mesma contagem, grava e confere. Use no registro de cada lote,
  mesmo quando nenhum item foi resolvido ([record.md](record.md)): a tabela tem uma linha por dia de trabalho. Só para
  consultar, use o `--read`. Rodar de novo sem mudança não altera arquivo nenhum.

O que o `--update` grava:

- **no `<PLAN>-PROGRESS.md`:** a data, as tabelas do Avanço total (fases e, com o `<PLAN>-PENDING.md`, "Outros
  indicadores") e a linha do dia: corrige a de hoje ou acrescenta uma nova;
- **no `<PLAN>-PENDING.md`, se houver:** as duas últimas colunas das tabelas de pendências, e a tabela em que cada linha
  fica, na ordem dos números. O texto da linha não muda.

Não toca no resto: os textos, os "Parâmetros do plano", os outros dias e as linhas e colunas que não conhece. Ele **para sem
gravar nada**, em nenhum dos dois arquivos, quando:

- há algum aviso (a lista está abaixo);
- já existe uma linha mais nova que a data, porque a contagem é sempre do estado atual;
- falta uma tabela, uma linha ou a coluna de uma situação: acrescente-a pelo modelo ([../documents.md](../documents.md),
  seção 8 ou 13) e rode de novo;
- uma linha nova pede uma coluna que ele não conhece: use o `--read` e escreva a linha pela ferramenta de edição.

`--date AAAA-MM-DD` dá outra data à linha (ex.: a sessão que passou da meia-noite). Num projeto com um plano só, o
`--plan` é dispensável; com mais de um, o script para e pede o plano. Os documentos sempre o escrevem, para o comando
continuar valendo quando o projeto ganhar outro plano.

Termina com código 1 se houver avisos ou divergência na conferência (mantém 0 quando ainda não existe a linha do dia).
Os avisos: um erro na lista de pendências (um `Pnn` que um item cita e não está nela, número repetido ou que falta, colunas a
mais ou a menos na linha) e, nos planos do formato antigo, item novo fora do `CREATED_LATER` e `Adiado`, que o formato não
aceita. Com pendências, a saída também diz quais mudam de tabela ("Resolvidas agora" e "Reabertas") e quais nenhum item cita
("Sem item no plano"). Isso não é aviso: a contagem segue.

A linha do dia sai no formato da tabela: o script lê o cabeçalho e preenche as colunas que conhece.

## Projeto inteiro (`--all`)

O avanço do projeto inteiro fica no `<DOCS>PROGRESS.md` (modelo em [../documents.md](../documents.md), seção 13), que
nasce com o primeiro plano. É atualizado **no fim da sessão**, uma vez, em toda sessão que alterou arquivos
([record.md](record.md)): o avanço de cada item já fica no `<PLAN>-PROGRESS.md` do plano.

Regras de contagem:

1. Entram **todos os planos**, os encerrados inclusive: os das pastas de `<DOCS>plans/` e os do `progress_config.py`. O
   status de cada um vem da tabela "Planos" do `<DOCS>INDEX.md`, onde ele é mantido; a coluna Status do
   `<DOCS>PROGRESS.md` é cópia.
2. Cada plano conta pelo total de itens de hoje.
3. O total do projeto é a **soma dos itens** resolvidos (`Feito` + `Cancelado`) de todos os planos sobre a soma de
   todos os itens: um item vale o mesmo em qualquer plano.
4. Os adiados de um plano entram aqui como itens comuns, ainda não resolvidos.
5. **Pendências gerais** são as linhas da tabela de "Pendências" do `<DOCS>PENDING.md`; **Pontos em aberto**, os
   tópicos da seção deles. Sem numeração fixa, contam o que resta, sem percentual.

`count_progress.py --all` aceita os mesmos `--read`, `--update` e `--date`, e não combina com o `--plan`. O `--read`
mostra o avanço por plano e o total, o registro geral, a linha do dia sugerida (com `—` no Δ da primeira linha) e a
conferência com a linha do `<DOCS>PROGRESS.md`. O `--update` grava nele a data, o Avanço total (com a linha de um
plano novo e o status de cada um, copiado do `INDEX.md`), a frase do registro geral e a linha do dia; não mexe nos
arquivos dos planos (termina com código 1 em avisos ou divergência, mantendo 0 quando ainda não existe a linha do
dia). Avisa quando um plano está no `INDEX.md` e não tem a pasta, ou o contrário, e quando o `<DOCS>PROGRESS.md` não
existe. Sem `--plan` e com mais de um plano, a mensagem de erro sugere o `--all`.

## Quando o Python não roda

O sandbox de algumas ferramentas bloqueia o atalho `py` do Windows (no Antigravity CLI, em 23/12/2026, até `py --version`
falhava), e o comando `python` pode abrir a loja da Microsoft. Não saia do sandbox por conta própria: use o caminho real
do interpretador no lugar do `<PY>`, e, se não o souber, peça ao usuário para rodar
`py -c "import sys; print(sys.executable)"`. Esse caminho é da máquina: não vai para os "Dados do projeto".

## Arquivo não encontrado

O script para, sem contar nada, quando não acha um arquivo de que precisa:

- a pasta do plano pedido no `--plan`, ou qualquer plano (confira o `--docs`);
- o `<DOCS>progress_config.py`, quando há um `<DOCS>count_progress.py` (ou `contar_avanco.py`) no projeto: ele foi montado
  antes de 23/12/2026, e a configuração ainda está nesse script. Siga "Atualizar um projeto já montado", em
  [setup.md](setup.md);
- o `<PLAN>.md` ou o `<PLAN>-PROGRESS.md` na pasta do plano (o `DIR` ou o `--plan` não batem com os arquivos);
- o arquivo do `PENDING_FILE` ou, num plano do formato antigo, a seção de Pendências dentro dele;
- o `<PLAN>-PENDING.md`, quando o plano cita `Pnn` na coluna P;
- no `--all`, o `<DOCS>INDEX.md` (ou a tabela "Planos" dele), o `<DOCS>PENDING.md` (ou a seção "Pendências" dele) e o
  `<PLAN>.md` de algum plano. A falta do `<DOCS>PROGRESS.md` não para a contagem: vira aviso.

O script só avisa; quem decide é o usuário. A IA para e pergunta o que aconteceu, começando por uma pergunta: **há
algum arquivo no padrão antigo?** Antes de 15/12/2026, o script se chamava `contar_avanco.py`, a configuração tinha
nomes em português (`PLANO`, `ARQ_REGRAS`...), as pendências ficavam no `ARCHITECTURE.md`, as regras de trabalho
ficavam no `<PLAN>.md` e os arquivos do plano ficavam soltos em `<DOCS>`, sem `plans/<PLAN>/`. Confira lendo os
arquivos, sem confiar só no que diz a configuração. Depois, ofereça os caminhos:

1. **Manter onde está:** apontar a configuração para o arquivo real (ex.: `"DIR": "."` para os arquivos soltos em
   `<DOCS>`; `"PENDING_FILE": "ARCHITECTURE.md"`, relativo à pasta do plano), com os nomes novos das chaves.
2. **Migrar para o formato novo:** mover as seções de Pendências e de Pontos em aberto para o `<PLAN>-PENDING.md` e
   numerar as linhas ([setup.md](setup.md), "Lista de pendências no formato antigo"), ou os arquivos do plano para
   `<DOCS>plans/<PLAN>/` (com a nota no topo de cada um e os links atualizados, como manda o princípio 3). Mover é
   decisão do usuário: avise e espere o "ok".
3. **Criar do zero:** um `<PLAN>-PENDING.md` novo. Só quando o plano não cita nenhum `Pnn`: com citações, os números
   deixariam de existir, e o script avisaria a cada execução. Nesse caso, explique por que o caminho não serve.

A escolha vai para o `<DOCS>HISTORY.md`, como trabalho fora dos planos ([record.md](record.md)).
