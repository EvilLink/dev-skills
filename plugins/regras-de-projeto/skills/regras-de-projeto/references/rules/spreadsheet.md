# Regras: planilhas de avanço

**Para:** ler quando o usuário pedir algo de uma planilha: a de um plano (`<PLAN>-PROGRESS.xlsx`) ou a do projeto inteiro
(`<DOCS>PROGRESS.xlsx`). As duas são opcionais. Vale direto deste skill: não é copiado para o projeto. O PROGRESS.md de
cada planilha guarda só os dados dela, no "Mapa da planilha" ([../documents.md](../documents.md), seções 8 e 13).

## Regras da planilha

- **Nada na planilha sem o usuário pedir.** A IA a **oferece uma vez**, porque o usuário pode não saber que ela
  existe: a do plano, ao criar o plano; a do projeto inteiro, na montagem do primeiro. Aceitar a oferta vale como
  pedido. Depois disso, a IA não a cria, não a atualiza e não volta a oferecer. Um pedido vale para aquela vez. Como
  os dias que faltam entram todos juntos, nada se perde entre um pedido e outro.
- **Na planilha que já existe, a IA só mexe pelo `progress_spreadsheet.py`**, que muda as células dos números e deixa
  o resto como está. Nunca por outra biblioteca ou por um script próprio, que podem perder gráficos e formatação.
- **O usuário faz nela o que quiser:** formatar, criar colunas, gráficos e abas, ou digitar os números à mão.
- **Renomear a pedido do usuário** é outra coisa: `git mv`, que mantém o arquivo idêntico.

