# Infraestrutura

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

## Checklist: nova entidade persistida

- [ ] Em que banco ou schema ela fica? Atualize a tabela "Onde cada contexto é armazenado".
- [ ] Mapeamento com tamanhos das policies e nomes pela convenção.
- [ ] Referências a outro schema só por ID.
- [ ] Repositório com as navegações necessárias, implementando o contrato específico do Domain.
- [ ] Registro na injeção de dependência.
- [ ] Migration, **depois da confirmação do usuário**.
- [ ] Campos sensíveis marcados para a auditoria.
- [ ] Code smells ([code-smells.md](code-smells.md)): repositório sem regra de negócio e gravação comum num lugar só.
