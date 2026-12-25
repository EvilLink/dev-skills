---
name: "arquitetura-ddd-n-layered"
description: Arquitetura de referência DDD pragmático + N-Layered agnóstica de linguagem para sistemas com regras de negócio e persistência (camadas Domain, AppLayer, Infrastructure, Interface/MVP e Shared; contextos, regras de dependência, decisões deliberadas, code smells, convenções de nomes e checklists de revisão). Use ao propor, estruturar, evoluir, documentar (ARCHITECTURE.md), refatorar ou revisar sistemas em DDD + N-Layered.
---

# Arquitetura de referência: DDD + N-Layered

A arquitetura que o usuário usa em sistemas com regras de negócio e persistência (cadastros, fluxos, banco de dados).
Vem do Sistema Exemplo e serve para qualquer linguagem. Os nomes e as ferramentas se adaptam à linguagem; as
responsabilidades e as regras de dependência, não.

**Versão do padrão: 25/12/2026, revisão 2.** Ao mudar este skill, atualize a versão aqui (numa data nova, a revisão
volta a 1; no mesmo dia, a revisão sobe), sincronize a versão SemVer no `.claude-plugin/plugin.json` deste plugin e os
badges do `README.md`, e registre as decisões tomadas em [references/pragmatic-ddd.md](references/pragmatic-ddd.md).

## Como usar

- **Projeto novo desse tipo:** **proponha** esta arquitetura ao usuário. Aceita, ela vira as seções de camadas do
  `ARCHITECTURE.md` do projeto (visão geral, decisões deliberadas e uma seção por camada, com checklist), já com os
  nomes, pastas e ferramentas da linguagem escolhida.
- **Precedência:** depois de adaptado ao projeto, vale o `ARCHITECTURE.md` dele; no que ele não fala, vale este skill.
  Regra de negócio, inclusive quem pode fazer o quê, não entra na arquitetura: fica no `BUSINESS-RULES.md` (quando o
  projeto usa esse documento).
