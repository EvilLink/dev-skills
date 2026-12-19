# Catálogo de regras

**Para:** escolher o que entra no documento do projeto. O **núcleo** entra sempre. As **regras por condição** entram só
quando a condição existe. Ao escrever, troque o termo genérico pelo concreto: não "rode o teste", mas o comando do
projeto; não "a camada de domínio", mas a pasta dela.

1. [Núcleo](#núcleo)
2. [Regras por condição](#regras-por-condição)
3. [Níveis de teste](#níveis-de-teste)
4. [Exceções ao teste primeiro](#exceções-ao-teste-primeiro)
5. [O que não escrever](#o-que-não-escrever)

## Núcleo

### O ciclo

1. **Listar:** antes de codar, liste os comportamentos que a mudança precisa ter (caso principal, limites, erros).
   Comece pelo mais simples que ainda ensine algo.
2. **Vermelho:** escreva **um** teste e rode-o. Ele tem de falhar **pelo motivo esperado**: a asserção do
   comportamento que falta. Erro de compilação, de import ou de preparação ainda não é o vermelho; crie só o esqueleto
   necessário para chegar à asserção.
3. **Verde:** escreva o mínimo de código de produção para o teste passar. Rode o teste e os que estão em volta.
4. **Refatorar:** com tudo verde, melhore nomes, duplicação e estrutura, no código e nos testes, sem mudar
   comportamento. Rode de novo.
5. **Repetir** com o próximo da lista. Caso novo que surgir no meio entra na lista, não no teste atual. No fim, rode a
   suíte que o projeto exige.

### Regras do ciclo

- Comportamento novo ou alterado não entra em produção sem um teste que tenha falhado antes, fora as exceções
  listadas.
- Teste que passa na primeira execução não provou nada: descubra se o comportamento já existia ou se o teste não
  verifica o que diz.
- Correção de bug começa por um teste que reproduz o bug.
- Refatoração e mudança de comportamento não se misturam no mesmo passo.

### Qualidade do teste

- **Verifica comportamento observável** (retorno, estado, efeito na fronteira), não método privado nem a sequência
  interna de chamadas. Refatorar sem mudar comportamento não deve quebrar teste.
- **Um comportamento por teste,** com nome que diz a situação e o resultado esperado.
- **Três partes visíveis:** preparação, ação e verificação.
- **Determinístico e independente:** passa sozinho, em qualquer ordem e repetidas vezes. Relógio, aleatoriedade, fuso e
  espera são controlados pelo teste, sem pausa fixa.
- **O valor esperado é explícito,** não recalculado com a mesma lógica do código testado.
- **Dublês só na fronteira** do que é lento, externo ou não determinístico. Não se simula a própria unidade testada.
- **Sem segredo nem dado pessoal real** em teste, fixture ou snapshot.

### Conduta de agentes de IA

Estas regras existem porque um agente consegue deixar a suíte verde sem cumprir o objetivo dela.

- **Mostre o vermelho e o verde:** informe o comando e o resultado dos dois. Não afirme que um teste falhou ou passou
  sem tê-lo executado; se não deu para executar, diga.
- **Não ajuste o teste para caber no código.** Enfraquecer asserção, apagar, ignorar ou marcar como instável um teste
  que falha exige o "ok" do usuário. Mudar um teste é correto quando o comportamento esperado mudou, e isso é dito.
- **Não escreva produção que só serve ao teste:** valor fixo para o caso testado, desvio para ambiente de teste ou
  exceção engolida.
- **Atualizar snapshot ou arquivo de referência** só depois de conferir a diferença, nunca em bloco para ficar verde.
- **Falha que já existia** é informada, não consertada em silêncio nem usada como desculpa para ignorar falha nova.
- **Um ciclo por vez:** não escreva todos os testes de uma vez e depois toda a implementação.

## Regras por condição

| Se o projeto tem | Acrescente |
|---|---|
| **Código legado sem testes** | Antes de alterar um trecho, escreva testes de caracterização: registram o que o código faz hoje, certo ou errado. Comportamento suspeito é levado ao usuário, não corrigido de passagem. Se o trecho não é testável, faça a menor abertura segura (extrair função, receber a dependência por parâmetro). Só o que a tarefa toca; sem cobertura retroativa |
| **Build quebrado, ou validação adiada por um plano** (ex.: migração) | Exceção temporária, até o build voltar. A parte que compila e roda sozinha segue o ciclo normal. Na que não compila, o teste é escrito junto com a mudança e marcado como "não executado", o que não conta como ciclo cumprido. Nada é consertado só para o teste rodar. Quando o build voltar (no plano, no Fechamento), cada teste marcado é executado e tem de falhar quando o comportamento é retirado; só então perde a marca |
| **Banco de dados** | Regra de negócio é testada sem banco. Consulta, mapeamento e restrição são testados contra o mesmo tipo de banco da produção, quando viável; substituto em memória pode se comportar diferente. Cada teste cria e limpa os próprios dados. Nunca banco compartilhado ou de produção |
| **API própria** | Testes do contrato: formato, códigos de resposta, validação de entrada, autenticação e autorização, inclusive o acesso negado |
| **Serviços de terceiros** | Dublê atrás de um adaptador do projeto; teste de integração ou de contrato só do adaptador. A suíte do dia a dia não usa a rede |
| **Interface gráfica** | Lógica de apresentação testada fora da tela. Teste de tela busca os elementos pelo que o usuário percebe (texto, papel), não por estrutura interna. Ponta a ponta, só nos fluxos críticos |
| **Concorrência, filas ou tarefas agendadas** | Lógica separada do agendamento. Espera por condição com limite de tempo, não por pausa fixa. Testar repetição e ordem trocada quando o sistema as permite |
| **Permissões ou dados sensíveis** | O caso negado tem teste tanto quanto o permitido |
| **Biblioteca pública** | Testes pela API pública. Mudança que quebra um deles é mudança de contrato e afeta a versão |
| **Dados, modelos ou cálculo numérico** | Transformações testadas com amostras pequenas e fixas; comparação com tolerância declarada; semente fixa. Qualidade de modelo é avaliação à parte, com limite combinado, e não substitui o teste da lógica |
| **Infraestrutura como código ou scripts** | Validação estática e simulação antes de aplicar; lógica extraída para funções testáveis. Nenhum teste altera ambiente real |
| **Muitas entradas equivalentes** | Testes parametrizados. Testes de propriedade só se o projeto já usa ou o usuário quiser a ferramenta |
| **CI** | Quais níveis rodam em cada etapa, o que bloqueia a integração e a regra para teste instável: prazo e responsável, não repetição até passar |
| **Meta de cobertura** | A meta existente, com o lembrete de que cobertura aponta o que falta testar e não prova qualidade |
| **Mais de um módulo ou stack** | Comandos e exemplos por módulo; onde se testa a integração entre eles |

Condição que não está na tabela: escreva a regra a partir do projeto, no mesmo formato, e confirme com o usuário.

## Níveis de teste

Use os nomes que o projeto já usa. Sem nomes, proponha os níveis pelo que a arquitetura tem, e não por uma proporção
fixa. Para cada nível, o documento diz **o que cobre, o que pode usar de verdade, onde fica e quando roda**.

Regra de escolha para o documento: **o nível mais barato que consegue falhar pelo motivo certo**. Uma regra de cálculo
falha num teste de função pura; um mapeamento de banco só falha de verdade contra o banco.

## Exceções ao teste primeiro

Proponha a lista e deixe no documento só o que o usuário aceitar. Exceção ao teste **primeiro** não é dispensa de
verificação: cada uma diz como a mudança é conferida.

| Exceção | Como é conferida |
|---|---|
| Exploração descartável (spike) | O código é descartado; a versão definitiva nasce pelo ciclo |
| Código gerado por ferramenta | Testa-se o uso dele, não o gerado |
| Configuração, textos e documentação | Build, validação da ferramenta ou revisão |
| Ajuste puramente visual | Conferência na tela, ou teste visual se o projeto já tiver |
| Refatoração sem mudança de comportamento | Os testes existentes passam antes e depois; se faltarem, caracterização primeiro |

## O que não escrever

- Teoria de TDD, história ou definição de livro: o documento é para quem vai trabalhar agora.
- Regra que repete o padrão da ferramenta ou que o linter já cobra.
- Percentual de cobertura, limite de tempo ou proporção entre níveis que ninguém decidiu.
- Comparação de frameworks. A escolha feita cabe em uma linha, com a data e o motivo.
- Regra que obrigue a reescrever os testes existentes.
