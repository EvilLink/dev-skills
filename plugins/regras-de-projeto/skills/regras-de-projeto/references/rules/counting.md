# Regras: contagem do avanço

**Para:** ler ao atualizar o avanço de um plano ou do projeto inteiro, ao configurar um plano ou quando o script não
rodar ou não encontrar um arquivo. Vale direto deste skill: não é copiado para o projeto. O `<PLAN>-PROGRESS.md`
guarda só os dados e os "Parâmetros do plano" (os valores e as decisões daquele plano: itens iniciais, blocos, itens
criados depois), pelo modelo de [../documents.md](../documents.md).

## Conceitos de contagem

Contando as linhas das tabelas de fase do `<PLAN>.md` **no fim do dia**. A planilha não tem regra própria.

| Conceito | Regra |
|---|---|
| **Resolvidos** | `Feito` + `Cancelado` |
| **Pendentes** | `Pendente` + `Em análise` + `Aprovado` |
| **Bloqueados** | `Bloqueado` |
| **Adiados** (módulo B) | `Adiado` |
| **No dia** | Resolvidos naquele dia: a diferença para a linha anterior do plano atual |
| **Plano inicial** | Os <INITIAL_ITEMS> itens da <START_DATE>: denominador fixo, que compara os dias. Os criados depois ficam de fora |
| **Plano atual** | Todos os itens que existem no fim do dia (o denominador cresce quando um item é criado) |
| **Δ** | Diferença, em pontos percentuais, para a linha anterior (dos percentuais já arredondados); na primeira linha da tabela, `—`. Na planilha, sai dos percentuais exatos, e pode diferir em até 1 ponto |
| **Em aberto** | Itens não resolvidos, no formato "5 (3 + 2 bloqueados)" |
| **Resolvido** (com blocos; última coluna do Avanço total) | Resolvidos sobre os itens que contam na fase: nas fases principais, sem os adiados; na fase dos adiados, com eles; nas outras, todos. Por isso a coluna soma o total do plano |
| **Pendências** (módulo A) | Linhas removidas da tabela de Pendências do `<PLAN>-PENDING.md`, do total que existia no dia |

### Itens criados depois do plano inicial

Item criado numa sessão: acrescente o ID na lista "Itens criados depois" dos "Parâmetros do plano" do
`<PLAN>-PROGRESS.md` **e** no `CREATED_LATER` de `CONFIGS["<PLAN>"]`, no `<DOCS>progress_config.py`. Sem isso, o plano
inicial deixa de bater, e o script avisa e não grava.

### Pendências do <PLAN>-PENDING.md (módulo A)

Removidas = total do dia − linhas que ainda restam na tabela de Pendências do `<PLAN>-PENDING.md`. Conte as
**linhas restantes** dessa tabela, não ocorrências de `Pxx` no `<PLAN>.md`: um item do plano pode citar mais de um `P`,
e mais de um item pode citar o mesmo `P`. Pendência nova aumenta o total; as linhas dos dias anteriores não mudam.

## Montagem

### Bloco principal (opcional; obrigatório com o módulo B)

Quando o plano tem uma parte que importa medir à parte, o avanço ganha blocos. Com a fase dos adiados (módulo B), o
bloco é obrigatório: sem ele, o script desliga o módulo. Com fases de fechamento, proponha-o. Nos dois casos, o
principal é o resto. Sem elas, não há bloco: a tabela do dia fica com `Δ` e `Em aberto` sobre o plano todo (decisão do
usuário em 13/12/2026), e no Avanço total o percentual de cada fase (resolvidos sobre itens) vai na coluna
"Resolvidos", como no Total (decisão do usuário em 21/12/2026). No Sistema Exemplo, a "Lógica" (F1–F7 sem os itens de
tela) é a métrica principal; os itens de tela, adiados para a F8, formam o bloco "GUI"; a F9 é o "Fechamento". Nesse
caso:

- o Avanço total ganha a coluna "Resolvido" por fase (ver "Conceitos de contagem") e uma tabela
  `Bloco | Itens | Resolvidos | %`;
- o Avanço por dia troca as colunas `Δ` e `Em aberto` por `<Bloco>`, `Δ <bloco>` e `Falta na <bloco>`
  (ex.: `| Data | No dia | Plano inicial | Plano atual | Lógica | Δ lógica | Falta na lógica | Pendências |`);