- **`AGENTS.md` do projeto:** junto com o `ARCHITECTURE.md`, proponha incluir o trecho de
  ["Trecho para o `AGENTS.md`"](#trecho-para-o-agentsmd), que manda carregar este skill antes de mexer em qualquer camada.
- **Code smells:** as regras de [references/code-smells.md](references/code-smells.md) valem direto daqui e não são
  copiadas. No `ARCHITECTURE.md` do projeto entra só a linha de cada checklist, citando esta skill no lugar do link.
- **Quando não usar:** para outro tipo de projeto (script, biblioteca pequena, site estático), não force: proponha a
  estrutura que couber.
- **Independência e integração opcional:** esta skill funciona sozinha em qualquer projeto ou em conjunto com a skill
  de governança `regras-de-projeto` (do mesmo marketplace). Quando usada em conjunto:
  - **No `ARCHITECTURE.md`:** fornece a visão geral com a tabela de camadas, a tabela "Onde cada contexto é armazenado",
    as decisões deliberadas de DDD pragmático e uma seção por camada com checklist.
  - **No `INDEX.md` e em templates de PR:** recomenda mapear uma linha por camada (`Domain`, `AppLayer`,
    `Infrastructure`, `Interface`, `Shared`) e incluir na revisão as áreas de Interface e Persistência, checagem de
    dependências entre camadas, necessidade de migration/alteração de banco e ausência de senha, hash ou connection
    string expostos.

## Trecho para o `AGENTS.md`

Vai no arquivo de instruções para agentes de IA que o projeto já usa, sem mexer no resto. Se não houver nenhum, proponha
criar o `AGENTS.md` só com este trecho e, se o usuário usa Claude Code, o `CLAUDE.md` com `@AGENTS.md`. Com a skill
`regras-de-projeto`, ele fica logo depois do "Pré-requisito".

```markdown
## Arquitetura

Este projeto segue o skill **`arquitetura-ddd-n-layered`**, versão de <versão do skill> ou posterior. Antes de propor,
escrever ou revisar código de qualquer camada (entidade, service, repositório, tela, endpoint), carregue o skill e leia
o arquivo da camada. Vale o [ARCHITECTURE.md](<caminho>/ARCHITECTURE.md), já adaptado ao projeto; no que ele não fala,
vale o skill. Sem o skill, ou com uma versão anterior, avise o usuário e siga o ARCHITECTURE.md.
```

A versão é a do topo deste arquivo, com data e revisão (`dd/mm/aaaa, revisão n`).

## Camadas e dependências

```text
Interface ──► Aplicação ──► Domain
    │             ▲            ▲
    │             └── Infraestrutura   (implementa os contratos do Domain e as portas da Aplicação)
    └ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─► Domain    (só enums e exceções)

Shared: usado por todas as camadas; só depende da biblioteca padrão da linguagem.
```

| Camada | Responsabilidade | Pode depender de |
|---|---|---|
| `Domain` | Entidades, enums, regras de validação (policies), exceções, contratos de repositório | `Shared` |
| `AppLayer` (aplicação) | Casos de uso: commands, DTOs, services, managers, mapeamento | `Domain`, `Shared` |
| `Infrastructure` | Banco, repositórios, arquivos, logging, injeção de dependência | `Domain`, `AppLayer`, `Shared` |
| Interface (`GUI`, API ou CLI) | Telas ou pontos de entrada, que recebem a ação do usuário e mostram o resultado | `AppLayer`, `Shared`; do `Domain`, só enums e exceções |
| `Shared` | Utilitários sem regra de negócio | Só a biblioteca padrão |

- **A seta não volta.** O Domain não conhece banco, tela nem framework. A aplicação não conhece a tela nem a
  tecnologia do banco. A infraestrutura nunca depende da interface.
- Se as camadas forem **pastas de um projeto só** (escolha do Sistema Exemplo), nada no compilador barra uma dependência
  errada: as regras valem pelo documento e pela revisão, e cada checklist confere isso.

## Contextos

- Um **contexto** é uma parte do negócio (ex.: `Logins`, `Users`, `Armarios`). Ele aparece **com o mesmo nome em
  todas as camadas** (`Domain/Logins`, `AppLayer/Logins`, `Infrastructure/.../Logins`, `GUI/Logins`).
- O `ARCHITECTURE.md` tem a tabela **"Onde cada contexto é armazenado"**: banco, schema ou arquivo de cada um.
- Entidades guardadas em lugares diferentes (schemas, bancos) se referenciam **só pelo ID, sem navegação**. A chave
  estrangeira, quando existe, é mapeada na infraestrutura.
- **Contexto só de leitura** (opcional; no Sistema Exemplo, `Reports`): para relatórios que cruzam contextos. Só existe na
  aplicação (interfaces, services e DTOs), lê pelos repositórios dos outros, nunca altera nada, e nenhum outro
  contexto depende dele. Regra de domínio que um relatório precise fica no contexto dono do dado.
- **Clareza na revisão:** ao propor ou reportar uma implementação, deixe explícito em qual **camada**, **contexto** e
  arquivo cada peça ficou, e por quê. Prefira escopos separados (um service ou contexto próprio) a classes que fazem de
  tudo.

## Onde está cada assunto

As regras detalhadas de cada camada ficam em `references/`, um arquivo por assunto, para carregar só o que a tarefa
toca.

| Assunto | Arquivo | Leia quando |
|---|---|---|
| Domain (entidades, enums, policies, exceções, contratos de repositório, domain services e checklist) | [references/domain.md](references/domain.md) | Ao modelar ou revisar a camada `Domain` |
| Aplicação / `AppLayer` (commands, DTOs, filtros, mapeamento, services, managers, portas, autorização, exceções e checklist) | [references/application.md](references/application.md) | Ao criar ou revisar casos de uso na camada de aplicação |
| Infraestrutura (exceções técnicas, mapeamento, repositórios, auditoria, conexão, migrations, DI, logging e checklist) | [references/infrastructure.md](references/infrastructure.md) | Ao implementar persistência, portas técnicas, DI ou logging |
| Interface com o usuário (MVP, view, controller, escopo, navegação, mensagens, layout, tratamento global, API/CLI e checklist) | [references/interface.md](references/interface.md) | Ao criar ou revisar telas, controllers, endpoints ou comandos CLI |
| Shared (utilitários puros e teste rápido) | [references/shared.md](references/shared.md) | Antes de colocar algo na camada `Shared` |
| Code smells (dez regras com o sinal e o conserto em cada camada, e a lista "Não conserte") | [references/code-smells.md](references/code-smells.md) | Ao escrever ou revisar código e antes de propor uma refatoração |
| Decisões deliberadas (DDD pragmático) e racional | [references/pragmatic-ddd.md](references/pragmatic-ddd.md) | Ao propor a arquitetura num projeto novo ou antes de propor alterar um ponto do padrão |
| Padrões de nomes | [references/naming.md](references/naming.md) | Ao nomear entidades, policies, exceções, repositórios, commands, DTOs, services, managers ou telas |
