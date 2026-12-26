# Regras: fluxo por lote

**Para:** ler antes de propor, implementar ou alterar qualquer arquivo. Vale direto deste skill: não é copiado para o
projeto.

O trabalho de um plano anda por **lotes**: o que é um lote, o tamanho dele e onde a divisão fica registrada estão em
[status-and-columns.md](status-and-columns.md) ("Lote"). Os passos abaixo valem para o lote inteiro; o status é de
cada item.

0. **Dividir em lotes**, quando os itens pendentes da fase (ou do plano) ainda não têm divisão aprovada: a IA propõe
   a divisão numa tabela `Lote | Itens | Entrega que o usuário testa`, com o motivo de cada corte, e o usuário a
   aprova. Com o "ok", registre-a no `<PLAN>.md`. Mudar uma divisão aprovada também passa por ele.
1. **Ler** o código dos itens do lote e as seções do `<ARCHITECTURE>` ou do `<CONVENTIONS>` que eles citam, e as
   regras do `<DOCS>BUSINESS-RULES.md` que eles tocam.
2. **Propor** o lote ao usuário, no formato da proposta (abaixo). Se a conversa pausar esperando resposta para outra
   sessão, marque `Em análise` nos itens do lote, no `<PLAN>.md`.
3. **Implementar só com o "ok".** O status vale por item: se o lote pausar no meio (entre sessões, ou com um item
   feito em partes), marque `Aprovado` no `<PLAN>.md` em cada item do lote ainda não registrado e diga na observação
   o que dele já entrou; se o lote for concluído na mesma interação, os status vão direto para `Feito` no registro
   (passo 5), evitando diffs intermediários desnecessários. Faça a menor alteração coerente com os itens; o trecho que
   você escrever segue o padrão, e o resto do arquivo legado fica como está. Altere os arquivos como manda a seção
   "Como alterar arquivos" (abaixo).
4. **Validar** o lote: <VALIDATION>. Diga como validou, por item quando a validação for diferente entre eles, e o que
   não foi possível validar (ex.: "não compilado").
5. **Registrar** os itens do lote juntos, uma vez, logo depois de implementá-lo (não só no fim da sessão), pelo
   checklist "Depois de cada implementação" de [record.md](record.md).
6. **Informar** os arquivos alterados, o que foi feito em cada item, como foi validado (e o que não foi compilado ou
   testado), os desvios do padrão que você viu e não corrigiu e os riscos que restam.
7. **Sugerir a mensagem do commit do lote e perguntar quem faz** (a IA ou o usuário), como em
   [commits.md](commits.md). Os comandos e o caminho de branch, push e PR, só se o usuário pedir.
8. **Avaliar se vale seguir na mesma sessão**, na mesma mensagem do passo 7, se ainda houver lote a fazer. Olhe o
   próximo lote só pela divisão aprovada, sem abrir os arquivos dele:
   - **Continuar**, quando ele usa os arquivos ou as decisões desta conversa, que uma sessão nova teria de reler, ou
     quando a conversa ainda está curta. Não diga nada a mais e espere.
   - **Encerrar**, quando pouco da conversa serve para ele e ela já está longa (vários lotes feitos, ou já resumida pela
     ferramenta): cada mensagem nova leva a conversa inteira junto. Sugira em uma ou duas linhas, com o motivo.

   Quem decide é o usuário: nunca encerre por conta própria. Se ele aceitar, siga "Ao encerrar", de
   [session.md](session.md), para o "Ao retomar" ficar gravado antes da sessão nova.

