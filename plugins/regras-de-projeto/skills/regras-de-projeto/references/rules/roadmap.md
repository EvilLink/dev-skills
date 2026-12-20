# Regras: roadmap

**Para:** ler antes de propor uma funcionalidade nova, ao abrir um plano, ao encerrar um ou ao lançar uma versão.
Vale direto deste skill: não é copiado para o projeto. O modelo do `<DOCS>ROADMAP.md` está em
[../documents.md](../documents.md), seção 11.

O `<DOCS>ROADMAP.md` guarda o **futuro**: as versões ainda não lançadas e as ideias sem versão. O que já saiu fica no
`CHANGELOG.md`; o que está em andamento, no plano. Ele não é um plano: não tem itens com status, não entra na contagem
de avanço e não tem `count_progress.py`. Todo projeto tem um, criado na montagem, mesmo que só com o "Sem versão"
vazio.

## Formato

- Cada versão é um `##`, em ordem crescente: a próxima a lançar fica em cima. `## Sem versão` vem por último.
- Cada versão tem **Tema** (uma linha), **Status** (`Planejada` ou `Plano aberto`) e, com o plano aberto, **Plano**
  (o link para o `<PLAN>.md`).
- **Decisão** só tem dois valores: `Decidida` ou `A decidir`.
- **Detalhe** é uma frase ou um link. O texto longo vai em `### Notas: <item>`, dentro da versão, e migra para o plano
  quando ele abrir. No ROADMAP fica uma linha por item.
- Não há ID por item: cite-o pelo nome e pela versão.

## Como manter

1. **Entrada:** um item entra, muda de versão ou sai só com o "ok" do usuário. Na mudança de versão, registre o motivo
   na coluna Detalhe.
2. **Ideia para depois** do objetivo de um plano: vai para cá, na versão que o usuário decidir (ou em "Sem versão").
   Não é item e não conta no avanço.
3. **Plano:** quando o trabalho de uma versão começa, abra o plano pela regra "Novo plano" ([plans.md](plans.md)),
   troque o **Status** para `Plano aberto` e ponha o link em **Plano**. O texto das `### Notas` dos itens vai para o
   plano.
4. **Lançamento:** quando a versão sai, **apague a seção dela** daqui; o que saiu fica no `CHANGELOG.md`
   ([versions-and-release.md](versions-and-release.md), "Como lançar uma versão").
5. **Versionamento:** versão maior (`X.0.0`) para mudança que quebra a compatibilidade ou refaz o sistema (ex.: uma
   migração); versão menor (`X.Y.0`) para funcionalidade nova; versão de correção (`X.Y.Z`) para bug.
6. **Antes de propor** uma funcionalidade, confira o ROADMAP: ela pode já estar planejada, com decisões tomadas.
