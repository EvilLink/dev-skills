# Regras: status e colunas do plano

**Para:** ler ao criar ou mudar itens do plano. Vale direto deste skill: não é copiado para o projeto.

### Tabela de fase

```markdown
| ID | Item | P | Seção | Status | Decisão / observação |
|---|---|---|---|---|---|
| F1-01 | <o que fazer, curto> | P01 | 2.5 | Pendente | |
```

- **ID:** `F<fase>-<nn>`, sequencial na fase. Nunca se repete nem se reaproveita, e a linha de um item nunca é apagada.
- **P** (módulo A): as pendências do `<PLAN>-PENDING.md` que o item fecha: `P07`, `P07 (parte)` ou `(P53)`
  (relacionada). Sem pendência, `—`. `Pnn` é a posição da linha na tabela de Pendências **como ela estava na
  `<START_DATE>`** (cite o commit desse dia), contando de cima. A numeração é fixa: uma linha removida não renumera
  as outras (o texto dela fica no histórico). Uma pendência acrescentada depois recebe o próximo número, anotado no
  `<PLAN>.md`, na seção "Pendências acrescentadas" (ex.: `P73 = "<texto da linha>" (F3-31)`). Toda pendência é
  citada por algum item, porque o
  total é o maior `Pnn` citado no plano.
- **Seção:** a seção do `<ARCHITECTURE>` ou do `<CONVENTIONS>` que orienta o item, ou `—`.
- **Decisão / observação:** a decisão resumida, com data. Uma revisão é acrescentada ("**Revisto em dd/mm/aaaa
  (decisão do usuário):** ..."), e o texto anterior fica, riscado (`~~texto~~`) se não vale mais.

O cabeçalho da fase diz, em uma linha, o que vale para a fase toda (ex.: "Sem efeito no banco.").

### Regras de negócio

Quando a fase pede regras de negócio decididas com o usuário, elas entram no cabeçalho da fase, numa tabela:

```markdown
| # | Regra |
|---|---|
| R1 | <a regra, com a decisão do usuário e a data> |
```

- A numeração é **única no projeto**: não reinicia por fase nem por plano, e um número nunca é reaproveitado. Um plano
  novo continua do maior `R` já usado, em qualquer plano ou no `<DOCS>BUSINESS-RULES.md`. Itens, propostas e o
  histórico citam a regra pelo número (`R22`).
- Regra alterada: acrescente "**Desde dd/mm/aaaa (decisão do usuário):** ..." e deixe o texto anterior riscado ou
  como "Texto anterior: ...".
- **Onde mora a regra que vale sempre:** no `<DOCS>BUSINESS-RULES.md`, e não no plano, que um dia é encerrado.
  Permissão (quem pode fazer o quê) vai direto para lá, quando é decidida, com o próximo número. As outras regras
  nascem aqui, ganham uma linha em "Regras ainda no plano" do `BUSINESS-RULES.md` e vão para lá no encerramento do
  plano, com o mesmo número; no plano, o texto fica como registro da decisão.

### Status

| Status | Significa |
|---|---|
| `Pendente` | Não começou |
| `Em análise` | Proposta apresentada, esperando o "ok" |
| `Aprovado` | "Ok" dado, em implementação |
| `Feito` | Implementado e registrado |
| `Adiado` (módulo B) | Vai para a fase dos adiados, com a marca **<MARK>** na observação |
| `Bloqueado` | Depende de uma decisão ainda não tomada (no módulo A, um ponto em aberto do `<PLAN>-PENDING.md`) ou de outro item |
| `Cancelado` | Deixou de ser necessário; o motivo fica na observação, e a linha continua na tabela |

### Casos especiais

- **Item criado depois do primeiro dia:** anote "Criado em DD/MM/AAAA" na observação e acrescente o ID na lista de
  itens criados depois do `<PLAN>-PROGRESS.md` e no `CREATED_LATER` de `CONFIGS["<PLAN>"]` no script.
- **Bloco:** itens que tocam os mesmos arquivos podem ser propostos e feitos juntos, com uma entrada só no histórico
  (título em [record.md](record.md)).
- **Item feito em partes:** a observação diz o que já entrou ("parte 1: ..."); o status só vira `Feito` na última.
- **Revisão de item feito:** a nota "Revisto em dd/mm/aaaa" na observação e uma entrada de revisão no histórico
  ([record.md](record.md)), sem item novo (a contagem não muda).
- **Ordem entre fases** decidida pelo usuário (ex.: "primeiro toda a lógica, depois a GUI"): fica registrada no plano,
  com data.
- **Item adiado** (módulo B): fica na tabela da fase de origem, com status `Adiado` e a marca **<MARK>** na observação (no Sistema
  Exemplo, os itens de tela das fases F1–F7 levam **GUI: depois de toda a lógica (F8).** e são feitos na F8). Depois de
  `Feito`, o item continua com a marca, porque é ela que o classifica na contagem.
- **Ideia para depois** do objetivo do plano: vai para o `<DOCS>ROADMAP.md`, na versão que o usuário decidir (ou em
  "Sem versão"), pelas regras de [roadmap.md](roadmap.md). Não é item e não conta no avanço.

### O formato que o `count_progress.py` lê

Sem ele, o script para com uma mensagem clara:

- título de fase no formato `## F<n> — <nome>`;
- tabela de itens com cabeçalho começando em `| ID |` e uma coluna `Status` (as colunas `P` e
  "Decisão / observação" são opcionais);
- linha de item começando com `| F<n>-<nn> |`, com um dos sete status;
- no módulo A, a tabela de Pendências é a primeira tabela da seção de Pendências do `<PLAN>-PENDING.md`, e os Pontos
  em aberto são os tópicos `- ` da seção deles. Com a tabela esvaziada, a seção fica, sem a tabela.