**Onde parar:** no fim do lote, depois do passo 8. Antes dele, só num imprevisto ou numa confirmação ("Como alterar
arquivos" e "Peça confirmação antes de", abaixo, que não mudam com o lote); respondida, o lote segue.

Trabalho fora dos planos segue o mesmo caminho, sem status nem lotes, e é registrado no registro geral
([record.md](record.md)).
Fora do plano, uma correção pequena e reversível pode ir direto — sempre pelas ferramentas de edição, para o usuário
decidir no diff da IDE (uma alteração por vez ou várias); mudança ampla, de persistência ou de design pede proposta e
confirmação antes.

### Formato da proposta

Uma proposta por lote, sempre nesta ordem e com estes títulos (lote pequeno pode ter seções curtas):

- **Abertura** (1–3 linhas): o `git status` (mudanças sem commit, dizendo de quem são), os itens do lote (os IDs e
  o que cada um faz, em poucas palavras), a entrega que eles fecham juntos e de onde o lote parte.
- **Situação**: o que já existe e está pronto × o que falta, em tópicos curtos.
- **Proposta**: tabela `Arquivo | Item | O que muda`, em que a coluna "Item" diz de que item é cada linha (o ID, ou
  vários, se a linha serve a mais de um). Em código, só o contrato público (interface, assinatura de função,
  endpoint), não a implementação inteira. Regras numeradas na ordem em que o código as executa, cada uma citando a
  origem (`R22`, `F3-30`, `4.5`). Nome novo justificado em uma linha, pela analogia com o código existente.
- **Riscos**: banco e dependências, estrutura de pastas, código legado afetado, validação (o que não dá para testar).
- **Perguntas**: numeradas, cada uma com a recomendação e o motivo prático, de preferência com um exemplo do próprio
  código. Escolha com prós e contras vai numa tabela `Opção | Prós | Contras`, com a recomendada em negrito e
  marcada "(recomendada)".
- **Fechamento**: uma linha pedindo o "ok" com as respostas às perguntas numeradas.

Se o debate mudar a proposta, vale a regra "Proposta que mudou no debate", de [conduct.md](conduct.md).

### Como alterar arquivos

- **O que a IA escreve** (código, textos, status, decisões, configuração): só pelas ferramentas de edição (as de editar
  e de criar arquivo), para que cada mudança apareça como diff na IDE, trecho a trecho, e o usuário a aceite ou recuse
  antes de valer. Nunca por script ou comando no terminal (`sed`, `echo >`, `cp`, um script que grava arquivo): a
  mudança escaparia da revisão dele.
- **O que os scripts deste skill calculam:** eles mesmos gravam. O avanço e as colunas calculadas da lista de pendências,
  com o `count_progress.py --update`, fazem parte do registro do lote e não pedem um "ok" à parte; a planilha, com o
  `progress_spreadsheet.py`, só quando o usuário pedir. Vale só para esses dois: um script que a IA criar na hora segue a
  regra de cima.
- **No terminal, fora isso, só o que lê ou valida:** `git status`, build, testes, `count_progress.py --read`. Comando
  que gera ou altera arquivos (gerador de migration, formatador, instalador de pacote) e arquivo que a ferramenta de
  edição não produz entram na proposta com o comando escrito; o usuário roda ele mesmo ou dá o "ok" para a IA rodar.
  Branch, commit, push, PR, merge, tag e Release seguem [commits.md](commits.md): a IA só os faz quando o usuário
  responde que é ela quem faz.
- **Apagar ou mover arquivo** (renomear também é mover): avise qual arquivo e por quê, e espere o "ok" antes, mesmo
  que a proposta aprovada já o previsse. Com o "ok", mover/renomear (`git mv`, para preservar o histórico do git) ou
  apagar pode ser feito pelo usuário ou por comando no terminal aprovado por ele.
- **Imprevisto, pare e pergunte antes de seguir:** um erro inesperado, uma regra do `<ARCHITECTURE>`, do
  `<CONVENTIONS>` ou do `BUSINESS-RULES.md` que a implementação contrariaria, ou um arquivo que não está na tabela da proposta. Explique o que
  encontrou e o que propõe, e espere a resposta. Não contorne sozinho, nem com a intenção de explicar depois.

### Peça confirmação antes de

- mexer em schema, migrations, connection string ou dados do banco;
- adicionar pacote ou dependência;
- apagar ou mover arquivo, renomear tipo ou mudar a estrutura de pastas;
- alterar arquivo que não está na proposta aprovada;
- mudar uma regra do `<ARCHITECTURE>`, do `<CONVENTIONS>` ou do `<DOCS>BUSINESS-RULES.md` (inclusive uma
  permissão), ou uma decisão deliberada;
- ir além do trecho que a tarefa toca (migrar o legado vizinho, por exemplo);
- trocar, criar ou apagar branch, fazer commit, dar push, abrir ou mesclar PR, criar tag ou Release: pergunte quem faz,
  a cada vez ([commits.md](commits.md)).

