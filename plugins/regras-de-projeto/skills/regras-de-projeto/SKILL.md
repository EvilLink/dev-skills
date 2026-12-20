---
name: "regras-de-projeto"
description: "Governança de repositórios e regras de trabalho do usuário com agentes de IA, que valem direto deste skill (sessão, proposta, registro, commit, planos; docs/ com índice, arquitetura, convenções, regras de negócio e um ou mais planos em docs/plans/, cada um com pendências, histórico, log e avanço; roadmap, README, CHANGELOG e releases). Pré-requisito de todo projeto cujo AGENTS.md o cite: carregue antes de qualquer trabalho nele. Use também ao criar, retomar, registrar ou lançar projetos, ao criar ou encerrar um plano e ao atualizar um projeto para uma versão nova do padrão."
---

# Padrão de projetos

O padrão que o usuário segue em todos os repositórios, em qualquer linguagem ou tecnologia. O modelo é o Sistema Exemplo:
este skill resume o que lá funcionou, para repetir em qualquer projeto.
O padrão não fixa tecnologia: as convenções da linguagem e da stack de cada projeto ficam no `CONVENTIONS.md` dele.

**Versão do padrão: 20/12/2026, revisão 7.** Ao mudar este skill, atualize a versão aqui (numa data nova, a revisão
volta a 1; no mesmo dia, a revisão sobe), sincronize a versão SemVer no `.claude-plugin/plugin.json` deste plugin e os
badges do `README.md`, e registre as decisões tomadas em [references/rules/rationale.md](references/rules/rationale.md). Cada
projeto registra, no pré-requisito do `AGENTS.md`, a versão mínima do skill que ele exige; ela sobe quando o projeto é
atualizado. Como identificar um projeto de versão anterior:

- **Antes de 18/12/2026:** as regras estão copiadas no projeto (tem `WORKFLOW.md`, a seção 1 do `CONVENTIONS.md` é
  "Regras de código", e a versão fica no fim do `AGENTS.md`, em "Montado com o padrão de projetos").
- **15/12/2026 sem revisão:** pode ser de antes ou de depois da mudança de estrutura desse dia; se tem o
  `WORKFLOW.md`, é de depois.

