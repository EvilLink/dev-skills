# Modelos dos arquivos gerados

**Para:** gravar as regras no projeto, depois do "ok" do usuário. `<...>` é o que se preenche; nenhum pode sobrar no
arquivo final. O que não se sabe vira `<!-- TODO: ... -->`.

## Onde gravar

1. **Já existe documento de testes** (ou uma seção em `CONTRIBUTING.md` ou equivalente): atualize-o no lugar.
2. **Existe pasta de documentação:** `TESTING.md` nela, seguindo o padrão de nomes da pasta.
3. **Senão:** `TESTING.md` na raiz.

Escreva no idioma da documentação do projeto. O modelo está em português; traduza títulos e texto quando for outro.

## `TESTING.md`

O modelo é o ponto de partida, não um formulário: tire a seção que não se aplica e mantenha o texto curto. Se passar
de umas 200 linhas, há regra que não é deste projeto ou que repete outro documento.

````markdown
# Testes e TDD no <Projeto>

Como se testa neste projeto. Vale para pessoas e agentes de IA, em todo código novo ou alterado.
<Links para os documentos relacionados que existirem: arquitetura, convenções, contribuição.>

## 1. Comandos

| Para | Comando | Onde rodar |
|---|---|---|
| Um teste | `<comando>` | <pasta> |
| Um arquivo ou módulo | `<comando>` | <pasta> |
| A suíte toda | `<comando>` | <pasta> |

<Preparação necessária: serviço local, variável de ambiente, dados. Comando que não foi executado: "(não verificado)".
Se os comandos já estão em outro documento, troque a tabela pelo link.>

## 2. O ciclo

1. **Listar** os comportamentos da mudança: caso principal, limites e erros.
2. **Vermelho:** escrever um teste, rodar e ver falhar pelo motivo esperado, e não por erro de compilação ou de
   preparação.
3. **Verde:** escrever o mínimo para passar; rodar o teste e os que estão em volta.
4. **Refatorar** com tudo verde, sem mudar comportamento, e rodar de novo.
5. **Repetir** com o próximo da lista. Antes de entregar, rodar <a suíte que o projeto exige>.

- Correção de bug começa por um teste que reproduz o bug.
- Teste novo que já nasce passando precisa de explicação: ou o comportamento já existia, ou o teste não o verifica.
- Refatoração e mudança de comportamento não se misturam no mesmo passo.

### Exceções

| Pode ficar sem teste antes | Como conferir |
|---|---|
| <exceção aceita pelo usuário> | <verificação> |

## 3. O que testar em cada nível

Escolha o nível mais barato que consegue falhar pelo motivo certo.

| Nível | Cobre | Usa de verdade | Onde fica | Quando roda |
|---|---|---|---|---|
| <nível> | <módulos ou camadas reais> | <banco, arquivos ou nada> | `<pasta>` | <a cada ciclo, antes de entregar, CI> |

## 4. Como escrever

- **Arquivo e nome:** `<padrão de arquivo>`; `<padrão do nome do teste>`.
- Verificar comportamento observável, não detalhe interno.
- Um comportamento por teste, com preparação, ação e verificação visíveis.
- Nada de ordem entre testes, pausa fixa, relógio real ou dado aleatório sem controle.
- Valor esperado explícito, sem repetir a lógica do código testado.
- Sem segredo nem dado pessoal real.

Exemplo a seguir: [<teste real do projeto>](<caminho>). <Por que ele é um bom exemplo, em uma linha.>

<Sem teste bom para citar, um exemplo curto na linguagem do projeto, sobre um comportamento real dele.>

## 5. Dublês e dependências externas

| Dependência | Nos testes do dia a dia | Na integração |
|---|---|---|
| <banco, serviço, relógio...> | <dublê, qual e onde está> | <recurso real e descartável, ou "não se testa", com o motivo> |

Dublê só na fronteira. <Ferramenta ou forma de dublê que o projeto usa.>

## 6. <Regras por condição que se aplicam: código legado, permissões, interface, CI...>

<Uma seção por assunto, com as regras já concretas para o projeto.>

## 7. Para agentes de IA

- Mostrar o comando e o resultado do vermelho e do verde. Sem ter executado, dizer que não executou.
- Não enfraquecer, apagar nem ignorar teste que falha sem o "ok" do usuário.
- Não escrever código de produção que só serve para o teste passar.
- Não atualizar snapshot em bloco: conferir a diferença antes.
- Um ciclo por vez, e não todos os testes seguidos de toda a implementação.
- Informar falha que já existia antes da mudança; não consertar em silêncio.

## 8. Antes de entregar

- [ ] Cada comportamento novo ou alterado tem um teste que falhou antes de passar, ou uma exceção da seção 2
- [ ] Limites e erros da lista estão cobertos
- [ ] <Suíte exigida> passou
- [ ] Nenhum teste foi ignorado, apagado ou enfraquecido sem aprovação
- [ ] <Conferência própria do projeto>

## 9. Decisões e situação conhecida

| Data | Decisão ou situação | Motivo |
|---|---|---|
| <data> | <ex.: ferramenta escolhida, banco real na integração, falha conhecida no ponto de partida> | <motivo> |
````

- **Exemplo real primeiro.** Um teste do próprio repositório vale mais que um inventado, desde que siga as regras do
  documento. Não cite como exemplo um teste que as contrarie.
- **Seção 9:** só as decisões do usuário e o que foi observado no ponto de partida (falhas, testes ignorados), com
  data no formato que o projeto usa.

## Ponteiro para os agentes de IA

O documento só funciona se o agente souber dele. Acrescente o trecho abaixo ao arquivo de instruções que o projeto já
usa, **sem mexer no resto**:

- Existe `AGENTS.md`: nele. Se o `CLAUDE.md` só importa o `AGENTS.md`, não repita lá.
- Só existe `CLAUDE.md` ou o arquivo de outra ferramenta: nesse.
- Vários arquivos independentes: proponha o ponteiro em cada um e deixe o usuário decidir.
- Nenhum: proponha criar o `AGENTS.md` só com este trecho e, se o usuário usa Claude Code, o `CLAUDE.md` com
  `@AGENTS.md`.

```markdown
## Testes

Este projeto usa TDD. Antes de criar ou alterar comportamento, leia [TESTING.md](<caminho>/TESTING.md).
Escreva o teste primeiro, rode e veja falhar pelo motivo esperado; só então implemente. Não enfraqueça, apague nem
ignore teste que falha sem o "ok" do usuário.
Para criar ou mudar as regras de teste, carregue antes o skill `regras-de-tdd`; sem ele, avise o usuário.
```

Se o rigor combinado for menor (TDD só em parte do sistema), diga no trecho em que parte ele vale.
