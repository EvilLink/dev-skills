# Regras: planilhas de avanço

**Para:** ler quando o usuário pedir algo de uma planilha: a de um plano (`<PLAN>-PROGRESS.xlsx`, na pasta dele) ou a do
projeto inteiro (`<DOCS>PROGRESS.xlsx`). As duas são opcionais, e o `progress_spreadsheet.py` cria e atualiza as duas. Vale
direto deste skill: não é copiado para o projeto.

## Regras da planilha

- **Nada na planilha sem o usuário pedir.** A IA a **oferece uma vez**, porque o usuário pode não saber que ela
  existe: a do plano, ao criar o plano; a do projeto inteiro, na montagem do primeiro. Depois disso, não volta a oferecer
  a que não existe. A que existe, ela **pergunta no fim da sessão** se o usuário quer atualizar ([session.md](session.md),
  "Ao encerrar", passo 2), e não no registro de cada lote. Aceitar a oferta ou responder "sim" à pergunta vale como
  pedido; sem resposta, a planilha fica como está. Um pedido vale para aquela vez. Como os dias que faltam entram todos
  juntos, nada se perde entre um pedido e outro.
- **A IA só mexe nela pelo `progress_spreadsheet.py`**, que muda as células dos números e deixa o resto como está. Nunca por
  outra biblioteca ou por um script próprio, que podem perder gráficos e formatação.
- **O usuário faz nela o que quiser:** formatar, criar colunas, gráficos e abas, ou digitar os números à mão.
- **Renomear a pedido do usuário** é outra coisa: `git mv`, que mantém o arquivo idêntico.

## O que ela tem

Os números do PROGRESS.md, com gráficos. O que cada um quer dizer está em [counting.md](counting.md). O modelo é o mesmo nas
duas, com zero no que não se usa: a do plano tem uma linha por fase, e a do projeto, uma linha por plano. A do plano tem
ainda a aba "Avanço por fase".

- **Aba "Avanço total":** os itens, as cinco situações e o % resolvido de cada linha; o Total; a célula de conferência com o
  Avanço por dia; e dois gráficos, o status dos itens e o % resolvido por linha.
- **Aba "Avanço por dia":** uma linha por dia de trabalho, em três grupos: a situação dos itens, o plano ou o projeto todo
  (total, em aberto e % resolvido), os dois com a variação em colunas próprias, e os outros dados (fases prontas,
  pendências e revisões). Quatro gráficos: % resolvido × % de fases prontas; em aberto e cancelados; status dos itens;
  feitos, itens novos e revisões.
- **Aba "Avanço por fase"** (só na do plano): o % resolvido de cada fase em cada dia, com uma coluna por fase e, no fim, a do
  plano todo. A cor da célula diz o que falta na fase: verde, nada; cinza, itens que já dá para fazer; azul-claro, só os
  adiados; amarelo, uma decisão ou outro item. Embaixo, um gráfico pequeno por fase, com a linha do plano todo em cinza, para
  comparar, e cada ponto na cor daquele dia.

Nos gráficos, cada situação tem sempre a mesma cor: verde para feitos, cinza para pendentes, amarelo para bloqueados,
azul-claro para adiados e vermelho para cancelados. Nas células das duas primeiras abas, azul é o valor que vem do
PROGRESS.md, e preto ou cinza, o que é fórmula. O zero aparece como `-`, a variação fica vazia quando nada mudou, e `—` é a
do primeiro dia.

## Criar

Só quando o usuário pedir. A planilha fica no repositório, ao lado do PROGRESS.md dela, e o script só usa a biblioteca
padrão do Python.

1. Rode `count_progress.py --plan <PLAN> --read` (ou `--all --read`): tem de dar "Confere", sem avisos, com o `--date` da
   última linha do Avanço por dia, se ela não for de hoje.
2. Rode `progress_spreadsheet.py --plan <PLAN> --create` (ou `--all --create`). O título das abas vem do
   `<PLAN>-PROGRESS.md` ou, na do projeto, do nome da pasta dele; o `--title "<título>"` o troca. A planilha já sai com os
   números de todos os dias, a conferência entre as abas e os gráficos. Se ela já existe, o script para: nunca a apague
   para criar de novo sem o usuário pedir.
3. Crie a seção "Planilha" no PROGRESS.md dela ([../documents.md](../documents.md), seção 8).
4. Atualize o `<DOCS>INDEX.md`: `Existe?` → `Sim` em "Onde está cada assunto" e o link da planilha, na seção do plano ou em
   "Comuns".

## Atualizar

Só quando o usuário pedir ou responder "sim" à pergunta do fim da sessão.

1. Peça ao usuário que feche a planilha, se ela estiver aberta no Excel, e rode
   `progress_spreadsheet.py --plan <PLAN> --update` (ou `--all --update`). O script confere a contagem com o último dia do
   PROGRESS.md e, se não baterem, para.
2. Diga o que mudou: os dias acrescentados e os corrigidos, como o script informa.

O script põe no Avanço total a contagem dos itens e, nas outras abas, as tabelas do PROGRESS.md: corrige os dias que
diferem, acrescenta os que faltam e estende os gráficos e as fórmulas que cobrem todos os dias. Células em que o usuário pôs
uma fórmula, colunas dele, outras abas e formatação ficam como estão. As fórmulas são recalculadas quando a planilha é
aberta no Excel.

No Avanço por fase, a cor de cada célula é a da legenda, em cima da tabela: para trocar uma, troque-a lá. Se o usuário não
quiser essa aba, pode apagá-la, e as outras duas continuam sendo atualizadas.

Quando algo não é como no modelo, ele para **sem gravar nada** e diz o que fazer. O que o usuário resolve no Excel:

- **Fase ou plano novo:** a fase precisa de uma coluna e de um gráfico no Avanço por fase, então renomeie a planilha e peça
  outra, como no último item desta lista. Na planilha do projeto, ou na de um plano sem essa aba, insira uma linha **entre**
  as da aba "Avanço total" (não depois da última, para as somas e os gráficos a incluírem), copie nela a linha de cima e
  troque o nome pelo do plano ou por `F4 — <nome>`. A ordem das linhas não importa: o script acha cada uma pelo nome.
- **Dia faltando no meio:** insira a linha no lugar certo da tabela e digite só a data.
- **Outra tabela ou comentário abaixo de uma tabela de dias:** insira no fim dela as linhas que ele pedir, em branco.
- **Planilha que não é a deste modelo:** renomeie-a e peça outra, com o `--create`. Os dias voltam todos, do PROGRESS.md; o
  que o usuário formatou ou criou na antiga não passa para a nova.