- os "Parâmetros do plano" do `<PLAN>-PROGRESS.md` dizem quais fases formam cada bloco, e o script é configurado
  com eles (abaixo).

### Configurar o plano

O `count_progress.py` roda direto deste skill, sem cópia no projeto ("Scripts", no `SKILL.md`). O que ele precisa saber
do projeto fica no `<DOCS>progress_config.py` (modelo em [../documents.md](../documents.md), seção 15): um por projeto,
com uma entrada por plano em `CONFIGS` e o prefixo do plano como chave (`"MIGRATION"` →
`plans/MIGRATION/MIGRATION.md`, `plans/MIGRATION/MIGRATION-PROGRESS.md`). A IA o edita pela ferramenta de edição, como
qualquer arquivo ([item-flow.md](item-flow.md)).

Plano novo: acrescente a entrada dele, rode `count_progress.py --plan <PLAN> --update` e confira o "Confere", sem avisos.
A linha que ele grava, do dia em que o plano é criado, é o ponto de partida da evolução. A configuração de cada plano e
os "Parâmetros do plano" do PROGRESS.md dele andam juntos.

As chaves de cada entrada (a que fica de fora vale o padrão do script, em `DEFAULTS`):

| Chave | O que é |
|---|---|
| `DIR` | Opcional: a pasta dos arquivos do plano, relativa a `<DOCS>`. Sem ela, `plans/<PLAN>`; `"."` para um projeto montado antes das pastas por plano, com os arquivos soltos em `<DOCS>` |
| `INITIAL_ITEMS` | Itens do plano no primeiro dia; `None` desliga o "Plano inicial" |
| `CREATED_LATER` | IDs criados depois do primeiro dia |
| `PHASE_NAMES` | Opcional: nome de cada fase na saída; sem ele, vale o título da fase no plano |
| `PENDING_FILE` | Módulo A: o `<PLAN>-PENDING.md`, na pasta do plano (o caminho é relativo a ela); `None` desliga os indicadores de pendências e pontos em aberto |
| `PENDING_SECTION`, `OPEN_POINTS_SECTION` | Módulo A: o começo do título das duas seções do `<PLAN>-PENDING.md` (`## Pendências`, `## Pontos em aberto`) |
| `MAIN_BLOCK`, `MAIN_PHASES` | O bloco principal e as fases dele. Opcional; obrigatório com o módulo B |
| `DEFERRED_PHASE`, `DEFERRED_NAME`, `DEFERRED_MARK` | Módulo B: a fase que recebe os itens adiados das fases principais, o nome desse bloco e a marca na observação que identifica o item adiado (com qualquer status) |
| `OTHERS_NAME` | Opcional: o nome do bloco das fases que sobram |
| `DATE_CELL`, `TOTAL_COLUMNS`, `DAILY_COLUMNS` | Opcional: as células azuis de uma planilha preenchida à mão, para a saída do `--read` dizer onde digitar cada valor |

Configuração do Sistema Exemplo, para referência, já com as pendências no `MIGRATION-PENDING.md`. Ele foi montado
antes das pastas por plano, por isso o `"DIR": "."`; com os arquivos em `plans/MIGRATION/`, a chave sai:

```python
CONFIGS = {
    "MIGRATION": {
        "DIR": ".",                                  # arquivos soltos em docs/, de antes das pastas por plano
        "INITIAL_ITEMS": 85,
        "PENDING_FILE": "MIGRATION-PENDING.md",
        "PENDING_SECTION": "## Pendências de migração",
        "CREATED_LATER": {"F2-09", "F2-10", ...},   # os 35 itens criados depois de 01/12/2026
        "MAIN_BLOCK": "Lógica",
        "MAIN_PHASES": ["F1", "F2", "F3", "F4", "F5", "F6", "F7"],
        "DEFERRED_PHASE": "F8",
        "DEFERRED_NAME": "GUI",
        "DEFERRED_MARK": "depois de toda a lógica (F8)",
        "OTHERS_NAME": "Fechamento",
        "DATE_CELL": "C4",
        "TOTAL_COLUMNS": {"Resolvidos": "D", "Pendentes": "E", "Bloqueados": "F", "Adiados": "G"},
        "DAILY_COLUMNS": {"Data": "B", "Resolvidos (inicial)": "D", "Itens (inicial)": "E", "Resolvidos (atual)": "G",
                          "Itens (atual)": "H", "Resolvidos (lógica)": "J", "Itens (lógica)": "K", "Bloqueados": "P",
                          "Removidas": "Q", "Total de pendências": "R"},
    },
}
```

