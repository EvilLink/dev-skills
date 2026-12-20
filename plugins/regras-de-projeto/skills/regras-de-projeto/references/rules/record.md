# Regras: registro

**Para:** ler depois de cada implementação, no fim da sessão, ao registrar uma decisão ou uma pendência e no começo
da sessão (a seção "Para o padrão"). Vale direto deste skill: não é copiado para o projeto. Os modelos dos arquivos e
das entradas estão em [../documents.md](../documents.md); aqui ficam as regras de onde, quando e como registrar, para
os planos e para o registro geral.

## Onde registrar

| O quê | Trabalho de um plano | Fora dos planos (registro geral) |
|---|---|---|
| O que mudou e as decisões | `<PLAN>-HISTORY.md` | `<DOCS>HISTORY.md` |
| Onde parou e o "Ao retomar" | `<PLAN>-LOG.md` | `<DOCS>LOG.md` |
| Pendências e pontos em aberto | `<PLAN>-PENDING.md` (módulo A) | `<DOCS>PENDING.md` |
| Regra ou preferência nova de trabalho | — | `<DOCS>PENDING.md`, seção "Para o padrão" |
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

Logo depois de implementar, e não só no fim da sessão. Vale também quando nenhum item foi resolvido (parte de um
item, revisão), para conferir.

**Item de um plano:**

- [ ] `<PLAN>.md`: status → `Feito` e a decisão resumida na observação. A linha nunca é apagada.
- [ ] `<PLAN>-HISTORY.md`: uma entrada com ID, data, o que mudou e os arquivos.
- [ ] Módulo A: quando **todos** os itens que citam uma pendência `Pxx` estiverem `Feito` ou `Cancelado`,
      copie o texto da linha para a entrada do histórico e só então remova a linha da tabela de Pendências do
      `<PLAN>-PENDING.md`.
- [ ] `<PLAN>-PROGRESS.md`: reescreva o Avanço total e acrescente ou atualize a linha do dia (o script sugere a
      linha pronta).
- [ ] Item criado nesta implementação: o ID na lista "Itens criados depois" dos "Parâmetros do plano" do
      `<PLAN>-PROGRESS.md` e no `CREATED_LATER` de `CONFIGS["<PLAN>"]` no script.
- [ ] `<PY> <DOCS>count_progress.py --plan <PLAN>`: "Confere", sem avisos.
- [ ] Módulo C: a planilha **não** foi alterada, porque é do usuário.

**Mudança de status sem conclusão (`Cancelado`, `Bloqueado`, `Adiado`):**

- **`Cancelado`:** registre o motivo na observação do `<PLAN>.md`, atualize o `<PLAN>-PROGRESS.md` e rode `--plan`
  (`Cancelado` conta em `Resolvidos`). No módulo A, se esse for o último item aberto que cita uma pendência `Pxx`,
  registre uma entrada curta no `<PLAN>-HISTORY.md` com o texto da pendência ("Pendência encerrada") antes de remover
  a linha do `<PLAN>-PENDING.md`.
- **`Bloqueado`:** registre o motivo na observação do `<PLAN>.md`, atualize o `<PLAN>-PROGRESS.md` e rode `--plan`.
  Se o bloqueio for uma decisão em aberto, anote o tópico em "Pontos em aberto" do `<PLAN>-PENDING.md` (módulo A) ou
  do `<DOCS>PENDING.md`.
- **`Adiado` (módulo B):** coloque a `<MARK>` na observação do `<PLAN>.md`, atualize o `<PLAN>-PROGRESS.md` e rode
  `--plan`.

**Trabalho fora dos planos:** segue [item-flow.md](item-flow.md), sem status (proposta e "ok" — ou, em correção pequena
e reversível, direto no diff da IDE para o usuário decidir), entrada no `<DOCS>HISTORY.md` e menção no `<DOCS>LOG.md`
no fim da sessão. Se ele resolveu uma linha do `<DOCS>PENDING.md`, copie o texto dela para a entrada antes de a linha
sair. Os arquivos do plano e o script não mudam.

### Decisão sem implementação

Uma escolha do usuário que não muda arquivo nenhum agora (uma regra de trabalho do projeto, uma escolha para o
sistema): entrada `<Assunto> — decisão (dd/mm/aaaa)` no HISTORY do plano a que ela serve ou, se não serve a nenhum, no
`<DOCS>HISTORY.md`. A regra em si vai para o documento do assunto; a de trabalho, para "Para o padrão".

### No fim da sessão

Quando o usuário encerra a sessão ou se despede ([session.md](session.md)):

