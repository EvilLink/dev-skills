# Regras: montagem de um projeto

**Para:** criar um projeto, aplicar o padrão a um repositório que ainda não o segue ou
[atualizar um projeto já montado](#atualizar-um-projeto-já-montado) para a versão atual. Como todas as regras, vale
direto deste skill. O projeto recebe só os arquivos de acompanhamento e os documentos próprios dele (arquitetura,
convenções da stack, regras de negócio); as regras de trabalho não são copiadas. Para um plano novo num projeto já
montado, siga "Novo plano" em [plans.md](plans.md).

A montagem também é um item: proponha e espere o "ok" do usuário antes de criar ou mudar qualquer arquivo.

## Passo a passo

1. **Leia o repositório:** README, `AGENTS.md`/`CLAUDE.md`, documentos de regras (arquitetura, convenções,
   contribuição), estrutura de pastas, `git status` e `git log` recentes.
2. **Proponha os valores das [variáveis](#variáveis) do projeto e do primeiro plano**, com a sua sugestão para cada um,
   pelo que viu no repositório.
3. **Monte com o usuário a primeira versão do plano:** as fases, os itens e a ordem, como em "Novo plano", passo 2
   ([plans.md](plans.md#novo-plano)). Numa migração ou refatoração, faça antes os passos 4 e 5: a lista de pendências, de
   onde saem os itens, compara o código com o padrão definido neles.
4. **Convenções da linguagem e da stack** (nomes, estilo, formatação, build, testes, lançamento) não vêm do padrão:
   pergunte ao usuário, proponha com base no ecossistema do projeto e registre no `<CONVENTIONS>`. As regras de código
   do padrão ficam em [code.md](code.md), e não são copiadas.
5. **Arquitetura:** proponha a estrutura que couber ao projeto (ou siga a skill de arquitetura adotada pelo usuário,
   se houver). Aceita, registre no `<ARCHITECTURE>` a visão geral, as decisões deliberadas e as seções de módulos ou
   camadas, com checklists de revisão.
6. **Proponha a estrutura de arquivos:** os novos e o que muda nos existentes. Mover ou renomear arquivo do usuário é
   decisão dele.
7. **Com o "ok", crie os arquivos** pelos modelos de [../repository.md](../repository.md) (raiz e `.github`) e de
   [../documents.md](../documents.md) (`<DOCS>`): os comuns (`<ARCHITECTURE>`, `<CONVENTIONS>`, o `ROADMAP.md` só com
   o "Sem versão" vazio, o registro geral vazio, com `HISTORY.md`, `LOG.md` e `PENDING.md` (seção 12) e, quando o
   sistema tem regra de negócio, `BUSINESS-RULES.md`, com os níveis de acesso e as permissões já conhecidos) em
   `<DOCS>` e os do plano na `<PLAN_DIR>` (`<DOCS>plans/<PLAN>/`), sempre em pasta, mesmo com um plano só. Nenhum
   arquivo do projeto recebe o texto das regras deste skill. O que você não sabe vira `<!-- TODO: ... -->`: não
   invente funcionalidade, requisito nem status. Com alguma pendência ou ponto em aberto, crie também o
   `<PLAN>-PENDING.md`.
8. **`AGENTS.md`** com o pré-requisito (este skill), o ponteiro para o índice e as regras essenciais; `CLAUDE.md` só
   com `@AGENTS.md`; `.github/copilot-instructions.md` apontando para o `AGENTS.md` (modelos em
   [../repository.md](../repository.md), seção 1); e `<DOCS>INDEX.md` com os "Dados do projeto" (os valores das
   variáveis do projeto), "Onde está cada assunto" (inclusive o mapa de módulos ou camadas e a coluna `Existe?`), a
   tabela "Planos" e o mapa de **todos os documentos obrigatórios e opcionais** do padrão — mantendo os opcionais ainda
   não criados citados em crases e marcados como `Não` em `Existe?` ([../documents.md](../documents.md), seção 9). O
   `<DOCS>CUSTOM-RULES.md` só é criado se o projeto já tiver alguma regra de trabalho própria
   ([../documents.md](../documents.md), seção 14).
9. **Comece a contagem:** crie o `<DOCS>PROGRESS.md` do projeto inteiro ([../documents.md](../documents.md), seção 13) e
   rode `count_progress.py --plan <PLAN> --update` e `count_progress.py --all --update` (que lê o `INDEX.md` do passo 8):
   eles gravam a primeira linha do dia em cada PROGRESS.md, e os dois têm de terminar com "Confere", sem avisos. Os
   scripts não são copiados para o projeto nem precisam de configuração ([counting.md](counting.md#ler-e-atualizar)).
10. **Planilhas:** ofereça a do plano e a do projeto inteiro, dizendo em uma linha o que cada uma mostra, e crie só a que
    o usuário aceitar ([spreadsheet.md](spreadsheet.md)). Por padrão, nenhuma.
11. **Registre a versão do padrão** (a data e a revisão do `SKILL.md`, no formato `dd/mm/aaaa, revisão n`) no
    pré-requisito do `AGENTS.md`, como no modelo: é a versão mínima do skill que o projeto exige.
12. **Informe** os arquivos criados, sugira o commit e pergunte quem faz ([commits.md](commits.md)).

Projeto ainda sem plano de itens (pequeno ou começando): `AGENTS.md`, `README.md`, `CHANGELOG.md`, o `<DOCS>INDEX.md`,
o `<DOCS>ROADMAP.md`, o registro geral (`HISTORY.md`, `LOG.md`, `PENDING.md`), o `<ARCHITECTURE>`, o `<CONVENTIONS>`
e, se o sistema tem regra de negócio, o `BUSINESS-RULES.md` bastam. O `PROGRESS.md` e a pasta `plans/` entram com o
primeiro plano. Pergunte.

## Variáveis

Nos arquivos do projeto, toda variável é trocada pelo valor combinado. Nas regras deste skill elas ficam como estão:
ao segui-las, a IA lê o valor das do projeto nos "Dados do projeto" do `<DOCS>INDEX.md` e o das de cada plano nos
"Dados do plano" do `<PLAN>.md`. `<DOCS>` é a exceção que se acha pelo próprio índice: o `AGENTS.md` aponta para o
`INDEX.md` com o caminho completo.

**Do projeto** (uma vez, na montagem; ficam nos "Dados do projeto" do `INDEX.md`):

| Variável | O que é | Exemplo (Sistema Exemplo) |
|---|---|---|
| `<DOCS>` | Pasta dos documentos, com a barra no fim | `docs/` |
| `<ARCHITECTURE>` | Documento de arquitetura: padrão alvo, módulos ou camadas, decisões deliberadas | `ARCHITECTURE.md`, na pasta `<DOCS>` |
| `<CONVENTIONS>` | Documento de convenções: idioma, nomes, estilo, build, testes e lançamento | `CONVENTIONS.md`, na pasta `<DOCS>` |
| `<PY>` | Comando do Python 3.8+ | `py` (Windows sem `python` no PATH) |
| Idioma | Dos documentos e das respostas | Português |
| Fonte da versão | Arquivo de projeto ou de pacote que a ferramenta de build lê ([versions-and-release.md](versions-and-release.md)) | `<Projeto>.csproj` (`<Version>`) |
| Workflow de lançamento | Caminho do workflow, ou "nenhum" | `.github/workflows/release.yml` |

**De cada plano** (na montagem e a cada plano novo; ficam nos "Dados do plano" do `<PLAN>.md`):

| Variável | O que é | Exemplo (Sistema Exemplo) |
|---|---|---|
| `<GOAL>` | O que o plano entrega | Migração para a v3.0.0 |
| `<PLAN>` | Prefixo dos arquivos do plano, em inglês e maiúsculas, único no projeto | `MIGRATION` (outro esforço: proponha um nome e confirme) |
| `<PLAN_DIR>` | Pasta do plano: `<DOCS>plans/<PLAN>/` | `docs/plans/MIGRATION/` |
| `<START_DATE>` | Data do "ok" do plano | 01/12/2026 |
| Fases | `F1`…`Fn`, cada uma com um nome; a última costuma ser o fechamento | F1–F7 lógica; F8 telas; F9 fechamento |
| `<VALIDATION>` | Como um item é validado | Revisão contra os checklists do `<ARCHITECTURE>`; build só no Fechamento |
| `<COMMIT_PREFIX>` | Começo do título do commit dos itens do plano, diferente em cada plano | `Migração` |

## Arquivos opcionais de um plano

Todo plano tem os mesmos arquivos e o mesmo avanço. Só a lista de pendências (`<PLAN>-PENDING.md`) e a planilha
(`<PLAN>-PROGRESS.xlsx`) são opcionais: quando cada uma existe, e o que ela acrescenta, está em "Novo plano", no
[plans.md](plans.md#novo-plano), num lugar só.

Nas regras e nos modelos, o que só vale para o plano que tem alguma pendência vem marcado com "(com pendências)":

- **No `<PLAN>.md`:** sem nenhuma, tire o que tem a marcação (a coluna `P` e o item delas no Fechamento); com alguma,
  apague só a marcação. O `<PLAN>-PROGRESS.md` é igual nos dois casos, com zero no que não usa.
- **No `INDEX.md`:** mantenha os arquivos opcionais citados na seção do plano (em crases, sem link, com "não usado"), e
  marque `Não` na coluna `Existe?` de "Onde está cada assunto" enquanto nenhum plano os tiver.
- **Nas regras deste skill**, o texto fica **com a marcação**, para qualquer plano poder ter pendências sem mexer nelas.

## Atualizar um projeto já montado

Para levar um projeto montado com uma versão anterior do padrão (a do `AGENTS.md`) à versão atual, inclusive um
projeto de antes de 18/12/2026, que ainda tem as regras copiadas (`WORKFLOW.md`, a seção 1 do `<CONVENTIONS>`, os
modelos e as regras de contagem dentro dos arquivos do plano). A atualização também é um item: proponha e espere o
"ok" antes de cada passo que muda arquivos, e mover ou apagar arquivo segue "Como alterar arquivos"
([item-flow.md](item-flow.md)).

1. **Compare o projeto com o skill atual**, seção por seção, frase a frase, e mostre a tabela
   `Assunto | Hoje | Padrão novo | Proposta`. Cada diferença tem um destino:
   - **Regra de trabalho que o projeto tem e o skill não** (uma preferência do usuário): vai para o
     `<DOCS>CUSTOM-RULES.md`.
   - **Regra do projeto ou da stack** (vale só para esta linguagem, ferramenta ou sistema): fica no documento do
     assunto do projeto (`<ARCHITECTURE>`, `<CONVENTIONS>`, `BUSINESS-RULES.md`). O skill é genérico.
   - **O que o projeto faz diferente de propósito** (decisão registrada): vai para o `<DOCS>CUSTOM-RULES.md` (listado
     no `INDEX.md`, apontando para a entrada do `HISTORY`/`LOG`), e ali vale o projeto.
   - **Dado do projeto ou do plano** (números, endereços, decisões com data): fica no arquivo de acompanhamento dele
     (os "Dados do projeto", os "Dados do plano", o histórico).

   Nenhum arquivo é apagado antes desta comparação.
2. **Simule numa cópia fora do repositório:** anote os números de hoje (os itens, os resolvidos e as pendências de cada
   plano e do projeto), pela última linha de cada Avanço por dia; aplique a nova estrutura numa cópia temporária e rode
   nela o `count_progress.py` com `--update`. Os números têm de ser os mesmos antes de mexer no repositório. Os scripts só
   leem o formato atual: antes da conversão, eles param. Como copiar e apagar a pasta temporária envolve comandos no
   terminal, proponha o comando para o usuário rodar ou aprovar ([item-flow.md](item-flow.md)).
3. **Primeiro commit, só mover:** a pasta do plano (`git mv`, para o histórico do arquivo continuar), as pendências
   na mesma ordem (no formato antigo, o número `Pnn` é a posição delas) e os links. Nenhum texto de regra muda aqui. Sem
   nada a mover, este commit não existe.
4. **Segundo commit, a estrutura nova:**
   - `WORKFLOW.md`: apagado, com o "ok" do usuário (as regras estão no skill).
   - `AGENTS.md`: pelo modelo de [../repository.md](../repository.md), seção 1 (pré-requisito com a versão e regras
     essenciais); saem a "Memória da IA" e os "Desvios do padrão" (se houver desvios, vão para o
     `<DOCS>CUSTOM-RULES.md`, listado no `INDEX.md`).
   - `<DOCS>INDEX.md`: ganha os "Dados do projeto", passa a citar todos os documentos obrigatórios e opcionais do padrão
     (com a coluna `Existe?` em "Onde está cada assunto") e os arquivos novos; saem as linhas do `WORKFLOW.md`.
   - `<CONVENTIONS>`: a seção 1 fica com o título e o ponteiro ("Movida para o skill, rules/code.md"), mais o que
     for só do projeto; a seção de lançamento aponta para o skill e para os "Dados do projeto".
   - `CHANGELOG.md`: sai o "Como lançar uma versão"; a fonte da versão e o workflow vão para os "Dados do projeto".
   - Arquivos do plano: o HISTORY e o LOG perdem o bloco "Modelo" e ganham a linha de ponteiro; o PROGRESS perde as
     "Regras de contagem", os "Parâmetros do plano", o "Mapa da planilha" ou o guia dela e o "Checklist rápido" (decisão
     com data que só estava ali vai para o HISTORY); o "Para depois" do `<PLAN>.md` vai para o `<DOCS>ROADMAP.md`.
   - Arquivos que faltarem: `<DOCS>ROADMAP.md`, o registro geral (`HISTORY.md`, `LOG.md`, `PENDING.md`) e o
     `<DOCS>PROGRESS.md`, pelos modelos de [../documents.md](../documents.md). Os que já existirem perdem os modelos
     e as regras, como os do plano.
   - `<DOCS>PENDING.md`: sai a seção "Para o padrão" (projetos montados até 20/12/2026, revisão 7). As linhas que o skill
     ainda não tem vão para o `<DOCS>CUSTOM-RULES.md`; as que ele já tem só saem. O texto de todas fica na entrada do
     passo 5.
   - **Avanço de um plano no formato antigo** (`Plano inicial` e `Plano atual` no Avanço por dia, até 23/12/2026). Converta
     cada plano **ativo**; os encerrados ficam como estão, porque o `--all` lê só os itens deles:
     1. **`<PLAN>-PROGRESS.md`:** troque o cabeçalho do Avanço total pelo do modelo ([../documents.md](../documents.md),
        seção 8); os números das fases, o `--update` refaz. Se faltar a tabela "Outros indicadores", acrescente-a. No Avanço
        por dia, troque o cabeçalho e converta cada linha antiga pela tabela abaixo. Acrescente a seção "Avanço por fase",
        com uma linha para cada dia que já tem a sua no Avanço por dia, e nenhum outro: na cópia do passo 2, troque o
        `<PLAN>.md` pelo do último commit daquele dia e rode o
        `count_progress.py --plan <PLAN> --read --date <AAAA-MM-DD>`, que a mostra em "Por fase".
     2. **`<PLAN>.md`:** dos "Dados do plano", saem as linhas "Itens no início", "Módulos" e "Marca do adiado".
     3. **Conferência:** `count_progress.py --plan <PLAN> --update` tem de terminar com "Confere", e o total e o % resolvido
        do dia têm de ser os de antes.
     4. **Planilha:** a do formato antigo não é mais atualizada. Diga ao usuário que ele pode renomeá-la e pedir outra
        ([spreadsheet.md](spreadsheet.md#criar)).

     | Coluna nova | De onde vem, numa linha antiga |
     |---|---|
     | Cancelados | Os itens que já estavam `Cancelado` naquele dia (a data está na observação do item ou no histórico do git) |
     | Feitos | Os resolvidos do "Plano atual", menos os cancelados |
     | Bloqueados e Pendentes | Do "Em aberto": `17 (15 + 2 bloqueados)` são 2 bloqueados e 15 pendentes |
     | Adiados | `0` |
     | Total | O total do "Plano atual" |
     | Em aberto, % resolvido e as variações | Calculados das colunas acima, como em [counting.md](counting.md) |
     | Fases prontas | O que o histórico do git mostrar, ou `—` |
     | Pendências | A mesma fração, sem o percentual; `0/0` sem a lista |
     | Revisões | As entradas "(revisão)" daquele dia no `<PLAN>-HISTORY.md` |

   - **Lista de pendências no formato antigo** (a tabela do `<PLAN>-PENDING.md` sem a coluna `Nº`, até 23/12/2026). Converta-a
     junto com o avanço de cada plano **ativo**, antes do `--update` da conferência:
     1. **Abertas:** ponha as duas tabelas do modelo ([../documents.md](../documents.md), seção 4) no lugar da antiga. As
        linhas que restam vão para "Abertas", com o mesmo texto e o número pelo qual os itens as citam: a posição que
        tinham na tabela na `<START_DATE>` (o histórico do git a mostra) ou, nas acrescentadas depois, o que está em
        "Pendências acrescentadas", no `<PLAN>.md`.
     2. **Resolvidas:** as que já saíram da tabela voltam para cá, com o texto e a data da entrada "Pendência encerrada" do
        `<PLAN>-HISTORY.md` ou, se faltar, do histórico do git. As entradas do histórico ficam como estão.
     3. **O que sai:** a seção "Pendências acrescentadas" do `<PLAN>.md`.
     4. **Conferência:** o `--update` preenche as colunas dos itens. As resolvidas e o total têm de ser os de antes. Se uma
        linha mudar de tabela, a contagem à mão a tirou cedo ou tarde demais: mostre ao usuário.
   - **`<DOCS>PROGRESS.md` no formato antigo** (`Projeto` e `Δ` no Avanço por dia, até 23/12/2026), depois dos planos:
     1. Troque o cabeçalho das duas tabelas pelo do modelo ([../documents.md](../documents.md), seção 13); os números do
        Avanço total, o `--update` refaz. Saem a frase "Registro geral: ..." e, se não há planilha, a seção "Planilha".
     2. Converta cada linha do Avanço por dia: as situações, as fases prontas e as revisões são a soma dos planos naquele dia.
        De um plano ativo, valem as da linha já convertida (a última até o dia); de um encerrado, os status dos itens dele
        naquele dia, no histórico do git (depois do encerramento, são sempre os do fim). As pendências gerais e os pontos em
        aberto não mudam. O total e os resolvidos têm de bater com a fração de `Projeto`.
     3. **Conferência:** `count_progress.py --all --update` tem de terminar com "Confere".
   - **Script ou configuração no projeto** (`<DOCS>count_progress.py`, `contar_avanco.py` ou `progress_config.py`): não
     existem mais. Depois das conferências e com o "ok" do usuário, apague-os e troque pelos modelos atuais os textos que os
     citam (no `INDEX.md`, no "Avanço" do `<PLAN>.md` e na abertura dos PROGRESS.md); o histórico e o log não mudam. Se o
     projeto alterou o script, pare e pergunte antes.
5. **Registre** no `<DOCS>HISTORY.md` a entrada `Atualização para o padrão de <versão> (dd/mm/aaaa)`: o que mudou em
   cada arquivo e, **por inteiro**, o texto das regras que saíram dos arquivos (o `WORKFLOW.md`, a seção 1 do
   `<CONVENTIONS>`, os modelos, as regras de contagem, o guia da planilha), citando o commit em que esse texto estava
   por último.
6. **Confira:** a contagem igual à de antes, no `--plan` de cada plano ativo e no `--all`; os links funcionando; nenhuma
   regra perdida entre o texto antigo e o skill (passo 1); a versão no pré-requisito do `AGENTS.md`.
