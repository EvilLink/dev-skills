# Investigar o projeto

**Para:** levantar, antes de propor, o que as regras de TDD vão precisar dizer sobre este projeto. Só leitura, mais a
execução dos testes que já existem.

Anote a origem de cada conclusão (`arquivo:linha` ou "decisão do usuário"): ela vai para a proposta. Os nomes de
arquivo citados aqui são exemplos para reconhecer o tipo de evidência, não uma lista fechada de stacks suportadas.

## O que descobrir

| Assunto | Onde procurar | Para decidir |
|---|---|---|
| Linguagens, módulos e versões | Manifestos e arquivos de projeto, lockfiles, pastas de primeiro nível | Uma ou mais seções de comandos |
| Ferramentas de teste, asserção e dublês | Dependências de desenvolvimento, configuração do executor de testes, imports nos testes | O que o documento cita; nada fora disso |
| Comandos | Scripts do manifesto, `Makefile` ou equivalente, README, CI | Rodar um teste, um grupo e a suíte toda |
| Onde ficam os testes e como se chamam | Os próprios arquivos de teste | Estrutura e nomes |
| Estilo dos testes | De 3 a 5 testes recentes de áreas diferentes; `git log` para saber quais são recentes | Exemplos e padrão de escrita |
| Arquitetura | `ARCHITECTURE.md` ou equivalente, pastas, direção das dependências | Os níveis de teste e o que cada um cobre |
| Dependências externas | Banco, rede, filas, arquivos, relógio, aleatoriedade, hardware, serviços de terceiros | O que vira dublê e o que é testado de verdade |
| CI | Pastas e arquivos de pipeline | O que já é exigido para integrar e onde cada nível roda |
| Cobertura | Configuração da ferramenta de cobertura e do CI | Se existe meta; não crie uma por conta própria |
| Regras já escritas | `AGENTS.md`, `CLAUDE.md`, regras de outras ferramentas de IA, `CONTRIBUTING.md`, `docs/` | O que citar em vez de repetir, e possíveis conflitos |
| Idioma | Documentos, nomes de teste e comentários existentes | O idioma do documento e dos nomes de teste |

## Conferir o ponto de partida

1. **Antes de executar, veja o que os testes tocam.** Se a configuração apontar para banco, serviço ou conta que não
   seja claramente local e descartável, não rode: pergunte ao usuário. O mesmo vale quando for preciso instalar
   dependência ou subir serviço.
2. Rode a suíte completa e anote total, falhas, ignorados e tempo.
3. Descubra e rode o comando de **um teste só**: é o mais usado no ciclo e costuma faltar na documentação.
4. Se algo falhar, separe teste quebrado de ambiente incompleto. Não conserte: registre e leve para a proposta.

Sem como executar (ferramenta ausente, sem acesso), siga com o que o repositório mostra e marque os comandos como não
verificados.

## Quando as evidências se contradizem

- **Documento e prática divergem:** mostre os dois lados e pergunte qual vale.
- **Mais de um padrão em uso:** mostre a contagem aproximada de cada um e recomende o dos testes mais recentes, se for
  também o mais comum. Senão, pergunte.
- **Configuração sem uso** (framework instalado e nenhum teste): não presuma que está adotado; pergunte.

## O que perguntar

Pergunte só o que o repositório não responde e que muda o texto das regras. Em geral:

1. **Rigor:** o teste vem antes em todo comportamento novo ou alterado, com as exceções da lista (recomendado), ou só
   em parte do sistema (por exemplo, nas regras de negócio)?
2. **Ferramenta de teste,** quando não há nenhuma. Recomende uma, pelo uso corrente no ecossistema, e cite no máximo
   uma alternativa.
3. **Dependências externas:** os testes de integração podem usar um recurso real e descartável, ou só dublês?
4. **Código legado:** teste de caracterização antes de alterar (recomendado), ou só para áreas críticas?
5. **Onde fica o documento,** se o projeto não tem pasta de documentação nem um lugar óbvio.

Se o usuário disser para seguir sem responder, use as recomendações e liste-as como suposições no resumo final.
