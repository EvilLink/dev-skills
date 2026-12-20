# Regras: commit, branch e PR

**Para:** ler ao sugerir um commit, criar uma branch ou abrir uma PR. Vale direto deste skill: não é copiado para o
projeto. O lançamento de uma versão (`release/` e `hotfix/`) está em
[versions-and-release.md](versions-and-release.md).

## Nada no versionamento sem consultar o usuário

**Nunca troque, crie ou apague branch, faça commit, dê push, abra ou mescle PR, nem crie tag ou Release sem consultar o
usuário antes.** Vale para qualquer sistema de versionamento (Git, Mercurial, SVN...) e qualquer serviço que hospede o
repositório (GitHub, GitLab, Bitbucket, Azure DevOps...), por comando, API, site ou integração, e para toda ação que
altere o repositório, local ou remoto, inclusive as que parecem inofensivas (`git switch` com tudo commitado, apagar uma
branch já mesclada, `git stash`). Sem consultar, só as de leitura, como `git status`, `git log`, `git diff` e
`git branch --show-current`. Os comandos deste arquivo são do Git; em outro sistema, vale o equivalente (a PR é a *merge
request* do GitLab, por exemplo).

Consultar é dizer o que vai ser feito e em qual branch, e esperar a resposta. O "ok" para implementar um item não
autoriza nada no versionamento, e o "ok" para uma ação não vale para a seguinte: se o passo não estava no caminho apresentado,
pergunte de novo.

## Sugerir o commit e perguntar quem faz

A IA sugere o commit e **pergunta quem faz: ela ou o usuário**. Antes de sugerir, confira o `git status`, a branch
atual e o `git log`, para a mensagem cobrir tudo o que entra no commit (inclusive o que ficou de sessões anteriores) e
não repetir o que já foi commitado.

A sugestão tem sempre, nesta ordem:

1. **A mensagem**, no formato abaixo, e os arquivos que entram (e os alterados que ficam de fora, com o motivo).
2. **O melhor caminho**, de onde o repositório está até a PR: em que branch commitar (a atual ou uma nova, com o nome),
   se já é hora do push e se abre PR, e para qual branch. Com os comandos prontos, quem quer que os rode.
3. **A pergunta:** "Quem faz: eu ou você?"

| Onde o repositório está | Melhor caminho |
|---|---|
| Na `develop` ou na `main` | Criar a branch de trabalho a partir da `develop`, commitar nela, push e PR para a `develop`. `git switch -c <tipo>/<nome>` leva junto o que ainda não foi commitado |
| Numa branch de trabalho do mesmo assunto | Commit e push nela. Abrir a PR quando o assunto estiver pronto; se ela já existe, o push a atualiza |
| Numa branch de trabalho de outro assunto | Criar outra branch a partir da `develop`. Se a mudança depende do que ainda não foi mesclado, avise e recomende mesclar a primeira antes |
| Numa `release/vX.Y.Z` ou `hotfix/vX.Y.Z` | Commit e push nela, e PR para a `main` ([versions-and-release.md](versions-and-release.md)) |
| Sem repositório remoto | Branch e commit; push e PR ficam para quando houver remoto |

- **Se for a IA:** ela faz só o caminho apresentado, e a resposta vale só para aquele commit. Adicione os arquivos pelo
  nome (nunca `git add .`), confira que nenhum segredo entra e, no fim, informe o hash, a branch e o link da PR. Se um
  comando falhar ou houver conflito, pare e pergunte.
- **Se for o usuário:** a IA não roda nada; os comandos e a mensagem da sugestão bastam para ele seguir.
- **Merge da PR, tag e Release** seguem a mesma regra, cada um com a sua pergunta, na hora dele: o "ok" para o commit
  ou para a PR não os inclui. Ao perguntar, diga o que a ação dispara (o merge na `main` pode lançar a versão pelo
  workflow).
- **Só com pedido explícito do usuário:** `push --force`, reescrever commit já enviado e apagar branch não mesclada.

## Branches

```
<tipo>/<nome>  →  develop  →  release/vX.Y.Z  →  main  →  (volta para a) develop
                              hotfix/vX.Y.Z   →  main  →  (volta para a) develop
```

- **Ninguém commita direto na `develop` nem na `main`**, nem um ajuste de uma linha: toda mudança nasce numa branch de
  trabalho, criada da `develop`, e volta para ela por **PR**. Depois do merge, a IA sugere apagar a branch e
  pergunta antes.
- **Uma branch por assunto:** um item do plano, ou itens seguidos que só fazem sentido juntos. O registro do item
  (plano, histórico, avanço) vai na mesma branch que ele.
- **Nome:** `<tipo>/<nome>`, em português, minúsculas, sem acento e com hífen, em poucas palavras
  (`feat/arquivo-morto-formulario`). Os IDs do plano vão no título do commit e da PR, não no nome da branch.
- **Repositório novo ou sem `develop`:** o primeiro commit do repositório vai na `main`; a partir dele, proponha criar
  a `develop` antes da primeira branch de trabalho.

| Tipo | Use para |
|---|---|
| `feat/` | Funcionalidade nova ou mudança no que o sistema faz |
| `fix/` | Correção de erro que pode esperar a próxima versão (o que não pode esperar é `hotfix/`) |
| `refactor/` | Reorganizar o código sem mudar o comportamento |
| `perf/` | Melhorar o desempenho sem mudar o comportamento |
| `style/` | Formatação do código (espaços, ordem de imports). Aparência de tela é `feat/` ou `fix/` |
| `test/` | Só testes: criar, corrigir ou reorganizar |
| `docs/` | Só documentação |
| `build/` | Build, empacotamento e dependências |
| `ci/` | Workflows e automações do repositório |
| `chore/` | Manutenção que não cabe nos outros tipos (`.gitignore`, configuração do editor) |
| `revert/` | Desfazer uma mudança já mesclada |

Mudança que cabe em mais de um tipo leva o do objetivo principal: funcionalidade com testes e documentação é `feat/`.
`release/` e `hotfix/` são só do lançamento.

## Mensagem de commit

- **Título:** `<COMMIT_PREFIX> <IDs>: <resumo>` para itens do plano (`Migração F6-12: arquivo morto do formulário`);
  `<Assunto>: <resumo>` para o que está fora dele (`Workflow de lançamento: conferir versão na PR e notas do
  CHANGELOG`). Em português, resumo começando em minúscula, sem ponto final e **com no máximo 70 caracteres** (para não
  quebrar nem truncar no `git log`). Vários itens: liste os IDs e use intervalo quando forem seguidos
  (`Migração F4-01 a F4-04, F4-13: ...`). O tipo da branch (`feat`, `fix`) não entra no título.
- **Corpo:** várias linhas, uma por mudança relevante (o que entrou, mudou ou saiu). A mensagem sempre tem título
  e corpo.
- **Sem `Co-Authored-By` nem outra linha de atribuição.** É preferência do usuário e vale mesmo que a ferramenta da
  IA peça a atribuição.

```
Migração F2-03: conexão do banco em JSON

- Conexão lida de data/database.json, fora do código
- Modelo versionado em data/database.example.json; o .gitignore ignora o resto de data/
- MIGRATION.md, MIGRATION-HISTORY.md e MIGRATION-PROGRESS.md atualizados
```

## PR

- **Título** no mesmo formato do título do commit; com vários commits, um que resuma todos.
- **Descrição** pelo modelo de PR do projeto ([../repository.md](../repository.md), seção 5), só com o que foi feito e
  validado de verdade.
- **Destino:** `develop` para as branches de trabalho; `main` só para `release/` e `hotfix/`.
