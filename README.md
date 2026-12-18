<div align="center">

# 📐 Padrão de Projetos — Skill & Plugin

**`padrao-de-projeto-ddd-n-layered`**

Centraliza o padrão de organização de repositórios, as regras de trabalho com agentes de IA, o controle de planos por item e a arquitetura de referência **DDD + N-Layered** em uma única skill reutilizável.

<!-- Badges estáticos: atualizar a versão/revisão a cada atualização do padrão -->
[![Versão](https://img.shields.io/badge/vers%C3%A3o-1.0.0-2ea44f)](https://github.com/EvilLink/skill-regras-de-projeto)
[![Padrão](https://img.shields.io/badge/padr%C3%A3o-18%2F12%2F2026%20(rev.%201)-0969da)](skills/padrao-de-projeto-ddd-n-layered/SKILL.md)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue)](LICENSE)
![Agentes](https://img.shields.io/badge/compat%C3%ADvel-Claude%20Code%20%7C%20AI%20Agents-7C3AED)
![Python](https://img.shields.io/badge/script-Python%203.8%2B-3776AB?logo=python&logoColor=white)

</div>

---

## 📑 Sumário

- [Sobre](#-sobre)
- [Como funciona](#-como-funciona)
- [Funcionalidades](#-funcionalidades)
- [Estrutura do repositório](#-estrutura-do-repositório)
- [Requisitos](#-requisitos)
- [Instalação](#-instalação)
- [Primeiro uso](#-primeiro-uso)
- [Status do projeto](#-status-do-projeto)
- [Roadmap](#-roadmap)
- [Suporte](#-suporte)
- [Licença](#-licença)

---

## 📖 Sobre

O **skill-regras-de-projeto** empacota o plugin/skill **`padrao-de-projeto-ddd-n-layered`**, criado para padronizar como projetos de software (em qualquer linguagem ou stack) são estruturados, documentados, planejados e evoluídos com o auxílio de agentes de IA.

Em vez de copiar longos manuais de fluxo de trabalho para dentro de cada repositório — o que gera cópias desatualizadas e divergentes — **as regras de trabalho vivem exclusivamente nesta skill**. Cada projeto armazena apenas o que é próprio dele (`ARCHITECTURE.md`, `CONVENTIONS.md`, `BUSINESS-RULES.md`) e o seu acompanhamento vivo (planos em `docs/plans/`, histórico, logs de sessão, pendências e avanço), declarando esta skill como pré-requisito obrigatório no topo do `AGENTS.md`.

> ⚠️ **Importante:** Todo projeto montado com este padrão exige que o agente de IA carregue a skill `padrao-de-projeto-ddd-n-layered` (na versão mínima indicada no `AGENTS.md`) **antes** de propor ou alterar qualquer arquivo.

---

## 🔄 Como funciona

```mermaid
flowchart TD
    A["🔌 1. Instale o plugin ou a skill no seu agente de IA"] --> B["🏗️ 2. Crie um projeto novo ou aplique o padrão a um repositório existente"]
    B --> C["📋 3. Trabalhe um item por vez: leitura → proposta → 'ok' do usuário → implementação"]
    C --> D["📝 4. Registre decisões, histórico e log sem apagar entradas anteriores"]
    D --> E["📊 5. Confira o avanço com count_progress.py e lance versões SemVer padronizadas"]
```

1. **Instale o plugin ou a skill:** disponibilize `padrao-de-projeto-ddd-n-layered` no Claude Code (ou em outro agente compatível com `SKILL.md`).
2. **Monte ou adeque o repositório:** o agente lê o projeto, propõe variáveis, convenções da stack, arquitetura (como DDD + N-Layered quando há regras de negócio e persistência) e o primeiro plano, aguardando o seu **"ok"** antes de criar arquivos.
3. **Avance item a item com controle total:** nada é implementado sem aprovação prévia; alterações passam pelas ferramentas de edição da IDE (diff visível), e commits/branches/pushes são sempre feitos pelo usuário com mensagem sugerida pela IA.
4. **Mantenha rastreabilidade completa:** cada informação mora em um único lugar — status no plano, decisões datadas no histórico, ponto de retomada no log, pendências em `PENDING.md` e documentação técnica como fonte da verdade.
5. **Valide números e publique releases:** o script `docs/count_progress.py` audita a contagem de itens por plano (`--plan`) ou do projeto inteiro (`--all`), e o fechamento gera changelogs e releases SemVer consistentes.

---

## ✨ Funcionalidades

- 🧭 **Fonte única de governança** — 16 módulos de regras em `references/rules/` (princípios, racional, sessão, fluxo por item, conduta, registro, status, commits, múltiplos planos, roadmap, contagem, planilhas, memória, código e releases) aplicados diretamente da skill, sem duplicação nos projetos.
- 🤝 **Onze princípios inegociáveis** — Nada sem o "ok" do usuário, um item por vez com ID estável, registro apenas acrescentado, cada informação em um lugar só, conta auditada por script, decisões datadas sem rediscussão, commit do usuário e documento como fonte da verdade.
- 🗂️ **Gestão de múltiplos planos (`docs/plans/<PLAN>/`)** — Suporte a um ou vários planos simultâneos ou sequenciais, com módulos opcionais para **Pendências (Módulo A)**, **Itens Adiados (Módulo B)** e **Painel em Planilha `.xlsx` (Módulo C)**.
- 🏛️ **Arquitetura de referência DDD + N-Layered pragmático** — Guia completo e agnóstico de linguagem para separar `Domain`, `AppLayer` (Aplicação), `Infrastructure`, Interface (`GUI`/API/CLI) e `Shared`, com regras claras de dependência entre camadas e checklists de revisão.
- 📄 **Modelos prontos de documentação e repositório** — Templates padronizados para `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`, `README.md`, `CHANGELOG.md`, template de Pull Request, `INDEX.md`, `ROADMAP.md`, `ARCHITECTURE.md`, `CONVENTIONS.md` e `BUSINESS-RULES.md`.
- 🔢 **Auditoria automática de progresso (`count_progress.py`)** — Script em Python puro que confere tabelas de fases, itens criados depois, pendências, pontos em aberto e tabelas diárias de progresso por plano ou no repositório inteiro.
- 🔄 **Migração guiada entre versões do padrão** — Versionamento próprio por data e revisão (`DD/MM/AAAA, revisão N`) com procedimento passo a passo para atualizar projetos montados em versões anteriores preservando decisões e desvios deliberados.

---

## 📂 Estrutura do repositório

```text
skill-regras-de-projeto/
├── .claude-plugin/
│   └── plugin.json                        # Manifesto do plugin para o Claude Code
├── skills/
│   └── padrao-de-projeto-ddd-n-layered/
│       ├── SKILL.md                       # Ponto de entrada da skill, versão do padrão e índice de regras
│       ├── references/
│       │   ├── architecture-ddd-n-layered.md  # Arquitetura de referência DDD + N-Layered e checklists
│       │   ├── documents.md                   # Modelos dos documentos de docs/ e docs/plans/<PLAN>/
│       │   ├── repository.md                  # Modelos da raiz (AGENTS, README, CHANGELOG, .gitignore, PR)
│       │   └── rules/                         # Regras de trabalho (valem direto da skill)
│       │       ├── principles.md              # Os 11 princípios do padrão
│       │       ├── rationale.md               # O motivo por trás de cada regra
│       │       ├── setup.md                   # Montagem, variáveis, módulos opcionais e atualização
│       │       ├── session.md                 # Abertura, retomada e encerramento de sessão
│       │       ├── item-flow.md               # Proposta, edição via diff e confirmações
│       │       ├── conduct.md                 # Conduta e comunicação nas conversas
│       │       ├── record.md                  # Registro em planos, registro geral e "Para o padrão"
│       │       ├── status-and-columns.md      # Status válidos e colunas das tabelas de plano
│       │       ├── commits.md                 # Formato e regras para sugestão de commits
│       │       ├── plans.md                   # Múltiplos planos, prefixos de ID, criação e encerramento
│       │       ├── roadmap.md                 # Gestão de versões futuras e ideias sem versão
│       │       ├── counting.md                # Regras de contagem de avanço e uso do script
│       │       ├── spreadsheet.md             # Modelos e preenchimento das planilhas .xlsx
│       │       ├── memory.md                  # O que guardar (ou não) na memória da ferramenta de IA
│       │       ├── code.md                    # Regras gerais de escrita e revisão de código
│       │       └── versions-and-release.md    # Branches, SemVer, changelog e workflow de release
│       └── scripts/
│           └── count_progress.py          # Script base copiado para docs/count_progress.py nos projetos
├── LICENSE
└── README.md
```

---

## 💻 Requisitos

| Item | Requisito |
|---|---|
| **Agente de IA** | Claude Code (suporte nativo a `.claude-plugin`) ou qualquer agente compatível com `SKILL.md` (Antigravity, Cursor, GitHub Copilot, etc.) |
| **Git** | Qualquer versão recente para versionamento dos projetos gerenciados |
| **Python** | Python `3.8+` (apenas biblioteca padrão) nos projetos que utilizam planos e o script `count_progress.py` |

> ℹ️ A biblioteca `openpyxl` só é necessária se você pedir ao agente para gerar arquivos de planilha `.xlsx` (Módulo C ou painel geral); a contagem normal do `count_progress.py` não exige pacotes externos.

---

## 📥 Instalação

### 1. Como plugin no Claude Code (recomendado)

Clone este repositório localmente ou instale-o apontando o Claude Code para o diretório/repositório do plugin:

```bash
git clone https://github.com/EvilLink/skill-regras-de-projeto.git
```

No Claude Code, carregue o diretório do plugin (que contém `.claude-plugin/plugin.json` na raiz) conforme o fluxo de plugins locais/repositórios da sua versão da CLI.

### 2. Como skill global (disponível em todos os seus projetos)

Copie ou crie um link simbólico da pasta `skills/padrao-de-projeto-ddd-n-layered` para o diretório global de skills do seu agente (por exemplo, `~/.claude/skills/`):

```powershell
# Exemplo no Windows (PowerShell)
Copy-Item -Recurse ".\skills\padrao-de-projeto-ddd-n-layered" "$HOME\.claude\skills\padrao-de-projeto-ddd-n-layered"
```

```bash
# Exemplo no Linux / macOS
mkdir -p ~/.claude/skills
cp -r ./skills/padrao-de-projeto-ddd-n-layered ~/.claude/skills/
```

### 3. Uso restrito a um único projeto

Se quiser disponibilizar a skill apenas dentro de um repositório específico sem instalá-la globalmente, copie `skills/padrao-de-projeto-ddd-n-layered` para `.claude/skills/` na raiz daquele projeto:

```text
meu-projeto/
└── .claude/
    └── skills/
        └── padrao-de-projeto-ddd-n-layered/
            └── SKILL.md
```

---

## 🚀 Primeiro uso

Com a skill instalada no seu agente de IA:

1. **Em um projeto novo ou ainda fora do padrão:** peça ao agente *"Aplique o padrão da skill `padrao-de-projeto-ddd-n-layered` a este repositório"*. Ele lerá o projeto, proporá as variáveis, a arquitetura, as convenções da stack e o plano inicial, aguardando o seu **"ok"** antes de criar a estrutura.
2. **Em um projeto que já segue o padrão:** basta abrir a sessão normalmente — o `AGENTS.md` instruirá o agente a carregar a skill `padrao-de-projeto-ddd-n-layered`, consultar o `docs/INDEX.md` e ler o `"Ao retomar"` do último log antes de iniciar.
3. **Em um projeto montado com versão antiga do padrão:** peça ao agente *"Atualize este projeto para a versão atual da skill `padrao-de-projeto-ddd-n-layered`"*. Ele apresentará uma tabela comparativa (`Assunto | Hoje | Padrão novo | Proposta`) para aprovação passo a passo.

---

## 🚧 Status do projeto

| Módulo | Status |
|---|---|
| Manifesto do plugin (`.claude-plugin/plugin.json`) | ✅ Concluído |
| Núcleo da skill (`SKILL.md`) e 16 arquivos de regras (`references/rules/`) | ✅ Concluído (`18/12/2026, rev. 1`) |
| Modelos de documentação (`documents.md`) e de repositório (`repository.md`) | ✅ Concluído |
| Arquitetura de referência DDD + N-Layered (`architecture-ddd-n-layered.md`) | ✅ Concluído |
| Script de contagem e auditoria de progresso (`scripts/count_progress.py`) | ✅ Concluído |

---

## 🗺️ Roadmap

- [ ] Incorporar novas regras transversais coletadas na seção `"Para o padrão"` (`docs/PENDING.md`) dos projetos ativos a cada nova revisão da skill
- [ ] Evoluir os guias de atualização entre revisões conforme novos cenários de projetos apareçam

---

## 💬 Suporte

Encontrou uma inconsistência em alguma regra, modelo ou no script de contagem, ou quer registrar uma melhoria para a próxima revisão do padrão? Abra uma [**issue**](https://github.com/EvilLink/skill-regras-de-projeto/issues) descrevendo:

- em qual projeto ou cenário estava aplicando a skill;
- qual regra, modelo ou comando apresentou dúvida ou problema;
- o comportamento ou texto esperado.

---

## 📄 Licença

Distribuído sob a licença **MIT**. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

<div align="center">

Desenvolvido por **EvilLink**

</div>