- **No `<PLAN>-LOG.md` do plano trabalhado**, uma entrada no fim, pelo modelo: o que foi feito (e os commits), os
  itens criados ou cancelados, as regras novas, o que foi visto e não corrigido, as decisões abertas, as preferências
  que o usuário mostrou, o avanço, o estado do git e o **"Ao retomar"** (o próximo passo e a ordem sugerida). Sessão
  que trabalhou em mais de um plano: uma entrada no LOG de cada um, só com o que foi daquele plano.
- **No `<DOCS>LOG.md`**, uma entrada só quando a sessão teve trabalho fora dos planos, só com esse trabalho. Sem ele,
  o `<DOCS>LOG.md` não recebe entrada.
- **No `<DOCS>PROGRESS.md`**, em toda sessão que alterou algum arquivo (e também na mesma mudança em que um plano é
  criado ou encerrado, [plans.md](plans.md)): reescreva o Avanço total e acrescente ou atualize a linha do dia
  ([counting.md](counting.md), "Projeto inteiro"). Rode `<PY> <DOCS>count_progress.py --all`: tem de dar "Confere",
  sem avisos. Projeto ainda sem plano não tem esse arquivo.
- Sugira o commit do que ficou pendente, inclusive destes registros, e pergunte quem faz ([commits.md](commits.md); a
  branch deles está em "Branches").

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
  | Item | `### F1-01 — <título curto> (dd/mm/aaaa)` |
  | Bloco (itens que tocam os mesmos arquivos, feitos juntos) | `### F3-02, F3-03 — ...`, uma entrada só |
  | Item em partes | `### F5-11 (parte 2) — ...`; a última parte diz "F5-11 concluído" |
  | Revisão de item feito | `### F6-13 (revisão) — ...` |
  | Fora dos planos | `### <Assunto> (dd/mm/aaaa)`, no `<DOCS>HISTORY.md` |
  | Decisão sem implementação | `### <Assunto> — decisão (dd/mm/aaaa)` |
  | Segunda sessão do dia | `(dd/mm/aaaa, sessão 2)` no título, no HISTORY e no LOG |

## Pendências e pontos em aberto

- **Do plano (módulo A):** a numeração `Pnn` e a coluna P estão em [status-and-columns.md](status-and-columns.md).
  A linha sai da tabela quando todos os itens que a citam estão `Feito` ou `Cancelado`, depois de o texto dela ir para a
  entrada do histórico ("Pendência encerrada"): é o único lugar onde ele fica guardado.
- **Gerais:** uma linha entra no `<DOCS>PENDING.md` só com o "ok" do usuário. Resolvida, o texto dela vai para a
  entrada do `<DOCS>HISTORY.md` ("Pendência resolvida"), e só então a linha sai.
- **Ponto em aberto** (do plano ou geral) não se resolve por conta própria: quando a tarefa chegar nele, pergunte e,
  depois da decisão, registre a regra no documento do assunto e tire o tópico da lista.
- **Encerramento de um plano** ([plans.md](plans.md)): as linhas e os pontos em aberto do `<PLAN>-PENDING.md` que
  continuam valendo vão para o `<DOCS>PENDING.md`, com a confirmação do usuário. No plano, o texto fica como registro.

## Para o padrão

A seção "Para o padrão" do `<DOCS>PENDING.md` guarda as regras e as preferências novas de trabalho, que valem para
todos os projetos e ainda não estão neste skill ([conduct.md](conduct.md), "Preferência nova"; princípio 8).

1. **Entrada:** uma linha na tabela `Regra ou preferência | Anotada em | Origem | Onde entra no skill`, só com o "ok"
   do usuário. "Origem" diz a conversa ou o item em que nasceu; "Onde entra no skill", o arquivo de regras de destino
   (`conduct.md`, `item-flow.md`...).
2. **Até a atualização do skill:** a IA lê a seção no começo de toda sessão ([session.md](session.md)) e segue o que
   está anotado, como se já fosse regra.
3. **Atualização do skill:** as linhas entram no arquivo de regras indicado, em lote, revisadas com o usuário. Se o
   usuário decidir **não** levar uma linha para o skill, ele escolhe se ela é descartada ou se vira uma regra
   customizada no `<DOCS>CUSTOM-RULES.md` daquele projeto (atualizando `Existe?` para `Sim` com link no `INDEX.md`, sem
   alterar o `AGENTS.md`); nos dois
   casos, o texto e a decisão vão para uma entrada do `<DOCS>HISTORY.md` (referenciada no `CUSTOM-RULES.md`, se ele a
   receber) antes de a linha sair da tabela.
4. **Atualização do projeto** para a versão nova do skill ([setup.md](setup.md), "Atualizar um projeto já montado"):
   as linhas já incorporadas no skill saem, e o texto delas vai para uma entrada do `<DOCS>HISTORY.md`.

O `count_progress.py` não conta esta seção: ela não é pendência do sistema.
