# Code smells

Sinais de que o código está ficando difícil de mudar. Aqui ficam só os que dependem desta arquitetura: o conserto diz em
que camada cada peça vai parar. Os que as regras das camadas já barram (estado global, regra na tela, número solto) não se
repetem aqui, e estilo, formatação e comentários ficam nas convenções do projeto.

- **Smell é aviso, não erro.** No código novo, evite-o. No que já existe, aponte o caso (onde está, qual é o smell e o
  conserto) e só conserte dentro do que a tarefa já toca.
- **Antes de apontar, confira a lista ["Não conserte"](#não-conserte).** Nela, o que parece smell é decisão da arquitetura.
- **Os números são sinais para olhar,** não limites.

## Regras

### 1. Código repetido

*Duplicated Code*, *Oddball Solution*

- **Sinal:** o mesmo trecho em mais de um lugar, ou duas formas de resolver a mesma coisa no projeto.
- **Conserto:** um lugar só, escolhido pelo que o trecho é:

| O que se repete | Onde fica |
|---|---|
| Validação, limite, padronização ou formatação de um valor | Na policy; compartilhada, se for de mais de um contexto |
| Consulta | Num método do contrato específico do repositório |
| Conversão de entidade para DTO | No mapeamento central |
| Passos de métodos do mesmo service | Num método privado dele |
| Passos de services diferentes | Numa função interna do contexto; se usa repositório ou porta, num service próprio |
| Gravação igual em todos os repositórios | Numa base comum, na infraestrutura |
| Comportamento de várias telas | Num lugar comum da interface |
| Função pura, sem regra de negócio | No `Shared` |

- **Antes de criar** um método, um filtro ou um utilitário, procure se o projeto já tem um que faz isso.

### 2. Peça com assuntos demais

*Large Class*, *Divergent Change*, *Promiscuous Controller*

- **Sinal:** o contrato do service passa de 10 métodos, ou a classe muda por motivos sem relação entre si (cadastro,
  movimentação e configuração no mesmo lugar).
- **Conserto:** divida por caso de uso, na mesma camada e no mesmo contexto. Cada service fica com contrato próprio e com
  o assunto no nome (`ArmarioService` para o cadastro, `ArmarioMovementService` para a movimentação). Num controller,
  divida a tela em partes, cada uma com a view e o controller dela.
- **Não resolve** partir a mesma classe em vários arquivos, nem separar por passo técnico (um service só para validar e
  outro só para gravar).

### 3. Método longo

*Long Method*

- **Sinal:** mais de 40 linhas de código, sem contar comentários e linhas vazias.
- **Conserto:** num método de escrita, o passo que cresceu vira um método privado com o nome do que faz
  (`EnsureUsernameAvailable`). O método público continua mostrando os cinco passos ([application.md](application.md),
  "Services"), na mesma ordem.

### 4. A mesma escolha em vários lugares

*Conditional Complexity* (*Repeated Switches*)

- **Sinal:** o mesmo `switch`, ou a mesma cadeia de `if`, sobre um enum ou um tipo em mais de um lugar. Cada valor novo
  obriga a achar todos.
- **Conserto:** uma tabela ou função num lugar só diz o que varia para cada valor, e os outros a consultam. Se é regra de
  negócio, numa policy; se é de exibição, na interface. DTOs tratados do mesmo jeito podem ter um contrato comum, só com
  os dados que compartilham.
- **Não leve o comportamento para a entidade:** é o conserto clássico, mas contraria o modelo anêmico.

### 5. Dados que andam juntos

*Data Clump*, *Long Parameter List*, *Tramp Data*

- **Sinal:** o mesmo grupo de campos em vários commands, DTOs ou assinaturas; vários parâmetros seguidos do mesmo tipo,
  fáceis de trocar sem ninguém notar; dado que só atravessa um método para chegar a outro.
- **Conserto:** um tipo pequeno, só com dados, com o nome do que o grupo representa. Fica na aplicação do contexto ou, se
  uma policy o recebe, no Domain. Não é um *Value Object*: a validação continua na policy.

### 6. Booleano que esconde o sentido

*Flag Argument*, *Boolean Blindness*

- **Sinal:** o booleano escolhe entre dois comportamentos, ou precisa de um comentário para dizer o que é verdadeiro e o
  que é falso.
- **Conserto:** um enum com o nome dos dois casos, no contexto dono do conceito, ou dois métodos.
- **Continua booleano** o que é mesmo sim ou não (`IsActive`), e o estado que a view recebe pronto (`SetBusy`).

### 7. Código que ninguém chama

*Dead Code*, *Speculative Generality*

- **Sinal:** método de contrato, campo de DTO, parâmetro ou classe sem nenhum uso, criado para quando precisar.
- **Conserto:** não crie. O método entra no contrato junto com a tela ou o caso de uso que o chama. O que sobrou sai
  quando a tarefa passa por ele.

### 8. Nome que não conta tudo

*Fallacious Method Name*, *Side Effects*

- **Sinal:** método `Get` ou `Is` que grava, muda estado ou abre tela; exceção, command ou DTO usado para outra coisa que
  não a do nome.
- **Conserto:** `Get` e `Is` só leem. Se o método também muda algo, o nome diz (`ReloadLoggedAccount`), ou a mudança vai
  para um método separado, que quem chama decide usar.

### 9. Regra dentro do repositório

*Brain Repository*

- **Sinal:** o repositório valida, confere permissão, lança exceção de negócio ou decide o que gravar.
- **Conserto:** a decisão sobe para o service ou para a policy. O repositório só lê e grava: filtro, ordem e navegações
  continuam nele.

### 10. Consulta dentro de laço

*N+1* (não está nos catálogos de smells, mas esta arquitetura empurra para ele)

- **Sinal:** chamada a um repositório ou a um service dentro de um laço. Aparece ao montar DTOs com dados de outro
  contexto, que se liga só pelo ID.
- **Conserto:** junte os IDs da lista, busque todos numa consulta só e combine na memória.

Outros dois já são regra no arquivo da camada: um método de lista para cada campo (*Combinatorial Explosion*), em
[application.md](application.md), e o contrato que oferece o que a entidade não permite (*Refused Bequest*), em
[domain.md](domain.md).

## Não conserte

O que os catálogos chamam de smell e aqui é de propósito. Consertar desfaria uma decisão da arquitetura
([pragmatic-ddd.md](pragmatic-ddd.md)). Se o projeto não adotou a decisão, a linha não vale para ele.

| Smell | Por que fica | Vira problema quando |
|---|---|---|
| *Fate over Action* (*Data Class*): entidade só com dados | Modelo anêmico: a regra fica no service e nas policies | — |
| *Feature Envy*: service que usa mais os dados da entidade que os próprios | Modelo anêmico | O dado é de outro contexto: peça pela interface do service dele |
| *Primitive Obsession*: e-mail ou documento guardado como texto | A policy do conceito valida, padroniza e formata | A regra do valor aparece fora da policy |
| *Mutable Data*: service que altera a entidade carregada | Regra do update: só o que mudou é gravado e vai para a auditoria | Quem altera não é o service |
| *Null Check*: muitos testes de `New<Campo>` vazio | No update, vazio quer dizer "não alterar" | — |
| *Lazy Element*: contrato de repositório vazio | Quando surgir a primeira consulta própria, os services não mudam a dependência | A peça vazia não é um contrato |
| *Middle Man*: service que só repassa uma leitura | A interface só fala com a aplicação, nunca com o repositório | A classe só repassa para outra da mesma camada |
| *Shotgun Surgery*: campo novo que mexe em entidade, mapeamento, command, DTO e tela | É o preço de separar as camadas | O que muda em vários lugares é uma regra: é código repetido (regra 1) |
| *Parallel Inheritance Hierarchies*: o mesmo contexto em todas as camadas, a tela em três peças | É a estrutura da arquitetura | — |
| *Message Chain*: navegação longa dentro de uma consulta | O ORM traduz a navegação para o banco; um método no lugar dela, não | Percorre várias entidades fora de uma consulta |
| *Type Embedded in Name*: sufixos como `DTO`, `Command` e `Service` | São os padrões de nomes ([naming.md](naming.md)) | — |
| *Meddling Service*: service que compõe uma consulta | Filtro, ordem e projeção ficam na aplicação, sobre a leitura que o repositório expõe | Usa SQL ou o contexto do ORM, proibidos no service |
