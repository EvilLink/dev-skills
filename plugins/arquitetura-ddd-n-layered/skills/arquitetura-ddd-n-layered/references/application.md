# Aplicação (AppLayer)

Os casos de uso. Recebe **commands**, aplica as regras do Domain, usa os repositórios e devolve **DTOs**. **Nunca
devolve entidades para a interface.**

**Pode usar:** o Domain, o Shared e outros contextos da aplicação **pela interface**.
**Não pode usar:** classes do banco ou do ORM além do mínimo de consulta combinado
([pragmatic-ddd.md](pragmatic-ddd.md)), biblioteca de interface, acesso direto a arquivo ou criptografia (usa portas),
classes concretas de outros contextos ou da infraestrutura.

## Commands, DTOs e filtros

- **Command** (`<Ação><Entidade>Command`): a intenção de uma ação, só dados. No update, o ID e os campos alteráveis
  como `New<Campo>` opcionais (vazio = não alterar). Command não é retorno.
- **DTO** (`<Entidade>DTO`): o que a interface recebe. **Nunca** tem senha, hash, token ou dado sensível. Pode conter
  DTOs relacionados, sem ciclos (o "filho" não traz a coleção do "pai" se a tela não precisa).
- **Filtro** (`<Entidade>Filter`): os critérios de uma lista, só dados e todos opcionais. Vazio = não filtra, e os
  preenchidos valem juntos.

## Mapeamento

- **Só entidade → DTO.** Não há DTO → entidade: a entrada é o command, e o service monta a entidade nova ou carrega a
  existente. O DTO tem dados montados para a tela (nomes dos pais, contagens) e não tem o que só a entidade conhece.
- O mapeamento só mapeia: nada de regra, validação ou acesso a dados. Formatação de negócio (ex.: número de série)
  chama a policy.
- Em consultas, a projeção para DTO é **a última operação**: filtro e ordem vêm antes, sobre a entidade.
- **Regra do update:** a entidade a alterar é **sempre carregada do repositório** pelo ID do command, e só os campos
  alterados mudam. Nunca grave uma entidade recriada a partir de um DTO.

## Services

Implementam os casos de uso. **Sem estado**, com tempo de vida de uma operação. Interface pública
(`I<Entidade>Service`) e implementação interna (`<Entidade>Service`).

**Ordem de um método de escrita:**

1. Validar o formato com as **policies** → falha lança a exceção do contexto com a mensagem.
2. Verificar a **autorização**.
3. Verificar as regras que dependem do banco (existência, duplicidade) → exceção específica.
4. Criar a entidade, ou carregar e alterar só os campos necessários.
5. Gravar pelo repositório.

- **Campos únicos:** índice único no banco **e** checagem no passo 3. O índice garante; a checagem dá a mensagem.
- **Escrita devolve o DTO** do que foi gravado, para quem chamou não precisar de outra consulta.
- **Um método por lista, com filtro opcional:** sem filtro, vêm todos. Não crie um método para cada campo nem um
  `GetAll`: cada critério novo seria mais um método, e eles não se combinam. Se a tabela é grande demais para carregar
  inteira, o filtro é obrigatório, e a busca sem nenhum critério é recusada.
- Consulta que devolve valor simples (uma lista de números, por exemplo) devolve o tipo simples, sem DTO.
- Operações de entrada e saída (banco, arquivo, rede) assíncronas, quando a linguagem oferece; nunca bloqueie
  esperando uma operação assíncrona.
- Busca por data usa o intervalo UTC do dia local; nunca compare data e hora por igualdade. Busca por nome
  ("contém") sem diferenciar maiúsculas.

| Tipo de método | Padrão | Não encontrado |
|---|---|---|
| Escrita | `Create`, `Update` (recebem o command) → DTO; `Delete` → nada | exceção específica |
| Um item, por campo único | `Get<Entidade>By<Campo>` → DTO | `<Entidade>NotFoundException` |
| Lista | `Get<Entidades>(<Entidade>Filter)` → lista de DTOs | lista vazia |
| Filhos de um item | `Get<Entidades>By<Pai>` → lista de DTOs | lista vazia |

## Managers

Guardam **estado da aplicação** que vive enquanto o programa está aberto (ex.: a conta logada). Uma instância só,
estado exposto só para leitura. Orquestram services, mas não repetem regras. Como vivem o programa inteiro, abrem um
escopo por operação para usar services e repositórios, em vez de segurá-los.

## Portas para a infraestrutura

- Toda porta para recurso técnico (arquivo, diretório, hash de senha, relógio, e-mail) é **definida na aplicação**, e
  a infraestrutura implementa. Nunca no Domain.
- Nenhum tipo da biblioteca técnica na assinatura da porta: só tipos próprios e primitivos.
- Falhas chegam como exceções da aplicação, nunca as da biblioteca técnica.
- **Arquivo e banco na mesma operação:** um método só faz a sequência inteira (copiar, gravar no banco e só então
  apagar a origem) e desfaz o que fez se um passo falhar. Quem chama só diz o que gravar e não consegue pular um passo.

## Autorização

Aqui fica o **mecanismo**: onde e como a permissão é conferida. **Quem pode fazer o quê** (os níveis de acesso e o que
cada um pode) é regra de negócio: fica no `BUSINESS-RULES.md` do projeto, e o `ARCHITECTURE.md` só aponta para lá.

- Feita **no service**, antes de qualquer alteração, com a conta logada.
- A interface pode esconder botões por nível, mas isso é só conveniência: **a regra vale no service**.
- Nível insuficiente e falta de login têm exceções próprias.

## Exceções da aplicação

- Problemas que só o caso de uso detecta (dependem de banco ou sessão): `<Entidade>NotFoundException`,
  `<Campo>AlreadyExistsException`, credenciais, falta de permissão, falta de login.
- Herdam da base do contexto, que fica no Domain. A exceção fica no contexto **da entidade a que se refere**, não no
  de quem a lança.
- Nunca uma exceção genérica com texto solto: prefira a específica que já existe.

## Checklist: novo contexto na aplicação

- [ ] Commands (update com `New<Campo>` opcionais), DTOs sem dados sensíveis e listas com filtro, sem um método por campo.
- [ ] Mapeamento entidade → DTO (e projeção para listas), sem DTO → entidade.
- [ ] Interface pública do service e implementação interna.
- [ ] Escrita na ordem: policies → autorização → banco → entidade → gravar.
- [ ] Update carrega a entidade do repositório.
- [ ] Exceções de caso de uso herdando da base do Domain, uma por arquivo.
- [ ] Nada de banco, interface, arquivo ou criptografia direto.
- [ ] Registro na injeção de dependência (services por operação, managers como instância única).
- [ ] Code smells ([code-smells.md](code-smells.md)): nada repetido entre services, método longo cortado pelos passos,
      service com um assunto só, nenhuma consulta dentro de laço, `Get` que só lê.
- [ ] Quando o projeto tem suíte de testes: testes unitários para as policies (funções puras) e para os casos de uso
      (services com dublês de repositório e portas).
