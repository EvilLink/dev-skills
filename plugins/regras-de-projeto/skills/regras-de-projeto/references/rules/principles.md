# Regras: princípios

**Para:** ler antes de qualquer trabalho num projeto. Vale direto deste skill: não é copiado para o projeto. As
variáveis do projeto (`<DOCS>`, `<ARCHITECTURE>`...) estão nos "Dados do projeto" do `INDEX.md`; as de cada plano,
nos "Dados do plano" do `<PLAN>.md`.

1. **Nada é implementado sem o "ok" do usuário.** A IA lê, propõe e espera. ([item-flow.md](item-flow.md)).
   O que custa caro desfazer (banco, dependências, estrutura de pastas) sempre passa por ele. Na correção pequena e
   reversível fora dos planos, que pode ir direto, o "ok" é ele aceitar o diff na IDE.
2. **Um lote por vez, com ID estável por item.** O lote junta os itens que fecham juntos uma entrega que o usuário
   consegue testar, com uma proposta, uma validação, um registro e um commit ([item-flow.md](item-flow.md)). Cada
   item mantém ID e status próprios: IDs não são reaproveitados, e a linha de um item nunca é apagada.
3. **O registro só é acrescentado.** Plano, histórico e log não perdem texto: o que deixou de valer é riscado
   (`~~texto~~`) ou anotado ("Revisto em dd/mm/aaaa"). Ao renomear ou dividir um arquivo, as entradas antigas
   continuam com os nomes da época: atualize só os links e ponha uma nota no topo do arquivo dizendo o que mudou de
   nome. Assim dá para retomar de onde parou em qualquer sessão, e o histórico é a base do changelog.
4. **Cada informação fica num lugar só:** o status no plano, as decisões no histórico, onde parou no log, os números
   no arquivo de avanço, a versão no arquivo do projeto, as pendências no `<PLAN>-PENDING.md` (as que não são de um
   plano, no `<DOCS>PENDING.md`; [record.md](record.md)) e as regras no
   documento do assunto (trabalho neste skill — com as regras próprias do projeto, se houver, no
   `<DOCS>CUSTOM-RULES.md` —, arquitetura no `<ARCHITECTURE>`, convenções no `<CONVENTIONS>`, regras de negócio que
   valem sempre no `BUSINESS-RULES.md`). Os outros arquivos apontam para lá, e o `<DOCS>INDEX.md` diz onde está cada
   assunto.
5. **A conta é do script.** O avanço sai do status dos itens; se o arquivo de avanço e o script divergirem, vale o
   script.
6. **Toda decisão é registrada com data e origem** ("decisão do usuário em 12/12/2026"), com as alternativas
   descartadas e, se ela mudou, o que valia antes. **Decisão registrada não é rediscutida** sem o usuário pedir.
7. **Quem faz o commit é escolha do usuário.** A IA sugere a mensagem e pergunta quem faz: ela ou ele. Os
   comandos e o caminho (branch, push e PR), só se ele pedir. Nunca troca, cria ou apaga branch, faz commit, dá push, abre ou mescla PR, nem cria
   tag ou Release sem consultá-lo antes. ([commits.md](commits.md)).
8. **O documento é a fonte da verdade, não o código.** Código antigo pode ser legado; o exemplo a seguir está no
   `<ARCHITECTURE>` e no `<CONVENTIONS>`, e a regra de negócio no `BUSINESS-RULES.md`; assim ninguém (pessoa ou IA)
   copia o erro. Regra nova **do projeto** (arquitetura, convenção, negócio) vai na hora para o documento do assunto,
   e o assunto, para o `<DOCS>INDEX.md`. Regra nova **de trabalho**, que diverge deste skill ou que ele não prevê, vai
   para o `<DOCS>CUSTOM-RULES.md` (opcional, listado no `<DOCS>INDEX.md`) e vale só naquele projeto. O `AGENTS.md` só
   tem o pré-requisito, o ponteiro para o índice e as regras que precisam valer antes de abrir os outros arquivos.
9. **Vale a solução mais simples que funciona.** Cada peça nova (tabela, pasta, abstração, trava, cache) se justifica
   por um uso concreto do sistema real.
10. **O escopo é o do lote.** Não se altera além do trecho que os itens do lote tocam; os desvios vistos e não
    corrigidos são listados no fim, e não consertados.
11. **Datas são absolutas**, em `dd/mm/aaaa` (nunca "ontem" ou "semana passada"; exceção: `AAAA-MM-DD` nos títulos de
    versão do `CHANGELOG.md`, pelo Keep a Changelog).
