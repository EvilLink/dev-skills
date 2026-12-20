# Regras: versões e lançamento

**Para:** ler ao preparar ou lançar uma versão, ou ao montar o workflow de lançamento. Vale direto deste skill: não é
copiado para o projeto. O `CHANGELOG.md` do projeto tem só as versões (modelo em [../repository.md](../repository.md),
seção 3); os dados do projeto que o lançamento usa (a fonte da versão e o workflow) estão nos "Dados do projeto" do
`<DOCS>INDEX.md`.

## Branches e versões

- **Branches do lançamento:** a `main` só recebe PR de `release/vX.Y.Z` (criada da `develop`) ou de `hotfix/vX.Y.Z`
  (criada da `main`). Depois do lançamento, a `main` volta para a `develop`. O fluxo inteiro e as branches de trabalho
  (`feat/`, `fix/`...), que chegam à `develop` por PR, estão em [commits.md](commits.md#branches).
- **Versão:** SemVer (`MAIOR.MENOR.CORREÇÃO`), com uma única fonte da verdade: o arquivo de projeto ou de pacote que a
  ferramenta de build lê ("Fonte da versão", nos "Dados do projeto"). Ela só sobe na branch `release/vX.Y.Z` ou
  `hotfix/vX.Y.Z`.

## Como lançar uma versão

O roteiro de quem lança. Cada passo que muda arquivo segue [item-flow.md](item-flow.md). Pedir o lançamento já é pedir
o roteiro: em branch, commit, push, PR, merge, tag e Release, a IA diz o próximo passo e pergunta quem faz
([commits.md](commits.md)). Com workflow de lançamento, a tag e a Release são dele, e quem autoriza o merge na `main` autoriza o lançamento: diga isso ao perguntar.

1. Crie a branch `release/vX.Y.Z` a partir da `develop` (correção urgente: `hotfix/vX.Y.Z` a partir da `main`).
2. Nela, atualize:
   - a versão na fonte da versão do projeto;
   - a seção `## [X.Y.Z] - AAAA-MM-DD` do `CHANGELOG.md`, com as mudanças relevantes desde a última versão: as entradas
     do `<DOCS>HISTORY.md` **e** do `<PLAN>-HISTORY.md` de cada plano, mais o que já estiver em "Não lançado";
   - o badge de versão no `README.md`;
   - se a versão estava no `<DOCS>ROADMAP.md`, apague a seção dela de lá (o que saiu fica no CHANGELOG;
     [roadmap.md](roadmap.md)).
3. Abra a PR para a `main`. O workflow de lançamento confere a branch, a versão (maior que a última tag), a seção do
   CHANGELOG, o badge e o build. Nada é lançado na PR.
4. Mescle a PR. O workflow gera os artefatos de distribuição, cria a tag `vX.Y.Z` e a Release com as notas da seção.
5. Leve a `main` de volta para a `develop`, por PR, para a versão e o CHANGELOG seguirem juntos.

Projeto sem workflow de lançamento: os passos 3 e 4 viram "abra a PR, mescle e crie a tag `vX.Y.Z` e a Release com as
notas da seção". Os títulos das seções seguem o formato `## [X.Y.Z] - AAAA-MM-DD`: o workflow acha as notas da versão
por ele.

## Workflow de lançamento

Não há arquivo pronto: o workflow depende da linguagem, do build e do que o projeto entrega. Monte-o a partir das
regras abaixo, olhando a estrutura do repositório onde ele vai ficar. É um arquivo novo: proponha antes (o que ele
confere, o que gera, o que fica de fora) e crie só com o "ok" do usuário.

### Antes de montar, descubra no repositório

- **A fonte da versão:** o arquivo de projeto ou de pacote que a ferramenta de build lê (`package.json`,
  `pyproject.toml`, `Cargo.toml`, `pom.xml`, `build.gradle`...). Se a linguagem não tiver um (há casos em que a
  versão é só a tag), proponha um arquivo `VERSION` na raiz.
- **Build e testes:** os comandos que o projeto já usa (README, AGENTS.md, <CONVENTIONS>, scripts do gerenciador
  de pacotes, Makefile, CI existente). Não invente comando: se não achar, pergunte.
- **O que o projeto entrega:** executável por sistema operacional, pacote publicado num registro, site implantado
  ou nada para baixar. Isso decide o job de build e os anexos da Release.
- **Plataformas:** para quais sistemas e arquiteturas o projeto distribui. Vira a matriz do build.
- **Workflows que já existem** em `.github/workflows/`: aproveite o que já roda build e testes, em vez de duplicar.
- **Segredos:** se publicar exigir token (registro de pacotes, hospedagem), quem cadastra o segredo no GitHub é o
  usuário; o workflow só o referencia pelo nome.

### Gatilhos e permissões

- Roda em **PR para a `main`**, que só confere e não lança nada, e em **push na `main`** (o merge da PR), que lança.
- Permissão padrão só de leitura. Escrita (`contents: write`) só no job que cria a tag e a Release.
- Uma execução por branch de cada vez, sem cancelar a que já está rodando.
- O job que confere a versão baixa o histórico com as tags (no checkout, `fetch-depth: 0`), para comparar versões.

### Job 1: conferir a versão (na PR e no push)

Nesta ordem. Cada falha termina com uma mensagem em português dizendo o que corrigir.

1. Ler a versão da fonte da verdade, no formato `X.Y.Z`. Pré-lançamento (`1.0.0-beta.1`) só se o projeto usar;
   combine com o usuário.
2. Se a tag `vX.Y.Z` já existe: no push, a versão já foi lançada, e o workflow termina sem erro e sem lançar nada;
   na PR, é erro ("suba a versão").
3. Se já houver tag `vX.Y.Z` anterior, a versão precisa ser maior que a da última tag, comparando como versão e não
   como texto (`1.10.0` é maior que `1.9.0`). Na primeira release do repositório (sem tags ainda), este passo passa
   direto.
4. Na PR, a branch de origem precisa ser `release/vX.Y.Z` ou `hotfix/vX.Y.Z`, e a versão no nome da branch precisa
   ser a mesma da fonte da verdade.
5. O `CHANGELOG.md` precisa ter a seção `## [X.Y.Z]`.
6. Se o README tiver o badge de versão, ele precisa mostrar a versão nova.

O job entrega aos outros a versão e se ela é nova.

### Job 2: build (só se a versão for nova)

- Usa os comandos de build e testes do projeto. Na PR, confere que tudo passa; no push, gera os artefatos de
  distribuição.
- Uma entrada na matriz para cada plataforma que o projeto distribui.
- Confere que configuração local e segredos (`data/`, `.env`, chaves) não foram para o pacote, e falha se foram.
- Nome dos pacotes: `<App>-vX.Y.Z-<plataforma>`, com a extensão do formato (`.zip`, por exemplo).
- Guarda os artefatos para o job seguinte só no push.
- Projeto que não entrega nada para baixar (biblioteca, site): o job só roda build e testes. Publicar no registro
  ou implantar é um passo à parte, que só entra com confirmação do usuário.

### Job 3: tag e Release (só no push e com versão nova)

- Separa as notas da versão: o texto da seção `## [X.Y.Z]` do CHANGELOG.md até a próxima seção `## [`.
- Cria a tag `vX.Y.Z` no commit do merge e a Release com o nome `vX.Y.Z`, as notas como texto e os artefatos
  anexados.
- Se o projeto gera artefatos, a falta de qualquer um deles é erro. Se não gera, a Release sai sem anexos.

### Como escrever o arquivo

- Caminho `.github/workflows/release.yml`, com `name: Lançamento`.
- Um comentário no topo dizendo o que o workflow faz na PR e no push, de onde vem a versão e onde está o passo a
  passo ("Como lançar uma versão", no skill `regras-de-projeto`).
- Com o arquivo criado, registre o caminho dele em "Workflow de lançamento", nos "Dados do projeto" do `INDEX.md`.
- Nomes de jobs e passos em português.
- Actions oficiais (`actions/...`) fixadas pela versão principal; de terceiros, pelo SHA do commit, com a versão
  num comentário ao lado.
- Depois de criar, lembre o usuário de proteger a `main` no GitHub, exigindo que as conferências passem antes do
  merge ("Require status checks to pass"). Isso ele faz nas configurações do repositório.
- Diga que o workflow ainda não foi executado: a primeira PR de `release/vX.Y.Z` é o teste das conferências, e o
  primeiro merge, o da Release.
