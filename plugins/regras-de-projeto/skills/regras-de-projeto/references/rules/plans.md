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

Cada plano escolhe os **módulos** de que precisa, e eles ficam nos "Dados do plano". Nestas regras, o que é de um
módulo vem marcado com "(módulo A)", "(módulo B)" ou "(módulo C)", e só vale para os planos que o usam:

| Módulo | Use quando | O que acrescenta |
|---|---|---|
| **A. Pendências** | Há um padrão alvo e desvios conhecidos no código (migração, refatoração) | O `<PLAN>-PENDING.md` (Pendências e Pontos em aberto), coluna `P` no plano, indicador "Pendências removidas" no avanço, o cabeçalho de legado no `<ARCHITECTURE>` e no `<CONVENTIONS>` e o item das pendências no Fechamento |
| **B. Adiados** | Uma parte do trabalho vai de propósito para uma fase própria, depois do resto (ex.: "toda a lógica antes da GUI") | Status `Adiado` com a `<MARK>`, a fase dos adiados e o bloco dela na contagem |
| **C. Planilha** | O usuário quer gráficos do avanço | A `<PLAN>-PROGRESS.xlsx`, criada e atualizada só quando o usuário pede ([spreadsheet.md](spreadsheet.md)), e a seção "Planilha" do `<PLAN>-PROGRESS.md` |

1. Proponha o prefixo (`<PLAN>`, em inglês e maiúsculas, diferente do de todos os planos do projeto, encerrados
   inclusive), o objetivo, os módulos (A, B e C; o C, a planilha, é uma oferta: diga em uma linha o que ela mostra) e
   os outros dados do plano, com a sua sugestão para cada um.
2. Monte com o usuário as fases, os itens e a ordem, até o "ok". A data do "ok" é a `<START_DATE>`, e o número de
   itens nesse dia, o `<INITIAL_ITEMS>`.
3. Crie a pasta `<DOCS>plans/<PLAN>/` com os arquivos do plano, pelos modelos de [../documents.md](../documents.md):
   `<PLAN>.md`, `<PLAN>-HISTORY.md`, `<PLAN>-LOG.md`, `<PLAN>-PROGRESS.md` e, no módulo A, `<PLAN>-PENDING.md`.
4. Acrescente a entrada do plano em `CONFIGS`, no `<DOCS>progress_config.py` ([counting.md](counting.md),
   "Configurar o plano"). No primeiro plano do projeto, crie o arquivo ([../documents.md](../documents.md), seção 15).
5. No `<DOCS>INDEX.md`, acrescente a linha do plano na tabela "Planos" e a seção com os arquivos dele (citando também
   os opcionais de módulo, em crases se não usados), e atualize `Existe?` para `Sim` e os links dos arquivos que
   passaram a existir (`PROGRESS.md`, `progress_config.py` e, nas linhas por plano de "Onde está cada assunto", o link
   para `[Planos](#planos)`). No primeiro plano do projeto, crie também o `<DOCS>PROGRESS.md`
   ([../documents.md](../documents.md), seção 13).
6. Rode `count_progress.py --plan <PLAN> --update` e `count_progress.py --all --update`: eles gravam a primeira linha do dia
   no `<PLAN>-PROGRESS.md` e a de hoje no `<DOCS>PROGRESS.md`, e os dois têm de terminar com "Confere", sem avisos.
   Se o usuário aceitou a planilha (módulo C), crie-a agora ([spreadsheet.md](spreadsheet.md)).
7. Informe os arquivos criados, sugira o commit e pergunte quem faz ([commits.md](commits.md)).

Se o plano nasce de uma versão do `<DOCS>ROADMAP.md`, troque o **Status** dela para `Plano aberto` e ponha o link do
plano; o texto das `### Notas` dos itens vai para o plano ([roadmap.md](roadmap.md)).

### Encerrar um plano

Também é um item: proponha e espere o "ok".

1. **Condição:** todos os itens estão `Feito` ou `Cancelado`. Item `Adiado`, `Bloqueado` ou ainda pendente pede uma
   decisão do usuário: cancelar, com o motivo, ou levar para outro plano. Levar é cancelar aqui, com a observação
   "Levado para `<OUTRO_PLANO> F2-05`", e criar o item lá, com a observação "Veio de `<PLAN> F3-07`".
2. Os arquivos do plano ficam na pasta dele, como registro: nada se apaga nem se move. A entrada em `CONFIGS` também
   fica, para o avanço final continuar conferível.
3. **Regras de negócio** (`R`) do plano que continuam valendo: proponha quais vão para o `<DOCS>BUSINESS-RULES.md`
   e, com o "ok", leve-as para a seção do assunto, com o mesmo número, e tire as linhas delas de "Regras ainda no
   plano". No plano, o texto fica como registro da decisão, com a nota "Levada para o BUSINESS-RULES.md em
   dd/mm/aaaa". Sem `BUSINESS-RULES.md` no projeto, ele é criado neste passo (atualizando `Existe?` para `Sim` e o link
   no `<DOCS>INDEX.md`). Do mesmo jeito, as pendências e os pontos em aberto do `<PLAN>-PENDING.md` que continuam
   valendo vão para o `<DOCS>PENDING.md` ([record.md](record.md)).
4. Na tabela "Planos" do `<DOCS>INDEX.md`, o status vira "Encerrado em dd/mm/aaaa (ativo desde dd/mm/aaaa)", sem
   perder a data de início, que nunca é substituída pela de encerramento. Depois, rode
   `count_progress.py --plan <PLAN> --update` e `count_progress.py --all --update`: eles gravam o avanço final e
   copiam o status para o `<DOCS>PROGRESS.md`. O plano continua contando no `--all`.
5. Acrescente no fim do `<PLAN>-LOG.md` a última entrada, "Plano encerrado", com o avanço final.
6. Ideias para versões futuras: o usuário decide quais viram um plano novo. As outras ficam no `<DOCS>ROADMAP.md`
   ([roadmap.md](roadmap.md)).

Plano encerrado **não reabre**: trabalho que surgir depois sobre o mesmo assunto vai para o registro geral (se for
avulso) ou vira um plano novo (se pedir uma lista estruturada de itens).
