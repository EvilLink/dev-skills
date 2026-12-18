# Estrutura de Repositório para Skills e Plugins do Claude Code

Este documento descreve o padrão esperado pelo Claude Code para organizar **skills** e **plugins** em repositórios Git.

---

## 1. Repositório de Plugin Único (Mais comum)

Quando o repositório é dedicado a um único plugin ou conjunto de skills, as pastas `.claude-plugin` e `skills` devem ficar **diretamente na raiz do repositório**.

```text
meu-plugin-claude/
├── .claude-plugin/
│   └── plugin.json
├── skills/
│   └── nome-da-skill/
│       └── SKILL.md
└── README.md
```

* **Sugestão de nome para o repositório:** `claude-plugin-<nome>` ou `claude-skill-<nome>` (ex.: `claude-skill-abnt`, `claude-plugin-dotnet`).

---

## 2. Repositório com Vários Plugins (Marketplace)

Se o objetivo for centralizar vários plugins diferentes em um único repositório, mantenha apenas o manifesto do marketplace (`.claude-plugin/marketplace.json`) na raiz e separe cada plugin em sua própria subpasta dentro de `plugins/`:

```text
meus-plugins-claude/
├── .claude-plugin/
│   └── marketplace.json
└── plugins/
    ├── plugin-a/
    │   ├── .claude-plugin/
    │   │   └── plugin.json
    │   └── skills/
    │       └── skill-a/
    │           └── SKILL.md
    └── plugin-b/
        ├── .claude-plugin/
        │   └── plugin.json
        └── skills/
            └── skill-b/
                └── SKILL.md
```

* **Sugestão de nome para o repositório:** `claude-plugins` ou `claude-marketplace`.

---

## 3. Uso Restrito a um Único Projeto (Sem distribuição)

Se a skill for utilizada **apenas dentro de um projeto específico** e você não pretende distribuí-la como plugin, não é necessário criar a pasta `.claude-plugin`. 

Basta posicionar a skill diretamente no diretório `.claude/skills/` na raiz do projeto:

```text
meu-projeto/
├── .claude/
│   └── skills/
│       └── nome-da-skill/
│           └── SKILL.md
└── ... (demais arquivos do projeto)
```