# Regras: registro

**Para:** ler depois de cada implementação, no fim da sessão e ao registrar uma decisão ou uma pendência. Vale direto
deste skill: não é copiado para o projeto. Os modelos dos arquivos e das entradas estão em
[../documents.md](../documents.md); aqui ficam as regras de onde, quando e como registrar, para os planos e para o
registro geral.

## Onde registrar

| O quê | Trabalho de um plano | Fora dos planos (registro geral) |
|---|---|---|
| O que mudou e as decisões | `<PLAN>-HISTORY.md` | `<DOCS>HISTORY.md` |
| Onde parou e o "Ao retomar" | `<PLAN>-LOG.md` | `<DOCS>LOG.md` |
| Pendências e pontos em aberto | `<PLAN>-PENDING.md`, criado com o primeiro deles ([../documents.md](../documents.md), seção 4) | `<DOCS>PENDING.md` |
| Regra ou preferência nova de trabalho | `<DOCS>CUSTOM-RULES.md` ([conduct.md](conduct.md)) | `<DOCS>CUSTOM-RULES.md` |
| Avanço | `<PLAN>-PROGRESS.md` | `<DOCS>PROGRESS.md` (projeto inteiro: todos os planos + registro geral) |

- **Trabalho de um plano** é o que serve ao objetivo de um plano ativo: vai só para os arquivos dele.
- **Registro geral** é o que vale para o sistema e não serve a nenhum plano ativo: correção avulsa, mudança de
  documento, decisão que não depende de plano. Ele não tem itens, status, IDs nem números `Pnn`.
- **Na dúvida**, pergunte ao usuário onde registrar.
- O status do item fica no `<PLAN>.md`; a regra do projeto, no documento do assunto (`<ARCHITECTURE>`,
  `<CONVENTIONS>`, `BUSINESS-RULES.md`); o futuro, no `<DOCS>ROADMAP.md` ([roadmap.md](roadmap.md)). O registro aponta
  para lá, e não repete.

## Quando registrar

### Depois de cada implementação

Uma vez por lote, com os itens dele juntos, logo depois de implementá-lo, e não só no fim da sessão. Vale também
quando nenhum item foi resolvido (parte de um item, revisão): a linha do dia registra o dia de trabalho.

**Lote de um plano:**

- [ ] `<PLAN>.md`: em cada item do lote, status → `Feito` e a decisão resumida na observação. A linha nunca é apagada.
- [ ] `<PLAN>-HISTORY.md`: uma entrada para o lote, com os IDs, a data, o que mudou e os arquivos; uma linha por item
      quando o que mudou for diferente entre eles. Revisão de item já feito leva "(revisão)" no título: é por ele que o
      script conta as revisões do dia.
