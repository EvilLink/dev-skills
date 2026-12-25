# Decisões deste skill e racional

**Para:** consultar antes de propor mudar ou simplificar o skill. Ao mudar uma decisão, risque a linha antiga e
acrescente a nova, com data.

| Decisão | Motivo |
|---|---|
| As regras são gravadas no repositório do usuário (pedido do usuário em 19/12/2026) | Ao contrário das regras de trabalho de `regras-de-projeto`, que valem direto do skill, aqui o conteúdo é próprio de cada projeto: comandos, pastas, níveis e exemplos. Também vale para quem não tem o skill |
| Agnóstico de linguagem, montado pelo que o projeto tem (pedido do usuário em 19/12/2026) | O skill fixa o método e o modo de descobrir o resto. Descartada uma pasta de modelos por linguagem: envelhece a cada versão de framework e deixa de fora as stacks não previstas |
| Plugin separado, e não um módulo de `regras-de-projeto` | Segue o catálogo: uma responsabilidade por plugin, instalável sozinho. A integração é opcional |
| Documento `TESTING.md`, e não `TDD.md` | Reúne comandos, níveis e dublês além do ciclo, e é o nome que se procura num repositório. Se o projeto já tem outro, vale o dele |
| Criar as regras não instala framework, não muda o CI nem escreve testes | São mudanças de dependência e de escopo, que o usuário decide à parte |
| TDD só para código novo ou alterado em projeto legado | Exigir cobertura retroativa trava a adoção e gera teste escrito só para preencher número |
| Com o build quebrado, teste escrito junto com a mudança e marcado como "não executado" até o build voltar (decisão do usuário em 19/12/2026) | Concilia o TDD com planos de `regras-de-projeto` que validam por revisão até o Fechamento. Escrito junto, o teste registra o comportamento esperado enquanto ele está claro. Descartados: deixar o agente só avisar do conflito (cada um improvisaria uma saída), escrever os testes só no Fechamento e citar o `TESTING.md` em `regras-de-projeto` (ligaria plugins independentes) |
| O ponteiro no `AGENTS.md` manda ler o `TESTING.md` no dia a dia e carregar o skill só para criar ou mudar as regras de teste (decisão do usuário em 25/12/2026) | O `TESTING.md` funciona sem o skill; quem muda as regras precisa do catálogo e do modo de investigar o projeto, que só o skill tem |
| Seção própria para agentes de IA | Um agente pode deixar a suíte verde alterando o teste; as regras pedem a evidência do vermelho e do verde |
| Sem percentual de cobertura nem proporção entre níveis por padrão | Dependem do projeto; um número sem decisão vira regra inventada |
