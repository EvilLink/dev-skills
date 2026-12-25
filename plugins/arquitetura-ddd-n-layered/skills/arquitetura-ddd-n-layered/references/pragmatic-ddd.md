# Decisões deliberadas (DDD pragmático) e racional

## Decisões deliberadas

O Sistema Exemplo se afasta do DDD clássico em alguns pontos, para manter o sistema simples. Num projeto novo, **proponha
cada uma** ao usuário; as aceitas vão para a tabela "Decisões deliberadas" do `ARCHITECTURE.md`, com o motivo e o
"Não faça".

| Decisão | Motivo | Alternativa clássica, que fica de fora |
|---|---|---|
| **Modelo anêmico:** entidades sem regra de negócio; o service valida com as policies. Permitido método simples que só muda estado | Regras visíveis num lugar só, no caso de uso | Entidades ricas, com as invariantes dentro |
| **Valores de negócio em tipos simples** (e-mail e documento como texto), com a regra na policy do conceito | Banco, command e DTO usam o mesmo tipo, sem conversão, e a regra continua num lugar só | *Value Objects* |
| **Um repositório por entidade** persistida | Sem agregados com invariantes que justifiquem a fronteira | Repositório só por raiz de agregado |
| **Consultas compostas na aplicação** sobre a leitura que o repositório expõe (filtro, ordem, projeção para DTO), com um conjunto pequeno e combinado de operações do ORM | Sem um método de repositório para cada consulta | CQRS, serviços de consulta separados |
| **Gravação dentro do repositório**, a cada escrita | Casos de uso gravam, em geral, uma entidade por vez | Unit of Work. Gravação atômica de várias entidades: consulte o usuário |
| **Mapeamento central**, num lugar só, e só entidade → DTO | Mapeamentos aninhados reaproveitados; um arquivo para conferir | Um mapper por contexto; mapeamento de volta para entidade |
| **Camadas como pastas** de um projeto só | Projeto pequeno, um só deploy | Um projeto ou módulo por camada, com o compilador barrando dependências |

## Racional das decisões da arquitetura

Consulte antes de propor mudar ou simplificar um ponto desta arquitetura.

| Decisão | Motivo |
|---|---|
| Ordem de escrita na aplicação mantida em `policies → autorização → banco` | Falha rápido em entrada malformada com validações puras antes de consultar sessão/permissão, preservando o padrão do Sistema Exemplo. Descartado inverter para `autorização → policies` (decisão do usuário em 18/12/2026) |
| Code smells em arquivo próprio, com dez regras e a lista "Não conserte" | Foram analisados 62 smells (os 56 do catálogo de Jerzyk e Madeyski, que incluem os 24 do Fowler, e os 6 de Aniche e outros para MVC), com medição no código do Sistema Exemplo. Entraram só os que a skill ainda não barrava e cujo conserto depende das camadas. Ficaram de fora os de estilo, gosto e comentário. A lista existe porque uma IA caçando smells desfaria as decisões deliberadas (decisão do usuário em 24/12/2026) |
| Sinais de 40 linhas por método e de 10 métodos por contrato de service | Calibrados no Sistema Exemplo: pegavam 5 de cerca de 1.160 métodos (com 30 linhas, seriam 19) e 2 contratos (decisão do usuário em 24/12/2026) |
| Um método por lista, com filtro (`<Entidade>Filter`) | Valia antes um método por campo (`Get<Entidades>By<Campo>`) e um `GetAll<Entidades>`. No Sistema Exemplo, 23 métodos criados por esse padrão saíram ainda sem uso, e eles não combinavam critérios (decisão do usuário em 24/12/2026) |
| Excluir fora do contrato genérico de repositório | Valia antes o genérico com excluir: só a convenção impedia apagar uma entidade que nunca pode ser apagada (decisão do usuário em 24/12/2026) |
| Nenhum controle solto na tela: tudo em contêineres encaixados | Com posição fixa, cada controle novo (um menu, um filtro) obriga a mover os outros à mão, e a tela não acompanha a escala do monitor (decisão do usuário em 25/12/2026) |
| Trecho no `AGENTS.md` do projeto que manda carregar este skill antes de mexer em qualquer camada | As regras de code smells valem direto daqui e não são copiadas: sem o trecho, a IA só as via se carregasse o skill por conta própria. Sem o skill, ela avisa e segue o `ARCHITECTURE.md`, em vez de parar, porque ele já tem o principal (decisão do usuário em 25/12/2026) |
| Separação desta arquitetura em skill própria (`arquitetura-ddd-n-layered`) | Permite adotar a arquitetura DDD + N-Layered em qualquer projeto sem acoplá-la às regras de governança de repositório (`regras-de-projeto`), além de manter os arquivos separados por camada para leitura sob demanda pela IA (decisão do usuário em 18/12/2026) |
