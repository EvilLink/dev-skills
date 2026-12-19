<div align="center">

# 🧩 dev-skills — Marketplace de Skills & Plugins

Catálogo de plugins e skills reutilizáveis para padronizar **governança de repositórios** e **arquitetura de software** com agentes de IA, empacotados de forma independente para você instalar apenas o que precisa — ou combiná-los no mesmo projeto.

<!-- Badges estáticos: atualizar as versões/revisões a cada atualização das skills -->
[![regras-de-projeto](https://img.shields.io/badge/regras--de--projeto-2.2.0%20(19%2F12%2F2026%20rev.%202)-2ea44f)](plugins/regras-de-projeto/skills/regras-de-projeto/SKILL.md)
[![arquitetura-ddd-n-layered](https://img.shields.io/badge/arquitetura--ddd--n--layered-1.0.0%20(18%2F12%2F2026%20rev.%201)-0969da)](plugins/arquitetura-ddd-n-layered/skills/arquitetura-ddd-n-layered/SKILL.md)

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

---

## 🧰 Plugins e skills disponíveis

| Plugin / Skill | Versão | Revisão do padrão | Foco |
|---|---|---|---|
| **[`regras-de-projeto`](plugins/regras-de-projeto/skills/regras-de-projeto/SKILL.md)** | `2.2.0` | `19/12/2026, rev. 2` | Governança de repositórios e fluxo de trabalho com agentes de IA |
| **[`arquitetura-ddd-n-layered`](plugins/arquitetura-ddd-n-layered/skills/arquitetura-ddd-n-layered/SKILL.md)** | `1.0.0` | `18/12/2026, rev. 1` | Arquitetura de referência DDD pragmático + N-Layered e checklists por camada |

### 1. `regras-de-projeto` — Governança de Repositório

Em vez de copiar manuais extensos de processo para dentro de cada repositório — que envelhecem separados — **as regras de trabalho vivem exclusivamente nesta skill**. Cada projeto guarda apenas o que é próprio dele (`ARCHITECTURE.md`, `CONVENTIONS.md`, `BUSINESS-RULES.md`) e o acompanhamento vivo (planos em `docs/plans/`, histórico, logs, pendências e avanço), declarando `regras-de-projeto` como pré-requisito no topo do `AGENTS.md`.

- 🧭 **Fonte única de governança** — 16 módulos de regras em `references/rules/` (princípios, racional, montagem, sessão, fluxo por item, conduta, registro, status, commits, múltiplos planos, roadmap, contagem, planilhas, memória, código e releases).
- 🤝 **Onze princípios inegociáveis** — Nada sem o "ok" do usuário, um item por vez com ID estável, registro apenas acrescentado, cada informação em um lugar só, conta auditada por script, decisões datadas sem rediscussão, commit do usuário e documento como fonte da verdade.
- 🗂️ **Gestão de múltiplos planos (`docs/plans/<PLAN>/`)** — Suporte a planos simultâneos ou sequenciais, com módulos opcionais para **Pendências (Módulo A)**, **Itens Adiados (Módulo B)** e **Painel em Planilha `.xlsx` (Módulo C)**.
- 📄 **Modelos prontos** — Templates para `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`, `README.md`, `CHANGELOG.md`, PR, `INDEX.md`, `ROADMAP.md`, `ARCHITECTURE.md`, `CONVENTIONS.md`, `BUSINESS-RULES.md` e `CUSTOM-RULES.md`.
- 🔢 **Auditoria automática de progresso (`count_progress.py`)** — Script em Python puro que confere tabelas de fases, itens adicionados depois, pendências, pontos em aberto e avanço diário por plano (`--plan`) ou no projeto inteiro (`--all`).
- 🔄 **Migração guiada entre revisões** — Procedimento passo a passo para atualizar projetos montados em versões anteriores do padrão preservando decisões e desvios deliberados.

> ⚠️ **Importante:** Todo projeto montado com este padrão exige que o agente de IA carregue a skill `regras-de-projeto` (na versão mínima indicada no `AGENTS.md`) **antes** de propor ou alterar qualquer arquivo.

### 2. `arquitetura-ddd-n-layered` — Arquitetura DDD + N-Layered

Guia de referência pragmático e agnóstico de linguagem para estruturar sistemas com regras de negócio e persistência (cadastros, fluxos, banco de dados). Organizado por assunto em `references/` para que a IA leia apenas a camada relevante para a tarefa.

- 🏛️ **Separação clara de camadas e dependências** — `Domain`, `AppLayer` (Aplicação), `Infrastructure`, Interface (`GUI`/API/CLI) e `Shared`, com regra estrita de direção das dependências ("a seta não volta").
- 📦 **Organização por contextos** — Mesmo nome de contexto em todas as camadas, isolamento entre bancos/schemas por ID e suporte a contextos só de leitura (como `Reports`).
- 🎯 **DDD pragmático explícito** — Decisões deliberadas documentadas (modelo anêmico com policies puras, repositório por entidade, mapeamento apenas entidade → DTO, ordem de escrita `policies → autorização → banco`, camadas como pastas quando apropriado) para evitar refatorações indesejadas.
- 🖥️ **Interface desacoplada (MVP / API / CLI)** — Views passivas, controllers sem dependência da biblioteca de UI, escopo por operação, tratamento global de erros e autorização reforçada no service.
- ✅ **Checklists acionáveis** — Checklists prontos para novo contexto no Domain, novo contexto na Aplicação, nova entidade persistida e nova tela, além de padrões de nomes.

---

## 🔄 Como funcionam juntos (ou separados)

```mermaid
flowchart TD
    M["🧩 Marketplace dev-skills (evillink)"] --> P1["🧭 regras-de-projeto — Governança de repositório"]
    M --> P2["🏛️ arquitetura-ddd-n-layered — Arquitetura DDD + N-Layered"]

    P1 --> C1["📦 Só governança (qualquer arquitetura ou stack)"]
    P1 -- "Estrutura docs/, planos e esqueleto de ARCHITECTURE.md" --> C2["📦 Ambas juntas no mesmo projeto"]
    P2 -- "Preenche camadas, contextos, decisões e checklists" --> C2
    P2 --> C3["📦 Só DDD + N-Layered (sem governança)"]
```

- **Só `regras-de-projeto`:** ideal para scripts, bibliotecas, sites estáticos, CLIs ou sistemas que adotam outra arquitetura (Hexagonal, Clean, MVC, etc.).
- **Só `arquitetura-ddd-n-layered`:** ideal para projetar, documentar ou revisar sistemas em DDD + N-Layered sem adotar o processo de planos e documentos de governança.
- **Ambas juntas:** durante a montagem de um sistema com regras de negócio e persistência, `regras-de-projeto` estrutura o repositório e `arquitetura-ddd-n-layered` serve de base para o `ARCHITECTURE.md` do projeto.

---

## 📂 Estrutura do repositório

```text
dev-skills/
├── .claude-plugin/
│   └── marketplace.json                               # Manifesto do marketplace (evillink) com os 2 plugins
├── plugins/
│   ├── regras-de-projeto/                             # Plugin 1 — Governança de repositório (v2.2.0)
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
│   │           │       ├── setup.md                   # Montagem, variáveis, módulos opcionais e atualização
│   │           │       ├── session.md                 # Abertura, retomada e encerramento de sessão
│   │           │       ├── item-flow.md               # Proposta, edição via diff e confirmações
│   │           │       ├── conduct.md                 # Conduta e comunicação nas conversas
│   │           │       ├── record.md                  # Registro em planos, registro geral e "Para o padrão"
│   │           │       ├── status-and-columns.md      # Status válidos e colunas das tabelas de plano
│   │           │       ├── commits.md                 # Formato e regras para sugestão de commits
│   │           │       ├── plans.md                   # Múltiplos planos, prefixos de ID, criação e encerramento
│   │           │       ├── roadmap.md                 # Gestão de versões futuras e ideias sem versão
│   │           │       ├── counting.md                # Regras de contagem de avanço e uso do script
│   │           │       ├── spreadsheet.md             # Modelos e preenchimento das planilhas .xlsx
│   │           │       ├── memory.md                  # O que guardar (ou não) na memória da ferramenta de IA
│   │           │       ├── code.md                    # Regras gerais de escrita e revisão de código
│   │           │       └── versions-and-release.md    # Branches, SemVer, changelog e workflow de release
│   │           └── scripts/
│   │               └── count_progress.py              # Script base copiado para docs/count_progress.py nos projetos
│   └── arquitetura-ddd-n-layered/                     # Plugin 2 — Arquitetura DDD + N-Layered (v1.0.0)
│       ├── .claude-plugin/
│       │   └── plugin.json
│       └── skills/
│           └── arquitetura-ddd-n-layered/
│               ├── SKILL.md                           # Visão geral, camadas/dependências, contextos e índice
│               └── references/
│                   ├── domain.md                      # Entidades, enums, policies, exceções, repositórios e checklist
│                   ├── application.md                 # Commands, DTOs, mapeamento, services, managers, portas e checklist
│                   ├── infrastructure.md              # Mapeamento, repositórios, auditoria, DI, logging e checklist
│                   ├── interface.md                   # MVP, view, controller, escopo, navegação, API/CLI e checklist
│                   ├── shared.md                      # Utilitários puros e teste rápido
│                   ├── pragmatic-ddd.md               # Decisões deliberadas (DDD pragmático) e racional
│                   └── naming.md                      # Padrões de nomes das peças
├── LICENSE
└── README.md
```

---

## 💻 Requisitos

| Item | Requisito |
|---|---|
| **Agente de IA** | Claude Code (suporte nativo a `.claude-plugin/marketplace.json`) ou qualquer agente compatível com `SKILL.md` (Antigravity, Cursor, GitHub Copilot, etc.) |
| **Git** | Qualquer versão recente para versionamento dos projetos gerenciados |
| **Python** | Python `3.8+` (apenas biblioteca padrão) nos projetos que usam planos e o script `count_progress.py` de `regras-de-projeto` |

> ℹ️ A biblioteca `openpyxl` só é necessária se você pedir ao agente para gerar arquivos de planilha `.xlsx` (Módulo C ou painel geral de `regras-de-projeto`); a contagem normal do `count_progress.py` não exige pacotes externos. A skill `arquitetura-ddd-n-layered` não tem nenhuma dependência de runtime.

---

## 📥 Instalação

### 1. Via Marketplace no Claude Code (recomendado)

Adicione este repositório como marketplace e instale apenas o(s) plugin(s) desejado(s):

```bash
# 1. Adicionar o marketplace
/plugin marketplace add EvilLink/dev-skills

# 2. Instalar os plugins que precisar (independentes)
/plugin install regras-de-projeto@evillink
/plugin install arquitetura-ddd-n-layered@evillink
```

### 2. Como skill global (disponível em todos os seus projetos)

Clone o repositório e copie (ou crie um link simbólico) apenas a(s) pasta(s) de skill desejada(s) para o diretório global de skills do seu agente (por exemplo, `~/.claude/skills/`):

```powershell
# Exemplo no Windows (PowerShell)
git clone https://github.com/EvilLink/dev-skills.git
Copy-Item -Recurse ".\dev-skills\plugins\regras-de-projeto\skills\regras-de-projeto" "$HOME\.claude\skills\regras-de-projeto"
Copy-Item -Recurse ".\dev-skills\plugins\arquitetura-ddd-n-layered\skills\arquitetura-ddd-n-layered" "$HOME\.claude\skills\arquitetura-ddd-n-layered"
```

```bash
# Exemplo no Linux / macOS
git clone https://github.com/EvilLink/dev-skills.git
mkdir -p ~/.claude/skills
cp -r ./dev-skills/plugins/regras-de-projeto/skills/regras-de-projeto ~/.claude/skills/
cp -r ./dev-skills/plugins/arquitetura-ddd-n-layered/skills/arquitetura-ddd-n-layered ~/.claude/skills/
```

### 3. Uso restrito a um único projeto

Para disponibilizar uma ou ambas as skills apenas dentro de um repositório específico, copie a(s) pasta(s) para `.claude/skills/` na raiz daquele projeto:

```text
meu-projeto/
└── .claude/
    └── skills/
        ├── regras-de-projeto/
        │   └── SKILL.md
        └── arquitetura-ddd-n-layered/
            └── SKILL.md
```

---

## 🚀 Primeiro uso

### Com `regras-de-projeto`

1. **Projeto novo ou ainda fora do padrão:** peça ao agente *"Aplique o padrão da skill `regras-de-projeto` a este repositório"*. Ele lerá o projeto, proporá variáveis, convenções, estrutura de documentos e o primeiro plano, aguardando o seu **"ok"** antes de criar arquivos.
2. **Projeto que já segue o padrão:** basta abrir a sessão normalmente — o `AGENTS.md` instruirá o agente a carregar `regras-de-projeto`, consultar o `docs/INDEX.md` e ler o `"Ao retomar"` do último log.
3. **Projeto em versão anterior do padrão:** peça ao agente *"Atualize este projeto para a versão atual da skill `regras-de-projeto`"*. Ele apresentará uma tabela comparativa (`Assunto | Hoje | Padrão novo | Proposta`) para aprovação passo a passo.

### Com `arquitetura-ddd-n-layered`

1. **Estruturando um novo sistema com regras de negócio e persistência:** peça ao agente *"Proponha a arquitetura deste projeto seguindo a skill `arquitetura-ddd-n-layered`"* para definir contextos, decisões deliberadas de DDD pragmático e gerar/atualizar o `ARCHITECTURE.md` adaptado à sua stack.
2. **Implementando ou revisando camadas:** ao criar um novo contexto, entidade persistida, service ou tela, peça ao agente para validar a implementação pelos checklists da skill `arquitetura-ddd-n-layered` (ou do `ARCHITECTURE.md` já adaptado).

---

## 🚧 Status do catálogo

| Módulo | Versão / Revisão | Status |
|---|---|---|
| Manifesto do marketplace (`.claude-plugin/marketplace.json`) | `evillink` (2 plugins) | ✅ Concluído |
| Plugin `regras-de-projeto` (governança, 16 regras, modelos e `count_progress.py`) | `2.2.0` (`19/12/2026, rev. 2`) | ✅ Concluído |
| Plugin `arquitetura-ddd-n-layered` (camadas, DDD pragmático, nomes e checklists) | `1.0.0` (`18/12/2026, rev. 1`) | ✅ Concluído |

---

## 🗺️ Roadmap

- [ ] Incorporar novas regras transversais coletadas na seção `"Para o padrão"` (`docs/PENDING.md`) dos projetos ativos a cada nova revisão de `regras-de-projeto`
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
