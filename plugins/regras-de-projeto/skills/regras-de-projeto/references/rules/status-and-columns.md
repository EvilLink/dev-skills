# Regras: status e colunas do plano

**Para:** ler ao criar ou mudar itens do plano. Vale direto deste skill: não é copiado para o projeto.

### Tabela de fase

```markdown
| ID | Item | P | Seção | Status | Decisão / observação |
|---|---|---|---|---|---|
| F1-01 | <o que fazer, curto> | P01 | 2.5 | Pendente | |
```

- **ID:** `F<fase>-<nn>`, sequencial na fase. Nunca se repete nem se reaproveita, e a linha de um item nunca é apagada.
- **P** (com pendências): as pendências do `<PLAN>-PENDING.md` que o item fecha: `P07`, `P07 (parte)` ou `(P53)`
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
| `Adiado` | O usuário escolheu deixar para depois; o motivo e a data ficam na observação |
| `Bloqueado` | Depende de uma decisão ainda não tomada (um ponto em aberto, [record.md](record.md)) ou de outro item |
| `Cancelado` | Deixou de ser necessário; o motivo fica na observação, e a linha continua na tabela |

### Casos especiais

- **Item criado depois do primeiro dia:** anote "Criado em DD/MM/AAAA" na observação. Não precisa anotar em outro lugar:
  o avanço mostra que o total do plano cresceu.
- **Lote:** os itens que fecham juntos uma entrega que o usuário consegue testar, mesmo que mexam em arquivos
  diferentes. Os itens que tocam os mesmos arquivos são um caso dele. Cada lote tem uma proposta, uma implementação,
  uma validação, uma entrada no `<PLAN>-HISTORY.md` (título em [record.md](record.md)) e um commit
  ([item-flow.md](item-flow.md)). Cada item continua com ID e status próprios, e os itens são registrados juntos, no
  fim do lote. A contagem não muda: o script conta por item.
  - **Tamanho:** em geral, de 2 a 7 itens: uma fase pequena ou uma fatia de ponta a ponta (ex.: a regra e a tela
    dela). Divida o lote quando ele misturar uma decisão grande de desenho (uma tela nova, um modelo novo) com
    trabalho mecânico, quando o diff ficar grande demais para revisar numa passada ou quando uma confirmação (banco,
    pacote, mover ou apagar arquivo) merecer uma parada própria. Um item sozinho só vira lote quando nada combina com
    ele. Nunca junte itens de planos diferentes.
  - **Divisão:** a IA propõe como dividir os itens pendentes de uma fase ou do plano, e o usuário aprova. A divisão
    fica no `<PLAN>.md`: numa linha no cabeçalho da fase (ex.: "Lotes (decisão do usuário em 21/12/2026): 1. F3-02 a
    F3-04 — cadastro de armário; 2. F3-05, F3-07 — relatório") ou, quando junta itens de fases diferentes,
    na observação de cada item (ex.: "Lote: cadastro de armário, com F3-02 e F3-03 (decisão do usuário em
    21/12/2026)"). Divisão alterada segue a regra das revisões: o texto anterior fica, riscado.
- **Item feito em partes:** a observação diz o que já entrou ("parte 1: ..."); o status só vira `Feito` na última.
- **Revisão de item feito:** a nota "Revisto em dd/mm/aaaa" na observação e uma entrada de revisão no histórico
  ([record.md](record.md)), sem item novo (a contagem não muda).
- **Ordem entre fases** decidida pelo usuário (ex.: "primeiro toda a lógica, depois a GUI"): fica registrada no plano,
  com data.
- **Item adiado:** qualquer plano pode usar, sem configurar nada. O item fica na tabela da própria fase, com status
  `Adiado`, e conta no total como ainda não feito.
  - **Quando fazer:** quando acabam os `Pendente`, os `Adiado` são os próximos ([session.md](session.md)). Retomado, o
    item segue o caminho normal (`Em análise`, `Aprovado`, `Feito`).
  - **Adiado que também depende de algo:** cada item tem um status só. Fica `Adiado`, e só vira `Bloqueado` se, na hora de
    fazê-lo, ainda depender.
  - **Uma parte inteira do plano para depois** (ex.: as telas, depois de toda a lógica): ponha-a numa fase própria desde o
    começo. A linha da fase mostra o avanço dela em separado.
- **Ideia para depois** do objetivo do plano: vai para o `<DOCS>ROADMAP.md`, na versão que o usuário decidir (ou em
  "Sem versão"), pelas regras de [roadmap.md](roadmap.md). Não é item e não conta no avanço.

### O formato que o `count_progress.py` lê

Sem ele, o script para com uma mensagem clara:

- título de fase no formato `## F<n> — <nome>`;
- tabela de itens com cabeçalho começando em `| ID |` e uma coluna `Status` (as colunas `P` e
  "Decisão / observação" são opcionais);
- linha de item começando com `| F<n>-<nn> |`, com um dos sete status;
- com pendências, a tabela delas é a primeira tabela da seção de Pendências do `<PLAN>-PENDING.md`, e os Pontos
  em aberto são os tópicos `- ` da seção deles. Com a tabela esvaziada, a seção fica, sem a tabela.
