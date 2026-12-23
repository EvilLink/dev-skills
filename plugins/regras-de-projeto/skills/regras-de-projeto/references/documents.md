# Documentos de `<DOCS>`

Como criar e manter os documentos da pasta `<DOCS>`. Os modelos usam as variáveis da montagem (`<GOAL>`,
`<PLAN>`, `<PLAN_DIR>`, `<DOCS>`, `<ARCHITECTURE>`, `<CONVENTIONS>`, `<PY>`, `<MARK>`...; veja
references/rules/setup.md) e `<...>` para o que se preenche.

Os documentos do projeto guardam o **acompanhamento** (planos, histórico, log, avanço, pendências) e o que é **do
projeto** (arquitetura, convenções da stack, regras de negócio). As regras de trabalho, os modelos de entrada e as
regras de contagem ficam neste skill e não são copiados: cada arquivo leva só uma linha que aponta para cá.

Onde fica cada arquivo:

```
<DOCS>
├── INDEX.md, ROADMAP.md, <ARCHITECTURE>, <CONVENTIONS>, BUSINESS-RULES.md, CUSTOM-RULES.md (opcional), progress_config.py    comuns ao projeto
├── HISTORY.md, LOG.md, PENDING.md                                                                 registro geral
├── PROGRESS.md, PROGRESS.xlsx (opcional, só a pedido do usuário)                                  avanço do projeto inteiro
└── plans/
    └── <PLAN>/            a <PLAN_DIR> de cada plano, uma pasta por plano
        └── <PLAN>.md, <PLAN>-PENDING.md, <PLAN>-HISTORY.md, <PLAN>-LOG.md, <PLAN>-PROGRESS.md, <PLAN>-PROGRESS.xlsx
```

Os arquivos de um plano apontam para os comuns com `../../` (`[<ARCHITECTURE>](../../<ARCHITECTURE>)`), e os comuns
apontam para os do plano com `plans/<PLAN>/` (`[<PLAN>.md](plans/<PLAN>/<PLAN>.md)`).