## Ler e atualizar

- **`count_progress.py --plan <PLAN> --read`** (o padrão, se nenhum dos dois for dito): conta, mostra o Avanço total e os
  valores da aba diária, sugere a linha do dia e confere a que já estiver no PROGRESS.md. **Nunca grava.** Use para saber
  o avanço ou conferir.
- **`count_progress.py --plan <PLAN> --update`**: faz a mesma contagem, grava no `<PLAN>-PROGRESS.md` e confere. Use
  no registro de cada lote, mesmo quando nenhum item foi resolvido ([record.md](record.md)): a tabela tem uma linha
  por dia de trabalho, e a desse dia fica com `No dia` 0. Só para consultar, use o `--read`. Rodar de novo sem mudança
  não altera o arquivo.

O `--update` grava a data, as tabelas do Avanço total (fases, blocos e "Outros indicadores") e a linha do dia: corrige a
de hoje ou acrescenta uma nova. Não toca no resto: os textos, os "Parâmetros do plano", os outros dias e as linhas e
colunas que não conhece. Ele **para sem gravar nada** quando:

- há algum aviso (a lista está abaixo);
- já existe uma linha mais nova que a data, porque a contagem é sempre do estado atual;
- falta uma tabela ou uma linha do modelo: crie-a pelo modelo ([../documents.md](../documents.md), seção 8 ou 13) e rode
  de novo;
- uma linha nova pede uma coluna que ele não conhece: use o `--read` e escreva a linha pela ferramenta de edição.

`--date AAAA-MM-DD` dá outra data à linha (ex.: a sessão que passou da meia-noite). Com um plano só em `CONFIGS`, o
`--plan` é dispensável; com mais de um, o script para e pede o plano. Os documentos sempre o escrevem, para o comando
continuar valendo quando o projeto ganhar outro plano.

Termina com código 1 se houver avisos ou divergência na conferência (mantém 0 quando ainda não existe a linha do dia).
Os avisos: item novo fora do `CREATED_LATER`; `DEFERRED_PHASE` sem `MAIN_BLOCK` ou fase configurada ausente no plano;
`Adiado` sem o módulo B (conta como pendente), fora das fases principais ou sem a marca; pendência que nenhum item cita.

A linha do dia sai no formato da tabela: o script lê o cabeçalho e preenche as colunas que conhece (`Data`, `No dia`,
`Plano inicial`, `Plano atual`, o nome do bloco, `Δ...`, `Falta...`/`Em aberto`, `Pendências`).

## Projeto inteiro (`--all`)

O avanço do projeto inteiro fica no `<DOCS>PROGRESS.md` (modelo em [../documents.md](../documents.md), seção 13), que
nasce com o primeiro plano. É atualizado **no fim da sessão**, uma vez, em toda sessão que alterou arquivos
([record.md](record.md)): o avanço de cada item já fica no `<PLAN>-PROGRESS.md` do plano.

Regras de contagem:

1. Entram **todos os planos de `CONFIGS`**, os encerrados inclusive. O status de cada um vem da tabela "Planos" do
   `<DOCS>INDEX.md`, onde ele é mantido; a coluna Status do `<DOCS>PROGRESS.md` é cópia.
2. Cada plano conta pelo **plano atual** (o total de itens de hoje). A comparação com o plano inicial fica só no
   `<PLAN>-PROGRESS.md`.
3. O total do projeto é a **soma dos itens** resolvidos (`Feito` + `Cancelado`) de todos os planos sobre a soma de
   todos os itens: um item vale o mesmo em qualquer plano.
4. Os blocos e os adiados de um plano entram aqui como itens comuns.
5. **Pendências gerais** são as linhas da tabela de "Pendências" do `<DOCS>PENDING.md`; **Pontos em aberto**, os
   tópicos da seção deles. Sem numeração fixa, contam o que resta, sem percentual.

