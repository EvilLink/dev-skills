# Interface com o usuário

No padrão **MVP** (*Model-View-Presenter*; o *presenter* se chama **controller**):

- **View:** só exibe dados e repassa eventos. Não decide nada.
- **Controller:** decide. Lê a view, monta o command, chama a aplicação, trata as exceções esperadas e manda a view
  exibir o resultado. **Não conhece a biblioteca de interface.**
- **Model:** os commands e DTOs da aplicação.

Uma tela = três peças com o mesmo nome base: `I<Tela>View` (contrato), `<Tela>Controller` e a implementação da
view na biblioteca de interface. Controllers e contratos ficam **fora** da pasta da plataforma (ex.: `GUI/Windows`):
uma interface para outro sistema operacional só implementa as views.

**Pode usar:** interfaces dos services e managers, commands, DTOs e filtros; do Domain, só enums e exceções.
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

## Layout da tela

**Nenhum controle fica solto numa posição fixa.** Quem posiciona é o contêiner, com o que a biblioteca de interface do
projeto oferece:

1. **Cada parte da tela tem o seu contêiner**, encaixado num lado (topo, base, esquerda, direita) ou preenchendo o espaço
   que sobra.
2. **Campos, rótulos, botões e listas ficam dentro de um contêiner.** Ele alinha, e margem e preenchimento dão o espaço.
3. **Controles que se revezam no mesmo lugar** (ex.: a lista e o aviso de lista vazia) ficam no mesmo contêiner, os dois
   ocupando tudo.

| Tela | Em cima | No meio, com o espaço que sobra | Embaixo |
|---|---|---|---|
| Cadastro | Aviso, se houver | Campos | Botões |
| Tela de trabalho | Menu e filtros, se houver | Lista | Botões |

| Biblioteca | Encaixar | Organizar dentro |
|---|---|---|
| WinForms | `Dock` | `TableLayoutPanel`, `FlowLayoutPanel` |
| WPF | `DockPanel` | `Grid`, `StackPanel` |
| Web | CSS Grid | Flexbox, CSS Grid |

Assim, um controle novo empurra os outros em vez de cair em cima deles, e a tela acompanha a escala do monitor.

## Checklist: nova tela

- [ ] Contrato da view só com primitivos, DTOs e enums.
- [ ] Controller sem biblioteca de interface, sem entidade, sem acesso ao container.
- [ ] Services por escopo de operação; managers direto.
- [ ] Captura só da base do contexto; nada de captura genérica.
- [ ] Ações assíncronas com o indicador de ocupado ligado e desligado.
- [ ] Nenhum controle solto: cada parte da tela no seu contêiner.
- [ ] Outras telas abertas pelo navegador, pelo contrato.
- [ ] Permissões no controller e, de novo, no service.
- [ ] Code smells ([code-smells.md](code-smells.md)): a mesma escolha por tipo num lugar só, controller com um assunto só,
      nada repetido entre telas.