| Planilha | Criar | Atualizar |
|---|---|---|
| De um plano | `progress_spreadsheet.py --create` | `progress_spreadsheet.py --update`, ou à mão |
| Do projeto inteiro | Pelo [modelo](#criar-a-planilha-geral) | À mão |

## A planilha de um plano

A mesma para todo plano, com zero no que ele não usa. O que cada número quer dizer está em [counting.md](counting.md).

- **Aba "Avanço total":** uma linha por fase, com os itens, as cinco situações e o % resolvido; o Total; a célula de
  conferência com a outra aba; e dois gráficos, o status dos itens e o % resolvido por fase.
- **Aba "Avanço por dia":** uma linha por dia de trabalho, em três grupos: a situação dos itens, o plano todo (total, em
  aberto e % resolvido), os dois com a variação em colunas próprias, e os outros dados (fases prontas, pendências e
  revisões). Quatro gráficos: % resolvido × % de fases prontas; em aberto e cancelados; status dos itens; feitos, itens
  novos e revisões.

Nos gráficos, cada situação tem sempre a mesma cor: verde para feitos, cinza para pendentes, amarelo para bloqueados,
azul-claro para adiados e vermelho para cancelados.

Convenção de cores da fonte, nas duas planilhas:

| Cor | Significado | O que fazer |
|---|---|---|
| Azul | Valor que vem do PROGRESS.md | Digitar |
| Preto ou cinza | Fórmula | Não mexer |

O zero aparece como `-`, a variação fica vazia quando nada mudou, e `—` é a do primeiro dia. Cada coluna do Avanço por dia
do PROGRESS.md vai para estas colunas azuis da aba:

| Coluna da tabela | Colunas da planilha |
|---|---|
| Data | `B` |
| Feitos, Pendentes, Bloqueados, Adiados, Cancelados | `C`, `E`, `G`, `I`, `K` |
| Fases prontas | `S` / `T` |
| Pendências | `V` / `W` |
| Revisões | `Y` |

## Mapa da planilha

Cada planilha criada tem, no PROGRESS.md dela (seção "Planilha"), uma tabela com os dados que só ela tem: as abas, as
linhas de cada parte (ex.: as fases nas linhas 7 a 15), a célula de conferência, o nome da tabela do Excel da aba
diária e as colunas próprias, além das do modelo. Quem cria a planilha, ou acrescenta uma coluna a ela, atualiza o mapa.
O passo a passo de quem preenche à mão usa os endereços de lá.

## Atualizar com o script

Só quando o usuário pedir.

1. Peça ao usuário que feche a planilha, se ela estiver aberta no Excel, e rode
   `progress_spreadsheet.py --plan <PLAN> --update`. O script confere a contagem com a última linha do Avanço por dia e,
   se não baterem, para.
2. Diga o que mudou: os dias acrescentados e os corrigidos, como o script informa.

O script põe no Avanço total a contagem do `<PLAN>.md` e, no Avanço por dia, a tabela do `<PLAN>-PROGRESS.md`: corrige os
dias que diferem, acrescenta os que faltam e estende os gráficos e as fórmulas que cobrem todos os dias. Células em que
o usuário pôs uma fórmula, colunas dele, outras abas e formatação ficam como estão. As fórmulas são recalculadas
quando a planilha é aberta no Excel.

Quando algo não é como no modelo, ele para **sem gravar nada** e diz o que fazer. O que o usuário resolve no Excel:

- **Planilha do formato antigo** (criada até 23/12/2026, com colunas como "Resolvidos (atual)"): renomeie-a e peça outra,
  com o `--create`. Os dias voltam todos, do PROGRESS.md; o que o usuário formatou ou criou na antiga não passa para a
  nova.
- **Fase nova:** insira uma linha **entre** as fases da aba "Avanço total" (não depois da última, para as somas e os
  gráficos a incluírem), copie nela a linha de cima e troque o nome por `F4 — <nome>`. A ordem das linhas não importa: o
  script acha cada fase pelo ID.
- **Dia faltando no meio:** insira a linha no lugar certo da tabela e digite só a data.
- **Outra tabela ou comentário abaixo da tabela diária:** insira no fim da tabela as linhas que ele pedir, em branco.

## Passo a passo de quem preenche à mão

O roteiro do usuário, quando ele prefere digitar ou quando a planilha não é a do script. Vale para a de um plano e para a
do projeto inteiro.

1. **Rode o script**, se quiser conferir os números antes de copiar: `count_progress.py --plan <PLAN> --read`
   (planilha do plano) ou `--all --read` (planilha geral), com `--date AAAA-MM-DD` para rotular outro dia. Ele imprime os
   valores das duas abas e confere a linha do dia do PROGRESS.md. O script sempre conta o **estado atual** dos arquivos
   (`--date` só define o dia da linha).
2. **Aba "Avanço total":** troque a data e reescreva as colunas azuis das linhas do mapa, copiando do Avanço total do
   PROGRESS.md.
3. **Aba "Avanço por dia":** se já existe a linha do dia, corrija; senão, **insira** uma linha nova no fim da tabela
   (ver as armadilhas) e preencha só as colunas azuis.
4. **Confira:** a célula de conferência do mapa tem de mostrar **OK**. "Divergente" = algum número digitado está
   diferente entre as duas abas; "Sem linha do dia" = falta, na aba diária, a linha da data da aba "Avanço total".
5. **Confira contra o PROGRESS.md:** total e percentuais da planilha iguais aos das tabelas de avanço.

Armadilhas:

- **Inserir, não digitar por cima.** Abaixo da tabela diária ficam as notas e os gráficos. Use clique direito na
  última linha → **Inserir → Linhas da tabela abaixo**: isso empurra notas e gráficos e copia as fórmulas.
- **Gráficos com intervalo fixo** precisam ser estendidos depois de inserir uma linha: confira se as séries incluíram
  o dia novo.
- **Data como data.** A data das duas abas precisa ser igual e do tipo data, e não texto; o `XLOOKUP` não acha texto.
- **A variação depende da linha de cima.** Uma linha antiga errada estraga a seguinte: corrija a antiga primeiro.

## Criar a planilha de um plano

Só quando o usuário pedir. A planilha fica no repositório, na pasta do plano, e o script só usa a biblioteca padrão do
Python.

1. Rode `count_progress.py --plan <PLAN> --read`: tem de dar "Confere", sem avisos, com o `--date` da última linha do
   Avanço por dia, se ela não for de hoje.
2. Rode `progress_spreadsheet.py --plan <PLAN> --create`. O título das abas vem do `<PLAN>-PROGRESS.md`; o
   `--title "<título>"` o troca. A planilha já sai com os números de todos os dias, a conferência entre as abas e os
   gráficos. Se ela já existe, o script para: nunca a apague para criar de novo sem o usuário pedir.
3. Crie a seção "Planilha" no `<PLAN>-PROGRESS.md`, com o "Mapa da planilha" ([../documents.md](../documents.md), seção
   8): as fases começam na linha 7 da aba "Avanço total", o Total fica logo abaixo da última, a célula de conferência é a
   da coluna `C` três linhas abaixo do Total, e a tabela do Excel é a `tblAvancoDia`.
4. Atualize o `<DOCS>INDEX.md` (`Existe?` → `Sim` com link para `[Planos](#planos)` em "Onde está cada assunto", e o link
   `[<PLAN>-PROGRESS.xlsx](plans/<PLAN>/<PLAN>-PROGRESS.xlsx)` na seção do plano).

## Criar a planilha geral

A planilha do projeto inteiro, `<DOCS>PROGRESS.xlsx`. Por padrão o projeto não tem: ofereça-a na montagem do
primeiro plano. Ela não tem script: a IA a cria **uma vez**, só quando o usuário pede, pelo skill de
planilhas (`.xlsx`), se disponível, ou por script Python com `openpyxl` (com o comando aprovado na proposta), e depois
não mexe mais nela. Modelo:

- **Aba "Avanço total":** data do retrato em `C4` (data de verdade, não texto); uma linha por plano, numa tabela do
  Excel, com `B` Plano, `C` Status, `D` Itens, `E` Resolvidos e `F` Bloqueados em azul, e `G` % resolvido em
  fórmula; a linha Total em fórmula; abaixo da tabela, "Pendências gerais" e "Pontos em aberto" em azul; células de
  conferência que procuram a linha da data de `C4` na outra aba (`XLOOKUP`) e mostram **OK**, "Divergente" ou "Sem
  linha do dia"; um gráfico de barras do % resolvido por plano. Plano novo entra como linha inserida na tabela, e as
  fórmulas do total já o cobrem.
- **Aba "Avanço por dia":** uma tabela do Excel, `tblProjeto`, **só acrescentada**, com `B` Data, `D`/`E` Projeto
  (resolvidos e itens), `H` Pendências gerais e `I` Pontos em aberto em azul; `C` No dia (resolvidos menos os da
  linha de cima), `F` % e `G` Δ em pontos percentuais (`—` na primeira linha) em fórmula; notas "Como usar" e, abaixo,
  os gráficos: a linha do % do projeto e as colunas de pendências gerais e pontos em aberto. Sem colunas por plano.
- Com a planilha criada, configure o `GENERAL_SHEET` do `<DOCS>progress_config.py` (criando o arquivo, se ele não existir;
  modelo em [../documents.md](../documents.md), seção 15), para a saída do `--all` dizer onde digitar cada valor, troque a
  seção "Planilha" do `<DOCS>PROGRESS.md` pelo "Mapa da planilha" e atualize o `<DOCS>INDEX.md` (`Existe?` → `Sim` e o link
  `[PROGRESS.xlsx](PROGRESS.xlsx)` em "Onde está cada assunto" e em "Comuns").
