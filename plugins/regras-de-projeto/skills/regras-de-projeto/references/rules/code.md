# Regras: código

**Para:** ler antes de escrever ou revisar código. Vale direto deste skill: não é copiado para o projeto. O
`<CONVENTIONS>` do projeto tem só as convenções da linguagem e da stack, combinadas com o usuário; o `AGENTS.md`
leva, em "Regras essenciais", só as regras que mais se quebram, em uma linha cada.

- **Onde mora a regra:** no documento do assunto: arquitetura no `<ARCHITECTURE>`, convenções da stack no
  `<CONVENTIONS>`, regra de negócio (inclusive quem pode fazer o quê) no `BUSINESS-RULES.md`, e as regras de código
  do padrão neste arquivo. Regra nova do projeto vai para o documento, e o assunto, para o `<DOCS>INDEX.md`; o
  `AGENTS.md` só leva as regras essenciais.
- **Código legado não é exemplo:** siga os exemplos dos documentos, não o código existente.
- **Contratos e comportamento:** preserve os contratos públicos e o comportamento existente, salvo pedido explícito.
  Não reformate arquivos que a tarefa não toca.
- **Segredos:** nunca exponha senha, hash ou connection string (log, mensagem, DTO, exceção). Segredo local fica em
  `data/` (ou `.env`, conforme a stack), fora do git. O modelo (`*.example.json`, `.env.example`) só é versionado
  quando alguém edita o arquivo à mão; se quem grava é o próprio programa, nada vai para o git. Trate autenticação,
  autorização, validação de entrada e credenciais como pontos sensíveis.
- **Erros:** específicos do contexto, com mensagem que o usuário entenda; não esconda erro com captura genérica.
- **Escopo das peças:** prefira módulos e unidades com responsabilidade clara e escopo separado a classes ou arquivos
  que fazem de tudo.
- **Testes automatizados** (quando o projeto tem suíte de testes): crie ou atualize testes no mesmo item que muda o
  comportamento — priorizando lógica pura e fluxos críticos (com dublês para dependências externas). Declare na
  proposta e no resumo o que foi e o que não pôde ser testado.
