# Regras: fluxo por item

**Para:** ler antes de propor, implementar ou alterar qualquer arquivo. Vale direto deste skill: não é copiado para o
projeto.

1. **Ler** o código do item e a seção do `<ARCHITECTURE>` ou do `<CONVENTIONS>` que ele cita, e as regras do
   `<DOCS>BUSINESS-RULES.md` que ele toca.
2. **Propor** ao usuário, no formato da proposta (abaixo). Se a conversa pausar esperando resposta para outra sessão,
   marque o status como `Em análise` no `<PLAN>.md`.
3. **Implementar só com o "ok".** Se o item for feito em partes ou pausar no meio, marque `Aprovado` no `<PLAN>.md`; se
   for concluído na mesma interação, o status vai direto para `Feito` no registro final (passo 5), evitando diffs
   intermediários desnecessários. Faça a menor alteração coerente com o item; o trecho que você escrever segue o padrão,
   e o resto do arquivo legado fica como está. Altere os arquivos como manda a seção "Como alterar arquivos" (abaixo).
4. **Validar:** <VALIDATION>. Diga como validou e o que não foi possível validar (ex.: "não compilado").
5. **Registrar**, logo depois de cada implementação (não só no fim da sessão), pelo checklist "Depois de cada
   implementação" de [record.md](record.md).
6. **Informar** os arquivos alterados, o que foi feito, como foi validado (e o que não foi compilado ou testado), os
   desvios do padrão que você viu e não corrigiu e os riscos que restam.
7. **Sugerir a mensagem do commit e perguntar quem faz** (a IA ou o usuário), como em [commits.md](commits.md). Os
   comandos e o caminho de branch, push e PR, só se o usuário pedir.

Trabalho fora dos planos segue o mesmo caminho, sem status, e é registrado no registro geral ([record.md](record.md)).
Fora do plano, uma correção pequena e reversível pode ir direto — sempre pelas ferramentas de edição, para o usuário
decidir no diff da IDE (uma alteração por vez ou várias); mudança ampla, de persistência ou de design pede proposta e
confirmação antes.

### Formato da proposta

Sempre nesta ordem e com estes títulos (item pequeno pode ter seções curtas):

- **Abertura** (1–2 linhas): o `git status` (mudanças sem commit, dizendo de quem são) e de onde o item parte.
- **Situação**: o que já existe e está pronto × o que falta, em tópicos curtos.
- **Proposta**: tabela `Arquivo | O que muda`. Em código, só o contrato público (interface, assinatura de função,
  endpoint), não a implementação inteira. Regras numeradas na ordem em que o código as executa, cada uma citando a
  origem (`R22`, `F3-30`, `4.5`). Nome novo justificado em uma linha, pela analogia com o código existente.
- **Riscos**: banco e dependências, estrutura de pastas, código legado afetado, validação (o que não dá para testar).
- **Perguntas**: numeradas, cada uma com a recomendação e o motivo prático, de preferência com um exemplo do próprio
  código. Escolha com prós e contras vai numa tabela `Opção | Prós | Contras`, com a recomendada em negrito e
  marcada "(recomendada)".
- **Fechamento**: uma linha pedindo o "ok" com as respostas às perguntas numeradas.

Se o debate mudar a proposta, vale a regra "Proposta que mudou no debate", de [conduct.md](conduct.md).

### Como alterar arquivos

- **Só pelas ferramentas de edição da IA** (as de editar e de criar arquivo), para que cada mudança apareça como
  diff na IDE, trecho a trecho, e o usuário a aceite ou recuse antes de valer. Nunca por script ou comando no terminal (`sed`, `echo >`, `cp`, um script que grava
  arquivo): a mudança escaparia da revisão dele. Copiar um arquivo, como o `count_progress.py` na montagem, é criar o
  arquivo novo pela ferramenta, com o conteúdo inteiro.
- **No terminal, só o que lê ou valida:** `git status`, build, testes, `<PY> <DOCS>count_progress.py --plan <PLAN>`
  e `--all`. Comando que
  gera ou altera arquivos (gerador de migration, formatador, instalador de pacote) e arquivo que a ferramenta de
  edição não produz (a planilha `.xlsx`, por exemplo) entram na proposta com o comando escrito; o usuário roda ele
  mesmo ou dá o "ok" para a IA rodar. Branch, commit, push, PR, merge, tag e Release seguem
  [commits.md](commits.md): a IA só os faz quando o usuário responde que é ela quem faz.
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

