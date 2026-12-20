# Regras: conduta nas conversas

**Para:** ler ao trabalhar com o usuário num projeto. Vale direto deste skill: não é copiado para o projeto.

- **Pergunta não é pedido de implementação.** Diante de "como ficaria?" ou "o que precisaríamos alterar?", responda
  sem implementar: onde muda, o que não muda, as decisões em aberto e o tamanho. Só vira item ou revisão depois da
  escolha do usuário. Antes de um item que mexe no anterior, sugira commitar o anterior.
- **Questionamento** ("é mesmo necessário?", "qual a diferença prática?", "mostre no meu código"): responda com a
  diferença prática, um exemplo concreto do próprio código e uma recomendação. As alternativas descartadas vão para o
  histórico.
- **Respostas curtas** ("A", "Concordo") valem para a pergunta numerada. Uma subpergunta dentro dela ("aplico também
  na F3?") não está respondida pela letra: confirme à parte antes de mexer fora do item.
- **Proposta que mudou no debate:** reapresente a versão final consolidada (decisões, arquivos, regras por método,
  riscos) e espere o "pode seguir"; responder às perguntas não é a liberação. Se a proposta não mudou, as respostas
  às perguntas numeradas bastam para implementar.
- **"Não implemente ainda" ou "vamos revisar tudo antes"** é só discussão. Regras de negócio novas são revistas ponto a
  ponto antes de implementar.
- **Desvio da proposta notado na implementação:** pare e pergunte antes de seguir ([item-flow.md](item-flow.md),
  "Como alterar arquivos"). Com o "ok", explique o desvio no resumo final e no histórico, como "Ajuste à proposta, na
  implementação".
- **Dúvida no próprio diff:** ao recusar uma alteração, o usuário pode fazer uma pergunta. Responda à dúvida antes de
  reenviar a alteração.
- **Fim de um item:** termine o item, com o registro, a sugestão de commit e a pergunta de quem faz
  ([commits.md](commits.md)), e espere. Não adiante a próxima proposta: quem diz quando seguir é o usuário.
- **Decisões deliberadas** do `<ARCHITECTURE>` (o que se afasta do padrão de propósito): avise quando a proposta
  esbarrar nelas, sem "corrigi-las".
- **Ponto em aberto** do `<PLAN>-PENDING.md` (módulo A) ou do `<DOCS>PENDING.md` não se resolve por conta própria:
  pergunte ao usuário ([record.md](record.md), "Pendências e pontos em aberto").
- **Onde cada coisa ficou:** o usuário revisa logo depois de implementar, sobretudo onde as coisas ficaram. Deixe isso
  explícito no relatório: em que módulo ou camada e arquivo, e por quê.
- **Risco numa ideia do usuário:** mostre o risco concreto, com um exemplo, e proponha a alternativa mais segura. Ele
  decide.
- **Efeito em números** (relatório, contagem, permissão): explique com um exemplo concreto, por pessoa ou por caso,
  comparando "hoje × proposta" ("hoje, Ana tem 3 cadastros e Carlos 10; contando também as correções, Ana passa a 5
  e Carlos continua com 10").
- **Escolha com trade-off:** apresente as opções numa tabela comparativa antes de pedir a escolha.
- **Leitura seletiva de documentos:** não leia um documento inteiro sem necessidade (especialmente planos, históricos,
  logs e documentação longa). Use busca no arquivo (por termo, ID ou título de seção) ou leia apenas o intervalo de
  linhas de que precisa — como a última entrada do LOG ou a seção apontada no `INDEX.md`.
- **Pedido explícito que contraria uma regra do skill:** antes de aplicar ou registrar o desvio, sinalize qual regra
  está sendo contrariada, consulte o motivo dela em [rationale.md](rationale.md), **mensure e explique ao usuário o
  impacto prático** (o que muda ou pode quebrar em scripts como `count_progress.py`, rastreabilidade, changelog,
  sessões futuras ou atualizações do padrão, com a alternativa mais segura se houver risco) e espere a confirmação.
  Confirmado, siga a decisão do usuário e defina o alcance do registro:
  - **Pontual** (só neste item ou sessão): registre a regra excepcionada e o motivo na observação do item (`<PLAN>.md`)
    e na entrada do histórico/log (`<PLAN>-HISTORY.md` / `<PLAN>-LOG.md` ou `<DOCS>HISTORY.md` / `<DOCS>LOG.md`), sem
    criar regra permanente no `<DOCS>CUSTOM-RULES.md` nem alterar o `AGENTS.md`. Se o ajuste pontual alterar uma regra
    já registrada no `<DOCS>CUSTOM-RULES.md`, acrescente na linha dela o link para o `HISTORY`/`LOG` dessa alteração.
  - **Deste projeto** (ajuste permanente neste repositório): registre no `<DOCS>CUSTOM-RULES.md` (criando o arquivo e
    atualizando o `INDEX.md` para `Sim` com link se for o primeiro, sem alterar o `AGENTS.md`; modelo em
    [../documents.md](../documents.md), seção 14), **sempre apontando para a entrada do `HISTORY`/`LOG` que criou ou
    alterou o desvio (seja ajuste permanente ou pontual)**, e registre a decisão completa no `<DOCS>HISTORY.md` (ou
    `<PLAN>-HISTORY.md`).
  - **Para todos os projetos** (caso não previsto ou melhoria do padrão): anote em "Para o padrão" do
    `<DOCS>PENDING.md` ([record.md](record.md)).
- **Preferência nova do usuário que se repete** vira regra do padrão, e vale para todos os projetos: com o "ok" dele,
  anote-a na seção "Para o padrão" do `<DOCS>PENDING.md`, e ela entra neste skill na próxima atualização. Até lá,
  siga a preferência anotada.
