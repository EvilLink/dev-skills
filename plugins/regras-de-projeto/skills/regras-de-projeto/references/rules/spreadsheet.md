# Regras: planilhas de avanço

**Para:** ler quando o usuário pedir algo de uma planilha: a de um plano (`<PLAN>-PROGRESS.xlsx`, módulo C) ou a do
projeto inteiro (`<DOCS>PROGRESS.xlsx`). Vale direto deste skill: não é copiado para o projeto. O PROGRESS.md de cada
planilha guarda só os dados dela, no "Mapa da planilha" ([../documents.md](../documents.md), seções 8 e 13).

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
| De um plano sem blocos, sem os módulos A e B e com `INITIAL_ITEMS` | `progress_spreadsheet.py --create` | `progress_spreadsheet.py --update`, ou à mão |
| De um plano com blocos, adiados ou pendências | Pelo [modelo](#modelo-com-blocos-adiados-e-pendências) | À mão |
| Do projeto inteiro | Pelo [modelo](#criar-a-planilha-geral) | À mão |

Convenção de cores da fonte, nas duas planilhas:

| Cor | Significado | O que fazer |
|---|---|---|
| Azul | Valor que vem do PROGRESS.md | Digitar |
| Preto | Fórmula | Não mexer |
| Cinza (`—`) | Não se aplica | Deixar |

Na planilha de um plano, cada coluna do Avanço por dia vai para estas colunas azuis da aba "Avanço por dia" (o "Mapa da
planilha" diz se a do projeto difere; na criada pelo script, os bloqueados ficam na `M`):

| Coluna da tabela | Colunas da planilha |
|---|---|
| Data | `B` |
| Plano inicial | `D` / `E` |
| Plano atual | `G` / `H` |
| Bloco principal, se houver (ex.: Lógica) | `J` / `K` |
| Em aberto ou Falta no bloco principal (o número de bloqueados) | `P` |
| Pendências (módulo A) | `Q` / `R` |

## Mapa da planilha

Cada planilha criada tem, no PROGRESS.md dela (seção "Planilha"), uma tabela com os dados que só ela tem: as abas, as
linhas de cada parte (ex.: as fases nas linhas 7 a 15), as células de conferência, o nome da tabela do Excel da aba
diária e as colunas próprias, além das do modelo (ex.: totais fora do bloco principal). Quem cria a planilha, ou
acrescenta uma coluna a ela, atualiza o mapa. O passo a passo de quem preenche à mão usa os endereços de lá.

## Atualizar com o script

Só quando o usuário pedir. Serve para toda planilha com a estrutura do modelo, inclusive as criadas antes da versão
3.0.0; se a estrutura for outra, o script diz o que falta e para.

1. Peça ao usuário que feche a planilha, se ela estiver aberta no Excel, e rode
   `progress_spreadsheet.py --plan <PLAN> --update`. O script confere a contagem com a última linha do Avanço por dia e,
   se não baterem, para.
2. Diga o que mudou: os dias acrescentados e os corrigidos, como o script informa.

O script põe no Avanço total a contagem do `<PLAN>.md` e, no Avanço por dia, a tabela do `<PLAN>-PROGRESS.md`: corrige os
dias que diferem, acrescenta os que faltam e estende os gráficos e as fórmulas que cobrem todos os dias. Células em que
o usuário pôs uma fórmula, colunas dele, outras abas e formatação ficam como estão. As fórmulas são recalculadas
quando a planilha é aberta no Excel.

Quando algo não é como no modelo, ele para **sem gravar nada** e diz o que fazer. O que o usuário resolve no Excel:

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
   valores azuis das duas abas, com as células quando elas estão no `progress_config.py`, e confere a linha do dia do
   PROGRESS.md. O script sempre conta o **estado atual** dos arquivos (`--date` só define o dia da linha).
2. **Aba "Avanço total":** troque a data e reescreva as colunas azuis das linhas do mapa, copiando do Avanço total do
   PROGRESS.md.
3. **Aba "Avanço por dia":** se já existe a linha do dia, corrija; senão, **insira** uma linha nova no fim da tabela
   (ver as armadilhas) e preencha só as colunas azuis.
4. **Confira:** as células de conferência do mapa têm de mostrar **OK**. "Divergente" = algum número digitado está
   diferente entre as duas abas; "Sem linha do dia" = falta, na aba diária, a linha da data da aba "Avanço total".
5. **Confira contra o PROGRESS.md:** total e percentuais da planilha iguais aos das tabelas de avanço.

Armadilhas:

- **Inserir, não digitar por cima.** Abaixo da tabela diária ficam as notas e os gráficos. Use clique direito na
  última linha → **Inserir → Linhas da tabela abaixo**: isso empurra notas e gráficos e copia as fórmulas.
- **Gráficos com intervalo fixo** precisam ser estendidos depois de inserir uma linha: confira se as séries incluíram
  o dia novo.
- **Data como data.** A data das duas abas precisa ser igual e do tipo data, e não texto; o `XLOOKUP` não acha texto.
- **"No dia" e "Δ" dependem da linha de cima.** Uma linha antiga errada estraga a seguinte: corrija a antiga primeiro.
- **Item adiado concluído (módulo B).** Um item adiado que vira `Feito` **continua** na coluna dos adiados da fase de
  origem e **não** entra nos resolvidos de lá; a conclusão entra só na linha da fase dos adiados. Assim o total não
  conta o item duas vezes. O script reconhece o item pela `<MARK>`, por isso a marca não sai da observação.

## Criar a planilha de um plano

Só quando o usuário pedir. A planilha fica no repositório, na pasta do plano.

### Com o script

Para plano sem blocos, sem os módulos A e B e com `INITIAL_ITEMS`. Só usa a biblioteca padrão do Python.

1. Rode `count_progress.py --plan <PLAN> --read`: tem de dar "Confere", sem avisos, com o `--date` da última linha do
   Avanço por dia, se ela não for de hoje.
2. Rode `progress_spreadsheet.py --plan <PLAN> --create`. O título das abas vem do `<PLAN>-PROGRESS.md`; o
   `--title "<título>"` o troca. A planilha já sai com os números de todos os dias, a conferência entre as abas e quatro
   gráficos. Se ela já existe, o script para: nunca a apague para criar de novo sem o usuário pedir.
3. Siga "Depois de criar". Para o "Mapa da planilha": as fases começam na linha 7 da aba "Avanço total", o Total fica
   logo abaixo da última, a célula de conferência é a da coluna `C` três linhas abaixo do Total, e a tabela do Excel é a
   `tblAvancoDia`.

### Modelo com blocos, adiados e pendências

Para os outros planos: use o skill de planilhas (`.xlsx`), se o agente tiver um, ou um script Python com `openpyxl`,
com o comando aprovado na proposta ([item-flow.md](item-flow.md)). A IA a cria **uma vez**; depois, quem a preenche é
o usuário. O modelo é o do Sistema Exemplo:

- **Aba "Avanço total":** data do retrato em `C4` (data de verdade, não texto); uma linha por fase, com `D`
  Resolvidos, `E` Pendentes, `F` Bloqueados e `G` Adiados em azul, e `C` Itens, `H` Itens principais, `I` Principal
  resolvido, `J` % principal e `K` % resolvido em fórmula; os blocos (principal, adiados, fechamento, Total) em
  fórmula; e células de conferência que procuram a linha da data de `C4` na outra aba (`XLOOKUP`) e mostram **OK**,
  "Divergente" ou "Sem linha do dia"; gráficos por fase.
- **Aba "Avanço por dia":** uma tabela do Excel (`tbl...`), em que uma linha inserida copia as fórmulas, com `B` Data,
  `D`/`E` Plano inicial, `G`/`H` Plano atual, `J`/`K` bloco principal, `P` Bloqueados e `Q`/`R` Pendências em azul;
  "No dia", percentuais, Δ e em aberto em fórmula; notas "Como usar" abaixo da tabela; gráficos da evolução. A tabela
  é **só acrescentada**.
- Sem bloco principal, as colunas dele (`H` a `J` na primeira aba, `J`/`K` na segunda) saem — na segunda aba, as
  colunas seguintes se deslocam para a esquerda, e o `DAILY_COLUMNS` e o "Mapa da planilha" seguem as letras reais da
  planilha criada. Sem o módulo A, saem as de Pendências.

### Depois de criar

- Se o plano não tinha o módulo C, acrescente-o em "Módulos", nos "Dados do plano" do `<PLAN>.md`, e crie a seção
  "Planilha" no `<PLAN>-PROGRESS.md` ([../documents.md](../documents.md), seção 8).
- Planilha preenchida à mão: ponha as células azuis no `<DOCS>progress_config.py` (`DATE_CELL`, `TOTAL_COLUMNS`,
  `DAILY_COLUMNS` de `CONFIGS["<PLAN>"]`, em [counting.md](counting.md)), para a saída do `--read` dizer onde digitar cada
  valor. A que o script atualiza não precisa.
- Escreva o "Mapa da planilha" no `<PLAN>-PROGRESS.md`.
- Atualize o `<DOCS>INDEX.md` (`Existe?` → `Sim` com link para `[Planos](#planos)` em "Onde está cada assunto", e o link
  `[<PLAN>-PROGRESS.xlsx](plans/<PLAN>/<PLAN>-PROGRESS.xlsx)` na seção do plano).

## Criar a planilha geral

A planilha do projeto inteiro, `<DOCS>PROGRESS.xlsx`. Por padrão o projeto não tem: ofereça-a na montagem do
primeiro plano. Como a do plano, a IA a cria **uma vez**, só quando o usuário pede, pelo skill de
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
- Com a planilha criada, configure o `GENERAL_SHEET` do `<DOCS>progress_config.py` (o exemplo está no modelo dele,
  [../documents.md](../documents.md), seção 15), para a saída do `--all` dizer onde digitar cada valor, troque a seção
  "Planilha" do `<DOCS>PROGRESS.md` pelo "Mapa da planilha" e atualize o `<DOCS>INDEX.md` (`Existe?` → `Sim` e o link
  `[PROGRESS.xlsx](PROGRESS.xlsx)` em "Onde está cada assunto" e em "Comuns").
