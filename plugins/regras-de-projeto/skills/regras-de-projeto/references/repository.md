# Arquivos da raiz e do `.github`

Modelos dos arquivos que todo projeto tem fora de `<DOCS>`. `<...>` é o que se preenche; o que não se sabe vira
`<!-- TODO: ... -->`.

1. [AGENTS.md, CLAUDE.md e ponteiros](#1-agentsmd-claudemd-e-ponteiros)
2. [README.md](#2-readmemd)
3. [CHANGELOG.md](#3-changelogmd)
4. [.gitignore e dados locais](#4-gitignore-e-dados-locais)
5. [Modelo de PR](#5-modelo-de-pr)
6. [Licença](#6-licença)

---

## 1. AGENTS.md, CLAUDE.md e ponteiros

Um arquivo só com as instruções para agentes de IA (`AGENTS.md`); os outros só apontam para ele. É o único arquivo
que a IA carrega sozinha, por isso traz o **pré-requisito** (este skill), o ponteiro para o `<DOCS>INDEX.md` e **só
as regras que precisam valer antes de ela abrir os outros**. Ele não resume os documentos nem as regras de trabalho:
elas moram neste skill, e o `<DOCS>INDEX.md` diz em que arquivo e seção está cada assunto do projeto (inclusive o
`CUSTOM-RULES.md`, se o projeto tiver regras de trabalho próprias). As "Regras essenciais" são a única
repetição: uma linha cada, só com o núcleo que não muda de uma revisão do skill para outra. O detalhe fica no skill,
para a cópia não envelhecer separada.

````markdown
# <Projeto>: instruções para agentes de IA

<O que é o sistema, a stack, a arquitetura e o status, em uma ou duas linhas.>
Responda em português.

## Pré-requisito

Este projeto segue o padrão do skill **`regras-de-projeto`**, versão de <versão do skill> ou posterior.
Carregue o skill antes de qualquer trabalho: as regras de trabalho (sessão, proposta, registro, commit, planos)
estão nele, e não neste repositório. Sem o skill, ou com uma versão anterior, **pare** e diga ao usuário como instalá-lo ou
atualizá-lo na ferramenta em uso (<https://github.com/EvilLink/dev-skills>, "Instalação"): não trabalhe pelo que achar nos
arquivos.

## Comece pelo índice

Abra o [<DOCS>INDEX.md](<DOCS>INDEX.md): ele tem os dados do projeto, diz em que arquivo e seção está cada assunto e
quais são os planos. Leia a parte do que vai tocar **antes** de propor ou alterar qualquer coisa.

Este arquivo só tem o que precisa valer antes de abrir os outros. Se algo daqui divergir deles, vale o
`<DOCS>CUSTOM-RULES.md` (se existir) e, depois, o skill e os documentos.

## Regras essenciais

**Trabalho**
- Nada é implementado sem o "ok" do usuário.
- Nunca troque, crie ou apague branch, faça commit, dê push, abra ou mescle PR, nem crie tag ou Release sem consultar o
  usuário antes. Nunca commit direto na `develop` nem na `main`.
- O que você escreve (código, textos, status) só entra pelas ferramentas de edição da IA, para cada mudança aparecer como
  diff na IDE e o usuário aceitar ou recusar; nunca por script ou terminal. Só os scripts do skill gravam o que calculam.
- Não leia documentos inteiros: busque no arquivo ou leia só as linhas e seções de que precisa.
- Banco, dependência, apagar ou mover arquivo, mudar uma regra: só com confirmação.
- Código existente não é exemplo: o que você escrever segue os documentos; o resto do arquivo fica como está.
- Decisões deliberadas se afastam do padrão clássico de propósito: não "corrija".

**Código**
- <As 5 a 10 regras que mais se quebram, uma linha cada.>

## Manutenção deste arquivo

Regra nova do sistema (arquitetura, convenção, negócio) vai para o documento do assunto, e o assunto, para o INDEX.md;
regra nova de trabalho vai para o `<DOCS>CUSTOM-RULES.md`. Aqui só entra o que precisa valer antes de abrir os outros arquivos.
````

- **Regras de código:** escolha as que mais se quebram no projeto, no `<CONVENTIONS>`, no `<ARCHITECTURE>` e em
  [rules/code.md](rules/code.md) (regras de dependência, async, tratamento de erros, datas em UTC, idioma dos
  identificadores, segredos), em uma linha cada. A regra completa continua no documento dela ou no skill.
- **Versão:** a do `SKILL.md` na montagem, com data e revisão (`dd/mm/aaaa, revisão n`). Sobe quando o projeto é
  atualizado para uma versão nova do padrão.

Ponteiros:

- `CLAUDE.md`, uma linha: `@AGENTS.md`
- `.github/copilot-instructions.md`, uma linha: `Siga as instruções de [AGENTS.md](../AGENTS.md), a começar pelo
  pré-requisito (o skill regras-de-projeto); o mapa dos documentos, por assunto, está em
  [<DOCS>INDEX.md](../<DOCS>INDEX.md).`
- Opcional, para o GitHub Copilot: `.github/agents/<projeto>-developer.agent.md`, com frontmatter (`name`,
  `description` dizendo quando usar, `tools`, `user-invocable: true`, `argument-hint`) e um corpo curto que manda
  seguir o AGENTS.md e, pelo INDEX.md, os documentos de cada assunto ("eles prevalecem sobre este arquivo"), mais o
  fluxo de trabalho e os critérios de qualidade.

---

## 2. README.md

Escrito para **quem usa o sistema**, em português e sem jargão: o que é, como instalar, como usar. O que é para
quem programa fica em `<DOCS>` e no `AGENTS.md`.

```markdown
<div align="center">

<img src="<caminho do logo>" alt="Logo do <Projeto>" width="128" />

# <Projeto>

**<Nome por extenso>**

<Uma ou duas frases: o problema que o sistema resolve, para quem.>

<!-- Badges estáticos (repositório privado): atualizar a versão a cada release, na branch release/vX.Y.Z -->
[![Versão](https://img.shields.io/badge/vers%C3%A3o-X.Y.Z-2ea44f)](https://github.com/<dono>/<repo>/releases/latest)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue)](LICENSE)
![Plataforma](https://img.shields.io/badge/plataforma-<Windows>-0078D6)
![<Stack>](https://img.shields.io/badge/<stack>-<versão>-<cor>)

[**⬇️ Baixar a última versão**](https://github.com/<dono>/<repo>/releases/latest)

</div>

---

## 📑 Sumário

- [Sobre](#-sobre)
- [Como funciona](#-como-funciona)
- [Funcionalidades](#-funcionalidades)
- [Capturas de tela](#-capturas-de-tela)
- [Requisitos](#-requisitos)
- [Instalação](#-instalação)
- [Primeiro uso](#-primeiro-uso)
- [Status do projeto](#-status-do-projeto)
- [Roadmap](#-roadmap)
- [Suporte](#-suporte)
- [Licença](#-licença)

---

## 📖 Sobre

<Para quem é, onde nasceu, que problema resolve.>

### 👤 Sobre o desenvolvedor

<Opcional: quem desenvolve e por quê.>

---

## 🔄 Como funciona

<Um fluxograma mermaid com as etapas principais (flowchart TD, uma caixa por etapa com emoji e número),
seguido da mesma lista numerada em texto.>

---

## ✨ Funcionalidades

- <emoji> **<Funcionalidade>**, <em uma linha>

---

## 🖼️ Capturas de tela

<!-- TODO: Adicionar capturas de tela (sugestão: <DOCS>images/) -->

*Em breve.*

---

## 💻 Requisitos

| Item | Requisito |
|---|---|
| **Sistema operacional** | <...> |

---

## 📥 Instalação

### 1. <Passo>

---

## 🚀 Primeiro uso

<Login inicial, configuração inicial, o que o sistema pede na primeira vez.>

---

## 🚧 Status do projeto

| Módulo | Status |
|---|---|

---

## 🗺️ Roadmap

O que vem nas próximas versões está no [ROADMAP](<DOCS>ROADMAP.md).

---

## 💬 Suporte

Encontrou um problema ou tem uma sugestão? Abra uma [**issue**](https://github.com/<dono>/<repo>/issues) descrevendo:

- o que você estava fazendo;
- o que aconteceu;
- o que esperava que acontecesse;
- se possível, uma captura de tela.

---

## 📄 Licença

Distribuído sob a licença **<MIT>**. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

<div align="center">

Desenvolvido por **<autor>**

</div>
```

- Seções separadas por `---` e com emoji no título; o Sumário aponta para as âncoras com o emoji (`#-sobre`).
- Avisos em citação com emoji: `> ℹ️ ...` para informação, `> ⚠️ **Importante:** ...` para alerta.
- O badge de versão é estático e sobe a cada lançamento, junto com a versão do projeto e o CHANGELOG. Se o
  workflow de lançamento conferir o badge, mantenha o formato `vers%C3%A3o-X.Y.Z-`.
- O autor vem do projeto (arquivo de projeto ou de pacote, `git log`) ou do usuário; não adivinhe.

---

## 3. CHANGELOG.md

```markdown
# Changelog

Mudanças relevantes do <Projeto>, da mais recente para a mais antiga. Formato baseado no
[Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/), com versões no padrão
[SemVer](https://semver.org/lang/pt-BR/) (MAIOR.MENOR.CORREÇÃO). Como lançar uma versão: skill
`regras-de-projeto`, references/rules/versions-and-release.md.

## [Não lançado]

### Adicionado
- <...>

### Alterado
### Removido
### Corrigido
```

- Só as seções com conteúdo (`Adicionado`, `Alterado`, `Removido`, `Corrigido`; `Obsoleto` e `Segurança` quando
  houver).
- Entre uma versão e outra, o "Não lançado" não precisa ser preenchido: basta apontar para o `<DOCS>HISTORY.md` e para o
  plano ativo, se houver. A seção da versão é montada no lançamento, a partir do `<DOCS>HISTORY.md` e do
  `<PLAN>-HISTORY.md` de cada plano, que já classificam cada mudança nesses termos.
- Os títulos das seções seguem o formato `## [X.Y.Z] - AAAA-MM-DD`: o workflow acha as notas da versão por ele.
- O passo a passo do lançamento não fica aqui: está em [rules/versions-and-release.md](rules/versions-and-release.md).
  Num projeto montado antes de 18/12/2026, a seção "Como lançar uma versão" sai do CHANGELOG na atualização, e o que
  ela tinha de próprio do projeto (a fonte da versão, o workflow) vai para os "Dados do projeto" do `INDEX.md`.

---

## 4. .gitignore e dados locais

Configuração local com segredo (conexão do banco com senha, chaves) fica em `data/` (ou em `.env`, conforme o padrão
da stack), fora do git. O modelo com valores de exemplo (`*.example.json` ou `.env.example`) só é versionado quando
**alguém edita o arquivo à mão**: ele mostra o formato a quem vai preencher.

- **Alguém edita o arquivo à mão:**

  ```gitignore
  # Dados locais do <Projeto> (configurações e conexão do banco, com senha): só os modelos são versionados
  data/*
  !data/*.example.json
  # Se a stack usar .env:
  # .env
  # !.env.example
  ```

- **Quem grava é o próprio programa** (ex.: uma tela de configuração): nada de `data/` é versionado.

  ```gitignore
  # Dados locais do <Projeto> (configurações e conexão do banco, com senha), gravados pelo programa
  data/
  ```

Além disso: a saída do build, as dependências baixadas e os arquivos da IDE e do usuário.
Comece pelo modelo oficial do GitHub para a linguagem e acrescente as linhas acima; não copie blocos de outras
linguagens.

---

## 5. Modelo de PR

`.github/PULL_REQUEST_TEMPLATE/template.md`:

```markdown
## 📝 Resumo

Descreva brevemente o objetivo deste Pull Request.

## ✨ O que foi modificado

- [ ] **Funcionalidade:** descrição da alteração.
- [ ] **Regras de negócio:** regras ou validações atualizadas.
- [ ] **Arquitetura:** mudanças estruturais ou de dependências.
- [ ] **Documentação:** arquivos atualizados.
- [ ] **<Outra área do projeto>:** ajuste às áreas do sistema (ex.: interface, API, persistência, CLI).

### Arquivos principais

- `caminho/arquivo` — descrição da alteração.

## 🧪 Como foi validado

- [ ] Revisão conforme `<DOCS><ARCHITECTURE>`, `<DOCS><CONVENTIONS>` e `<DOCS>BUSINESS-RULES.md`
- [ ] Nenhuma regra de dependência definida no `<DOCS><ARCHITECTURE>` foi violada
- [ ] Nenhuma senha, token ou segredo foi exposto
- [ ] Build e testes executados

## ⚠️ Pontos de atenção

Liste riscos, limitações, pendências ou comportamentos que merecem atenção na revisão.

## 🔗 Issues relacionadas

- Closes #numero
```

Ajuste as áreas de "O que foi modificado" e os itens de validação à arquitetura do projeto (por exemplo, incluindo
checagem de migrations/banco quando houver persistência). Sem o `BUSINESS-RULES.md`, ele sai da primeira linha de
validação. Na descrição do PR no GitHub, caminhos relativos com `../../` quebram (404); use o caminho em código ou a
URL completa (`blob/<branch>/...`) se quiser link clicável.

---

## 6. Licença

O Sistema Exemplo usa MIT. Em projeto novo, pergunte a licença antes de criar o `LICENSE`; o nome do titular é o do autor.
