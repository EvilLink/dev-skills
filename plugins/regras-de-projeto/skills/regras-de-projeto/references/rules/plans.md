# Regras: vários planos

**Para:** ler com mais de um plano, ao criar um plano novo ou ao encerrar um. Vale direto deste skill: não é copiado
para o projeto.

Um projeto pode ter vários planos, ativos ao mesmo tempo ou um depois do outro. A lista e o status de cada um ficam
na tabela "Planos" do `<DOCS>INDEX.md`; os arquivos de cada plano, na pasta dele, `<DOCS>plans/<PLAN>/`, sempre com o
prefixo no nome (`MIGRATION-LOG.md`), para que um nome de arquivo nunca seja ambíguo.

### IDs com o prefixo do plano

Com mais de um plano ativo, cite o item com o prefixo do plano nas conversas, propostas, histórico e log
(`MIGRATION F1-01`), porque cada plano tem o seu `F1-01`. O título do commit já distingue os planos pelo
`<COMMIT_PREFIX>`, que é diferente em cada um.

### Novo plano

Também é um item: proponha e espere o "ok" antes de criar ou mudar qualquer arquivo.

Todo plano tem os mesmos arquivos (`<PLAN>.md`, `<PLAN>-HISTORY.md`, `<PLAN>-LOG.md` e `<PLAN>-PROGRESS.md`) e o mesmo
avanço, com zero no que não usa. Só dois arquivos são opcionais:

| Arquivo | Use quando | O que acrescenta |
|---|---|---|
| `<PLAN>-PENDING.md` | O plano tem uma pendência (um desvio conhecido do padrão, no código) ou um ponto em aberto. Nasce com o primeiro deles, na criação do plano ou depois | A lista de pendências e os pontos em aberto do plano. Com alguma pendência, também a coluna `P` nas tabelas de fase, o cabeçalho de legado no `<ARCHITECTURE>` e no `<CONVENTIONS>` e o item delas no Fechamento |
| `<PLAN>-PROGRESS.xlsx` | O usuário quer gráficos do avanço | A planilha, criada e atualizada só quando o usuário pede ([spreadsheet.md](spreadsheet.md)), e a seção "Planilha" do `<PLAN>-PROGRESS.md` |

Nestas regras e nos modelos, o que só vale para o plano que tem alguma pendência vem marcado com "(com pendências)".

1. Proponha o prefixo (`<PLAN>`, em inglês e maiúsculas, diferente do de todos os planos do projeto, encerrados
   inclusive), o objetivo, os outros dados do plano, com a sua sugestão para cada um, e a planilha, que é uma oferta: diga
   em uma linha o que ela mostra.
2. Monte com o usuário as fases, os itens e a ordem, até o "ok". A data do "ok" é a `<START_DATE>`. **Numa migração ou
   refatoração, comece pela lista de pendências:** compare o código com o padrão alvo (o `<ARCHITECTURE>` e o
   `<CONVENTIONS>`) e proponha a lista dos desvios, com o local, o problema e o padrão correto de cada um. O usuário a
   aprova, e os itens saem dela: cada pendência é citada por pelo menos um item.
3. Crie a pasta `<DOCS>plans/<PLAN>/` com os arquivos do plano, pelos modelos de [../documents.md](../documents.md).
4. No `<DOCS>INDEX.md`, acrescente a linha do plano na tabela "Planos" e a seção com os arquivos dele (citando também
   os opcionais, em crases se não usados), e atualize `Existe?` para `Sim` e os links dos arquivos que passaram a
   existir (o `PROGRESS.md` e, nas linhas por plano de "Onde está cada assunto", o link para `[Planos](#planos)`). No
   primeiro plano do projeto, crie também o `<DOCS>PROGRESS.md` ([../documents.md](../documents.md), seção 13).
5. Rode `count_progress.py --plan <PLAN> --update` e `count_progress.py --all --update`: eles gravam a primeira linha do dia
   no `<PLAN>-PROGRESS.md` e a de hoje no `<DOCS>PROGRESS.md`, e os dois têm de terminar com "Confere", sem avisos. O plano
   não precisa ser configurado: o script o acha pela pasta ([counting.md](counting.md#configurar)).
   Se o usuário aceitou a planilha, crie-a agora ([spreadsheet.md](spreadsheet.md)).
6. Informe os arquivos criados, sugira o commit e pergunte quem faz ([commits.md](commits.md)).

Se o plano nasce de uma versão do `<DOCS>ROADMAP.md`, troque o **Status** dela para `Plano aberto` e ponha o link do
plano; o texto das `### Notas` dos itens vai para o plano ([roadmap.md](roadmap.md)). Se nasce de pendências do
`<DOCS>PENDING.md`, elas passam de lá para o `<PLAN>-PENDING.md`, com o número da lista nova.

### Encerrar um plano

Também é um item: proponha e espere o "ok".

1. **Condição:** todos os itens estão `Feito` ou `Cancelado`. Item `Adiado`, `Bloqueado` ou ainda pendente pede uma
   decisão do usuário: cancelar, com o motivo, ou levar para outro plano. Levar é cancelar aqui, com a observação
   "Levado para `<OUTRO_PLANO> F2-05`", e criar o item lá, com a observação "Veio de `<PLAN> F3-07`".
2. **O que sobrou no `<PLAN>-PENDING.md`**, as pendências em "Abertas" e os pontos em aberto: sugira levar para o
   `<DOCS>PENDING.md`, dizendo de onde veio (`MIGRATION P53`). O usuário decide se cada um vira um plano novo ou se é
   resolvido sem plano. A pendência de um item levado para outro plano vai junto, para a lista de lá. Veja isso antes de
   cancelar os itens do passo 1, porque a pendência que fica sem item por fazer passa para "Resolvidas". O destino fica na
   observação do item cancelado ou, sem item, na última entrada do log (passo 6); no `<PLAN>-PENDING.md`, o texto fica
   como registro.
3. Os arquivos do plano ficam na pasta dele, como registro: nada se apaga nem se move. Se ele tem uma entrada no
   `<DOCS>progress_config.py`, ela também fica, para o avanço final continuar conferível.
4. **Regras de negócio** (`R`) do plano que continuam valendo: proponha quais vão para o `<DOCS>BUSINESS-RULES.md`
   e, com o "ok", leve-as para a seção do assunto, com o mesmo número, e tire as linhas delas de "Regras ainda no
   plano". No plano, o texto fica como registro da decisão, com a nota "Levada para o BUSINESS-RULES.md em
   dd/mm/aaaa". Sem `BUSINESS-RULES.md` no projeto, ele é criado neste passo (atualizando `Existe?` para `Sim` e o link
   no `<DOCS>INDEX.md`).
5. Na tabela "Planos" do `<DOCS>INDEX.md`, o status vira "Encerrado em dd/mm/aaaa (ativo desde dd/mm/aaaa)", sem
   perder a data de início, que nunca é substituída pela de encerramento. Depois, rode
   `count_progress.py --plan <PLAN> --update` e `count_progress.py --all --update`: eles gravam o avanço final e
   copiam o status para o `<DOCS>PROGRESS.md`. O plano continua contando no `--all`.
6. Acrescente no fim do `<PLAN>-LOG.md` a última entrada, "Plano encerrado", com o avanço final.
7. Ideias para versões futuras: o usuário decide quais viram um plano novo. As outras ficam no `<DOCS>ROADMAP.md`
   ([roadmap.md](roadmap.md)).

Plano encerrado **não reabre**: trabalho que surgir depois sobre o mesmo assunto vai para o registro geral (se for
avulso) ou vira um plano novo (se pedir uma lista estruturada de itens).
