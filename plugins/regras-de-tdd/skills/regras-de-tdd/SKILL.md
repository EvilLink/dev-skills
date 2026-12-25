---
name: "regras-de-tdd"
description: Cria e mantém, dentro do repositório do usuário, as regras de TDD daquele projeto (documento TESTING.md e ponteiro no AGENTS.md/CLAUDE.md), agnósticas de linguagem e montadas a partir do que o projeto já usa (stack, comandos, estrutura, arquitetura, testes existentes e código legado). Use ao adotar TDD num projeto, ao criar, revisar ou atualizar as regras de teste dele, ou quando o usuário pedir regras, padrão ou convenção de testes para o repositório.
---

# Regras de TDD para o projeto do usuário

Este skill **gera as regras de TDD de um projeto, dentro do repositório dele**. O resultado é um documento curto e
específico (por padrão, `TESTING.md`), com os comandos, os caminhos, os nomes e os exemplos daquele projeto, que
qualquer pessoa ou agente de IA segue **mesmo sem este skill instalado**.

O skill não fixa linguagem, framework nem arquitetura. Ele fixa o método (o ciclo do TDD) e o modo de descobrir o
resto: o que é da stack sai do repositório ou de uma decisão do usuário.

**Versão do padrão: 25/12/2026, revisão 1.** Ao mudar este skill, atualize a versão aqui (numa data nova, a revisão
volta a 1; no mesmo dia, a revisão sobe), sincronize a versão SemVer no `.claude-plugin/plugin.json` deste plugin e os
badges do `README.md`, e registre as decisões tomadas em [references/rationale.md](references/rationale.md).

## Princípios

1. **O projeto manda.** Framework, pastas e nomes já em uso são mantidos. Trocar um deles é proposta à parte, nunca
   efeito colateral da criação das regras.
2. **Nada inventado.** Cada regra específica tem uma origem: um arquivo do repositório ou uma decisão do usuário. O
   que não se sabe é perguntado; o que fica sem resposta vira `<!-- TODO: ... -->`.
3. **Só o que se aplica.** Regra que o projeto não usa não entra no documento. Projeto sem banco não ganha regra de
   banco.
4. **Comando escrito é comando executado.** O documento só afirma que um comando funciona se ele rodou nesta máquina.
   O que não pôde rodar é marcado como não verificado.
5. **Cada informação num lugar só.** Se os comandos ou os nomes já estão em outro documento, o `TESTING.md` aponta
   para lá.
6. **Nada é gravado sem o "ok" do usuário.** Primeiro a proposta, depois os arquivos.

## Passo a passo: criar as regras

1. **Investigue o projeto** por [references/discovery.md](references/discovery.md): stack, comandos, testes que já
   existem, arquitetura, dependências externas, CI e documentos de regras. Rode a suíte atual, se houver, para saber
   de onde se parte.
2. **Classifique a situação** pela tabela abaixo. Ela diz por onde as regras começam.
3. **Escolha as regras** em [references/rules.md](references/rules.md): o núcleo entra sempre; as demais, só quando a
   condição delas existe no projeto.
4. **Proponha ao usuário**, numa mensagem só:
   - o que foi encontrado, com o arquivo de origem de cada conclusão;
   - as regras específicas que pretende escrever (níveis de teste, pastas, nomes, dublês, exceções);
   - os arquivos que vai criar ou alterar;
   - só as perguntas que o repositório não responde, numeradas, cada uma com a recomendação e o motivo.
5. **Com o "ok", grave** pelo modelo de [references/template.md](references/template.md): o documento de regras e o
   ponteiro no arquivo de instruções dos agentes.
6. **Confira** pela lista do fim desta página e informe os arquivos alterados, o que foi executado, o que não pôde
   ser verificado e os `TODO` que restaram. O commit é do usuário.

Criar as regras **não inclui** instalar framework, criar projeto de testes, mudar o CI nem escrever testes para o
código existente. Se faltar algo disso, diga o que falta e proponha como trabalho separado.

