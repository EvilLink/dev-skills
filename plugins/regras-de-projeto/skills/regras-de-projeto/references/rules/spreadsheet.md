# Regras: planilhas de avanço

**Para:** ler se o projeto tiver ou quiser uma planilha: a de um plano (`<PLAN>-PROGRESS.xlsx`, módulo C) ou a do
projeto inteiro (`<DOCS>PROGRESS.xlsx`). Vale direto deste skill: não é copiado para o projeto. O PROGRESS.md de cada
planilha guarda só os dados dela, no "Mapa da planilha" ([../documents.md](../documents.md), seções 8 e 13). As partes
"Criar a planilha" e "Criar a planilha geral" são só para quando o usuário pede.

## Regras da planilha

- **A planilha é do usuário: só ele a preenche e altera.** A IA nunca edita o conteúdo dela nem a regrava por
  biblioteca, que pode perder gráficos e formatação. O usuário decide o que fazer e onde fazer: copia os números do
  PROGRESS.md quando quiser, pelo passo a passo abaixo, e a saída do script diz em que célula digitar cada um.
- **Renomear a pedido do usuário** é outra coisa: `git mv`, que mantém o arquivo idêntico.

Convenção de cores da fonte, nas duas planilhas:

| Cor | Significado | O que fazer |
|---|---|---|
| Azul | Valor que vem do PROGRESS.md | Digitar |
| Preto | Fórmula | Não mexer |
| Cinza (`—`) | Não se aplica | Deixar |

Na planilha de um plano, cada coluna do Avanço por dia vai para estas colunas azuis da aba "Avanço por dia" (no
modelo; o "Mapa da planilha" diz se a planilha do projeto difere):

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
diária e as colunas próprias, além das do modelo (ex.: um "% resolvido" ou totais fora do bloco principal). Quem cria
a planilha, ou acrescenta uma coluna a ela, atualiza o mapa. O passo a passo abaixo usa os endereços de lá.

## Passo a passo de quem preenche

O roteiro do usuário. Vale para a planilha de um plano e para a do projeto inteiro.

1. **Rode o script**, se quiser conferir os números antes de copiar: `<PY> <DOCS>count_progress.py --plan <PLAN>`
   (planilha do plano) ou `--all` (planilha geral), com `--date AAAA-MM-DD` para rotular outro dia. Ele imprime os
   valores azuis das duas abas, com as células quando o script está configurado, e confere a linha do dia do
   PROGRESS.md. O script sempre conta o **estado atual** dos arquivos (`--date` só define o dia da linha); só lê,
   não altera nada.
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

## Criar a planilha

A planilha de um plano. A IA cria a planilha **uma vez**, só quando o usuário pede, e depois não mexe mais nela. Use o
skill de planilhas (`.xlsx`), se o agente tiver um, ou um script Python com `openpyxl` (com o comando aprovado na
proposta, como manda [item-flow.md](item-flow.md)), porque ela fica no repositório, ao lado dos documentos. Modelo (o
do Sistema Exemplo):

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
- Com a planilha criada, configure as células azuis no script (`DATE_CELL`, `TOTAL_COLUMNS`, `DAILY_COLUMNS` de
  `CONFIGS["<PLAN>"]`, em [counting.md](counting.md)), para a saída dizer onde digitar cada valor, escreva o "Mapa da
  planilha" no `<PLAN>-PROGRESS.md` e atualize o `<DOCS>INDEX.md` (`Existe?` → `Sim` com link para `[Planos](#planos)`
  em "Onde está cada assunto", e o link `[<PLAN>-PROGRESS.xlsx](plans/<PLAN>/<PLAN>-PROGRESS.xlsx)` na seção do plano).

## Criar a planilha geral

A planilha do projeto inteiro, `<DOCS>PROGRESS.xlsx`. Por padrão o projeto não tem: na montagem do primeiro plano,
pergunte ao usuário se ele a quer. Como a do plano, a IA a cria **uma vez**, só quando o usuário pede, pelo skill de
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
- Com a planilha criada, configure o `GENERAL_SHEET` do script (`DATE_CELL`, `TOTAL_COLUMNS`, `DAILY_COLUMNS`; o
  exemplo está no comentário dele), para a saída do `--all` dizer onde digitar cada valor, troque a seção "Planilha"
  do `<DOCS>PROGRESS.md` pelo "Mapa da planilha" e atualize o `<DOCS>INDEX.md` (`Existe?` → `Sim` e o link
  `[PROGRESS.xlsx](PROGRESS.xlsx)` em "Onde está cada assunto" e em "Comuns").
