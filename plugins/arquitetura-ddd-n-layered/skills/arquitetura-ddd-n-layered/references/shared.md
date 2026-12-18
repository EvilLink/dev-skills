# Shared

Utilitários usados por **mais de uma camada**. Escolha sempre a pasta mais restrita que atende.

- **Pode entrar:** funções puras e extensões sobre tipos da biblioteca padrão, sem regra de negócio.
- **Não pode:** depender de qualquer coisa além da biblioteca padrão (nada do projeto, nenhum pacote); ter regra de
  negócio (validar ou formatar e-mail e documentos é policy); estado global mutável; entrada e saída; textos de tela.
- **Teste rápido:** "isto faria sentido em qualquer outro sistema?" Se sim, é Shared. Se depende do negócio, é do
  Domain.
