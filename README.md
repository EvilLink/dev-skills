<div align="center">

# 🧩 dev-skills — Marketplace de Skills & Plugins

Catálogo de plugins e skills reutilizáveis para padronizar **governança de repositórios**, **arquitetura de software** e **regras de TDD** com agentes de IA, empacotados de forma independente para você instalar apenas o que precisa — ou combiná-los no mesmo projeto.

<!-- Badges estáticos: atualizar as versões/revisões a cada atualização das skills -->
[![regras-de-projeto](https://img.shields.io/badge/regras--de--projeto-4.2.0%20(26%2F12%2F2026%20rev.%202)-2ea44f)](plugins/regras-de-projeto/skills/regras-de-projeto/SKILL.md)
[![arquitetura-ddd-n-layered](https://img.shields.io/badge/arquitetura--ddd--n--layered-1.3.0%20(25%2F12%2F2026%20rev.%202)-0969da)](plugins/arquitetura-ddd-n-layered/skills/arquitetura-ddd-n-layered/SKILL.md)
[![regras-de-tdd](https://img.shields.io/badge/regras--de--tdd-1.1.0%20(25%2F12%2F2026%20rev.%201)-d97706)](plugins/regras-de-tdd/skills/regras-de-tdd/SKILL.md)

[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue)](LICENSE)
![Agentes](https://img.shields.io/badge/compat%C3%ADvel-Claude%20Code%20%7C%20AI%20Agents-7C3AED)
![Python](https://img.shields.io/badge/script-Python%203.8%2B-3776AB?logo=python&logoColor=white)

</div>

---

## 📑 Sumário

- [Sobre](#-sobre)
- [Plugins e skills disponíveis](#-plugins-e-skills-disponíveis)
- [Como funcionam juntos (ou separados)](#-como-funcionam-juntos-ou-separados)
- [Estrutura do repositório](#-estrutura-do-repositório)
- [Requisitos](#-requisitos)
- [Instalação](#-instalação)
- [Primeiro uso](#-primeiro-uso)
- [Status do catálogo](#-status-do-catálogo)
- [Roadmap](#-roadmap)
- [Suporte](#-suporte)
- [Licença](#-licença)

---

## 📖 Sobre

O **dev-skills** é um marketplace de plugins para Claude Code e agentes compatíveis com o formato `SKILL.md`. Cada responsabilidade vive em um **plugin independente**, com versionamento próprio e objetivo único:

- **Governança do repositório** (`regras-de-projeto`) — organiza documentação viva, fluxo de trabalho com IA, planos por item, rastreabilidade, auditoria de progresso e releases, sem fixar arquitetura nem tecnologia.
- **Arquitetura de software** (`arquitetura-ddd-n-layered`) — define o padrão de referência **DDD pragmático + N-Layered** agnóstico de linguagem para sistemas com regras de negócio e persistência, sem exigir o fluxo de governança.
- **Regras de TDD** (`regras-de-tdd`) — cria, dentro do repositório do usuário, as regras de teste daquele projeto, a partir da stack e dos testes que ele já tem, sem fixar linguagem, framework nem arquitetura.

---

## 🧰 Plugins e skills disponíveis

| Plugin / Skill | Versão | Revisão do padrão | Foco |
|---|---|---|---|
| **[`regras-de-projeto`](plugins/regras-de-projeto/skills/regras-de-projeto/SKILL.md)** | `4.2.0` | `26/12/2026, rev. 2` | Governança de repositórios e fluxo de trabalho com agentes de IA |
| **[`arquitetura-ddd-n-layered`](plugins/arquitetura-ddd-n-layered/skills/arquitetura-ddd-n-layered/SKILL.md)** | `1.3.0` | `25/12/2026, rev. 2` | Arquitetura de referência DDD pragmático + N-Layered e checklists por camada |
| **[`regras-de-tdd`](plugins/regras-de-tdd/skills/regras-de-tdd/SKILL.md)** | `1.1.0` | `25/12/2026, rev. 1` | Criação das regras de TDD próprias de cada projeto |

### 1. `regras-de-projeto` — Governança de Repositório

Em vez de copiar manuais extensos de processo para dentro de cada repositório — que envelhecem separados — **as regras de trabalho vivem exclusivamente nesta skill**. Cada projeto guarda apenas o que é próprio dele (`ARCHITECTURE.md`, `CONVENTIONS.md`, `BUSINESS-RULES.md`) e o acompanhamento vivo (planos em `docs/plans/`, histórico, logs, pendências e avanço), declarando `regras-de-projeto` como pré-requisito no topo do `AGENTS.md`.

- 🧭 **Fonte única de governança** — 16 módulos de regras em `references/rules/` (princípios, racional, montagem, sessão, fluxo por lote, conduta, registro, status, commits, múltiplos planos, roadmap, contagem, planilhas, memória, código e releases).
- 🤝 **Onze princípios inegociáveis** — Nada sem o "ok" do usuário, um lote por vez com ID estável por item, registro apenas acrescentado, cada informação em um lugar só, conta auditada por script, decisões datadas sem rediscussão, usuário escolhe quem faz o commit (ele ou a IA) e documento como fonte da verdade.
- 🌿 **Fluxo de Git definido** — `feat/`, `fix/`, `docs/`... → `develop` → `release/vX.Y.Z` → `main`, sempre por PR. A cada commit, a IA sugere a mensagem (os comandos e o caminho de branch, push e PR, só a pedido), e nada muda no versionamento, em qualquer sistema ou hospedagem (branch, commit, push, PR, merge, tag ou Release) sem consultar o usuário antes.
- 🗂️ **Gestão de múltiplos planos (`docs/plans/<PLAN>/`)** — Suporte a planos simultâneos ou sequenciais, todos com os mesmos arquivos e o mesmo avanço, sem nada para configurar. Dois arquivos são opcionais: a **lista de pendências** (os desvios conhecidos do código, numerados, com os itens que resolvem cada um) e o **painel em planilha `.xlsx`**, criado e atualizado só quando você pede.
- 📄 **Modelos prontos** — Templates para `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`, `README.md`, `CHANGELOG.md`, PR, `INDEX.md`, `ROADMAP.md`, `ARCHITECTURE.md`, `CONVENTIONS.md`, `BUSINESS-RULES.md` e `CUSTOM-RULES.md`.
- 🔢 **Contagem automática do avanço (`count_progress.py`)** — Conta os itens feitos, pendentes, bloqueados, adiados e cancelados, com a variação de cada um no dia, as fases prontas, as revisões e as pendências: por fase, num plano (`--plan`), ou por plano, no projeto inteiro (`--all`). O `--read` só mostra e confere; o `--update` também grava os números no `PROGRESS.md`, com o avanço de cada fase dia a dia, e passa as pendências resolvidas para a tabela delas.
- 📊 **Planilhas (`progress_spreadsheet.py`)** — A pedido, cria (`--create`) e atualiza (`--update`) a planilha de um plano (`--plan`) ou a do projeto inteiro (`--all`), com avanço total, avanço por dia, conferência entre as abas e seis gráficos. A de um plano tem ainda o avanço de cada fase dia a dia, com a cor do que falta nela e um gráfico por fase. A atualização não mexe na sua formatação, nas suas colunas e nos seus gráficos, e o modelo é o mesmo para todas.
- 📁 **Nenhum script nem configuração no projeto** — Os scripts rodam direto da pasta da skill, em Python puro, e acham os planos sozinhos, pelas pastas de `docs/plans/`.
- 🔄 **Migração guiada entre revisões** — Procedimento passo a passo para atualizar projetos montados em versões anteriores do padrão preservando decisões e desvios deliberados. Os scripts só leem o formato atual: um projeto antigo é atualizado antes de contar.

> ⚠️ **Importante:** Todo projeto montado com este padrão exige que o agente de IA carregue a skill `regras-de-projeto` (na versão mínima indicada no `AGENTS.md`) **antes** de propor ou alterar qualquer arquivo.

### 2. `arquitetura-ddd-n-layered` — Arquitetura DDD + N-Layered

Guia de referência pragmático e agnóstico de linguagem para estruturar sistemas com regras de negócio e persistência (cadastros, fluxos, banco de dados). Organizado por assunto em `references/` para que a IA leia apenas a camada relevante para a tarefa.

- 🏛️ **Separação clara de camadas e dependências** — `Domain`, `AppLayer` (Aplicação), `Infrastructure`, Interface (`GUI`/API/CLI) e `Shared`, com regra estrita de direção das dependências ("a seta não volta").
- 📦 **Organização por contextos** — Mesmo nome de contexto em todas as camadas, isolamento entre bancos/schemas por ID e suporte a contextos só de leitura (como `Reports`).
- 🎯 **DDD pragmático explícito** — Decisões deliberadas documentadas (modelo anêmico com policies puras, repositório por entidade, mapeamento apenas entidade → DTO, ordem de escrita `policies → autorização → banco`, camadas como pastas quando apropriado) para evitar refatorações indesejadas.
- 🖥️ **Interface desacoplada (MVP / API / CLI)** — Views passivas, controllers sem dependência da biblioteca de UI, escopo por operação, tratamento global de erros e autorização reforçada no service.
- 🩺 **Proteção contra code smells** — Dez regras com o sinal e o conserto em cada camada, e a lista "Não conserte", com o que parece smell e é decisão da arquitetura, para a IA não desfazer o padrão ao refatorar.
- ✅ **Checklists acionáveis** — Checklists prontos para novo contexto no Domain, novo contexto na Aplicação, nova entidade persistida e nova tela, além de padrões de nomes.

### 3. `regras-de-tdd` — Regras de TDD do projeto

Investiga o repositório e **cria nele um `TESTING.md`** com as regras de TDD daquele projeto: os comandos, as pastas, os nomes e os exemplos são os dele. O documento funciona sozinho, inclusive para quem não tem a skill instalada.

- 🔎 **Parte do que o projeto já usa** — Stack, comandos, testes existentes, arquitetura, dependências externas e CI. O que o repositório não responde é perguntado, não inventado.
- 🔴 **Ciclo com evidência** — Listar, vermelho, verde, refatorar: o teste precisa falhar pelo motivo esperado antes da implementação.
- 🧱 **Adapta-se à situação** — Projeto novo, sem testes, com suíte saudável, com suíte quebrada ou monorepo. Em código legado, vale para o que for novo ou alterado, com testes de caracterização.
- 🤖 **Regras para agentes de IA** — Não enfraquecer nem apagar teste para ficar verde, e não afirmar resultado que não foi executado.
- ✋ **Só com o seu "ok"** — Apresenta a proposta antes de gravar, e não instala framework nem altera o CI por conta própria.

---

## 🔄 Como funcionam juntos (ou separados)

```mermaid
flowchart TD
    M["🧩 Marketplace dev-skills (evillink)"] --> P1["🧭 regras-de-projeto — Governança de repositório"]
    M --> P2["🏛️ arquitetura-ddd-n-layered — Arquitetura DDD + N-Layered"]
    M --> P3["🧪 regras-de-tdd — Regras de TDD do projeto"]

    P1 --> C1["📦 Só governança (qualquer arquitetura ou stack)"]
    P1 -- "Estrutura docs/, planos e esqueleto de ARCHITECTURE.md" --> C2["📦 Combinadas no mesmo projeto (duas ou as três)"]
    P2 -- "Preenche o ARCHITECTURE.md: camadas, contextos, decisões e checklists" --> C2
    P2 --> C3["📦 Só DDD + N-Layered (sem governança)"]
    P3 -- "Liga o TESTING.md aos documentos do projeto" --> C2
    P3 --> C4["📦 Só regras de TDD: cria o TESTING.md (qualquer stack)"]
```

- **Só `regras-de-projeto`:** ideal para scripts, bibliotecas, sites estáticos, CLIs ou sistemas que adotam outra arquitetura (Hexagonal, Clean, MVC, etc.).
- **Só `arquitetura-ddd-n-layered`:** ideal para projetar, documentar ou revisar sistemas em DDD + N-Layered sem adotar o processo de planos e documentos de governança.
- **Só `regras-de-tdd`:** ideal para adotar TDD, ou organizar as regras de teste, em qualquer projeto novo ou existente.
- **Governança + arquitetura:** durante a montagem de um sistema com regras de negócio e persistência, `regras-de-projeto` estrutura o repositório e `arquitetura-ddd-n-layered` serve de base para o `ARCHITECTURE.md` do projeto.
- **Com `regras-de-tdd` junto das outras:** o `TESTING.md` entra no `docs/INDEX.md`, aponta para os comandos do `CONVENTIONS.md` e organiza os níveis de teste pelas camadas do `ARCHITECTURE.md`.

---

## 📂 Estrutura do repositório

```text
dev-skills/
├── .claude-plugin/
│   └── marketplace.json                               # Manifesto do marketplace (evillink) com os 3 plugins
├── plugins/
│   ├── regras-de-projeto/                             # Plugin 1 — Governança de repositório (v4.2.0)
│   │   ├── .claude-plugin/
│   │   │   └── plugin.json
│   │   └── skills/
│   │       └── regras-de-projeto/
│   │           ├── SKILL.md                           # Ponto de entrada, versão do padrão e índice de regras
│   │           ├── references/
│   │           │   ├── documents.md                   # Modelos dos documentos de docs/ e docs/plans/<PLAN>/
│   │           │   ├── repository.md                  # Modelos da raiz (AGENTS, README, CHANGELOG, .gitignore, PR)
│   │           │   └── rules/                         # 16 arquivos de regras (valem direto da skill)
│   │           │       ├── principles.md              # Os 11 princípios do padrão
│   │           │       ├── rationale.md               # O motivo por trás de cada regra
│   │           │       ├── setup.md                   # Montagem, variáveis, arquivos opcionais e atualização
│   │           │       ├── session.md                 # Abertura, retomada e encerramento de sessão
│   │           │       ├── item-flow.md               # Proposta, edição via diff e confirmações
│   │           │       ├── conduct.md                 # Conduta e comunicação nas conversas
│   │           │       ├── record.md                  # Registro em planos, registro geral e pendências
│   │           │       ├── status-and-columns.md      # Status válidos e colunas das tabelas de plano
│   │           │       ├── commits.md                 # Commits (mensagem e quem faz), fluxo de branches e PR
│   │           │       ├── plans.md                   # Múltiplos planos, prefixos de ID, criação e encerramento
│   │           │       ├── roadmap.md                 # Gestão de versões futuras e ideias sem versão
│   │           │       ├── counting.md                # O que cada número do avanço quer dizer e o script de contagem
│   │           │       ├── spreadsheet.md             # Criação e atualização das planilhas .xlsx
│   │           │       ├── memory.md                  # O que guardar (ou não) na memória da ferramenta de IA
│   │           │       ├── code.md                    # Regras gerais de escrita e revisão de código
│   │           │       └── versions-and-release.md    # SemVer, changelog, lançamento e workflow de release
│   │           └── scripts/
│   │               ├── count_progress.py              # Conta o avanço e atualiza o PROGRESS.md (--read, --update)
│   │               └── progress_spreadsheet.py        # Cria e atualiza as planilhas .xlsx (--create, --update)
│   ├── arquitetura-ddd-n-layered/                     # Plugin 2 — Arquitetura DDD + N-Layered (v1.3.0)
│   │   ├── .claude-plugin/
│   │   │   └── plugin.json
│   │   └── skills/
│   │       └── arquitetura-ddd-n-layered/
│   │           ├── SKILL.md                           # Visão geral, camadas/dependências, contextos e índice
│   │           └── references/
│   │               ├── domain.md                      # Entidades, enums, policies, exceções, repositórios e checklist
│   │               ├── application.md                 # Commands, DTOs, filtros, mapeamento, services, managers, portas e checklist
│   │               ├── infrastructure.md              # Mapeamento, repositórios, auditoria, DI, logging e checklist
│   │               ├── interface.md                   # MVP, view, controller, escopo, navegação, API/CLI e checklist
│   │               ├── shared.md                      # Utilitários puros e teste rápido
│   │               ├── code-smells.md                 # Code smells: sinal, conserto por camada e o que não consertar
│   │               ├── pragmatic-ddd.md               # Decisões deliberadas (DDD pragmático) e racional
│   │               └── naming.md                      # Padrões de nomes das peças
│   └── regras-de-tdd/                                 # Plugin 3 — Regras de TDD do projeto (v1.1.0)
│       ├── .claude-plugin/
│       │   └── plugin.json
│       └── skills/
│           └── regras-de-tdd/
│               ├── SKILL.md                           # Princípios, passo a passo, situações e conferência final
│               └── references/
│                   ├── discovery.md                   # O que descobrir no projeto e o que perguntar
│                   ├── rules.md                       # Catálogo: núcleo do TDD e regras por condição
│                   ├── template.md                    # Modelo do TESTING.md e do ponteiro para os agentes
│                   └── rationale.md                   # Decisões da skill e racional
├── LICENSE
└── README.md
```

---

## 💻 Requisitos

| Item | Requisito |
|---|---|
| **Agente de IA** | Claude Code, Codex CLI ou Antigravity CLI (instalação por comando, veja [Instalação](#-instalação)) ou qualquer agente compatível com `SKILL.md` (Cursor, GitHub Copilot, etc.) |
| **Git** | Qualquer versão recente para versionamento dos projetos gerenciados |
| **Python** | Python `3.8+` (apenas biblioteca padrão) nos projetos que usam planos, para os scripts de `regras-de-projeto` |

> ℹ️ Os dois scripts não exigem pacotes externos. As skills `arquitetura-ddd-n-layered` e `regras-de-tdd` não têm nenhuma dependência de runtime.

---

## 📥 Instalação

Os plugins são independentes: em qualquer uma das opções, instale só os que precisar. Depois de instalar, abra uma sessão nova do agente para carregar as skills.

### 1. Claude Code (`claude`)

No terminal, adicione este repositório como marketplace e instale os plugins:

```bash
# 1. Adicionar o marketplace
claude plugin marketplace add EvilLink/dev-skills

# 2. Instalar os plugins
claude plugin install regras-de-projeto@evillink
claude plugin install arquitetura-ddd-n-layered@evillink
claude plugin install regras-de-tdd@evillink
```

A instalação vale para todos os seus projetos. Para limitar ao projeto da pasta atual, acrescente `--scope project` ao `install`.

Se preferir, faça o mesmo de dentro de uma sessão do Claude Code:

```text
/plugin marketplace add EvilLink/dev-skills
/plugin install regras-de-projeto@evillink
/plugin install arquitetura-ddd-n-layered@evillink
/plugin install regras-de-tdd@evillink
```

### 2. Codex CLI (`codex`)

O Codex lê o mesmo marketplace. No terminal:

```bash
# 1. Adicionar o marketplace
codex plugin marketplace add EvilLink/dev-skills

# 2. Instalar os plugins
codex plugin add regras-de-projeto@evillink
codex plugin add arquitetura-ddd-n-layered@evillink
codex plugin add regras-de-tdd@evillink
```

### 3. Antigravity CLI (`agy`)

O `agy` instala direto pela URL do GitHub, sem adicionar o marketplace antes, e converte os plugins para o formato dele. No terminal:

```bash
# Todos os plugins de uma vez
agy plugin install https://github.com/EvilLink/dev-skills

# Ou só os que precisar, pela URL da pasta de cada um
agy plugin install https://github.com/EvilLink/dev-skills/tree/main/plugins/regras-de-projeto
agy plugin install https://github.com/EvilLink/dev-skills/tree/main/plugins/arquitetura-ddd-n-layered
agy plugin install https://github.com/EvilLink/dev-skills/tree/main/plugins/regras-de-tdd
```

> ℹ️ O formato `plugin@evillink` não funciona no `agy`, que não reconhece este marketplace pelo nome. Use as URLs acima.

### Conferir, atualizar e remover

Os exemplos usam `regras-de-projeto`; troque pelo nome do plugin desejado.

| Ação | Claude Code | Codex CLI | Antigravity CLI |
|---|---|---|---|
| **Conferir** | `claude plugin list` | `codex plugin list` | `agy plugin list` |
| **Atualizar** | `claude plugin marketplace update evillink` e depois `claude plugin update regras-de-projeto@evillink` | `codex plugin marketplace upgrade evillink` | Repita o `agy plugin install` com a mesma URL |
| **Remover** | `claude plugin uninstall regras-de-projeto@evillink` | `codex plugin remove regras-de-projeto@evillink` | `agy plugin uninstall regras-de-projeto` |

> ℹ️ No Claude Code, a atualização pode ser automática: em `/plugin` → **Marketplaces** → `evillink`, ligue o *auto-update*, que vem desligado.

### 4. Como skill global (disponível em todos os seus projetos)

Clone o repositório e copie (ou crie um link simbólico) apenas a(s) pasta(s) de skill desejada(s) para a pasta global de skills do seu agente:

| Agente | Pasta global |
|---|---|
| **Claude Code** | `~/.claude/skills/` |
| **Codex** | `~/.agents/skills/` |
| **Antigravity** (CLI e IDE) | `~/.gemini/config/skills/` |

> ℹ️ O `agy` também lê `~/.agents/skills/`. Se você usa o Codex e o `agy`, uma cópia só nessa pasta atende os dois. A IDE do Antigravity não lê essa pasta.

Nos exemplos, troque o destino pela pasta do seu agente:

```powershell
# Exemplo no Windows (PowerShell)
$destino = "$HOME\.claude\skills"   # Codex: "$HOME\.agents\skills" | Antigravity: "$HOME\.gemini\config\skills"

git clone https://github.com/EvilLink/dev-skills.git
New-Item -ItemType Directory -Force $destino
Copy-Item -Recurse ".\dev-skills\plugins\regras-de-projeto\skills\regras-de-projeto" $destino
Copy-Item -Recurse ".\dev-skills\plugins\arquitetura-ddd-n-layered\skills\arquitetura-ddd-n-layered" $destino
Copy-Item -Recurse ".\dev-skills\plugins\regras-de-tdd\skills\regras-de-tdd" $destino
```

```bash
# Exemplo no Linux / macOS
destino=~/.claude/skills   # Codex: ~/.agents/skills | Antigravity: ~/.gemini/config/skills

git clone https://github.com/EvilLink/dev-skills.git
mkdir -p "$destino"
cp -r ./dev-skills/plugins/regras-de-projeto/skills/regras-de-projeto "$destino"
cp -r ./dev-skills/plugins/arquitetura-ddd-n-layered/skills/arquitetura-ddd-n-layered "$destino"
cp -r ./dev-skills/plugins/regras-de-tdd/skills/regras-de-tdd "$destino"
```

### 5. Uso restrito a um único projeto

Para disponibilizar uma ou mais skills apenas dentro de um repositório específico, copie a(s) pasta(s) para a pasta de skills na raiz daquele projeto: `.claude/skills/` no Claude Code, ou `.agents/skills/` no Codex e no Antigravity.

```text
meu-projeto/
├── .claude/
│   └── skills/                          # Claude Code
│       ├── regras-de-projeto/
│       │   └── SKILL.md
│       ├── arquitetura-ddd-n-layered/
│       │   └── SKILL.md
│       └── regras-de-tdd/
│           └── SKILL.md
└── .agents/
    └── skills/                          # Codex e Antigravity
        └── (as mesmas pastas)
```

---

## 🚀 Primeiro uso

### Com `regras-de-projeto`

1. **Projeto novo ou ainda fora do padrão:** peça ao agente *"Aplique o padrão da skill `regras-de-projeto` a este repositório"*. Ele lerá o projeto, proporá variáveis, convenções, estrutura de documentos e o primeiro plano, aguardando o seu **"ok"** antes de criar arquivos.
2. **Projeto que já segue o padrão:** basta abrir a sessão normalmente — o `AGENTS.md` instruirá o agente a carregar `regras-de-projeto`, consultar o `docs/INDEX.md` e ler o `"Ao retomar"` do último log. Ele também compara a versão da skill com a do projeto: se o projeto estiver atrasado, oferece a atualização; se for a skill, mostra o comando da sua ferramenta para atualizá-la.
3. **Projeto em versão anterior do padrão:** peça ao agente *"Atualize este projeto para a versão atual da skill `regras-de-projeto`"*. Ele apresentará uma tabela comparativa (`Assunto | Hoje | Padrão novo | Proposta`) para aprovação passo a passo. Para a 4.0.0, o principal são as tabelas de avanço e a lista de pendências, que ganharam colunas: o agente refaz as linhas antigas com o script, pelo histórico do git, e o `docs/progress_config.py` deixa de existir. Até lá, os scripts não contam o projeto.

### Com `arquitetura-ddd-n-layered`

1. **Estruturando um novo sistema com regras de negócio e persistência:** peça ao agente *"Proponha a arquitetura deste projeto seguindo a skill `arquitetura-ddd-n-layered`"* para definir contextos, decisões deliberadas de DDD pragmático e gerar/atualizar o `ARCHITECTURE.md` adaptado à sua stack.
2. **Implementando ou revisando camadas:** ao criar um novo contexto, entidade persistida, service ou tela, peça ao agente para validar a implementação pelos checklists da skill `arquitetura-ddd-n-layered` (ou do `ARCHITECTURE.md` já adaptado).

### Com `regras-de-tdd`

1. **Criando as regras:** peça ao agente *"Crie as regras de TDD deste projeto com a skill `regras-de-tdd`"*. Ele investiga o repositório, roda a suíte existente quando for seguro e apresenta a proposta com as perguntas que restarem, aguardando o seu **"ok"** antes de gravar o `TESTING.md`.
2. **Atualizando regras que já existem:** peça *"Revise as regras de teste deste projeto com a skill `regras-de-tdd`"*. Ele compara o documento com o repositório atual e mostra o que propõe mudar (`Assunto | Hoje | Proposta | Motivo`).

---

## 🚧 Status do catálogo

| Módulo | Versão / Revisão | Status |
|---|---|---|
| Manifesto do marketplace (`.claude-plugin/marketplace.json`) | `evillink` (3 plugins) | ✅ Concluído |
| Plugin `regras-de-projeto` (governança, 16 regras, modelos e scripts de contagem e de planilha) | `4.2.0` (`26/12/2026, rev. 2`) | ✅ Concluído |
| Plugin `arquitetura-ddd-n-layered` (camadas, DDD pragmático, code smells, nomes e checklists) | `1.3.0` (`25/12/2026, rev. 2`) | ✅ Concluído |
| Plugin `regras-de-tdd` (investigação, catálogo de regras e modelo do `TESTING.md`) | `1.1.0` (`25/12/2026, rev. 1`) | ✅ Concluído |

---

## 🗺️ Roadmap

- [ ] Incorporar as melhorias sugeridas nas [issues](https://github.com/EvilLink/dev-skills/issues) a cada nova revisão de `regras-de-projeto`
- [ ] Evoluir os guias de atualização entre revisões conforme novos cenários de projetos apareçam
- [ ] Expandir o catálogo `dev-skills` com novas skills independentes de engenharia de software conforme a necessidade

---

## 💬 Suporte

Encontrou uma inconsistência em alguma regra, modelo, arquitetura ou no script de contagem, ou quer registrar uma melhoria para a próxima revisão? Abra uma [**issue**](https://github.com/EvilLink/dev-skills/issues) descrevendo:

- qual skill/plugin e cenário você estava usando;
- qual regra, modelo ou comando apresentou dúvida ou problema;
- o comportamento ou texto esperado.

---

## 📄 Licença

Distribuído sob a licença **MIT**. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

<div align="center">

Desenvolvido por **EvilLink**

</div>
