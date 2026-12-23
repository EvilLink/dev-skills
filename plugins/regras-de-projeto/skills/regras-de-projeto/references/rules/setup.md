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
2. **Proponha os valores das [variáveis](#variáveis) do projeto e do primeiro plano, e os
   [módulos](#módulos-opcionais) do plano**, com a sua sugestão para cada um, pelo que viu no repositório.
3. **Monte com o usuário a primeira versão do plano:** as fases (com o papel de cada uma: principal, adiados ou
   fechamento), os itens e a ordem. É uma proposta: revise com o usuário até o "ok". A data do "ok" é a
   `<START_DATE>`, e o número de itens nesse dia é o `<INITIAL_ITEMS>`.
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
   invente funcionalidade, requisito nem status. No módulo A, crie também o `<PLAN>-PENDING.md`.
8. **`AGENTS.md`** com o pré-requisito (este skill), o ponteiro para o índice e as regras essenciais; `CLAUDE.md` só
   com `@AGENTS.md`; `.github/copilot-instructions.md` apontando para o `AGENTS.md` (modelos em
   [../repository.md](../repository.md), seção 1); e `<DOCS>INDEX.md` com os "Dados do projeto" (os valores das
   variáveis do projeto), "Onde está cada assunto" (inclusive o mapa de módulos ou camadas e a coluna `Existe?`), a
   tabela "Planos" e o mapa de **todos os documentos obrigatórios e opcionais** do padrão — mantendo os opcionais ainda
   não criados citados em crases e marcados como `Não` em `Existe?` ([../documents.md](../documents.md), seção 9). O
   `<DOCS>CUSTOM-RULES.md` só é criado se o projeto já tiver alguma regra de trabalho própria
   ([../documents.md](../documents.md), seção 14).
9. **Configure a contagem:** crie o `<DOCS>progress_config.py`, com a entrada do plano em `CONFIGS`
   ([../documents.md](../documents.md), seção 15), e o `<DOCS>PROGRESS.md` do projeto inteiro (seção 13). Rode
   `count_progress.py --plan <PLAN> --update` e `count_progress.py --all --update` (que lê o `INDEX.md` do passo 8): eles
   gravam a primeira linha do dia em cada PROGRESS.md, e os dois têm de terminar com "Confere", sem avisos (veja
   [counting.md](counting.md), "Montagem"). Os scripts não são copiados para o projeto.
10. **Planilhas:** ofereça a do plano (módulo C) e a do projeto inteiro, dizendo em uma linha o que cada uma mostra, e
    crie só a que o usuário aceitar ([spreadsheet.md](spreadsheet.md)). Por padrão, nenhuma.
11. **Registre a versão do padrão** (a data e a revisão do `SKILL.md`, no formato `dd/mm/aaaa, revisão n`) no
    pré-requisito do `AGENTS.md`, como no modelo: é a versão mínima do skill que o projeto exige.
12. **Informe** os arquivos criados, sugira o commit e pergunte quem faz ([commits.md](commits.md)).

Projeto ainda sem plano de itens (pequeno ou começando): `AGENTS.md`, `README.md`, `CHANGELOG.md`, o `<DOCS>INDEX.md`,
o `<DOCS>ROADMAP.md`, o registro geral (`HISTORY.md`, `LOG.md`, `PENDING.md`), o `<ARCHITECTURE>`, o `<CONVENTIONS>`
e, se o sistema tem regra de negócio, o `BUSINESS-RULES.md` bastam. O `progress_config.py`, o `PROGRESS.md` e a pasta
`plans/` entram com o primeiro plano. Pergunte.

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
| `<INITIAL_ITEMS>` | Itens do plano nessa data (denominador fixo do "Plano inicial") | 85 |
| Fases | `F1`…`Fn`, cada uma com nome e papel: principal, adiados ou fechamento | F1–F7 principais; F8 GUI (adiados); F9 fechamento |
| `<MARK>` | Módulo B: texto que marca o item adiado | `GUI: depois de toda a lógica (F8).` |
| `<VALIDATION>` | Como um item é validado | Revisão contra os checklists do `<ARCHITECTURE>`; build só no Fechamento |
| `<COMMIT_PREFIX>` | Começo do título do commit dos itens do plano, diferente em cada plano | `Migração` |

## Módulos opcionais

Partes do padrão que só entram quando um plano precisa delas: A. Pendências, B. Adiados e C. Planilha. A definição
de cada um (quando usar e o que acrescenta) está em "Novo plano", no [plans.md](plans.md#novo-plano), num lugar só.
Cada plano escolhe os seus, e eles ficam nos "Dados do plano". Proponha ao usuário quais usar, junto com as variáveis
do plano.

Nas regras e nos modelos, o que pertence a um módulo vem marcado com "(módulo A)", "(módulo B)" ou "(módulo C)".

- **Nos arquivos do plano** (`<PLAN>.md` e `<PLAN>-PROGRESS.md`): tire tudo o que for de módulo que o plano não usa e
  apague a marcação do que fica. Na seção do plano no `INDEX.md`, mantenha os arquivos opcionais dos módulos citados
  (em crases, sem link, indicando módulo não usado), e marque `Não` na coluna `Existe?` de "Onde está cada assunto"
  enquanto nenhum plano usar o módulo. Sem o módulo A, a coluna `P` sai da tabela de fase, não há `<PLAN>-PENDING.md`,
  e a entrada do plano no `progress_config.py` fica sem `PENDING_FILE`. Sem o módulo B, não há status `Adiado` nem fase dos
  adiados, e a entrada fica sem `DEFERRED_PHASE`.
- **Nas regras deste skill**, o texto dos módulos fica **com a marcação**. Ele vale só para os planos que usam o
  módulo, como dizem os "Dados do plano"; assim, um plano novo pode usar um módulo sem mexer nas regras.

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
     (os "Parâmetros do plano", o "Mapa da planilha", os "Dados do projeto").

   Nenhum arquivo é apagado antes desta comparação.
2. **Simule numa cópia fora do repositório:** aplique a nova estrutura numa cópia temporária fora do repositório e rode
   o script do projeto e o do skill. Os dois têm de dar os mesmos números (Avanço total, linha do dia e pendências) antes de
   mexer no repositório. Como copiar e apagar a pasta temporária envolve comandos no terminal, proponha o comando para
   o usuário rodar ou aprovar ([item-flow.md](item-flow.md)).
3. **Primeiro commit, só mover:** a pasta do plano (`git mv`, para o histórico do arquivo continuar), as pendências
   na mesma ordem (a numeração `Pnn` é a posição delas) e os links. Nenhum texto de regra muda aqui. Sem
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
   - Arquivos do plano: o HISTORY e o LOG perdem o bloco "Modelo" e ganham a linha de ponteiro; o PROGRESS troca as
     "Regras de contagem" pelos "Parâmetros do plano" (só o que é do plano), o guia da planilha pelo "Mapa da
     planilha" e perde o "Checklist rápido"; o "Para depois" do `<PLAN>.md` vai para o `<DOCS>ROADMAP.md`.
   - Arquivos que faltarem: `<DOCS>ROADMAP.md`, o registro geral (`HISTORY.md`, `LOG.md`, `PENDING.md`) e o
     `<DOCS>PROGRESS.md`, pelos modelos de [../documents.md](../documents.md). Os que já existirem perdem os modelos
     e as regras, como os do plano.
   - `<DOCS>PENDING.md`: sai a seção "Para o padrão" (projetos montados até 20/12/2026, revisão 7). As linhas que o skill
     ainda não tem vão para o `<DOCS>CUSTOM-RULES.md`; as que ele já tem só saem. O texto de todas fica na entrada do
     passo 5.
   - `<DOCS>count_progress.py` (projetos montados antes de 23/12/2026):
     1. **Configuração:** leve o `CONFIGS` e o `GENERAL_SHEET` dele para um `<DOCS>progress_config.py` novo
        ([../documents.md](../documents.md), seção 15), com os mesmos valores. No `contar_avanco.py`, de antes de
        15/12/2026, as chaves têm nomes em português: troque-os pelos atuais ([counting.md](counting.md), "Configurar o
        plano"). Se o projeto alterou outra parte do script, pare e pergunte antes.
     2. **Conferência:** rode o script do projeto (que não conhece o `--read`) e o do skill, com `--read`, para o mesmo
        dia: os números têm de ser iguais.
     3. **Textos que citam o script antigo ou a planilha "só do usuário":** troque pelos dos modelos atuais. Ficam no
        `INDEX.md`; no "Avanço" do `<PLAN>.md`; na abertura, nos "Parâmetros do plano" e na "Planilha" do
        `<PLAN>-PROGRESS.md`; e na abertura e na "Planilha" do `<DOCS>PROGRESS.md`. O histórico e o log não mudam.
     4. **Só então**, com o "ok" do usuário, apague o script do projeto.
5. **Registre** no `<DOCS>HISTORY.md` a entrada `Atualização para o padrão de <versão> (dd/mm/aaaa)`: o que mudou em
   cada arquivo e, **por inteiro**, o texto das regras que saíram dos arquivos (o `WORKFLOW.md`, a seção 1 do
   `<CONVENTIONS>`, os modelos, as regras de contagem, o guia da planilha), citando o commit em que esse texto estava
   por último.
6. **Confira:** a contagem igual à de antes, no `--plan` de cada plano e no `--all`; os links funcionando; nenhuma
   regra perdida entre o texto antigo e o skill (passo 1); a versão no pré-requisito do `AGENTS.md`.

Quando o script não encontra um arquivo por causa de nomes ou lugares antigos, veja também "Arquivo não encontrado",
em [counting.md](counting.md).