Para levar um deles à versão atual: "Atualizar um projeto já montado", em
[references/rules/setup.md](references/rules/setup.md#atualizar-um-projeto-já-montado).

**O padrão e as regras de trabalho vivem neste skill.** Elas não são copiadas para os repositórios: valem direto
daqui, em todo projeto montado com o padrão. O projeto guarda só o **acompanhamento** (planos, histórico, log,
avanço, pendências) e o que é **dele** (`ARCHITECTURE.md`, as convenções da stack no `CONVENTIONS.md` e, quando o
sistema tem regra de negócio, `BUSINESS-RULES.md`). Este skill é **pré-requisito** para qualquer IA que trabalhe
num desses projetos: o `AGENTS.md` deles diz isso no topo, com a versão mínima. Sem o skill, a IA para e avisa o
usuário.

**Precedência.** Vale este skill, com três exceções do projeto:

- o conteúdo dos documentos dele (a arquitetura, as convenções da stack e as regras de negócio daquele sistema);
- o `<DOCS>CUSTOM-RULES.md` (opcional, listado no `INDEX.md`), que registra, com a decisão do usuário e link para o
  histórico/log, onde o projeto se afasta do skill de propósito;
- a seção "Para o padrão" do `<DOCS>PENDING.md`, com as regras novas que o usuário já aprovou e que valem desde já, até
  entrarem no skill.

Fora isso, uma divergência entre o projeto e o skill é atraso de atualização: siga "Atualizar um projeto já montado".

**Regra nova de trabalho** vale para todos os projetos: numa conversa, ela vai para a seção "Para o padrão" do
`docs/PENDING.md` do projeto, com o "ok" do usuário, e entra neste skill na próxima atualização dele.

## Princípios

Os onze princípios do padrão estão em [references/rules/principles.md](references/rules/principles.md): leia-os
antes de qualquer trabalho num projeto. Em resumo: nada sem o "ok" do usuário; um item por vez, com ID estável;
registro só acrescentado; cada informação num lugar só; a conta é do script; decisão com data, origem e alternativas,
sem rediscutir; quem faz o commit é escolha do usuário, e nada muda no versionamento sem consultá-lo; o documento é a fonte da verdade; a solução mais simples que
funciona; o escopo é o do item; datas absolutas. O motivo de cada regra está em [references/rules/rationale.md](references/rules/rationale.md):
consulte-o antes de propor mudar ou simplificar uma delas.

## Idioma e formatos

- Converse em português. Documentos, mensagens de commit, comentários e textos para quem usa o sistema também.
- Identificadores no código em inglês. Termos do negócio sem tradução natural ficam em português, sem acento
  (`Armario`, `Formulario`), e se combinam com o inglês (`ArmarioService`), seguindo a convenção de maiúsculas e
  minúsculas da linguagem do projeto.
- Arquivos de documentação do projeto com nome em inglês e maiúsculas: `ARCHITECTURE.md`, `MIGRATION-LOG.md`. Os
  arquivos deste skill também têm nome em inglês, em minúsculas com hífen (`item-flow.md`).
- Datas nos documentos em `DD/MM/AAAA` (exceção: `AAAA-MM-DD` nos títulos de versão do `CHANGELOG.md`, pelo Keep a
  Changelog, e na flag `--date` do `count_progress.py`); no código e no banco, UTC. Versões em SemVer
  (`MAIOR.MENOR.CORREÇÃO`).
- Status dos itens do plano: `Pendente` · `Em análise` · `Aprovado` · `Feito` · `Adiado` · `Bloqueado` · `Cancelado`.

## Estrutura de um projeto

```
<projeto>/
├── AGENTS.md            para agentes de IA: pré-requisito (este skill), ponteiro para o INDEX.md e regras essenciais
├── CLAUDE.md            uma linha: @AGENTS.md
├── README.md            para quem usa o sistema, não para quem programa
├── CHANGELOG.md         Keep a Changelog + SemVer, em português
├── LICENSE
├── .gitignore           segredos e dados locais fora do git
├── .github/
│   ├── copilot-instructions.md        ponteiro para o AGENTS.md
│   ├── PULL_REQUEST_TEMPLATE/template.md
│   └── workflows/release.yml          quando houver lançamento, montado pelas regras do padrão
├── data/                dados locais, fora do git; os modelos *.example.json, só se alguém edita o arquivo à mão
└── docs/
    ├── INDEX.md                 dados do projeto, mapa por assunto, mapa dos documentos e tabela "Planos"
    ├── ROADMAP.md               o futuro: versões ainda não lançadas e ideias sem versão
    ├── HISTORY.md               registro geral: o trabalho fora dos planos e as decisões que não dependem de um plano
    ├── LOG.md                   registro geral: uma entrada por sessão com trabalho fora dos planos
    ├── PENDING.md               registro geral: pendências gerais, pontos em aberto e "Para o padrão"
    ├── PROGRESS.md              avanço do projeto inteiro: todos os planos e o registro geral (com o primeiro plano)
    ├── PROGRESS.xlsx            painel do projeto inteiro, só do usuário (opcional; por padrão, não existe)
    ├── ARCHITECTURE.md          padrão alvo da arquitetura: módulos ou camadas, decisões deliberadas, checklists
    ├── CONVENTIONS.md           convenções da stack: idioma, nomes, estilo, build, testes e lançamento
    ├── BUSINESS-RULES.md        regras de negócio que valem sempre, como quem pode fazer o quê (se houver)
    ├── CUSTOM-RULES.md          regras de trabalho próprias que divergem do skill (opcional; só quando houver)
    ├── count_progress.py        um por projeto: conta o avanço de cada plano (--plan) ou do projeto (--all) e confere
    └── plans/                   uma pasta por plano, sempre, mesmo com um plano só
        └── <PLAN>/
            ├── <PLAN>.md                dados do plano, fases e status de cada item
            ├── <PLAN>-PENDING.md        pendências e pontos em aberto (módulo A)
            ├── <PLAN>-HISTORY.md        o que mudou em cada item concluído (base do changelog)
            ├── <PLAN>-LOG.md            uma entrada por sessão, com o "Ao retomar"
            ├── <PLAN>-PROGRESS.md       avanço total, avanço por dia e parâmetros do plano
            └── <PLAN>-PROGRESS.xlsx     painel do usuário, o agente não altera (módulo C)
```

Na árvore, `docs/`, `ARCHITECTURE.md` e `CONVENTIONS.md` são os valores padrão das variáveis `<DOCS>`,
`<ARCHITECTURE>` e `<CONVENTIONS>`; o valor delas num projeto está nos "Dados do projeto" do `INDEX.md`. `<PLAN>`
nomeia o esforço, em inglês e maiúsculas: `MIGRATION` numa migração (é o
caso do Sistema Exemplo). Um projeto pode ter vários planos, ativos ao mesmo tempo ou um depois do outro, cada um na
sua pasta e sempre com o prefixo no nome dos arquivos. As variáveis do projeto são combinadas na montagem; as de cada
plano, quando o plano é criado.

## Criar um projeto ou aplicar o padrão a um existente

Siga [references/rules/setup.md](references/rules/setup.md): o passo a passo, a montagem do primeiro plano
com o usuário, as variáveis do projeto (`<DOCS>`, `<ARCHITECTURE>`, `<CONVENTIONS>`, `<PY>`) e as de cada plano
(`<GOAL>`, `<PLAN>`, `<PLAN_DIR>`, `<START_DATE>`, `<INITIAL_ITEMS>`, `<MARK>`, `<VALIDATION>`, `<COMMIT_PREFIX>`), e
os módulos opcionais de cada plano (A. Pendências, B. Adiados, C. Planilha). A montagem também é um item: nada é
criado antes do "ok" do usuário.

Plano novo num projeto já montado, ou encerrar um plano: siga [references/rules/plans.md](references/rules/plans.md).

Projeto montado com uma versão anterior do padrão, para levar à versão atual: siga "Atualizar um projeto já montado",
em [references/rules/setup.md](references/rules/setup.md#atualizar-um-projeto-já-montado).

## Regras de trabalho

As regras ficam em `references/rules/`, um arquivo por tipo, e valem direto daqui: nenhuma é copiada para o projeto.
Ao segui-las, troque as variáveis pelos valores do projeto ("Dados do projeto" do `INDEX.md`) e do plano ("Dados do
plano" do `<PLAN>.md`). O `AGENTS.md` do projeto leva só as "Regras essenciais", em uma linha cada, para valerem antes
de o skill carregar.

| Tipo | Arquivo | Leia quando |
|---|---|---|
| Princípios | [rules/principles.md](references/rules/principles.md) | Antes de qualquer trabalho num projeto |
| Motivos das regras | [rules/rationale.md](references/rules/rationale.md) | Antes de propor mudar ou simplificar uma regra |
| Montagem de um projeto, variáveis e atualização de um projeto já montado | [rules/setup.md](references/rules/setup.md) | Ao criar um projeto, aplicar o padrão ou atualizar um projeto para a versão atual |
| Começo e fim de sessão | [rules/session.md](references/rules/session.md) | Ao começar, retomar ou encerrar uma sessão |
| Fluxo por item: proposta, como alterar arquivos e confirmações | [rules/item-flow.md](references/rules/item-flow.md) | Antes de propor, implementar ou alterar qualquer arquivo |
| Conduta nas conversas | [rules/conduct.md](references/rules/conduct.md) | Ao trabalhar com o usuário num projeto |
| Registro: onde, quando e como registrar (planos e registro geral), pendências e "Para o padrão" | [rules/record.md](references/rules/record.md) | Depois de cada implementação, no fim da sessão, ao registrar uma decisão ou pendência e no começo da sessão |
| Status e colunas do plano | [rules/status-and-columns.md](references/rules/status-and-columns.md) | Ao criar ou mudar itens do plano |
| Commit (mensagem e quem faz), fluxo de branches e PR | [rules/commits.md](references/rules/commits.md) | Ao sugerir um commit, criar uma branch ou abrir uma PR |
| Vários planos: IDs com prefixo, novo plano, encerrar | [rules/plans.md](references/rules/plans.md) | Com mais de um plano, ao criar um plano novo ou ao encerrar um |
| Roadmap: versões futuras e ideias sem versão | [rules/roadmap.md](references/rules/roadmap.md) | Antes de propor uma funcionalidade nova, ao abrir ou encerrar um plano e ao lançar uma versão |
| Contagem do avanço (de cada plano e do projeto inteiro) e o script | [rules/counting.md](references/rules/counting.md) | Ao atualizar o avanço, instalar o script ou quando ele não encontrar um arquivo |
| Planilhas: a do plano e a do projeto inteiro, passo a passo de quem preenche e modelos | [rules/spreadsheet.md](references/rules/spreadsheet.md) | Se o projeto tiver ou quiser uma planilha |
| Memória da IA | [rules/memory.md](references/rules/memory.md) | Ao guardar algo na memória da ferramenta |
| Código | [rules/code.md](references/rules/code.md) | Antes de escrever ou revisar código |
| Versões, como lançar uma versão e o workflow de lançamento | [rules/versions-and-release.md](references/rules/versions-and-release.md) | Ao preparar ou lançar uma versão, ou ao montar o workflow |

## Onde está cada coisa

| Para | Leia |
|---|---|
| Regras de trabalho (princípios, motivos, montagem, sessão, fluxo, registro, conduta, status, commit, branches e PR, planos, roadmap, contagem, planilha, memória, código, versões) | `references/rules/`, pela tabela de "Regras de trabalho" |
| Criar README, CHANGELOG, AGENTS.md, CLAUDE.md, .gitignore e o modelo de PR | [references/repository.md](references/repository.md) |
| Criar ou manter INDEX.md, ROADMAP.md, o registro geral (HISTORY.md, LOG.md, PENDING.md), ARCHITECTURE.md, CONVENTIONS.md, BUSINESS-RULES.md, CUSTOM-RULES.md e os arquivos de cada plano (plano, pendências, histórico, log e avanço), com os modelos de entrada | [references/documents.md](references/documents.md) |
| Contar o avanço de um plano (`--plan`) ou do projeto inteiro (`--all`) | `scripts/count_progress.py`, criado no `docs/` do projeto |
| Atualizar um projeto já montado para a versão atual do padrão | [references/rules/setup.md](references/rules/setup.md#atualizar-um-projeto-já-montado) |