`count_progress.py --all` aceita os mesmos `--read`, `--update` e `--date`, e não combina com o `--plan`. O `--read`
mostra o avanço por plano e o total, o registro geral, a linha do dia sugerida (com `—` no Δ da primeira linha) e a
conferência com a linha do `<DOCS>PROGRESS.md`. O `--update` grava nele a data, o Avanço total (com a linha de um
plano novo e o status de cada um, copiado do `INDEX.md`), a frase do registro geral e a linha do dia; não mexe nos
arquivos dos planos (termina com código 1 em avisos ou divergência, mantendo 0 quando ainda não existe a linha do
dia). Avisa quando um plano está no `INDEX.md` e não em `CONFIGS`, ou o contrário, quando a configuração de algum
plano cita fase inexistente ou `DEFERRED_PHASE` sem `MAIN_BLOCK`, e quando o `<DOCS>PROGRESS.md` não existe. Sem
`--plan` e com mais de um plano em `CONFIGS`, a mensagem de erro sugere o `--all`.

## Quando o Python não roda

O sandbox de algumas ferramentas bloqueia o atalho `py` do Windows (no Antigravity CLI, em 23/12/2026, até `py --version`
falhava), e o comando `python` pode abrir a loja da Microsoft. Não saia do sandbox por conta própria: use o caminho real
do interpretador no lugar do `<PY>`, e, se não o souber, peça ao usuário para rodar
`py -c "import sys; print(sys.executable)"`. Esse caminho é da máquina: não vai para os "Dados do projeto".

## Arquivo não encontrado

O script para, sem contar nada, quando não acha um arquivo de que precisa:

- o `<DOCS>progress_config.py`. Se houver um `<DOCS>count_progress.py` (ou `contar_avanco.py`), o projeto foi montado antes de 23/12/2026, e a
  configuração ainda está nele: siga "Atualizar um projeto já montado", em [setup.md](setup.md);
- o `<PLAN>.md` ou o `<PLAN>-PROGRESS.md` na pasta do plano (a chave do plano em `CONFIGS`, o `DIR` ou o `--plan`
  não batem com os arquivos);
- o plano pedido no `--plan`, quando ele não tem entrada em `CONFIGS`;
- o arquivo do `PENDING_FILE`, ou a seção de Pendências dentro dele;
- um arquivo de pendências, quando o plano cita `Pnn` na coluna P e o `PENDING_FILE` está `None`;
- no `--all`, o `<DOCS>INDEX.md` (ou a tabela "Planos" dele), o `<DOCS>PENDING.md` (ou a seção "Pendências" dele) e o
  `<PLAN>.md` de algum plano de `CONFIGS`. A falta do `<DOCS>PROGRESS.md` não para a contagem: vira aviso.

O script só avisa; quem decide é o usuário. A IA para e pergunta o que aconteceu, começando por uma pergunta: **há
algum arquivo no padrão antigo?** Antes de 15/12/2026, o script se chamava `contar_avanco.py`, a configuração tinha
nomes em português (`PLANO`, `ARQ_REGRAS`...), as pendências ficavam no `ARCHITECTURE.md`, as regras de trabalho
ficavam no `<PLAN>.md` e os arquivos do plano ficavam soltos em `<DOCS>`, sem `plans/<PLAN>/`. Confira lendo os
arquivos, sem confiar só no que diz a configuração. Depois, ofereça os caminhos:

1. **Manter onde está:** apontar a configuração para o arquivo real (ex.: `"DIR": "."` para os arquivos soltos em
   `<DOCS>`; `"PENDING_FILE": "ARCHITECTURE.md"`, relativo à pasta do plano), com os nomes novos das chaves.
2. **Migrar para o formato novo:** mover as seções de Pendências e de Pontos em aberto para o `<PLAN>-PENDING.md`,
   sem mudar a ordem das linhas (a numeração `Pnn` é a posição delas), ou os arquivos do plano para
   `<DOCS>plans/<PLAN>/` (com a nota no topo de cada um e os links atualizados, como manda o princípio 3). Mover é
   decisão do usuário: avise e espere o "ok".
3. **Criar do zero:** um `<PLAN>-PENDING.md` novo. Só quando o plano não cita nenhum `Pnn`: com citações, os números
   deixariam de existir, e o script avisaria a cada execução. Nesse caso, explique por que o caminho não serve.

A escolha vai para o `<DOCS>HISTORY.md`, como trabalho fora dos planos ([record.md](record.md)).
