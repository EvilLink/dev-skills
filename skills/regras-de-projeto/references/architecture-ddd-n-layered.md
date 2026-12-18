# Arquitetura de referência: DDD + N-Layered

A arquitetura que o usuário usa em sistemas com regras de negócio e persistência (cadastros, fluxos, banco de
dados). Vem do Sistema Exemplo e serve para qualquer linguagem. Os nomes e as ferramentas se adaptam à linguagem; as
responsabilidades e as regras de dependência, não.

**Como usar:** num projeto novo desse tipo, **proponha** esta arquitetura ao usuário. Aceita, ela vira as seções de
camadas do `ARCHITECTURE.md` do projeto (visão geral, decisões deliberadas e uma seção por camada, com checklist),
já com os nomes, pastas e ferramentas da linguagem escolhida. Daí em diante vale o `ARCHITECTURE.md`. Regra de
negócio, inclusive quem pode fazer o quê, não entra nele: fica no `BUSINESS-RULES.md` do projeto. Para outro
tipo de projeto (script, biblioteca pequena, site estático), não force: proponha a estrutura que couber.

1. [Camadas e dependências](#1-camadas-e-dependências)
2. [Contextos](#2-contextos)
3. [Domain](#3-domain)
4. [Aplicação (AppLayer)](#4-aplicação-applayer)
5. [Infraestrutura](#5-infraestrutura)
6. [Interface com o usuário](#6-interface-com-o-usuário)
7. [Shared](#7-shared)
8. [Decisões deliberadas (DDD pragmático)](#8-decisões-deliberadas-ddd-pragmático)
9. [Nomes](#9-nomes)

---

## 1. Camadas e dependências

```
Interface ──► Aplicação ──► Domain
    │             ▲            ▲
    │             └── Infraestrutura   (implementa os contratos do Domain e as portas da Aplicação)
    └ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─► Domain    (só enums e exceções)

Shared: usado por todas as camadas; só depende da biblioteca padrão da linguagem.
```

| Camada | Responsabilidade | Pode depender de |
|---|---|---|
| `Domain` | Entidades, enums, regras de validação (policies), exceções, contratos de repositório | `Shared` |
| `AppLayer` (aplicação) | Casos de uso: commands, DTOs, services, managers, mapeamento | `Domain`, `Shared` |
| `Infrastructure` | Banco, repositórios, arquivos, logging, injeção de dependência | `Domain`, `AppLayer`, `Shared` |
| Interface (`GUI`, API ou CLI) | Telas ou pontos de entrada, que recebem a ação do usuário e mostram o resultado | `AppLayer`, `Shared`; do `Domain`, só enums e exceções |
| `Shared` | Utilitários sem regra de negócio | Só a biblioteca padrão |

- **A seta não volta.** O Domain não conhece banco, tela nem framework. A aplicação não conhece a tela nem a
  tecnologia do banco. A infraestrutura nunca depende da interface.
- Se as camadas forem **pastas de um projeto só** (escolha do Sistema Exemplo), nada no compilador barra uma dependência
  errada: as regras valem pelo documento e pela revisão, e cada checklist confere isso.

---

## 2. Contextos

- Um **contexto** é uma parte do negócio (ex.: `Logins`, `Users`, `Armarios`). Ele aparece **com o mesmo nome em
  todas as camadas** (`Domain/Logins`, `AppLayer/Logins`, `Infrastructure/.../Logins`, `GUI/Logins`).
- O `ARCHITECTURE.md` tem a tabela **"Onde cada contexto é armazenado"**: banco, schema ou arquivo de cada um.
- Entidades guardadas em lugares diferentes (schemas, bancos) se referenciam **só pelo ID, sem navegação**. A chave
  estrangeira, quando existe, é mapeada na infraestrutura.
- **Contexto só de leitura** (opcional; no Sistema Exemplo, `Reports`): para relatórios que cruzam contextos. Só existe na
  aplicação (interfaces, services e DTOs), lê pelos repositórios dos outros, nunca altera nada, e nenhum outro
  contexto depende dele. Regra de domínio que um relatório precise fica no contexto dono do dado.

---

## 3. Domain

O coração do sistema. **Não sabe que existe banco de dados, tela ou framework.**

**Não pode usar:** biblioteca de banco ou ORM, anotações de persistência, biblioteca de interface, acesso a arquivo,
nada da aplicação, da infraestrutura ou da interface, commands ou DTOs.

### Entidades

- Classes simples, sem anotações de persistência: chave, tamanhos, índices e relacionamentos ficam no mapeamento da
  infraestrutura.
- Chave primária `Id`; chave estrangeira `<Entidade>Id`. Campos obrigatórios marcados como obrigatórios na linguagem.
- **Datas gravadas em UTC.** A conversão para o horário local acontece só na exibição. Data sem hora usa o tipo de
  data pura da linguagem, que não tem fuso.
- **Dados de criação** em toda entidade persistida: quando foi criada e por quem. Alterações não ganham colunas
  "modificado em/por": ficam na auditoria (seção 5).
- `ToString` (ou equivalente) pode existir para exibição e log, **sem dados sensíveis**.
- Enums com valor padrão explícito.

### Enums

- Cada valor com uma descrição em português, para exibição.
- O primeiro valor é o padrão mais seguro (ex.: `Inactive`, `User`).
- **Gravados no banco como texto**: a ordem pode mudar sem afetar os dados; renomear um valor exige migração.
- A ordem do enum vale para comparar **na memória**. No banco, só igual e diferente: lá, maior e menor comparariam
  em ordem alfabética.

### Policies (regras de validação)

- Funções puras, sem estado e sem acesso a repositório: uma por regra (`IsValid<Campo>`), devolvendo um
  **resultado de validação** único e compartilhado (válido ou não, com a mensagem).
- Limites como constantes, que a infraestrutura reutiliza no mapeamento: o limite fica num lugar só.
- Mensagens em português, prontas para o usuário.
- Validação que precisa consultar o banco ("username já existe") **não** é policy: fica no service da aplicação.
- **Policy compartilhada** (`<Conceito>Policy`): quando o mesmo conceito aparece em mais de um contexto (e-mail, nome
  de pessoa), a regra fica uma vez só. Padronização do valor antes de validar e comparar (`Normalize`) e formatação
  de um valor de negócio (ex.: número de série) também são policy.

### Exceções

- Cada contexto tem **uma exceção base** (`<Contexto>Exception`), com mensagem padrão. Ela é a base de **todas** as
  exceções do contexto, inclusive as da aplicação: a interface trata um tipo só por contexto.
- Uma exceção específica fica no Domain **só se o problema pode ser detectado com os dados da própria entidade**.
  Não encontrado, duplicidade, credenciais e autorização dependem de banco ou sessão: ficam na aplicação.
- Falha de policy não precisa de exceção própria: o service lança a base com a mensagem do resultado.
- Uma exceção por arquivo; mensagens em português, sem senha, hash ou dado sensível.

### Contratos de repositório

- O Domain define **só contratos de repositório**. Portas para recursos técnicos (arquivo, hash, JSON) e
  interfaces de casos de uso ficam na aplicação.
- Um contrato genérico (ler, criar, atualizar, excluir) e **um contrato específico por entidade persistida**, que o
  estende **mesmo vazio**. Assim, quando surgir a primeira consulta própria, os services não mudam a dependência.
- Consultas que se repetem ou são complexas viram métodos do contrato específico.
- **Hierarquias:** a raiz que alguma operação precisa carregar com todos os filhos ganha um contrato que acrescenta
  a leitura da árvore. É pesada: só para a operação que precisa da árvore inteira.

### Domain services

Raros: só para uma regra que envolve **mais de uma entidade** e não cabe numa policy. Validação de campo é policy;
orquestração de caso de uso (buscar, validar, salvar) é service da aplicação.

### Checklist: novo contexto no Domain

- [ ] Pasta do contexto só com as subpastas que ele usa.
- [ ] Entidades sem anotação de persistência, com `Id`, obrigatórios marcados e dados de criação.
- [ ] Enums com descrição em português e o valor mais seguro primeiro.
- [ ] `<Entidade>Policy` com `IsValid<Campo>` → resultado de validação e limites em constantes.
- [ ] Exceção base do contexto e só as exceções detectáveis com os dados da entidade, uma por arquivo.
- [ ] Contrato específico de repositório para cada entidade persistida (vazio, se não houver consultas próprias).
- [ ] Nenhuma dependência de banco, interface, aplicação ou infraestrutura.

---

## 4. Aplicação (AppLayer)

Os casos de uso. Recebe **commands**, aplica as regras do Domain, usa os repositórios e devolve **DTOs**. **Nunca
devolve entidades para a interface.**

**Pode usar:** o Domain, o Shared e outros contextos da aplicação **pela interface**.
**Não pode usar:** classes do banco ou do ORM além do mínimo de consulta combinado (seção 8), biblioteca de
interface, acesso direto a arquivo ou criptografia (usa portas), classes concretas de outros contextos ou da
infraestrutura.

### Commands e DTOs

- **Command** (`<Ação><Entidade>Command`): a intenção de uma ação, só dados. No update, o ID e os campos alteráveis
  como `New<Campo>` opcionais (vazio = não alterar). Command não é retorno.
- **DTO** (`<Entidade>DTO`): o que a interface recebe. **Nunca** tem senha, hash, token ou dado sensível. Pode conter
  DTOs relacionados, sem ciclos (o "filho" não traz a coleção do "pai" se a tela não precisa).

### Mapeamento

- **Só entidade → DTO.** Não há DTO → entidade: a entrada é o command, e o service monta a entidade nova ou carrega a
  existente. O DTO tem dados montados para a tela (nomes dos pais, contagens) e não tem o que só a entidade conhece.
- O mapeamento só mapeia: nada de regra, validação ou acesso a dados. Formatação de negócio (ex.: número de série)
  chama a policy.
- Em consultas, a projeção para DTO é **a última operação**: filtro e ordem vêm antes, sobre a entidade.
- **Regra do update:** a entidade a alterar é **sempre carregada do repositório** pelo ID do command, e só os campos
  alterados mudam. Nunca grave uma entidade recriada a partir de um DTO.

### Services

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
- Consulta que devolve valor simples (uma lista de números, por exemplo) devolve o tipo simples, sem DTO.
- Operações de entrada e saída (banco, arquivo, rede) assíncronas, quando a linguagem oferece; nunca bloqueie
  esperando uma operação assíncrona.
- Busca por data usa o intervalo UTC do dia local; nunca compare data e hora por igualdade. Busca por nome
  ("contém") sem diferenciar maiúsculas.

| Tipo de método | Padrão | Não encontrado |
|---|---|---|
| Escrita | `Create`, `Update` (recebem o command) → DTO; `Delete` → nada | exceção específica |
| Um item | `Get<Entidade>By<Campo>` → DTO | `<Entidade>NotFoundException` |
| Lista | `Get<Entidades>By<Campo>` → lista de DTOs | lista vazia |
| Todos | `GetAll<Entidades>` → lista de DTOs | lista vazia |

### Managers

Guardam **estado da aplicação** que vive enquanto o programa está aberto (ex.: a conta logada). Uma instância só,
estado exposto só para leitura. Orquestram services, mas não repetem regras. Como vivem o programa inteiro, abrem um
escopo por operação para usar services e repositórios, em vez de segurá-los.

### Portas para a infraestrutura

- Toda porta para recurso técnico (arquivo, diretório, hash de senha, relógio, e-mail) é **definida na aplicação**, e
  a infraestrutura implementa. Nunca no Domain.
- Nenhum tipo da biblioteca técnica na assinatura da porta: só tipos próprios e primitivos.
- Falhas chegam como exceções da aplicação, nunca as da biblioteca técnica.
- **Arquivo e banco na mesma operação:** um método só faz a sequência inteira (copiar, gravar no banco e só então
  apagar a origem) e desfaz o que fez se um passo falhar. Quem chama só diz o que gravar e não consegue pular um passo.

### Autorização

Aqui fica o **mecanismo**: onde e como a permissão é conferida. **Quem pode fazer o quê** (os níveis de acesso e o que
cada um pode) é regra de negócio: fica no `BUSINESS-RULES.md` do projeto, e o `ARCHITECTURE.md` só aponta para lá.

- Feita **no service**, antes de qualquer alteração, com a conta logada.
- A interface pode esconder botões por nível, mas isso é só conveniência: **a regra vale no service**.
- Nível insuficiente e falta de login têm exceções próprias.

### Exceções da aplicação

- Problemas que só o caso de uso detecta (dependem de banco ou sessão): `<Entidade>NotFoundException`,
  `<Campo>AlreadyExistsException`, credenciais, falta de permissão, falta de login.
- Herdam da base do contexto, que fica no Domain. A exceção fica no contexto **da entidade a que se refere**, não no
  de quem a lança.
- Nunca uma exceção genérica com texto solto: prefira a específica que já existe.

### Checklist: novo contexto na aplicação

- [ ] Commands (update com `New<Campo>` opcionais) e DTOs sem dados sensíveis.
- [ ] Mapeamento entidade → DTO (e projeção para listas), sem DTO → entidade.
- [ ] Interface pública do service e implementação interna.
- [ ] Escrita na ordem: policies → autorização → banco → entidade → gravar.
- [ ] Update carrega a entidade do repositório.
- [ ] Exceções de caso de uso herdando da base do Domain, uma por arquivo.
- [ ] Nada de banco, interface, arquivo ou criptografia direto.
- [ ] Registro na injeção de dependência (services por operação, managers como instância única).
- [ ] Quando o projeto tem suíte de testes: testes unitários para as policies (funções puras) e para os casos de uso
      (services com dublês de repositório e portas).

---

## 5. Infraestrutura

Implementa os contratos do Domain e as portas da aplicação com a tecnologia concreta: banco, arquivos, hash de
senha, logging e o container de injeção de dependência.

- Pode depender de Domain, aplicação e Shared. **Nunca** da interface.
- **Exceções técnicas** (do banco, de arquivo) que a interface precise tratar são convertidas para uma exceção do
  contexto, com mensagem em português. O resto cai no tratamento global da interface, com mensagem genérica.
  Detalhe do banco não chega à tela.
- **Mapeamento:** nomes de tabela e coluna pela convenção do banco (ex.: *snake_case*), tamanhos vindos das
  constantes das policies, enums como texto, referências a outro schema só por ID.
- **Repositórios:** a leitura traz as navegações que o Domain usa; a leitura da árvore, os filhos até o fim. No
  update, uma entidade carregada e acompanhada pelo ORM grava só o que mudou: não a marque inteira como alterada
  (gera auditoria falsa).
- **Auditoria** (quando o projeto tiver): no momento de gravar, para toda entidade alterada ou excluída. Uma linha
  por propriedade alterada (ação, entidade, ID, propriedade, valor antigo, valor novo, quando em UTC, quem). Campos
  sensíveis registram que mudaram, sem os valores. Quem criou e quando ficam na própria entidade, preenchidos na
  gravação com a conta logada.
- **Conexão** lida de um arquivo local em `data/`, fora do git. O modelo `*.example.json` só é versionado quando
  alguém edita o arquivo à mão; se quem grava é o próprio programa, nada de `data/` vai para o git.
- **Migrations** só com confirmação do usuário.
- **Injeção de dependência:** a infraestrutura registra a aplicação e a si mesma num ponto só. Ela não registra
  tipos da interface e não monta o container: quem monta é o ponto de entrada do programa.
- **Logging:** pela abstração de log da linguagem, com mensagens em formato de modelo (`"Conta {AccountId}
  atualizada"`), nunca concatenando texto. **Nunca** registre senha, hash ou connection string. O destino do log é
  configurado num lugar só.

### Checklist: nova entidade persistida

- [ ] Em que banco ou schema ela fica? Atualize a tabela "Onde cada contexto é armazenado".
- [ ] Mapeamento com tamanhos das policies e nomes pela convenção.
- [ ] Referências a outro schema só por ID.
- [ ] Repositório com as navegações necessárias, implementando o contrato específico do Domain.
- [ ] Registro na injeção de dependência.
- [ ] Migration, **depois da confirmação do usuário**.
- [ ] Campos sensíveis marcados para a auditoria.

---

## 6. Interface com o usuário

No padrão **MVP** (*Model-View-Presenter*; o *presenter* se chama **controller**):

- **View:** só exibe dados e repassa eventos. Não decide nada.
- **Controller:** decide. Lê a view, monta o command, chama a aplicação, trata as exceções esperadas e manda a view
  exibir o resultado. **Não conhece a biblioteca de interface.**
- **Model:** os commands e DTOs da aplicação.

Uma tela = três peças com o mesmo nome base: `I<Tela>View` (contrato), `<Tela>Controller` e a implementação da
view na biblioteca de interface. Controllers e contratos ficam **fora** da pasta da plataforma (ex.: `GUI/Windows`):
uma interface para outro sistema operacional só implementa as views.

**Pode usar:** interfaces dos services e managers, commands e DTOs; do Domain, só enums e exceções.
**Não pode usar:** entidades, policies e repositórios; a infraestrutura (exceto o ponto de entrada, que monta o
container); o container dentro de telas e controllers (*service locator*); acesso direto a arquivo; regra de negócio
(a tela só confere o que não existe no domínio, como "senha" e "confirmar senha" iguais).

- **Contrato da view:** propriedades para ler a entrada e métodos para exibir (`ShowAccounts`, `SetBusy`,
  `CloseWithSuccess`). Só primitivos, DTOs e enums.
- **Controller:** recebe a view primeiro e depois as dependências. Cada método público é uma ação do usuário. Captura
  **só** a exceção base do contexto e mostra a mensagem dela; o resto sobe para o tratamento global. Indica "ocupado"
  durante toda ação assíncrona e desliga no fim, mesmo com erro. Guarda estado da tela (ID selecionado), nunca
  entidades.
- **Escopo por operação:** cada ação do usuário abre um escopo, usa o service e o descarta. A conexão com o banco
  vive só durante a operação e não devolve dado velho em telas que ficam muito tempo abertas. Managers são injetados
  direto.
- **Navegação** por um navegador que abre a tela **pelo contrato da view**, não pela classe da janela.
- **Mensagens** por um serviço de mensagens, chamado só pelo controller e pelo tratamento global.
- **Tratamento global** de erros inesperados: registra no log e mostra uma mensagem genérica. Nunca mostre a mensagem
  de uma exceção que não seja do contexto.
- **Permissões na tela** decididas no controller, por conveniência; a regra continua no service.

Em API ou linha de comando, o papel do controller é o mesmo: o endpoint ou o comando recebe a entrada, monta o
command, chama a aplicação e converte a exceção do contexto na resposta.

### Checklist: nova tela

- [ ] Contrato da view só com primitivos, DTOs e enums.
- [ ] Controller sem biblioteca de interface, sem entidade, sem acesso ao container.
- [ ] Services por escopo de operação; managers direto.
- [ ] Captura só da base do contexto; nada de captura genérica.
- [ ] Ações assíncronas com o indicador de ocupado ligado e desligado.
- [ ] Outras telas abertas pelo navegador, pelo contrato.
- [ ] Permissões no controller e, de novo, no service.

---

## 7. Shared

Utilitários usados por **mais de uma camada**. Escolha sempre a pasta mais restrita que atende.

- **Pode entrar:** funções puras e extensões sobre tipos da biblioteca padrão, sem regra de negócio.
- **Não pode:** depender de qualquer coisa além da biblioteca padrão (nada do projeto, nenhum pacote); ter regra de
  negócio (validar ou formatar e-mail e documentos é policy); estado global mutável; entrada e saída; textos de tela.
- **Teste rápido:** "isto faria sentido em qualquer outro sistema?" Se sim, é Shared. Se depende do negócio, é do
  Domain.

---

## 8. Decisões deliberadas (DDD pragmático)

O Sistema Exemplo se afasta do DDD clássico em alguns pontos, para manter o sistema simples. Num projeto novo, **proponha
cada uma** ao usuário; as aceitas vão para a tabela "Decisões deliberadas" do `ARCHITECTURE.md`, com o motivo e o
"Não faça".

| Decisão | Motivo | Alternativa clássica, que fica de fora |
|---|---|---|
| **Modelo anêmico:** entidades sem regra de negócio; o service valida com as policies. Permitido método simples que só muda estado | Regras visíveis num lugar só, no caso de uso | Entidades ricas, com as invariantes dentro |
| **Um repositório por entidade** persistida | Sem agregados com invariantes que justifiquem a fronteira | Repositório só por raiz de agregado |
| **Consultas compostas na aplicação** sobre a leitura que o repositório expõe (filtro, ordem, projeção para DTO), com um conjunto pequeno e combinado de operações do ORM | Sem um método de repositório para cada consulta | CQRS, serviços de consulta separados |
| **Gravação dentro do repositório**, a cada escrita | Casos de uso gravam, em geral, uma entidade por vez | Unit of Work. Gravação atômica de várias entidades: consulte o usuário |
| **Mapeamento central**, num lugar só, e só entidade → DTO | Mapeamentos aninhados reaproveitados; um arquivo para conferir | Um mapper por contexto; mapeamento de volta para entidade |
| **Camadas como pastas** de um projeto só | Projeto pequeno, um só deploy | Um projeto ou módulo por camada, com o compilador barrando dependências |

---

## 9. Nomes

Padrões de nome das peças. Ajuste à convenção da linguagem (maiúsculas, prefixo `I` de interface só onde for
costume, sufixos usuais).

| Peça | Padrão | Exemplo |
|---|---|---|
| Entidade | substantivo singular | `Account` |
| Policy / compartilhada | `<Entidade>Policy` / `<Conceito>Policy`, com `IsValid<Campo>` | `AccountPolicy.IsValidUsername`, `EmailPolicy` |
| Exceção base / específica | `<Contexto>Exception` / `<Problema>Exception` | `LoginException`, `WrongCredentialsException` |
| Contrato de repositório / implementação | `I<Entidade>Repository` / `<Entidade>Repository` | `IAccountRepository` |
| Command / DTO | `<Ação><Entidade>Command` / `<Entidade>DTO` | `CreateAccountCommand`, `AccountDTO` |
| Service / manager | `<Entidade>Service` / `<Nome>Manager` | `AccountService`, `LoginManager` |
| Tela | `I<Tela>View`, `<Tela>Controller` e a view da plataforma | `ILoginView`, `LoginController` |
