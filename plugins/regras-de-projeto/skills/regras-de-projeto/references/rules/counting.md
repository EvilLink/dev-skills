# Regras: contagem do avanço

**Para:** ler ao atualizar o avanço de um plano ou do projeto inteiro, ou quando o script parar ou não rodar. Vale direto
deste skill: não é copiado para o projeto. Os arquivos de avanço guardam só os números, pelos modelos de
[../documents.md](../documents.md) (seções 8 e 13).

## O que cada número quer dizer

O script conta as linhas das tabelas de fase do `<PLAN>.md`, como estão **no fim do dia**. A contagem é a mesma em todo
plano, sem nada para configurar. Cada item está em uma situação só e conta na própria fase, uma vez:

| Situação | Status | Quer dizer |
|---|---|---|
| **Feitos** | `Feito` | Pronto |
| **Pendentes** | `Pendente`, `Em análise`, `Aprovado` | Falta fazer, e já dá para fazer |
| **Bloqueados** | `Bloqueado` | Espera uma decisão ou outro item |
| **Adiados** | `Adiado` | O usuário escolheu deixar para depois |
| **Cancelados** | `Cancelado` | Deixou de ser necessário |

As cinco somam o total, em cada linha do Avanço total e do Avanço por dia, e as variações delas somam a do total. As
outras colunas:

| Coluna | Regra |
|---|---|
| **Itens** ou **Total** | Todos os itens que existem no fim do dia. Cresce quando um item é criado |
| **Em aberto** | Pendentes + Bloqueados: o que falta fazer agora. Não conta os adiados |
| **% resolvido** | (Feitos + Cancelados) ÷ todos os itens, inclusive os adiados, que contam como ainda não feitos |
| **Variação**, entre parênteses | A diferença para a linha anterior: `95 (+2)`, `78% (+1 p.p.)`. Sem ela, nada mudou. Na primeira linha da tabela, só os feitos de um plano a têm, porque são todos daquele dia, em que ele nasceu. Em pontos percentuais, sai dos percentuais já arredondados; na planilha, dos exatos, e pode diferir em até 1 ponto |
| **Fases prontas** | Fases com todos os itens resolvidos, sobre o total de fases: `5/9`. Diminui quando um item novo reabre uma fase |
| **Pendências** (no plano) | As resolvidas sobre o total da lista do `<PLAN>-PENDING.md`: `56/75`. Uma pendência está resolvida quando todos os itens que a citam estão ([record.md](record.md), "Pendências e pontos em aberto"). O total cresce quando uma nova entra na lista. Sem nenhuma, `0/0` |
| **Pendências gerais** e **Pontos em aberto** (no projeto) | Os que restam no `<DOCS>PENDING.md`: as linhas da tabela de "Pendências" e os tópicos de "Pontos em aberto". Sem percentual, porque o que se resolve sai de lá |
| **Revisões** | Entradas do dia no `<PLAN>-HISTORY.md` com "(revisão)" no título ([record.md](record.md)): trabalho em item já feito, que não aparece nas situações |

A planilha não tem regra própria.

### Avanço por fase (`--plan`)

As fases andam em ritmos diferentes, e o percentual do plano não mostra isso. Por isso, o `<PLAN>-PROGRESS.md` tem também
uma linha por dia com os itens resolvidos (Feitos + Cancelados) de cada fase, sobre os que ela tem no fim do dia. A célula
diz ainda por que uma fase parou:

| Célula | O que falta na fase |
|---|---|
| `33/33` | Nada: está pronta |
| `28/33` | Itens que já dá para fazer: há algum pendente |
| `10/16 (bloqueado)` | Nenhum pendente, e ao menos um bloqueado: espera uma decisão ou outro item |
| `10/11 (adiado)` | Só o que o usuário deixou para depois |
| `—` | A fase ainda não existia naquele dia |

### Projeto inteiro (`--all`)

O avanço do projeto, no `<DOCS>PROGRESS.md`, é a soma de **todos os planos**, os encerrados inclusive: um item vale o mesmo
em qualquer plano. Tem uma linha por plano no lugar das fases, com o status da tabela "Planos" do `<DOCS>INDEX.md`, onde ele
é mantido. O arquivo nasce com o primeiro plano e é atualizado **no fim da sessão**, uma vez, em toda sessão que alterou
arquivos ([record.md](record.md)): o avanço de cada item já fica no `<PLAN>-PROGRESS.md`.

## Ler e atualizar

