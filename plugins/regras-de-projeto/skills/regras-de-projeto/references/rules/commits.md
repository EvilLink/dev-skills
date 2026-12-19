# Regras: mensagem de commit

**Para:** ler ao sugerir um commit. Vale direto deste skill: não é copiado para o projeto.

**O usuário faz o commit;** a IA sugere a mensagem. Antes, confira o `git status` e o `git log`, para a mensagem
cobrir tudo o que entra no commit (inclusive o que ficou de sessões anteriores) e não repetir o que já foi commitado.

- **Título:** `<COMMIT_PREFIX> <IDs>: <resumo>` para itens do plano (`Migração F6-12: arquivo morto do formulário`);
  `<Assunto>: <resumo>` para o que está fora dele (`Workflow de lançamento: conferir versão na PR e notas do
  CHANGELOG`). Em português, resumo começando em minúscula, sem ponto final e **com no máximo 70 caracteres** (para não
  quebrar nem truncar no `git log`). Vários itens: liste os IDs e use intervalo quando forem seguidos
  (`Migração F4-01 a F4-04, F4-13: ...`).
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