1. [Visão geral](#1-visão-geral)
2. [`<ARCHITECTURE>`: a arquitetura](#2-architecture-a-arquitetura)
3. [`<CONVENTIONS>`: as convenções](#3-conventions-as-convenções)
4. [`<PLAN>-PENDING.md`: pendências e pontos em aberto (módulo A)](#4-plan-pendingmd-pendências-e-pontos-em-aberto-módulo-a)
5. [`<PLAN>.md`: o plano](#5-planmd-o-plano)
6. [`<PLAN>-HISTORY.md`: histórico de concluídos](#6-plan-historymd-histórico-de-concluídos)
7. [`<PLAN>-LOG.md`: log de sessões](#7-plan-logmd-log-de-sessões)
8. [`<PLAN>-PROGRESS.md`: avanço](#8-plan-progressmd-avanço)
9. [`INDEX.md`: o mapa dos documentos](#9-indexmd-o-mapa-dos-documentos)
10. [`BUSINESS-RULES.md`: as regras de negócio](#10-business-rulesmd-as-regras-de-negócio)
11. [`ROADMAP.md`: o futuro](#11-roadmapmd-o-futuro)
12. [Registro geral: `HISTORY.md`, `LOG.md` e `PENDING.md`](#12-registro-geral-historymd-logmd-e-pendingmd)
13. [`PROGRESS.md`: o avanço do projeto inteiro](#13-progressmd-o-avanço-do-projeto-inteiro)
14. [`CUSTOM-RULES.md`: regras customizadas do projeto](#14-custom-rulesmd-regras-customizadas-do-projeto)
15. [`progress_config.py`: a configuração da contagem](#15-progress_configpy-a-configuração-da-contagem)

---

## 1. Visão geral

| Arquivo | Papel | Quem escreve | Quando |
|---|---|---|---|
| `INDEX.md` | Dados do projeto, mapa dos arquivos e tabela "Planos", com o status de cada plano | O agente | Quando um arquivo é criado, renomeado, dividido ou removido, quando um plano começa ou é encerrado e quando um dado do projeto muda |
| `<ARCHITECTURE>` | Padrão alvo da arquitetura: visão geral, módulos ou camadas, decisões deliberadas, uma seção por área com checklist | O agente, só com decisão do usuário | Quando uma regra de arquitetura muda |
| `<CONVENTIONS>` | Convenções da linguagem e da stack: idioma, nomes, estilo, visibilidade, build, testes e lançamento | O agente, só com decisão do usuário | Quando uma convenção muda |
| `BUSINESS-RULES.md` | Regras de negócio que valem sempre: níveis de acesso, quem pode fazer o quê e as regras que saíram dos planos. Só existe quando o sistema tem regra de negócio | O agente, só com decisão do usuário | Quando uma permissão é decidida e quando um plano é encerrado |
| `CUSTOM-RULES.md` | Regras de trabalho próprias do projeto: as que divergem do skill `regras-de-projeto` e as que ele não prevê (prevalecem sobre o skill). Só existe quando o projeto tem alguma | O agente, só com decisão do usuário | Quando o usuário decide criar, alterar ou revogar uma regra de trabalho neste projeto |
| `<PLAN>-PENDING.md` (módulo A) | Tabelas de Pendências e Pontos em aberto | O agente | Uma pendência sai quando os itens que a citam são concluídos; um ponto sai quando o usuário decide |
| `ROADMAP.md` | O futuro: versões ainda não lançadas e ideias sem versão, com o que já foi decidido de cada uma | O agente, só com o "ok" do usuário | Quando uma ideia entra ou muda de versão, quando um plano abre e quando uma versão sai |
| `HISTORY.md`, `LOG.md`, `PENDING.md` | Registro geral: o trabalho fora dos planos, as decisões que não dependem de um plano, as pendências gerais e os pontos em aberto | O agente | Como os do plano (rules/record.md); o LOG só nas sessões com trabalho fora dos planos |
| `<PLAN>.md` | Dados do plano e fases com o status dos itens | O agente: status **depois de cada implementação** | Durante a sessão |
| `<PLAN>-HISTORY.md` | O que mudou em cada item concluído, as decisões e as alternativas descartadas | O agente, **depois de cada implementação** | Durante a sessão |
| `<PLAN>-LOG.md` | Uma entrada por sessão: o que foi feito e o "Ao retomar" | O agente | No fim da sessão |
| `<PLAN>-PROGRESS.md` | Avanço total, avanço por dia e os parâmetros do plano (itens iniciais, blocos, itens criados depois) | Os números, o `count_progress.py --update`; os parâmetros e os textos, o agente | Depois de cada implementação, logo após o plano e o histórico |
| `PROGRESS.md` | Avanço do projeto inteiro: todos os planos e o registro geral, com a linha do dia | Os números, o `count_progress.py --all --update`; os textos, o agente | No fim da sessão, em toda sessão que alterou arquivos |
| `progress_config.py` | O que os scripts do skill precisam saber de cada plano (seção 15). Os scripts rodam direto do skill e não ficam no projeto | O agente | Quando um plano começa e quando um item é criado depois do primeiro dia |
| `<PLAN>-PROGRESS.xlsx` (módulo C) | Painel com gráficos | O usuário, ou o `progress_spreadsheet.py` | **Só quando o usuário pedir** (rules/spreadsheet.md) |
| `PROGRESS.xlsx` (opcional) | Painel do projeto inteiro | O usuário | Quando ele quiser, copiando os números do `PROGRESS.md` geral |

Como os arquivos são escritos (o "só acrescentado", a decisão com data e dono, os nomes da época ao renomear e o
lugar de cada informação estão nos princípios 3, 4 e 6, em rules/principles.md, e não se repetem aqui):

- Cada arquivo abre com um parágrafo curto: o que ele tem, o que não tem e onde está o resto (com links). Os
  arquivos de acompanhamento (HISTORY, LOG, PENDING, PROGRESS) não trazem o modelo da entrada nem as regras: só a
  linha "Modelo e regras: skill `regras-de-projeto`, references/documents.md, seção <n>".
- Arquivo grande demais para ler de uma vez se divide, sem mudar o texto, e a divisão é registrada. Foi assim
  que nasceram o HISTORY e o LOG: o MIGRATION.md do Sistema Exemplo passou de 300 KB.
- Links entre os arquivos usam âncoras (`MIGRATION-PROGRESS.md#avanço-total`).

### Cabeçalho do `<ARCHITECTURE>` e do `<CONVENTIONS>`

Os dois documentos abrem com o mesmo cabeçalho, sem status do projeto (o status fica no README e no `AGENTS.md`;
o andamento, no plano):

- **Com o módulo A em algum plano** (há código legado):

  ```markdown
  > Este documento descreve o padrão do projeto. Código que não o segue é legado: **não use como exemplo**.
  > Andamento e desvios conhecidos: nos planos listados no [INDEX.md](INDEX.md) (os `<PLAN>-PENDING.md`).
  ```

- **Sem o módulo A:** só a primeira frase, `> Este documento descreve o padrão do projeto.` Sem os arquivos do plano,
  sem o ponteiro de andamento.

---

## 2. `<ARCHITECTURE>`: a arquitetura

O `<ARCHITECTURE>` (por padrão, `ARCHITECTURE.md`, na pasta `<DOCS>`). Só arquitetura: o que não é (convenções,
pendências) tem documento próprio.

```markdown
# Arquitetura do <Projeto>

<cabeçalho, veja "Cabeçalho do <ARCHITECTURE> e do <CONVENTIONS>">

Convenções de código em [<CONVENTIONS>](<CONVENTIONS>).

---

## 1. Visão geral

<Stack e arquitetura em uma linha. Diagrama de dependências num bloco de código.>

| Módulo ou camada | Responsabilidade | Pode depender de |
|---|---|---|
| `<Módulo ou camada>` | <o que faz> | <de quem depende> |

### Decisões deliberadas

Pontos que fogem do padrão clássico por escolha. **Não "corrija" estes pontos** sem decisão do usuário.

| Decisão | Motivo | Não faça |
|---|---|---|
| **<Decisão>** | <por que, com exemplo> | <o que não fazer> |

---

## 2. <Módulo ou camada>

### 2.1 Estrutura
### 2.2 Regras de dependência
### 2.x <Regra>, com um exemplo de código no padrão
### 2.9 Checklist: <tarefa típica, ex.: novo módulo ou recurso>

- [ ] <item conferível na revisão>
```

- Cada seção de módulo ou camada termina num **checklist**: é o critério de revisão quando o build não serve (como
  durante uma migração) e a lista que o agente confere antes de dizer que terminou.
- A numeração das seções (2.5, 3.8) é citada no plano, nas propostas e nos commits: evite renumerar.
- **Não entra:** regra de negócio (`BUSINESS-RULES.md`); nomes, estilo e uso de ferramentas (`<CONVENTIONS>`); regra de
  trabalho (este skill); estado do plano, como "item bloqueado até..." ou "decidir na fase 8" (`<PLAN>.md`). Na
  autorização, por exemplo, o `<ARCHITECTURE>` diz **como** a permissão é conferida no código; **quem pode fazer o
  quê** fica no `BUSINESS-RULES.md`.
- Ao tirar uma seção citada em outros lugares, deixe o título com um ponteiro (ex.: "Movida para o
  BUSINESS-RULES.md, seção 2"), para a numeração não mudar.

---

## 3. `<CONVENTIONS>`: as convenções

O `<CONVENTIONS>` (por padrão, `CONVENTIONS.md`, na pasta `<DOCS>`). As convenções da linguagem e da stack, combinadas
com o usuário na montagem. As regras de código do padrão ficam em [rules/code.md](rules/code.md), e não são copiadas.

```markdown
# Convenções do <Projeto>

<cabeçalho, veja "Cabeçalho do <ARCHITECTURE> e do <CONVENTIONS>">

Arquitetura em [<ARCHITECTURE>](<ARCHITECTURE>). As regras de código do padrão estão no skill
`regras-de-projeto` (references/rules/code.md).

---

## 1. Idioma
## 2. Nomes (tabela `Tipo | Padrão | Exemplo`)
## 3. Estilo e formatação
## 4. Visibilidade
## 5. Build e testes
## 6. Lançamento
```

- O que não se sabe na montagem vira `<!-- TODO: ... -->`: não invente convenção.
- Como no `<ARCHITECTURE>`, a numeração das seções é citada: evite renumerar.
- Num projeto montado antes de 18/12/2026, a seção 1 era "Regras de código", copiada do skill: ao atualizar, ela fica
  com o título e um ponteiro ("Movida para o skill, rules/code.md"), para a numeração citada não mudar.
- **Build e testes** diz os comandos e quando rodá-los. Quem diz se o build valida um item do plano é a linha
  "Validação" dos "Dados do plano" de cada `<PLAN>.md` (ex.: só revisão até o Fechamento): a regra de validação mora
  só lá, e esta seção não a repete. Projeto sem plano: vale o que esta seção diz.

---

## 4. `<PLAN>-PENDING.md`: pendências e pontos em aberto (módulo A)

Só com o módulo A. Fica na pasta do plano, porque os itens do plano citam as pendências (`Pnn`) e as resolvem. É o
arquivo que o `count_progress.py` lê no `PENDING_FILE`.

```markdown
# <GOAL>: pendências e pontos em aberto

Desvios conhecidos do padrão e decisões ainda não tomadas. O padrão está no [<ARCHITECTURE>](../../<ARCHITECTURE>) e
no [<CONVENTIONS>](../../<CONVENTIONS>); os itens que resolvem cada pendência, no [<PLAN>.md](<PLAN>.md) (coluna P).
Modelo e regras: skill `regras-de-projeto`, references/documents.md, seção 4, e references/rules/record.md.

## Pendências

Desvios conhecidos do padrão. **Não copie estes padrões.** Ao tocar num arquivo, o trecho alterado segue o
padrão; migrar o resto só com confirmação. A linha sai desta tabela quando todos os itens do plano que a citam
são concluídos, e fica registrada no histórico.

| Local | Problema | Padrão correto |
|---|---|---|

## Pontos em aberto

Decisões ainda não tomadas. **Não implemente nenhuma delas por conta própria:** quando a tarefa chegar num
destes pontos, pergunte ao usuário e, depois da decisão, registre a regra no documento do assunto e tire o item daqui.

- <decisão pendente>
```

- Numa migração, a seção pode se chamar "Pendências de migração" (o script reconhece qualquer título que comece com
  `## Pendências`; veja `PENDING_SECTION` em references/rules/counting.md).
- Com a tabela de Pendências vazia no Fechamento, a seção fica, sem a tabela.

---

## 5. `<PLAN>.md`: o plano

O que falta, em que ordem e o status de cada item, com os dados do plano. É de onde o `count_progress.py` conta. As
regras de trabalho não ficam aqui: são comuns a todos os planos e moram neste skill.

````markdown
# <GOAL>: andamento

<O que é o plano.> As regras de trabalho estão no skill `regras-de-projeto`, a arquitetura no
[<ARCHITECTURE>](../../<ARCHITECTURE>) e as convenções no [<CONVENTIONS>](../../<CONVENTIONS>); aqui ficam **o que
falta, em que ordem e o status de cada item**, com a decisão resumida na linha do item. Os outros arquivos do plano
estão nesta pasta e no [INDEX.md](../../INDEX.md).

Este arquivo, o <PLAN>-HISTORY.md e o <PLAN>-LOG.md são **só acrescentados**: itens, decisões e entradas não são
apagados.

## Dados do plano

Os valores deste plano para as variáveis das regras do skill.

| Dado | Valor |
|---|---|
| Prefixo (`<PLAN>`) | <PLAN> |
| Objetivo (`<GOAL>`) | <GOAL> |
| Início (`<START_DATE>`) | <dd/mm/aaaa> |
| Itens no início (`<INITIAL_ITEMS>`) | <n> |
| Módulos | <A. Pendências, B. Adiados, C. Planilha, ou "nenhum"> |
| Validação (`<VALIDATION>`) | <como um item é validado> |
| Título do commit (`<COMMIT_PREFIX>`) | <Migração> |
| Marca do adiado (`<MARK>`, módulo B) | <GUI: depois de toda a lógica (F8).> |

## Pendências acrescentadas (módulo A)

<Pendências acrescentadas ao `<PLAN>-PENDING.md` depois da `<START_DATE>`, com o número que receberam (ex.:
`P73 = "<texto da linha>" (F3-31)`). Veja rules/status-and-columns.md, no skill.>

## Marco de validação

<Opcional. Quando o projeto começa com o build quebrado (ex.: uma migração), o build só é cobrado na fase de
Fechamento, e até lá a validação é por revisão, contra os checklists do <ARCHITECTURE>. Não faça consertos só para
compilar. Registre aqui a sondagem inicial (erros por área e a fase que os resolve), para comparar no Fechamento.>

## Avanço

O avanço fica no [<PLAN>-PROGRESS.md](<PLAN>-PROGRESS.md). Os números saem do status dos itens daqui: o
`count_progress.py`, do skill `regras-de-projeto`, conta e os grava lá.

---

## F1 — <Nome da fase>

<O que vale para a fase toda, em uma linha (ex.: "Sem efeito no banco."). A divisão da fase em lotes, aprovada pelo
usuário, numa linha (ex.: "Lotes (decisão do usuário em dd/mm/aaaa): 1. F1-01 a F1-03 — <entrega>; 2. ..."; veja
rules/status-and-columns.md, no skill). Regras de negócio da fase, se houver,
numa tabela | # | Regra |, com R1, R2... (veja rules/status-and-columns.md, no skill). Permissão vai direto para o
BUSINESS-RULES.md; as outras regras que continuam valendo vão para lá no encerramento do plano.>

| ID | Item | P | Seção | Status | Decisão / observação |
|---|---|---|---|---|---|
| F1-01 | <o que fazer, curto> | P01 | 2.5 | Pendente | |

## F<n> — <Fase dos adiados> (módulo B)

<Só quando o plano adia parte do trabalho para uma fase própria (ex.: "toda a lógica antes da GUI"). A decisão que
criou a fase, com a data; a ordem sugerida dos adiados, por ID; e a regra: item adiado é o que tem a marca
**<MARK>** na observação, e ele conta sempre nesta fase, com qualquer status.>

| ID | Item | P | Seção | Status | Decisão / observação |
|---|---|---|---|---|---|

## F<n> — Fechamento

| ID | Item | P | Seção | Status | Decisão / observação |
|---|---|---|---|---|---|
| F<n>-01 | Validação final (build e testes); comparar com a sondagem inicial do Marco de validação | — | — | Pendente | |
| F<n>-02 | Montar o changelog da versão a partir do <PLAN>-HISTORY.md e do HISTORY.md geral | — | — | Pendente | |
| F<n>-03 | Módulo A: tabela de Pendências do <PLAN>-PENDING.md vazia (a seção fica, sem a tabela) e Pontos em aberto resolvidos, ou com o destino de cada um decidido (o PENDING.md geral) | — | — | Pendente | |
````

- Ideias para depois do objetivo do plano não ficam aqui: vão para o `ROADMAP.md` (rules/roadmap.md).

- Na tabela "Dados do plano", as variáveis ficam trocadas pelos valores; só a coluna "Dado" mostra o nome delas.
- Sem o módulo B, tire a seção da fase dos adiados e a linha da marca; sem o módulo A, a coluna P, a seção
  "Pendências acrescentadas" e o terceiro item do Fechamento saem.

---

## 6. `<PLAN>-HISTORY.md`: histórico de concluídos

Uma entrada por lote concluído (ou parte, ou revisão). Serve de base para o changelog, por isso classifica o que
mudou nos termos do Keep a Changelog.

```markdown
# <GOAL>: histórico de concluídos

O que mudou em cada item concluído, com as decisões do usuário e as alternativas descartadas: é a base do changelog.
O plano e o status ficam no [<PLAN>.md](<PLAN>.md); onde paramos, no [<PLAN>-LOG.md](<PLAN>-LOG.md); o avanço,
no [<PLAN>-PROGRESS.md](<PLAN>-PROGRESS.md). Este arquivo é **só acrescentado**, com a entrada mais recente primeiro.
Modelo e regras: skill `regras-de-projeto`, references/documents.md, seção 6, e references/rules/record.md.

## Histórico de concluídos
```

Modelo da entrada (onde, quando e como registrar, a ordem e os títulos dos outros casos: rules/record.md):

```markdown
### F1-01 — <título curto> (dd/mm/aaaa)
- **Origem:** <por que o item existe ou mudou> (opcional)
- **Adicionado:** ...
- **Alterado:** ...
- **Removido:** ...
- **Corrigido:** ...
- **Decisões do usuário:** <a escolha> (A). Descartado <a alternativa> (B: <motivo prático>).
- **Ajuste à proposta, na implementação:** <o que mudou e por quê> (só se houve)
- **Regras novas ou alteradas (<ARCHITECTURE>, <CONVENTIONS> ou BUSINESS-RULES.md):** <seção ou Rnn> (<o quê>)
- **Arquivos:** novos `...`; alterados `...`; apagados `...`
- **Pendência encerrada** (módulo A): P02 — "<texto da linha removida do <PLAN>-PENDING.md>"
```

Num lote de vários itens, o título leva os IDs e a entrega (`### F3-02, F3-03, F4-01 — <entrega> (dd/mm/aaaa)`), e
cada linha do modelo que muda de um item para outro ganha uma linha por item (`- **Adicionado:**`, seguida de
`  - F3-02: ...` e `  - F3-03: ...`).

---

## 7. `<PLAN>-LOG.md`: log de sessões

Uma entrada por sessão em que o plano foi trabalhado (regras em rules/record.md).

```markdown
# <GOAL>: log de sessões

Uma entrada por sessão: o que foi feito, as decisões, o avanço e o **"Ao retomar"** (o próximo passo). Ao retomar,
leia a última entrada. A entrada nova entra **no fim**, quando a sessão acaba; o arquivo é **só acrescentado**.
Modelo e regras: skill `regras-de-projeto`, references/documents.md, seção 7, e references/rules/record.md.

## Log de sessões
```

Modelo da entrada:

```markdown
### dd/mm/aaaa
- Ao retomar: <o que o `git status` mostrou e de quem eram as mudanças>.
- **<IDs do lote> feitos** (<a entrega, em uma linha>). Decisões do usuário: <...>. Commit `<hash>` (ou "sem commit").
- **Itens criados ou cancelados:** <IDs e motivo>.
- **Regras novas ou alteradas no <ARCHITECTURE>, no <CONVENTIONS> ou no BUSINESS-RULES.md:** <seções ou Rnn e o que mudou>.
- **Visto e não corrigido:** <desvios encontrados fora do escopo, com onde estão>.
- **Decisões abertas:** <o que espera o usuário>.
- **Preferências do usuário nesta sessão:** <como ele quis trabalhar, se apareceu algo novo>.
- **Avanço:** <bloco principal, se houver> X/Y (Z%), total X/Y (Z%); no dia, N resolvidos (<IDs>).
- **Sessão encerrada** <com tudo commitado, menos este registro | com <IDs> sem commit; mensagem sugerida: "...">.
- **Ao retomar:** conferir o `git status` e <o próximo passo concreto>. Ordem sugerida:
  1. **<ID>** (<o que é>): <o que decidir; se pede confirmação de banco ou de pacote>.
  2. ...
```

Só as linhas que se aplicam.

---

## 8. `<PLAN>-PROGRESS.md`: avanço

O único lugar do avanço. Os números não nascem aqui: saem do status dos itens no plano. O `count_progress.py --update`
os grava e confere.

```markdown
# <GOAL>: avanço

Onde fica o **avanço** do plano ([Avanço total](#avanço-total) e [Avanço por dia](#avanço-por-dia)) e os parâmetros
dele. Os números não nascem aqui: saem do status dos itens no [<PLAN>.md](<PLAN>.md) e, no módulo A, da tabela de
[Pendências](<PLAN>-PENDING.md#pendências) do <PLAN>-PENDING.md. O `count_progress.py`, do skill `regras-de-projeto`,
conta tudo de lá e grava aqui o Avanço total e a linha do dia. Se divergirem, vale a contagem do script. Modelo e
regras de contagem: skill `regras-de-projeto`, references/documents.md, seção 8, e references/rules/counting.md.

## Avanço total

Retrato do plano inteiro **hoje**, por fase. Diferente do Avanço por dia, esta tabela é **reescrita** depois de
cada implementação.

Atualizado em: **DD/MM/AAAA**.

| Fase | Itens | Resolvidos | Pendentes | Bloqueados | Adiados (módulo B) | Resolvido (com blocos) |
|---|---|---|---|---|---|---|
| F1 — <nome> | 0 | 0 | 0 | 0 | 0 | 0/0 (0%) |
| **Total** | **0** | **0 (0%)** | 0 | 0 | 0 | |

| Bloco (com blocos) | Itens | Resolvidos | % |
|---|---|---|---|
| <Bloco principal> | 0 | 0 | 0% |

| Outros indicadores (módulo A) | Total | Resolvidos | % |
|---|---|---|---|
| Pendências do <PLAN>-PENDING.md (linhas removidas) | 0 | 0 | 0% |
| Pontos em aberto do <PLAN>-PENDING.md (restantes) | 0 | — | — |

## Avanço por dia

Uma linha por dia de trabalho. A primeira nasce com o plano, como ponto de partida; depois, a primeira implementação do
dia acrescenta a linha, e as seguintes a atualizam. As linhas antigas não mudam. Mede **itens**, não esforço.

| Data | No dia | Plano inicial | Plano atual | Δ | Em aberto | Pendências (módulo A) |
|---|---|---|---|---|---|---|

## Parâmetros do plano

Os valores e as decisões deste plano que a contagem usa. Andam junto com `CONFIGS["<PLAN>"]` no
[progress_config.py](../../progress_config.py).

- **Plano inicial:** <INITIAL_ITEMS> itens em <START_DATE>.
- **Blocos** (se houver): <nome do bloco principal> = <fases>; <bloco dos adiados> = <fase> (módulo B); <outro> =
  <fases>. <Decisão do usuário que criou cada bloco, com a data.>
- **Pendências** (módulo A): total de <n> (P01–P<n>) desde <data>. Pendência acrescentada aumenta o total, com a data.
- <Outra decisão de contagem deste plano, com a data, se houver.>

### Itens criados depois

Itens criados depois de <START_DATE>, hoje <n> (<INITIAL_ITEMS> + <n> = <total>, o plano atual):

| Origem | Itens |
|---|---|

## Planilha (módulo C)

A [`<PLAN>-PROGRESS.xlsx`](<PLAN>-PROGRESS.xlsx) só muda quando o usuário pede. Como atualizar ou preencher: skill
`regras-de-projeto`, references/rules/spreadsheet.md.

### Mapa da planilha

| Parte | Onde |
|---|---|
| Aba "Avanço total": data do retrato | `C4` |
| Aba "Avanço total": linhas das fases | <ex.: 7 a 15> |
| Aba "Avanço total": blocos e Total | <ex.: linhas 18 a 21> |
| Células de conferência | <ex.: `C24` e `C25`> |
| Aba "Avanço por dia": tabela do Excel | <ex.: `tblAvancoDia`> |
| Colunas próprias, além das do modelo | <ex.: `T` a `W` totais fora do bloco principal, em fórmula> |
```

- O Avanço total é reescrito depois de cada implementação; o Avanço por dia só ganha linhas (a do dia é atualizada). Quem
  grava os dois é o `count_progress.py --update`: mantenha os títulos das colunas, o `Atualizado em: **DD/MM/AAAA**` e o
  `**Total**` como no modelo, que é por eles que o script acha o que mudar.
- **Com blocos:** a tabela `Bloco | Itens | Resolvidos | %` fica no Avanço total, e no Avanço por dia as colunas `Δ` e
  `Em aberto` viram `<Bloco> | Δ <bloco> | Falta na <bloco>` ([rules/counting.md](rules/counting.md)). Sem blocos,
  saem a coluna "Resolvido" e a tabela de blocos, e a coluna "Resolvidos" de cada fase leva o percentual, como a do
  Total (ex.: `3 (60%)`, o percentual da coluna "Resolvido" da saída do script).
- Em "Outros indicadores" (módulo A), `Pontos em aberto` mostra em `Total` os tópicos **restantes** (sem numeração
  fixa) e `—` em `Resolvidos` e `%`, mantendo todos os indicadores do módulo A na mesma tabela.
- Os "Parâmetros do plano" guardam o que é **daquele plano** (números, fases, decisões com data). O que vale para
  todos (o que é Resolvido, Plano atual, Δ...) fica em references/rules/counting.md, e não se repete aqui.
- Sem o módulo C, a seção "Planilha" sai. O guia da planilha (cores, passo a passo, armadilhas) fica em
  references/rules/spreadsheet.md; aqui fica só o "Mapa da planilha", com os endereços que são daquela planilha.

Bloco principal, script e planilha: veja references/rules/counting.md e references/rules/spreadsheet.md.

---

## 9. `INDEX.md`: o mapa dos documentos

O mapa do projeto: os dados do projeto, em que arquivo e seção está cada assunto (com a coluna `Existe?` indicando o
que já foi criado), o que cada arquivo tem e quando ler, e a lista dos planos com o status de cada um. Não tem regras,
só aponta. Fica em `<DOCS>` e é o primeiro arquivo que o `AGENTS.md` manda abrir. Todo projeto tem um, mesmo sem plano,
e na montagem ele **cita todos os documentos obrigatórios e opcionais do padrão**.

```markdown
# Documentos do <Projeto>

Mapa do projeto: os dados do projeto, em que arquivo e seção está cada assunto, e o que cada arquivo tem. Este
arquivo não tem regras: as de trabalho estão no skill `regras-de-projeto`, e as do projeto, nos
documentos listados. As instruções para agentes de IA estão no [AGENTS.md](../AGENTS.md).

## Dados do projeto

Os valores deste projeto para as variáveis das regras do skill.

| Dado | Valor |
|---|---|
| Pasta dos documentos (`<DOCS>`) | `docs/` |
| Arquitetura (`<ARCHITECTURE>`) | `ARCHITECTURE.md` |
| Convenções (`<CONVENTIONS>`) | `CONVENTIONS.md` |
| Comando do Python (`<PY>`) | `py` |
| Idioma | Português |
| Fonte da versão | `<arquivo de projeto ou de pacote>` |
| Workflow de lançamento | `.github/workflows/release.yml` (ou "nenhum") |

## Onde está cada assunto

| Para | Leia | Existe? |
|---|---|---|
| Começar, retomar ou encerrar uma sessão; propor, implementar e registrar um item; commit; planos | O skill `regras-de-projeto` (pré-requisito, no [AGENTS.md](../AGENTS.md)) | Sim |
| Visão para quem usa o sistema e histórico de versões lançadas | [README.md](../README.md) e [CHANGELOG.md](../CHANGELOG.md) | Sim |
| Regras de trabalho próprias deste projeto (opcional) | [CUSTOM-RULES.md](CUSTOM-RULES.md) | Sim / Não |
| Validar um item | "Validação", nos "Dados do plano" de cada plano (veja [Planos](#planos); sem plano: [<CONVENTIONS>, 5](<CONVENTIONS>#5-build-e-testes)) | Sim |
| Mexer em <módulo ou camada> | [<ARCHITECTURE>, <n>](<ARCHITECTURE>#<âncora>) (checklist: <n.n>) | Sim |
| Idioma, nomes e estilo | [<CONVENTIONS>, 1 a 3](<CONVENTIONS>#1-idioma) | Sim |
| Regras de negócio e quem pode fazer o quê (opcional) | [BUSINESS-RULES.md](BUSINESS-RULES.md) | Sim / Não |
| O que falta, onde paramos, decisões e avanço de cada plano (com plano) | `<PLAN>.md`, `<PLAN>-LOG.md`, `<PLAN>-HISTORY.md` e `<PLAN>-PROGRESS.md` (veja [Planos](#planos)) | Sim / Não |
| Trabalho fora dos planos, decisões gerais e "Ao retomar" geral | [LOG.md](LOG.md) e [HISTORY.md](HISTORY.md) | Sim |
| Desvios conhecidos e pontos em aberto de um plano (módulo A, opcional) | `<PLAN>-PENDING.md` de cada plano (veja [Planos](#planos)) | Sim / Não |
| Pendências gerais e pontos em aberto | [PENDING.md](PENDING.md) | Sim |
| O que vem depois (versões futuras e ideias sem versão) | [ROADMAP.md](ROADMAP.md) | Sim |
| Avanço do projeto inteiro e configuração da contagem (com plano) | [PROGRESS.md](PROGRESS.md) e [progress_config.py](progress_config.py) | Sim / Não |
| Painel em planilha do projeto inteiro (opcional) | [PROGRESS.xlsx](PROGRESS.xlsx) | Sim / Não |
| Painel em planilha de um plano (módulo C, opcional) | `<PLAN>-PROGRESS.xlsx` de cada plano (veja [Planos](#planos)) | Sim / Não |

## Planos

| Plano | Objetivo | Status |
|---|---|---|
| [<PLAN>](plans/<PLAN>/<PLAN>.md) | <GOAL> | Ativo desde <dd/mm/aaaa> |

## Raiz

| Arquivo | O que tem | Quando ler |
|---|---|---|
| [README.md](../README.md) | O que é o sistema, como instalar e usar, para quem usa | Para conhecer o sistema |
| [CHANGELOG.md](../CHANGELOG.md) | O que mudou em cada versão | Ao preparar ou consultar uma versão |
| [AGENTS.md](../AGENTS.md) | Instruções para agentes de IA: o pré-requisito (o skill), o ponteiro para este índice e as regras essenciais | Antes de qualquer mudança |

## Comuns

| Arquivo | O que tem | Quando ler |
|---|---|---|
| [<ARCHITECTURE>](<ARCHITECTURE>) | Padrão alvo da arquitetura: módulos ou camadas, decisões deliberadas, checklists | Antes de mexer no código de um módulo ou camada |
| [<CONVENTIONS>](<CONVENTIONS>) | Convenções da stack: idioma, nomes, estilo, build, testes e lançamento | Antes de escrever ou revisar código |
| [ROADMAP.md](ROADMAP.md) | Versões futuras e ideias sem versão, com o que já foi decidido de cada uma | Antes de propor uma funcionalidade nova ou ao abrir um plano |
| [HISTORY.md](HISTORY.md) | O trabalho fora dos planos e as decisões que não dependem de nenhum plano | Para saber por que algo é como é, fora dos planos |
| [LOG.md](LOG.md) | Uma entrada por sessão que teve trabalho fora dos planos, com o "Ao retomar" | Ao começar ou retomar uma sessão |
| [PENDING.md](PENDING.md) | Pendências e pontos em aberto que não são de nenhum plano | Ao tocar o assunto de uma pendência |
| [BUSINESS-RULES.md](BUSINESS-RULES.md) | Regras de negócio que valem sempre: níveis de acesso e quem pode fazer o quê (opcional) | Antes de propor ou mudar uma regra do sistema ou uma permissão |
| [CUSTOM-RULES.md](CUSTOM-RULES.md) | Regras de trabalho próprias do projeto (prevalecem sobre o skill; opcional) | Antes de qualquer trabalho, no início de toda sessão |
| [PROGRESS.md](PROGRESS.md) | Avanço do projeto inteiro: todos os planos e o registro geral, com a linha do dia (com plano) | No fim da sessão |
| [PROGRESS.xlsx](PROGRESS.xlsx) | Painel com gráficos do projeto inteiro (opcional) | Só quando o usuário pedir |
| [progress_config.py](progress_config.py) | O que os scripts do skill precisam saber de cada plano: itens iniciais, itens criados depois, módulos (com plano) | Ao criar um item ou um plano |

## Plano <PLAN>: <GOAL>

Pasta [plans/<PLAN>/](plans/<PLAN>/).

| Arquivo | O que tem | Quando ler |
|---|---|---|
| [<PLAN>.md](plans/<PLAN>/<PLAN>.md) | Dados do plano, fases e status dos itens | Ao escolher ou propor um item |
| [<PLAN>-PENDING.md](plans/<PLAN>/<PLAN>-PENDING.md) (módulo A) | Pendências e pontos em aberto (opcional) | Ao tocar código legado ou decidir um ponto |
| [<PLAN>-HISTORY.md](plans/<PLAN>/<PLAN>-HISTORY.md) | O que mudou em cada item concluído, com as decisões | Para saber por que algo é como é |
| [<PLAN>-LOG.md](plans/<PLAN>/<PLAN>-LOG.md) | Uma entrada por sessão, com o "Ao retomar" | Ao começar ou retomar uma sessão |
| [<PLAN>-PROGRESS.md](plans/<PLAN>/<PLAN>-PROGRESS.md) | Avanço total e por dia, parâmetros do plano | Depois de cada implementação |
| [<PLAN>-PROGRESS.xlsx](plans/<PLAN>/<PLAN>-PROGRESS.xlsx) (módulo C) | Painel com gráficos (opcional) | Só quando o usuário pedir |
```

- **Tabela "Dados do projeto":** os valores combinados na montagem, um por variável do projeto
  (rules/setup.md, "Variáveis"). Ao seguir as regras do skill, a IA lê aqui o valor de `<ARCHITECTURE>`,
  `<CONVENTIONS>`, `<PY>`...
- **Tabela "Onde está cada assunto":** uma linha por assunto, cobrindo **todos os documentos obrigatórios e opcionais**
  do padrão, apontando o arquivo e a seção (com âncora) e terminando na coluna **`Existe?`** (`Sim` ou `Não`). O mapa
  de módulos ou camadas do projeto (uma linha "Mexer em <módulo ou camada>" por área, com a seção e o checklist) mora
  aqui. Ela aponta, não repete a regra. Seção nova, renumerada ou movida num documento: atualize a linha na mesma
  mudança.
- **Todos os documentos citados desde a montagem (obrigatórios e opcionais):** `BUSINESS-RULES.md`, `CUSTOM-RULES.md`,
  `PROGRESS.md`, `PROGRESS.xlsx`, `progress_config.py` e os arquivos opcionais dos planos (`<PLAN>-PENDING.md` e
  `<PLAN>-PROGRESS.xlsx`) **não são removidos** do `INDEX.md` quando ainda não existem ou quando um módulo não é
  usado. Enquanto um arquivo não existir no projeto, marque `Não` na coluna `Existe?` de "Onde está cada assunto" e
  escreva o nome dele em crases, sem link quebrado (ex.: `` `CUSTOM-RULES.md` ``, `` `PROGRESS.xlsx` ``), em todas as
  tabelas do índice (indicando "(módulo não usado)" na seção do plano, quando for o caso). Assim que o arquivo existir
  (inclusive as planilhas `.xlsx`), troque `Existe?` para `Sim` e transforme o nome em link; nas linhas de "Onde está
  cada assunto" que cobrem arquivos por plano (`<PLAN>.md`…, `<PLAN>-PENDING.md`, `<PLAN>-PROGRESS.xlsx`), aponte para
  a seção `[Planos](#planos)` quando `Existe?` for `Sim` (os links diretos de cada arquivo ficam em
  `## Plano <PLAN>: <GOAL>`).
- **Tabela "Planos":** uma linha por plano, ativo ou encerrado, na ordem em que começaram. O status é "Ativo desde
  dd/mm/aaaa" ou "Encerrado em dd/mm/aaaa (ativo desde dd/mm/aaaa)", que mantém a data de início. É aqui que o
  status de um plano é mantido: o `AGENTS.md` aponta para cá, e a coluna Status do `PROGRESS.md` geral é cópia.
- Cada plano tem a sua seção "Plano <PLAN>: <GOAL>", com todos os arquivos do modelo (obrigatórios e opcionais de
  módulo), também depois de encerrado. Projeto ainda sem plano: a seção `## Planos` fica sem tabela (ex.: "Nenhum plano
  aberto ainda."), sem seções `## Plano <PLAN>`, e as linhas de planos, `PROGRESS.md`, `PROGRESS.xlsx` e
  `progress_config.py` continuam citadas em "Onde está cada assunto" (com `Não` em `Existe?`) e em "Comuns" (em crases,
  sem link); "Validar um item" aponta para o `<CONVENTIONS>`, seção 5 (Build e testes).
- Arquivo novo (ou opcional criado depois), renomeado, dividido ou removido em `<DOCS>` ou na raiz, e plano que começa
  ou é encerrado: atualize o `INDEX.md` (incluindo `Existe?` e links) na mesma mudança.

---

## 10. `BUSINESS-RULES.md`: as regras de negócio

As regras do sistema que valem **sempre**, e não só enquanto durar um plano. Fica em `<DOCS>`, é uma só por projeto e
só existe quando o sistema tem regra de negócio. Sem ela, a regra só teria lugar no plano, que é encerrado, e as
permissões acabariam no `<ARCHITECTURE>`.

```markdown
# Regras de negócio do <Projeto>

As regras do sistema que valem **sempre**, e não só enquanto durar um plano. **Como** a permissão é conferida no código está
no [<ARCHITECTURE>](<ARCHITECTURE>).

- Regra nova ou alterada só com decisão do usuário, com a data; diga o que valia antes.
- A tela pode esconder o que a pessoa não pode fazer, mas a regra vale no service.

## 1. Níveis de acesso
## 2. <Contexto>: quem pode fazer o quê
## <n>. Regras ainda no plano (tabela `Regras | Assunto | Onde`)
```

- **Permissão** (quem pode fazer o quê) vai direto para cá, quando é decidida, com o próximo número `R` do projeto.
- **As outras regras** nascem no plano (`R22`, no cabeçalho da fase) e ganham uma linha em "Regras ainda no plano",
  que só aponta para elas. No encerramento do plano, as que continuam valendo vêm para a seção do assunto, com o mesmo
  número, e a linha sai dessa tabela. No plano, o texto fica como registro da decisão.
- A numeração `R` é única no projeto: um plano novo continua do maior número já usado, em qualquer plano ou aqui.
- O `<ARCHITECTURE>` fica só com **como** a permissão é conferida no código.
- As regras são citadas pelo número `R`, não pela seção: uma seção nova pode entrar onde couber.

---

## 11. `ROADMAP.md`: o futuro

As versões ainda não lançadas e as ideias sem versão. Fica em `<DOCS>`, é um só por projeto e nasce na montagem, só
com o "Sem versão" vazio. As regras (o que entra, plano aberto, lançamento) estão em
[rules/roadmap.md](rules/roadmap.md).

```markdown
# ROADMAP

O que vem depois: as versões ainda não lançadas e as ideias sem versão. O que já saiu está no
[CHANGELOG.md](../CHANGELOG.md); o que está em andamento, no plano da versão. Modelo e regras: skill
`regras-de-projeto`, references/documents.md, seção 11, e references/rules/roadmap.md.

## v<X.Y.0>

**Tema:** <uma linha>
**Status:** Planejada
**Plano:** [<PLAN>](plans/<PLAN>/<PLAN>.md) (só com o plano aberto)

| Item | Decisão | Anotado em | Detalhe |
|---|---|---|---|
| <Nome do item> | Decidida | dd/mm/aaaa | <Uma frase, ou o link para a nota ou o plano> |

### Notas: <item>

<Texto longo da decisão, até o plano da versão abrir.>

## Sem versão

| Item | Decisão | Anotado em | Detalhe |
|---|---|---|---|
```

- Na montagem, o arquivo tem só a introdução e o "Sem versão", com a tabela vazia.
- As âncoras das notas (`ROADMAP.md#notas-<item>`) podem ser citadas no plano e no `<ARCHITECTURE>`; ao mover uma nota
  para o plano, atualize esses links.

---

## 12. Registro geral: `HISTORY.md`, `LOG.md` e `PENDING.md`

O que não pertence a nenhum plano: o trabalho fora dos planos, as decisões que não dependem de um plano e as
pendências gerais. Ficam na raiz de `<DOCS>`, sem prefixo, com a mesma estrutura dos arquivos de um plano, e nascem na
montagem, vazios. Onde, quando e como registrar: [rules/record.md](rules/record.md). O avanço do projeto inteiro
(`PROGRESS.md`) está na seção 13.

### `HISTORY.md`

```markdown
# Histórico geral

O que mudou fora dos planos e as decisões que não dependem de nenhum plano, com a data, a origem e as alternativas
descartadas. O que é de um plano fica no `<PLAN>-HISTORY.md` dele; onde paramos, no [LOG.md](LOG.md); as pendências
gerais, no [PENDING.md](PENDING.md). Este arquivo é **só acrescentado**, com a entrada mais recente primeiro. Modelo e
regras: skill `regras-de-projeto`, references/documents.md, seção 12, e references/rules/record.md.

## Histórico
```

Modelo da entrada:

```markdown
### <Assunto> (dd/mm/aaaa)
- **Origem:** <por que o trabalho existe ou mudou> (opcional)
- **Adicionado:** ...
- **Alterado:** ...
- **Removido:** ...
- **Corrigido:** ...
- **Decisões do usuário:** <a escolha> (A). Descartado <a alternativa> (B: <motivo prático>).
- **Ajuste à proposta, na implementação:** <o que mudou e por quê> (só se houve)
- **Regras novas ou alteradas:** <documento, seção> (<o quê>)
- **Arquivos:** novos `...`; alterados `...`; apagados `...`
- **Pendência resolvida:** "<texto da linha do PENDING.md>"
```

Decisão sem implementação: título `### <Assunto> — decisão (dd/mm/aaaa)`, só com a origem e as decisões.

### `LOG.md`

```markdown
# Log geral de sessões

Uma entrada por sessão que teve trabalho fora dos planos: o que foi feito, as decisões e o **"Ao retomar"**. O
trabalho de um plano fica no `<PLAN>-LOG.md` dele. Ao retomar, leia a última entrada. A entrada nova entra **no fim**;
o arquivo é **só acrescentado**. Modelo e regras: skill `regras-de-projeto`, references/documents.md,
seção 12, e references/rules/record.md.

## Log de sessões
```

Modelo da entrada:

```markdown
### dd/mm/aaaa
- Ao retomar: <o que o `git status` mostrou e de quem eram as mudanças>.
- **<Assunto> feito** (<resumo em uma linha>). Decisões do usuário: <...>. Commit `<hash>` (ou "sem commit").
- **Decisões sem implementação:** <assunto e a decisão, com o link para a entrada do HISTORY.md>.
- **Regras novas ou alteradas:** <documento, seção e o que mudou>.
- **Pendências gerais:** <acrescentadas ou resolvidas no PENDING.md>.
- **Visto e não corrigido:** <desvios encontrados fora do escopo, com onde estão>.
- **Decisões abertas:** <o que espera o usuário>.
- **Preferências do usuário nesta sessão:** <como ele quis trabalhar, se apareceu algo novo>.
- **Sessão encerrada** <com tudo commitado, menos este registro | com <assunto> sem commit; mensagem sugerida: "...">.
- **Ao retomar:** conferir o `git status` e <o próximo passo concreto>.
```

Só as linhas que se aplicam.

### `PENDING.md`

```markdown
# Pendências gerais e pontos em aberto

O que falta fazer ou decidir e não pertence a nenhum plano. As pendências de um plano ficam no `<PLAN>-PENDING.md` dele; as ideias para versões futuras, no [ROADMAP.md](ROADMAP.md).
Modelo e regras: skill `regras-de-projeto`, references/documents.md, seção 12, e references/rules/record.md.

## Pendências

## Pontos em aberto
```

Com conteúdo, cada seção ganha o seu formato:

- **Pendências:** `| Local | Problema | O que fazer | Anotada em |`, uma linha por pendência (`Local` é um arquivo, uma
  pasta ou "sistema").
- **Pontos em aberto:** um tópico (`- `) por decisão ainda não tomada, com a data em que foi anotado.

Com a tabela esvaziada, a seção fica, sem a tabela. O `count_progress.py --all` conta as linhas de "Pendências" e os
tópicos de "Pontos em aberto". Regra ou preferência nova de trabalho não entra aqui: vai para o `CUSTOM-RULES.md`
(seção 14).

---

## 13. `PROGRESS.md`: o avanço do projeto inteiro

Todos os planos, os encerrados inclusive, e o registro geral. Fica na raiz de `<DOCS>` e nasce com o primeiro plano,
junto com o `progress_config.py`. O `count_progress.py --all --update` grava os números. Regras de contagem:
rules/counting.md, "Projeto inteiro (`--all`)"; quando atualizar: rules/record.md.

```markdown
# Avanço do projeto

O **avanço do projeto inteiro**: todos os planos, os encerrados inclusive, e o registro geral. O avanço de cada plano,
fase a fase, fica no `<PLAN>-PROGRESS.md` dele. Os números saem do status dos itens de cada plano, da tabela "Planos"
do [INDEX.md](INDEX.md) e do [PENDING.md](PENDING.md); o `count_progress.py`, do skill `regras-de-projeto`, conta e os
grava aqui. Se divergirem, vale a contagem do script. Modelo e regras: skill `regras-de-projeto`,
references/documents.md, seção 13, e references/rules/counting.md.

## Avanço total

Atualizado em: **DD/MM/AAAA**.

| Plano | Status | Itens | Resolvidos | Bloqueados | Resolvido |
|---|---|---|---|---|---|
| [<PLAN>](plans/<PLAN>/<PLAN>-PROGRESS.md) | Ativo desde dd/mm/aaaa | 0 | 0 | 0 | 0/0 (0%) |
| **Total** | | **0** | **0** | **0** | **0/0 (0%)** |

Registro geral: <n> pendências gerais e <n> pontos em aberto.

## Avanço por dia

| Data | Projeto | Δ | Pendências gerais | Pontos em aberto |
|---|---|---|---|---|

## Planilha

Sem planilha por enquanto. O modelo de criação da `PROGRESS.xlsx` está no skill `regras-de-projeto`,
references/rules/spreadsheet.md; se ela for criada, quem a preenche é o usuário, e as células azuis vão para o
`GENERAL_SHEET` do [progress_config.py](progress_config.py).
```

- O Avanço total é reescrito no fim da sessão; o Avanço por dia só ganha linhas (a do dia é atualizada).
- **Δ** é a diferença, em pontos percentuais, para a linha anterior; na primeira linha, `—`.
- Uma linha por plano, na ordem da tabela "Planos" do `INDEX.md`. Plano novo entra, e plano encerrado muda de status,
  na mesma mudança que altera o `INDEX.md`.
- **Planilha:** sem ela, a seção diz só isso, como no modelo. Com ela, a seção ganha o "Mapa da planilha", como na
  seção 8 (abas, linhas, células de conferência, tabela do Excel), com o caminho da `PROGRESS.xlsx`.

---

## 14. `CUSTOM-RULES.md`: regras customizadas do projeto

Regras de trabalho próprias deste projeto: as que divergem do skill `regras-de-projeto` e as que ele não prevê. Fica em
`<DOCS>`, é opcional e **só é criado quando o projeto tem alguma regra dessas** (não nasce vazio na montagem, assim como
o `BUSINESS-RULES.md`). Ele já aparece listado no `INDEX.md` desde a montagem (com `Não` na coluna `Existe?` de `Onde
está cada assunto` e em crases em `Comuns`); ao criá-lo, troque `Existe?` para `Sim` e adicione o link no `INDEX.md`,
sem alterar o `AGENTS.md`, e passe a lê-lo no início de toda sessão ([rules/session.md](rules/session.md)). **Aqui, vale
o projeto:** o que está registrado neste arquivo prevalece sobre o skill.

```markdown
# Regras customizadas do <Projeto>

Regras de trabalho próprias deste projeto: as que divergem do skill `regras-de-projeto` e as que ele não prevê. **Aqui,
vale o projeto** (prevalece sobre o skill). As decisões completas e as alternativas descartadas ficam no
[HISTORY.md](HISTORY.md) (ou no `<PLAN>-HISTORY.md` do plano correspondente). Modelo e regras: skill
`regras-de-projeto`, references/documents.md, seção 14, e references/rules/conduct.md.

- Regra nova, alteração ou revogação só com decisão explícita do usuário, com data. Se ela diverge do skill, a IA
  consulta antes o motivo da regra original e explica o impacto prático da divergência.
- Este arquivo é **só acrescentado**: regra revogada é riscada (`~~texto~~`) com a data e o link para o `HISTORY`/`LOG`
  que a revogou, sem apagar a linha.
- Toda entrada aponta para o `HISTORY`/`LOG` que a criou **e** para toda entrada que a alterou ou excepcionou (seja
  ajuste permanente ou pontual).

| Regra do skill | O que vale neste projeto | Decisão | Histórico / Log |
|---|---|---|---|
| <regra original e arquivo do skill, ou `—` se o skill não a prevê> | <o que o projeto faz> | Decisão do usuário em dd/mm/aaaa | [HISTORY.md](HISTORY.md#<âncora>) / [LOG.md](LOG.md#<âncora>) |
```

- **Rastreabilidade obrigatória:** cada linha aponta com link para a entrada do `HISTORY.md` / `<PLAN>-HISTORY.md` e/ou
  `LOG.md` / `<PLAN>-LOG.md` que criou a regra e para cada entrada posterior que a alterou (inclusive ajustes ou
  exceções pontuais).
- **Sem mexer no `AGENTS.md`:** ao criar, alterar ou revogar entradas aqui, atualize apenas este arquivo, o `INDEX.md`
  (na criação, trocando `Existe?` para `Sim` e adicionando o link) e o `HISTORY`/`LOG` correspondente; o `AGENTS.md` não
  muda.
- **Exceção pontual** a uma regra do skill (que vale só para um item ou sessão e não vira regra do projeto) fica só na
  observação do item (`<PLAN>.md`) e no `HISTORY`/`LOG` ([rules/conduct.md](rules/conduct.md)). Se uma exceção
  pontual alterar uma regra já registrada aqui, acrescente nela o link do `HISTORY`/`LOG` dessa alteração.

---

## 15. `progress_config.py`: a configuração da contagem

O que os scripts deste skill (`count_progress.py` e `progress_spreadsheet.py`) precisam saber dos planos e não dá para ver
nos arquivos deles. Fica em `<DOCS>`, um por projeto, e nasce com o primeiro plano, com uma entrada por plano. É dado, e
não código: a IA o cria e o altera pela ferramenta de edição. O que cada chave quer dizer está em rules/counting.md,
"Configurar o plano"; a que o plano não usa fica de fora.

```python
"""Configuração da contagem do avanço, lida pelos scripts do skill regras-de-projeto. Uma entrada por plano; anda junto
com os "Parâmetros do plano" do <PLAN>-PROGRESS.md. Chaves: references/rules/counting.md, no skill."""

CONFIGS = {
    "<PLAN>": {
        "INITIAL_ITEMS": <INITIAL_ITEMS>,
        "CREATED_LATER": set(),                  # IDs criados depois de <START_DATE>, ex.: {"F2-09", "F2-10"}
        "PENDING_FILE": "<PLAN>-PENDING.md",     # módulo A
    },
}
```

- **Com a `PROGRESS.xlsx`** (a planilha do projeto inteiro, preenchida à mão), acrescente as células azuis dela, para o
  `--all --read` dizer onde digitar cada valor:

  ```python
  GENERAL_SHEET = {
      "DATE_CELL": "C4",
      "TOTAL_COLUMNS": {"Plano": "B", "Status": "C", "Itens": "D", "Resolvidos": "E", "Bloqueados": "F",
                        "Pendências gerais": "<célula>", "Pontos em aberto": "<célula>"},
      "DAILY_COLUMNS": {"Data": "B", "Resolvidos": "D", "Itens": "E", "Pendências gerais": "H", "Pontos em aberto": "I"},
  }
  ```

- Plano encerrado continua no arquivo, para o avanço final seguir conferível e entrar no `--all`.