- [ ] `<PLAN>-PENDING.md`, se o trabalho revelou uma pendência: a linha nova e o item que a resolve ("Pendências e pontos
      em aberto", abaixo).
- [ ] Avanço, depois dos passos acima: `count_progress.py --plan <PLAN> --update`. Ele grava o Avanço total e as linhas do
      dia no `<PLAN>-PROGRESS.md`, passa as pendências resolvidas para a tabela delas e tem de terminar com "Confere",
      sem avisos.
- [ ] A planilha, se o plano tiver uma, só muda se o usuário pedir ([spreadsheet.md](spreadsheet.md)).

**Mudança de status sem conclusão (`Cancelado`, `Bloqueado`, `Adiado`):**

- **`Cancelado`:** registre o motivo na observação do `<PLAN>.md` e atualize o avanço com o `--update`
  (`Cancelado` conta no % resolvido). Com pendências, a que só ele ainda resolvia passa para "Resolvidas". Se o problema
  dela continua no código, ponha-a antes na coluna P do item que o absorveu ou, em vez de cancelar, adie este.
- **`Bloqueado`:** registre o motivo na observação do `<PLAN>.md` e atualize o avanço com o `--update`.
  Se o bloqueio for uma decisão em aberto, anote o tópico em "Pontos em aberto" do `<PLAN>-PENDING.md`.
- **`Adiado`:** registre o motivo e a data na observação do `<PLAN>.md` e atualize o avanço com o `--update`
  ([status-and-columns.md](status-and-columns.md), "Item adiado").

**Trabalho fora dos planos:** segue [item-flow.md](item-flow.md), sem status (proposta e "ok" — ou, em correção pequena
e reversível, direto no diff da IDE para o usuário decidir), entrada no `<DOCS>HISTORY.md` e menção no `<DOCS>LOG.md`
no fim da sessão. Se ele resolveu uma linha do `<DOCS>PENDING.md`, copie o texto dela para a entrada antes de a linha
sair. Os arquivos do plano não mudam.

### Decisão sem implementação

Uma escolha do usuário que não muda arquivo nenhum agora (uma regra de trabalho do projeto, uma escolha para o
sistema): entrada `<Assunto> — decisão (dd/mm/aaaa)` no HISTORY do plano a que ela serve ou, se não serve a nenhum, no
`<DOCS>HISTORY.md`. A regra em si vai para o documento do assunto; a de trabalho, para o `<DOCS>CUSTOM-RULES.md`.

### No fim da sessão

Quando o usuário encerra a sessão ou se despede ([session.md](session.md)):

- **No `<PLAN>-LOG.md` do plano trabalhado**, uma entrada no fim, pelo modelo: o que foi feito (e os commits), os
  itens criados ou cancelados, as regras novas, o que foi visto e não corrigido, as decisões abertas, as preferências
  que o usuário mostrou, o avanço, o estado do git e o **"Ao retomar"** (o próximo passo e a ordem sugerida). Sessão
  que trabalhou em mais de um plano: uma entrada no LOG de cada um, só com o que foi daquele plano.
- **No `<DOCS>LOG.md`**, uma entrada só quando a sessão teve trabalho fora dos planos, só com esse trabalho. Sem ele,
  o `<DOCS>LOG.md` não recebe entrada.
- **No `<DOCS>PROGRESS.md`**, em toda sessão que alterou algum arquivo (e também na mesma mudança em que um plano é
  criado ou encerrado, [plans.md](plans.md)): rode o `count_progress.py --all --update`, que grava o Avanço total e a
  linha do dia ([counting.md](counting.md), "Projeto inteiro") e tem de terminar com "Confere", sem avisos. Projeto
  ainda sem plano não tem esse arquivo.
- **Depois destes registros**, siga os passos 2 e 3 de "Ao encerrar" ([session.md](session.md)): a pergunta das
  planilhas e, por último, a sugestão do commit (a branch destes registros está em "Branches", de
  [commits.md](commits.md)).

## Como escrever uma entrada

- **Só acrescentado** (princípio 3, [principles.md](principles.md)): histórico e log não perdem texto; o que deixou
  de valer é riscado (`~~texto~~`) ou anotado ("Revisto em dd/mm/aaaa").
- **Decisão com data e origem** (princípio 6): "decisão do usuário em 12/12/2026", com as alternativas descartadas e,
  se ela mudou, o que valia antes.
- **Ordem:** no HISTORY, cada entrada nova entra logo abaixo do título da lista, com a mais recente primeiro; no LOG,
  no fim do arquivo.
- **No HISTORY**, classifique o que mudou em **Adicionado**, **Alterado**, **Removido** ou **Corrigido** (as seções
  do changelog, que é montado a partir dele). Só as linhas do modelo que se aplicam.
- **Títulos:**

  | Caso | Título |
  |---|---|
  | Lote | `### F3-02, F3-03, F4-01 — <entrega> (dd/mm/aaaa)`, uma entrada só, com uma linha por item quando o que mudou for diferente entre eles |
  | Lote de um item só | `### F1-01 — <título curto> (dd/mm/aaaa)` |
  | Item em partes | `### F5-11 (parte 2) — ...`; a última parte diz "F5-11 concluído" |
  | Revisão de item feito | `### F6-13 (revisão) — ...` |
  | Fora dos planos | `### <Assunto> (dd/mm/aaaa)`, no `<DOCS>HISTORY.md` |
  | Decisão sem implementação | `### <Assunto> — decisão (dd/mm/aaaa)` |
  | Segunda sessão do dia | `(dd/mm/aaaa, sessão 2)` no título, no HISTORY e no LOG |

## Pendências e pontos em aberto

- **Do plano:** pendência é um desvio do padrão, no código, que o plano deve resolver. Cada uma é uma linha do
  `<PLAN>-PENDING.md`, com um número (`P07`) que nunca muda nem é reaproveitado. A linha também nunca é apagada:
  resolvida, ela passa da tabela "Abertas" para a "Resolvidas".
  - **Como a lista nasce:** numa migração ou refatoração, de um levantamento, na criação do plano
    ([plans.md](plans.md#novo-plano)).
  - **Descoberta depois:** uma linha nova em "Abertas", com o próximo número, e o item que a resolve, novo ou já
    existente, que passa a citá-la na coluna P ([status-and-columns.md](status-and-columns.md)). Proponha os dois juntos.
  - **Resolvida em parte:** o texto da linha não muda. A coluna "Faltam" diz que itens ainda a resolvem.
  - **Resolvida:** quando todos os itens que a citam estão `Feito` ou `Cancelado`. O `--update` passa a linha para
    "Resolvidas", com a data e os itens; o cancelado aparece como "(cancelado)", e o motivo está na observação dele. Se um
    item reabrir, ou um novo passar a citá-la, ela volta para "Abertas".
  - **"Sem item no plano"**, na saída do script: ninguém a resolve. Proponha o item. Se o usuário decidir que ela não é
    mais um problema, passe a linha para "Resolvidas" pela ferramenta de edição, com a data, e registre a decisão no
    histórico.
- **Gerais:** uma linha entra no `<DOCS>PENDING.md` só com o "ok" do usuário. Resolvida, o texto dela vai para a
  entrada do `<DOCS>HISTORY.md` ("Pendência resolvida"), e só então a linha sai.
- **Ponto em aberto** (do plano ou geral) não se resolve por conta própria: quando a tarefa chegar nele, pergunte e,
  depois da decisão, registre a regra no documento do assunto e tire o tópico da lista.
- **Do plano para o geral**, só no encerramento, com o que sobrou ([plans.md](plans.md#encerrar-um-plano), passo 2).
  Enquanto o plano está ativo, a pendência e o ponto em aberto dele ficam no `<PLAN>-PENDING.md`.
