# Regras: começo e fim de sessão

**Para:** ler ao começar, retomar ou encerrar uma sessão. Vale direto deste skill: não é copiado para o projeto.

**Ao começar** (ou ao retomar depois de uma pausa):

1. Leia o `AGENTS.md`, o `INDEX.md` ("Dados do projeto", tabela "Planos" e a coluna `Existe?` em "Onde está cada
   assunto", em especial para `CUSTOM-RULES.md`), o `<DOCS>CUSTOM-RULES.md` (quando marcado como `Sim` em `Existe?` no
   `INDEX.md`: regras de trabalho próprias que prevalecem sobre o skill) e a **última entrada** do `<PLAN>-LOG.md` de
   cada plano ativo e do `<DOCS>LOG.md` (o fim de cada arquivo): onde parou e o "Ao retomar". Se o "Ao retomar" do
   `<DOCS>LOG.md` deixou algo por fazer, mencione-o.
2. **Compare a versão do skill com a do projeto:** a do skill está no topo do `SKILL.md` ("Versão do padrão"); a do
   projeto, no pré-requisito do `AGENTS.md`. Se forem iguais, siga em frente. Se não, veja, pela data e pela revisão, qual
   dos dois está desatualizado:
   - **O projeto** (o skill é mais novo): avise o usuário, diga em uma ou duas linhas o que muda para o projeto (as linhas
     do [rationale.md](rationale.md) com data posterior à versão dele) e ofereça a atualização, que é você quem faz, com o
     "ok" dele ("Atualizar um projeto já montado", em [setup.md](setup.md)). Quem decide quando é ele: se deixar para
     depois, anote isso num ponto em aberto do `<DOCS>PENDING.md`, com a versão recusada, e não ofereça de novo até o skill
     mudar de versão. Se a forma do avanço mudou, diga também que os scripts só leem o formato atual: até a atualização, o
     avanço do projeto não é contado.
   - **O skill** (é mais antigo que o exigido): pare, sem trabalhar no projeto, e dê ao usuário o comando da ferramenta em
     que você está rodando, só o dela. Ele o roda no terminal e abre uma sessão nova, que carrega o skill atualizado.

     | Ferramenta | Comando para atualizar o skill |
     |---|---|
     | Claude Code | `claude plugin marketplace update evillink` e, depois, `claude plugin update regras-de-projeto@evillink` |
     | Codex CLI | `codex plugin marketplace upgrade evillink` |
     | Antigravity CLI | `agy plugin install https://github.com/EvilLink/dev-skills/tree/main/plugins/regras-de-projeto` |
     | Outra, ou skill copiado à mão para a pasta de skills | Não há comando: baixar de novo o <https://github.com/EvilLink/dev-skills> e trocar a pasta do skill pela `plugins/regras-de-projeto/skills/regras-de-projeto` de lá |
3. **Qual plano seguir:**
   - **Com mais de um plano ativo:** pergunte em qual plano a sessão vai trabalhar, sugerindo o da entrada mais recente.
   - **Com um só plano ativo:** siga nele.
   - **Sem plano ativo** (projeto ainda sem plano ou com todos os planos encerrados): consulte o `<DOCS>LOG.md`, o
     `<DOCS>PENDING.md` e o `<DOCS>ROADMAP.md`, rode o `git status` (passo 4) e pergunte ao usuário o que quer fazer
     (trabalho fora dos planos ou abrir um plano novo em [plans.md](plans.md)).
4. Rode o `git status` e veja a branch atual. O usuário pode ter ficado de fazer o commit, então mudanças da sessão
   anterior podem estar sem commit: diga de quem é cada uma. Se um arquivo do usuário estiver alterado (ex.: a
   planilha do plano), mencione-o e pergunte se ele entra no commit.
5. **Com plano ativo,** retome primeiro o lote que ficou no meio: com itens `Em análise`, reapresente a proposta do
   lote; com itens `Aprovado`, diga o que falta para terminá-lo. Sem nenhum, proponha o próximo lote da divisão
   aprovada, com os itens `Pendente` da fase atual, na ordem do arquivo e respeitando a ordem que o plano definir
   (ex.: "primeiro toda a lógica, depois a GUI"), no formato da proposta ([item-flow.md](item-flow.md)). Se os
   pendentes da fase ainda não têm divisão aprovada, proponha-a antes (passo 0 do [item-flow.md](item-flow.md)). Quando
   não houver mais `Pendente` no plano, os próximos são os `Adiado`.

**Ao encerrar** (quando o usuário encerra a sessão, aceita a sua sugestão de encerrar no fim de um lote ou se despede:
"por hoje é isso", "até amanhã", "vamos parar por aqui"; na dúvida, pergunte se é o fim da sessão), nesta ordem:

1. **Registre a sessão** no LOG de cada plano trabalhado, no `<DOCS>LOG.md`, se houve trabalho fora dos planos, e no
   `<DOCS>PROGRESS.md`, pelo que diz "No fim da sessão" em [record.md](record.md). Vem antes da pergunta do passo 2 para
   nada se perder se o usuário sair sem responder.
2. **Pergunte se o usuário quer atualizar as planilhas que existem** (a de cada plano trabalhado e a do projeto), numa
   pergunta só, dizendo quais são, se a sessão mudou o avanço e ele ainda não pediu nem recusou isso depois do último
   lote. Mande a pergunta e espere a resposta: a sugestão de commit vem depois dela. Com o "sim", atualize-as
   ([spreadsheet.md](spreadsheet.md), "Atualizar") e acerte a entrada do LOG que você acabou de gravar. Sem planilha, não
   pergunte nem ofereça criar: siga para o passo 3 na mesma mensagem.
3. **Sugira o commit** do que ficou pendente, inclusive destes registros e das planilhas atualizadas, e pergunte quem faz
   ([commits.md](commits.md)).
