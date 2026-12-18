# Padrões de nomes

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