| Situação do projeto | Por onde as regras começam |
|---|---|
| **Novo, sem código** | Pela stack escolhida. Proponha a ferramenta de teste usual do ecossistema e peça a decisão. O primeiro ciclo é o menor comportamento útil do sistema |
| **Com código, sem testes** | Pela ferramenta (decisão do usuário) e pelas regras de código legado: TDD vale para o código novo ou alterado, sem exigir cobertura retroativa |
| **Com testes saudáveis** | Pelo que já existe: documente o padrão em uso, com testes reais como exemplo, e acrescente o ciclo |
| **Com testes quebrados, lentos ou inconsistentes** | Pelo estado real: registre as falhas conhecidas, combine com o usuário qual padrão vale daqui para a frente e não apresente o antigo como exemplo |
| **Com mais de uma stack ou módulo (monorepo)** | Pelo método comum num documento só, com uma seção de comandos e exemplos por módulo. Documentos separados, só se os módulos já tiverem documentação própria |

## Atualizar ou revisar regras existentes

Se o projeto já tem um documento de testes, **não crie outro**. Compare-o com o repositório atual (os comandos ainda
rodam? os caminhos e os exemplos citados existem?) e com [references/rules.md](references/rules.md), e mostre a tabela
`Assunto | Hoje | Proposta | Motivo`. Preserve as decisões registradas e o que o projeto faz diferente de propósito.
Mude só o que o usuário aprovar.

## Uso com outras skills (opcional)

Este skill funciona sozinho. Quando o projeto também usa as outras do mesmo marketplace:

- **`regras-de-projeto`:** o processo de trabalho (proposta, registro, commit) é o dela. O `TESTING.md` fica na pasta
  `<DOCS>` e ganha uma linha em "Onde está cada assunto" e outra em "Comuns" do `INDEX.md`. Os comandos de build e
  testes continuam no `<CONVENTIONS>`, seção 5, e o `TESTING.md` aponta para lá. A linha "Validação" de cada plano
  segue valendo. Se ela adia build ou testes, proponha a regra "Build quebrado, ou validação adiada por um plano", de
  [references/rules.md](references/rules.md#regras-por-condição); aceita, a decisão é registrada nessa linha do plano,
  e o `TESTING.md` aponta para ela.
- **`arquitetura-ddd-n-layered`** (ou outra arquitetura documentada): os níveis de teste seguem as camadas do
  `ARCHITECTURE.md`. Policies e outras funções puras são testadas sem dublês; os casos de uso, com dublês dos
  contratos de repositório e das portas; a infraestrutura, com teste de integração.

## Conferência final

- [ ] Todo comando do documento foi executado ou está marcado como não verificado
- [ ] Todo caminho e todo teste citado como exemplo existe no repositório
- [ ] Nenhuma ferramenta, pasta ou convenção aparece sem origem no projeto ou decisão do usuário
- [ ] Nenhuma variável do modelo (`<...>`) sobrou; o que falta está como `<!-- TODO: ... -->`
- [ ] O documento se entende sem este skill e não repete o que outro documento do projeto já diz
- [ ] O arquivo de instruções dos agentes aponta para o documento, e o conteúdo que ele já tinha foi preservado

## Onde está cada assunto

| Assunto | Arquivo | Leia quando |
|---|---|---|
| O que descobrir no projeto, onde procurar e o que perguntar | [references/discovery.md](references/discovery.md) | Antes de propor qualquer regra |
| Catálogo de regras: núcleo e regras por condição | [references/rules.md](references/rules.md) | Ao escolher o que entra no documento, ou ao revisar um existente |
| Modelo do `TESTING.md` e do ponteiro para os agentes | [references/template.md](references/template.md) | Ao gravar os arquivos |
| Motivo das decisões deste skill | [references/rationale.md](references/rationale.md) | Antes de mudar ou simplificar o próprio skill |
