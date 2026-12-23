# Regras: começo e fim de sessão

**Para:** ler ao começar, retomar ou encerrar uma sessão. Vale direto deste skill: não é copiado para o projeto.

**Ao começar** (ou ao retomar depois de uma pausa):

1. Leia o `AGENTS.md`, o `INDEX.md` ("Dados do projeto", tabela "Planos" e a coluna `Existe?` em "Onde está cada
   assunto", em especial para `CUSTOM-RULES.md`), o `<DOCS>CUSTOM-RULES.md` (quando marcado como `Sim` em `Existe?` no
   `INDEX.md`: regras de trabalho próprias que prevalecem sobre o skill) e a **última entrada** do `<PLAN>-LOG.md` de
   cada plano ativo e do `<DOCS>LOG.md` (o fim de cada arquivo): onde parou e o "Ao retomar". Se o "Ao retomar" do
   `<DOCS>LOG.md` deixou algo por fazer, mencione-o.
2. **Compare a versão do skill com a do projeto:** a do skill está no topo do `SKILL.md` ("Versão do padrão"); a do
   projeto, no pré-requisito do `AGENTS.md`. Se a do skill for **mais nova**, avise o usuário, diga em uma ou duas
   linhas o que muda para o projeto (as linhas do [rationale.md](rationale.md) com data posterior à versão dele) e
   ofereça a atualização ("Atualizar um projeto já montado", em [setup.md](setup.md)). Quem decide quando é ele: se
   deixar para depois, anote isso num ponto em aberto do `<DOCS>PENDING.md`, com a versão recusada, e não ofereça de
   novo até o skill mudar de versão. Um projeto que ainda tem o `<DOCS>count_progress.py` (montado antes de 23/12/2026)
   não roda os scripts do skill: até a atualização, conte com o dele, que só lê, e leve os números para os PROGRESS.md
   pela ferramenta de edição.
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

**Ao encerrar** (quando o usuário encerra a sessão ou se despede: "por hoje é isso", "até amanhã", "vamos parar
por aqui"; na dúvida, pergunte se é o fim da sessão): registre a sessão no LOG de cada plano trabalhado e, se houve
trabalho fora dos planos, no `<DOCS>LOG.md`, pelo que diz "No fim da sessão" em [record.md](record.md).
