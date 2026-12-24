# Domain

O coração do sistema. **Não sabe que existe banco de dados, tela ou framework.**

**Não pode usar:** biblioteca de banco ou ORM, anotações de persistência, biblioteca de interface, acesso a arquivo,
nada da aplicação, da infraestrutura ou da interface, commands ou DTOs.

## Entidades

- Classes simples, sem anotações de persistência: chave, tamanhos, índices e relacionamentos ficam no mapeamento da
  infraestrutura.
- Chave primária `Id`; chave estrangeira `<Entidade>Id`. Campos obrigatórios marcados como obrigatórios na linguagem.
- **Datas gravadas em UTC.** A conversão para o horário local acontece só na exibição. Data sem hora usa o tipo de
  data pura da linguagem, que não tem fuso.
- **Dados de criação** em toda entidade persistida: quando foi criada e por quem. Alterações não ganham colunas
  "modificado em/por": ficam na auditoria ([infrastructure.md](infrastructure.md)).
- `ToString` (ou equivalente) pode existir para exibição e log, **sem dados sensíveis**.
- Enums com valor padrão explícito.

## Enums

- Cada valor com uma descrição em português, para exibição.
- O primeiro valor é o padrão mais seguro (ex.: `Inactive`, `User`).
- **Gravados no banco como texto**: a ordem pode mudar sem afetar os dados; renomear um valor exige migração.
- A ordem do enum vale para comparar **na memória**. No banco, só igual e diferente: lá, maior e menor comparariam
  em ordem alfabética.

## Policies (regras de validação)

- Funções puras, sem estado e sem acesso a repositório: uma por regra (`IsValid<Campo>`), devolvendo um
  **resultado de validação** único e compartilhado (válido ou não, com a mensagem).
- Limites como constantes, que a infraestrutura reutiliza no mapeamento: o limite fica num lugar só.
- Mensagens em português, prontas para o usuário.
- Validação que precisa consultar o banco ("username já existe") **não** é policy: fica no service da aplicação.
- **Policy compartilhada** (`<Conceito>Policy`): quando o mesmo conceito aparece em mais de um contexto (e-mail, nome
  de pessoa), a regra fica uma vez só. Padronização do valor antes de validar e comparar (`Normalize`) e formatação
  de um valor de negócio (ex.: número de série) também são policy.

## Exceções

- Cada contexto tem **uma exceção base** (`<Contexto>Exception`), com mensagem padrão. Ela é a base de **todas** as
  exceções do contexto, inclusive as da aplicação: a interface trata um tipo só por contexto.
- Uma exceção específica fica no Domain **só se o problema pode ser detectado com os dados da própria entidade**.
  Não encontrado, duplicidade, credenciais e autorização dependem de banco ou sessão: ficam na aplicação.
- Falha de policy não precisa de exceção própria: o service lança a base com a mensagem do resultado.
- Uma exceção por arquivo; mensagens em português, sem senha, hash ou dado sensível.

## Contratos de repositório

- O Domain define **só contratos de repositório**. Portas para recursos técnicos (arquivo, hash, JSON) e
  interfaces de casos de uso ficam na aplicação.
- Um contrato genérico (ler, criar, atualizar) e **um contrato específico por entidade persistida**, que o estende
  **mesmo vazio**. Assim, quando surgir a primeira consulta própria, os services não mudam a dependência.
- **Excluir fica fora do genérico:** só entra no contrato específico da entidade que pode ser apagada. Nas outras, a
  operação nem existe, e ninguém precisa lembrar que é proibida.
- Consultas que se repetem ou são complexas viram métodos do contrato específico.
- **Hierarquias:** a raiz que alguma operação precisa carregar com todos os filhos ganha um contrato que acrescenta
  a leitura da árvore. É pesada: só para a operação que precisa da árvore inteira.

## Domain services

Raros: só para uma regra que envolve **mais de uma entidade** e não cabe numa policy. Validação de campo é policy;
orquestração de caso de uso (buscar, validar, salvar) é service da aplicação.

## Checklist: novo contexto no Domain

- [ ] Pasta do contexto só com as subpastas que ele usa.
- [ ] Entidades sem anotação de persistência, com `Id`, obrigatórios marcados e dados de criação.
- [ ] Enums com descrição em português e o valor mais seguro primeiro.
- [ ] `<Entidade>Policy` com `IsValid<Campo>` → resultado de validação e limites em constantes.
- [ ] Exceção base do contexto e só as exceções detectáveis com os dados da entidade, uma por arquivo.
- [ ] Contrato específico de repositório para cada entidade persistida (vazio, se não houver consultas próprias).
- [ ] Nenhuma dependência de banco, interface, aplicação ou infraestrutura.
- [ ] Code smells ([code-smells.md](code-smells.md)): nada criado sem uso, enum no lugar do booleano que escolhe um
      caminho, nenhuma regra repetida.