O script roda direto deste skill ("Scripts", no `SKILL.md`) e acha cada plano pela pasta dele
(`plans/MIGRATION/MIGRATION.md`). Os dois comandos valem para um plano (`--plan <PLAN>`) e para o projeto (`--all`):

- **`count_progress.py --plan <PLAN> --read`** (o padrão, se nenhum dos dois for dito): conta, mostra o Avanço total, sugere
  a linha do dia e confere a que já estiver no PROGRESS.md. **Nunca grava.** Use para saber o avanço ou conferir.
- **`count_progress.py --plan <PLAN> --update`**: faz a mesma contagem, grava e confere. Use no registro de cada lote,
  mesmo quando nenhum item foi resolvido ([record.md](record.md)): a tabela tem uma linha por dia de trabalho. Só para
  consultar, use o `--read`. Rodar de novo sem mudança não altera arquivo nenhum.

O que o `--update` grava:

- **no PROGRESS.md:** a data, o Avanço total (e, no plano com `<PLAN>-PENDING.md`, "Outros indicadores") e a linha do dia,
  no Avanço por dia e, no plano, no Avanço por fase: corrige a de hoje ou acrescenta uma nova. A linha de uma fase ou de um
  plano novo, e a coluna da fase, ele mesmo cria;
- **no `<PLAN>-PENDING.md`, se houver:** as duas últimas colunas das tabelas de pendências, e a tabela em que cada linha
  fica, na ordem dos números. O texto da linha não muda.

Não toca no resto: os textos, os outros dias e as linhas e colunas que não conhece. Ele **para sem gravar nada**, em nenhum
dos dois arquivos, quando:

- há algum aviso (a lista está abaixo);
- o arquivo tem uma linha com data depois de hoje: corrija a data dela ou o relógio da máquina;
- falta uma tabela, uma linha ou a coluna de uma situação: acrescente-a pelo modelo ([../documents.md](../documents.md),
  seção 8 ou 13) e rode de novo;
- uma linha nova pede uma coluna que ele não conhece: use o `--read` e escreva a linha pela ferramenta de edição.

**A linha gravada é sempre a de hoje**, o dia em que o script roda. Ele não cria a de um dia que já passou, e um dia sem
sessão fica sem linha: não a escreva à mão. O `--date AAAA-MM-DD` vale só com o `--read`, para conferir a linha de outro
dia.

Num projeto com um plano só, o `--plan` é dispensável; com mais de um, o script para e pede o plano. Os documentos sempre
o escrevem, para o comando continuar valendo quando o projeto ganhar outro plano.

Termina com código 1 se houver avisos ou divergência na conferência (mantém 0 quando ainda não existe a linha do dia).
Os avisos: no plano, um erro na lista de pendências (um `Pnn` que um item cita e não está nela, número repetido ou que
falta, colunas a mais ou a menos na linha); no projeto, um plano que está no `INDEX.md` e não tem a pasta, ou o contrário.
Com pendências, a saída também diz quais mudam de tabela ("Resolvidas agora" e "Reabertas") e quais nenhum item cita ("Sem
item no plano"). Isso não é aviso: a contagem segue.

A linha do dia sai no formato da tabela: o script lê o cabeçalho e preenche as colunas que conhece.

## Quando o script para

Ele para e diz o motivo quando falta um arquivo de que precisa ou quando o arquivo não segue o modelo de
[../documents.md](../documents.md). As causas mais comuns:

- **O projeto é de uma versão anterior do padrão.** Os scripts só leem o formato atual: proponha a atualização ("Atualizar
  um projeto já montado", em [setup.md](setup.md#atualizar-um-projeto-já-montado)). Até lá, o avanço dele não é contado. Um
  plano encerrado não precisa ser convertido, porque o `--all` lê só os itens dele.
- **O arquivo foi movido, renomeado ou apagado.** Pergunte ao usuário o que aconteceu e proponha o conserto. Não crie do
  zero um arquivo que já existiu: um `<PLAN>-PENDING.md` novo, por exemplo, perderia as pendências que o plano cita.

## Quando o Python não roda

O sandbox de algumas ferramentas bloqueia o atalho `py` do Windows (no Antigravity CLI, em 23/12/2026, até `py --version`
falhava), e o comando `python` pode abrir a loja da Microsoft. Não saia do sandbox por conta própria: use o caminho real
do interpretador no lugar do `<PY>`, e, se não o souber, peça ao usuário para rodar
`py -c "import sys; print(sys.executable)"`. Esse caminho é da máquina: não vai para os "Dados do projeto".
