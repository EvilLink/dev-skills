#!/usr/bin/env python3
"""Conta o avanço de um plano ou do projeto inteiro e atualiza o arquivo de avanço (padrão de projetos).

Roda direto da pasta do skill, sem cópia no projeto. O que é do projeto vem de docs/progress_config.py, com uma entrada
por plano em CONFIGS; os arquivos de cada plano ficam em docs/plans/<PLAN>/ (ou na pasta indicada em "DIR").

O que contar:
  --plan <PLAN>  um plano: as tabelas de fase do <PLAN>.md e, no módulo A, a tabela de Pendências e os Pontos em aberto do
                 <PLAN>-PENDING.md. O avanço dele fica no <PLAN>-PROGRESS.md.
  --all          o projeto: os itens de todos os planos de CONFIGS (encerrados inclusive), o status de cada um na tabela
                 "Planos" do INDEX.md e o registro geral do PENDING.md. O avanço fica no docs/PROGRESS.md.

O que fazer:
  --read         (padrão) conta, mostra, sugere a linha do dia e confere a que já estiver lá. Nunca grava.
  --update       faz a mesma contagem, grava no arquivo de avanço a data, o "Avanço total" e a linha do dia, e confere.
                 Não toca em mais nada: textos, parâmetros, linhas dos outros dias, linhas e colunas que não conhece.
                 Para, sem gravar nada, se houver algum aviso.

Uso (Python 3.8+, sem pacotes extras), a partir da raiz do projeto:
    python <pasta do skill>/scripts/count_progress.py --plan MIGRATION
    python <pasta do skill>/scripts/count_progress.py --plan MIGRATION --update
    python <pasta do skill>/scripts/count_progress.py --all --update --docs outra/pasta
    python <pasta do skill>/scripts/count_progress.py --plan MIGRATION --date 2026-12-10

Termina com código 1 quando há avisos (item novo fora de CREATED_LATER, adiado sem a marca...) ou divergência na
conferência com o arquivo de avanço. Para, sem contar, quando não encontra um arquivo de que precisa.
"""
import argparse
import datetime
import re
import runpy
import sys
from pathlib import Path

# A configuração do projeto. O que cada chave quer dizer está em references/rules/counting.md, e o modelo do arquivo, em
# references/documents.md, seção 15. Chave que não aparece na entrada de um plano fica com o valor de DEFAULTS.
CONFIG_FILE = "progress_config.py"
CONFIGS = {}        # {plano: configuração}, lido do CONFIG_FILE
GENERAL_SHEET = {}  # células azuis da docs/PROGRESS.xlsx, também do CONFIG_FILE

DEFAULTS = {
    "DIR": None, "INITIAL_ITEMS": None, "CREATED_LATER": set(), "PHASE_NAMES": {},
    "PENDING_FILE": None, "PENDING_SECTION": "## Pendências", "OPEN_POINTS_SECTION": "## Pontos em aberto",
    "MAIN_BLOCK": None, "MAIN_PHASES": [], "DEFERRED_PHASE": None, "DEFERRED_NAME": "Adiados",
    "DEFERRED_MARK": None, "OTHERS_NAME": "Demais",
    "DATE_CELL": None, "TOTAL_COLUMNS": {}, "DAILY_COLUMNS": {},
}
SHEET_DEFAULTS = {"DATE_CELL": None, "TOTAL_COLUMNS": {}, "DAILY_COLUMNS": {}}


def load_config(docs):
    """Lê o CONFIGS e o GENERAL_SHEET do progress_config.py do projeto."""
    path = docs / CONFIG_FILE
    if not path.is_file():
        old = next((name for name in ("count_progress.py", "contar_avanco.py") if (docs / name).is_file()), None)
        if old:
            sys.exit(f"{CONFIG_FILE} não encontrado em {docs}, mas há um {old} lá: o projeto foi montado antes da "
                     "versão 3.0.0 do skill, e a configuração ainda está nesse script. Siga 'Atualizar um projeto já montado', em "
                     "references/rules/setup.md.")
        sys.exit(f"{CONFIG_FILE} não encontrado em {docs}: confira o --docs ou crie o arquivo pelo modelo do skill "
                 "(references/documents.md, seção 15).")
    try:
        config = runpy.run_path(str(path))
    except Exception as error:
        sys.exit(f"Não consegui ler {path}: {type(error).__name__}: {error}")
    CONFIGS.clear()
    CONFIGS.update(config.get("CONFIGS") or {})
    GENERAL_SHEET.update(SHEET_DEFAULTS, **(config.get("GENERAL_SHEET") or {}))
    if not CONFIGS:
        sys.exit(f"CONFIGS está vazio em {path}: acrescente ao menos um plano.")


def use_plan(plan):
    """Carrega a configuração do plano nas constantes globais (PLAN, INITIAL_ITEMS...) usadas pela contagem."""
    if plan not in CONFIGS:
        sys.exit(f"Plano '{plan}' não está em CONFIGS, no {CONFIG_FILE} (planos configurados: {', '.join(CONFIGS)})")
    unknown = sorted(set(CONFIGS[plan]) - set(DEFAULTS))
    if unknown:
        sys.exit(f"CONFIGS['{plan}'] tem chaves desconhecidas: {', '.join(unknown)} (confira a grafia no {CONFIG_FILE})")
    globals().update(DEFAULTS, **CONFIGS[plan], PLAN=plan)
    globals()["CREATED_LATER"] = set(CREATED_LATER)  # aceita também uma lista


def plan_dir(docs):
    """Pasta dos arquivos do plano: docs/plans/<PLAN>, ou a indicada em DIR."""
    return docs / (DIR if DIR is not None else f"plans/{PLAN}")


def plan_file(docs, name):
    """Texto de um arquivo do plano; para, com uma mensagem clara, se ele não existir."""
    folder = plan_dir(docs)
    if not (folder / name).is_file():
        sys.exit(f"{name} não encontrado em {folder} (confira a chave do plano e o DIR em CONFIGS, o --plan ou "
                 "o --docs)")
    return (folder / name).read_text(encoding="utf-8")


# Registro geral e avanço do projeto (--all), na raiz de docs/.
INDEX_FILE = "INDEX.md"
INDEX_PLANS_SECTION = "## Planos"
GENERAL_PENDING_FILE = "PENDING.md"
GENERAL_PENDING_SECTION = "## Pendências"
GENERAL_OPEN_POINTS_SECTION = "## Pontos em aberto"
GENERAL_PROGRESS_FILE = "PROGRESS.md"

RESOLVED = {"Feito", "Cancelado"}
PENDING = {"Pendente", "Em análise", "Aprovado"}
BLOCKED = {"Bloqueado"}
DEFERRED = {"Adiado"}
STATUS = RESOLVED | PENDING | BLOCKED | DEFERRED


# ------------------------------------------------------------------------------------- leitura
def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def read_plan(text):
    """Devolve (phases, items): phases = {fase: título}, na ordem do arquivo;
    items = {id: (fase, status, observação, [números P])}, lidos das tabelas com cabeçalho '| ID |'."""
    phases, items, header = {}, {}, None
    for n, line in enumerate(text.splitlines(), 1):
        m = re.match(r"## (F\d+)\s*[—–-]\s*(.+?)\s*$", line)
        if m:
            phases[m.group(1)] = f"{m.group(1)} — {m.group(2)}"
            continue
        if line.startswith("| ID |"):
            names = cells(line)
            if "Status" not in names:
                sys.exit(f"{PLAN}.md linha {n}: tabela de itens sem a coluna 'Status'")
            note = next((i for i, c in enumerate(names) if "observa" in c.lower()), len(names) - 1)
            header = {"status": names.index("Status"), "p": names.index("P") if "P" in names else None, "note": note}
            continue
        m = re.match(r"\| (F\d+)-(\d+) \|", line)
        if not m:
            continue
        if header is None:
            sys.exit(f"{PLAN}.md linha {n}: item fora de uma tabela com cabeçalho '| ID | ... | Status | ...'")
        cel = cells(line)
        id_ = cel[0]
        status = cel[header["status"]] if len(cel) > header["status"] else ""
        note = cel[header["note"]] if len(cel) > header["note"] else ""
        pends = [int(p) for p in re.findall(r"P(\d+)", cel[header["p"]])] if header["p"] is not None else []
        if status not in STATUS:
            sys.exit(f"{PLAN}.md linha {n}: status '{status}' desconhecido em {id_}")
        if id_ in items:
            sys.exit(f"{PLAN}.md linha {n}: {id_} repetido")
        items[id_] = (m.group(1), status, note, pends)
        phases.setdefault(m.group(1), m.group(1))
    if not items:
        sys.exit(f"Nenhum item de fase encontrado no {PLAN}.md")
    return phases, items


def section(text, start):
    """Linhas da seção cujo título começa com `start`, até o próximo '## ' (ou None)."""
    lines = text.splitlines()
    ini = next((i for i, l in enumerate(lines) if l.startswith(start)), None)
    if ini is None:
        return None
    end = next((i for i in range(ini + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return lines[ini + 1:end]


def table_rows(lines):
    """Linhas de dados da primeira tabela de `lines` (0 se não houver tabela)."""
    header = next((i for i, l in enumerate(lines) if l.startswith("|")), None)
    if header is None:
        return 0
    n = 0
    for l in lines[header + 2:]:  # pula o cabeçalho e o separador
        if not l.startswith("|"):
            break
        n += 1
    return n


def count_pending(text, start=None, name=None):
    """Linhas que restam na primeira tabela da seção de pendências do arquivo de pendências."""
    start, name = start or PENDING_SECTION, name or PENDING_FILE
    lines = section(text, start)
    if lines is None:
        sys.exit(f"{name}: seção '{start}' não encontrada (com a tabela esvaziada, deixe a seção, sem a tabela)")
    return table_rows(lines)


def count_open_points(text, start=None):
    """Tópicos ('- ') da seção de pontos em aberto (0 se ela não existir)."""
    lines = section(text, start or OPEN_POINTS_SECTION)
    return 0 if lines is None else sum(1 for l in lines if l.startswith("- "))


def index_plans(text):
    """{plano: status} da tabela da seção "Planos" do INDEX.md (a primeira coluna é o prefixo, com ou sem link)."""
    lines = section(text, INDEX_PLANS_SECTION)
    if lines is None:
        sys.exit(f"{INDEX_FILE}: seção '{INDEX_PLANS_SECTION}' não encontrada")
    header = next((i for i, l in enumerate(lines) if l.startswith("|")), None)
    plans = {}
    if header is None:
        return plans
    for l in lines[header + 2:]:
        if not l.startswith("|"):
            break
        cel = cells(l)
        m = re.match(r"\[?([A-Z][A-Z0-9_-]*)\]?", cel[0])
        if not m:
            sys.exit(f"{INDEX_FILE}: não consegui ler o prefixo do plano em '{cel[0]}' (tabela '{INDEX_PLANS_SECTION}')")
        plans[m.group(1)] = cel[-1]
    return plans


def daily_table(text):
    """(cabeçalho, {data: células}) da tabela que começa com '| Data |' no PROGRESS.md."""
    lines = text.splitlines()
    ini = next((i for i, l in enumerate(lines) if l.startswith("| Data |")), None)
    if ini is None:
        return None, {}
    header, days = cells(lines[ini]), {}
    for l in lines[ini + 2:]:
        if not l.startswith("|"):
            break
        cel = cells(l)
        try:
            days[datetime.datetime.strptime(cel[0], "%d/%m/%Y").date()] = cel
        except ValueError:
            continue
    return header, days


def pair(cell):
    m = re.match(r"\s*(\d+)/(\d+)", cell or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


# --------------------------------------------------------------------------------------- conta
def pct(a, b):
    return f"{100 * a / b:.0f}%" if b else "—"


def pct_int(a, b):
    return int(f"{100 * a / b:.0f}") if b else 0


def config_warnings(phases, label_plan=False):
    """Avisos sobre blocos e fases de CONFIGS[PLAN] em relação às fases lidas do plano."""
    who = f"CONFIGS['{PLAN}']" if label_plan else "A configuração"
    out = []
    if DEFERRED_PHASE is not None and MAIN_BLOCK is None:
        out.append(f"{who} define DEFERRED_PHASE='{DEFERRED_PHASE}' sem MAIN_BLOCK: o módulo B (adiados) "
                   "está desligado.")
    if MAIN_BLOCK is not None:
        for f in list(MAIN_PHASES) + ([DEFERRED_PHASE] if DEFERRED_PHASE else []):
            if f not in phases:
                out.append(f"{who} cita a fase {f}, que não existe no {PLAN}.md.")
    return out


def count(phases, items):
    uses_blocks = MAIN_BLOCK is not None
    main_phases = list(MAIN_PHASES) if uses_blocks else list(phases)
    target = DEFERRED_PHASE if uses_blocks else None

    def is_deferred(f, st, note):
        """Item de uma fase principal que conta na fase dos adiados, com qualquer status."""
        return target is not None and f in main_phases and (st in DEFERRED or bool(DEFERRED_MARK and DEFERRED_MARK in note))

    c = {f: dict(n=0, res=0, pen=0, blo=0, dfr=0, dif=0, dif_res=0, dif_blo=0) for f in phases}
    for id_, (f, st, note, _p) in items.items():
        x = c[f]
        x["n"] += 1
        if is_deferred(f, st, note):
            x["dfr"] += 1
            x["dif"] += 1
            if st in RESOLVED:
                x["dif_res"] += 1
            elif st in BLOCKED:
                x["dif_blo"] += 1
        elif st in RESOLVED:
            x["res"] += 1
        elif st in PENDING or (st in DEFERRED and target is None):
            x["pen"] += 1
        elif st in BLOCKED:
            x["blo"] += 1
        else:
            x["dfr"] += 1

    dif = sum(c[f]["dif"] for f in main_phases)
    dif_res = sum(c[f]["dif_res"] for f in main_phases)
    dif_blo = sum(c[f]["dif_blo"] for f in main_phases)

    rows = {}  # por fase: (itens, resolvidos, pendentes, bloqueados, adiados, fração resolvida)
    for f, x in c.items():
        if f == target:
            rows[f] = (x["n"] + dif, x["res"] + dif_res, x["pen"] + x["dfr"] + dif - dif_res - dif_blo,
                       x["blo"] + dif_blo, "—")
        else:
            rows[f] = (x["n"], x["res"], x["pen"], x["blo"], x["dfr"])
        # Com blocos, os adiados contam só na fase para onde foram: assim a coluna soma exatamente o total do plano.
        # Sem blocos, não há adiados (dif = 0) e a fração é resolvidos sobre itens.
        n, res = (rows[f][0] if f == target else x["n"] - x["dif"]), rows[f][1]
        rows[f] += (f"{res}/{n} ({pct(res, n)})",)

    blocks = []  # (nome, itens, resolvidos, bloqueados)
    if uses_blocks:
        blocks.append((MAIN_BLOCK, sum(c[f]["n"] - c[f]["dif"] for f in main_phases),
                       sum(c[f]["res"] for f in main_phases), sum(c[f]["blo"] for f in main_phases)))
        if target in c:
            x = c[target]
            blocks.append((DEFERRED_NAME, x["n"] + dif, x["res"] + dif_res, x["blo"] + dif_blo))
        others = [f for f in c if f not in main_phases and f != target]
        if others:
            blocks.append((OTHERS_NAME, sum(c[f]["n"] for f in others), sum(c[f]["res"] for f in others),
                           sum(c[f]["blo"] for f in others)))
    total = (sum(b[1] for b in blocks), sum(b[2] for b in blocks), sum(b[3] for b in blocks)) if blocks else \
        (sum(x["n"] for x in c.values()), sum(x["res"] for x in c.values()), sum(x["blo"] for x in c.values()))
    return rows, blocks, total


# ----------------------------------------------------------------------------------- gravação
def plain(cell):
    """Texto da célula sem o negrito, as crases e o começo de link."""
    return re.sub(r"[*`\[]", "", cell)


class ProgressFile:
    """Um PROGRESS.md em edição (--update): troca só as linhas calculadas; o resto do arquivo fica byte a byte igual."""

    def __init__(self, path):
        self.path, self.problems = path, []
        self.original = path.read_bytes().decode("utf-8")
        self.lines = self.original.split("\n")  # com CRLF, cada linha guarda o seu "\r"

    def _table(self, first):
        """(cabeçalho, fim) da tabela cuja primeira coluna se chama `first`; o fim é a linha depois da última."""
        for head, line in enumerate(self.lines):
            if line.startswith("|") and cells(line)[0].split(" (")[0] == first:
                end = head + 1
                while end < len(self.lines) and self.lines[end].startswith("|"):
                    end += 1
                return head, end
        self.problems.append(f"não encontrei a tabela '| {first} | ... |'")
        return None, None

    def _put(self, index, values, insert=False):
        line = "|" + "|".join(f" {v} " if v else " " for v in values) + "|"
        if insert:
            self.lines.insert(index, line + ("\r" if "\r\n" in self.original else ""))
        elif cells(self.lines[index]) != values:
            self.lines[index] = line + ("\r" if self.lines[index].endswith("\r") else "")

    def replace(self, pattern, text, what):
        """Troca, na primeira linha em que aparece, o trecho que casa com `pattern`."""
        for i, line in enumerate(self.lines):
            m = re.search(pattern, line)
            if m:
                self.lines[i] = line[:m.start()] + text + line[m.end():]
                return
        self.problems.append(f"não encontrei a linha '{what}'")

    def date(self, date):
        self.replace(r"(?<=^Atualizado em: \*\*)(\d\d/\d\d/\d{4}|DD/MM/AAAA)(?=\*\*)", f"{date:%d/%m/%Y}",
                     "Atualizado em: **DD/MM/AAAA**")

    def fill(self, first, rows):
        """Preenche uma tabela. rows = [(padrão da primeira célula, primeira célula de uma linha nova, {coluna: valor})].

        A linha que falta entra antes do Total. As linhas e as colunas que o script não conhece ficam como estão."""
        head, end = self._table(first)
        if head is None:
            return
        names = [name.split(" (")[0] for name in cells(self.lines[head])]

        def find(pattern):
            return next((i for i in range(head + 2, end)
                         if re.match(pattern, plain(cells(self.lines[i])[0]))), None)
        for pattern, new_name, values in rows:
            index = find(pattern)
            if index is None:
                unknown = [name for name in names[1:] if name not in values]
                if unknown:
                    self.problems.append(f"falta a linha '{new_name}' na tabela '{first}', e não sei preencher a coluna "
                                         f"'{', '.join(unknown)}': acrescente a linha")
                    continue
                total = find(r"Total\b")
                self._put(total if total is not None else end, [new_name] + [values[n] for n in names[1:]], insert=True)
                end += 1
            else:
                old = cells(self.lines[index])
                old += [""] * (len(names) - len(old))
                self._put(index, old[:1] + [values.get(n, v) for n, v in zip(names[1:], old[1:])])

    def day(self, date, row):
        """Corrige a linha do dia ou a acrescenta no fim da tabela "Avanço por dia"."""
        head, end = self._table("Data")
        if head is None:
            return
        if "?" in row:
            unknown = [name for name, value in zip(cells(self.lines[head]), row) if value == "?"]
            self.problems.append(f"não sei preencher a coluna '{', '.join(unknown)}' da tabela 'Avanço por dia'")
            return
        index = next((i for i in range(head + 2, end) if cells(self.lines[i])[0] == f"{date:%d/%m/%Y}"), None)
        self._put(end if index is None else index, row, insert=index is None)

    def save(self):
        """Grava, se algo mudou, e devolve o texto. Com algum problema, para sem gravar."""
        if self.problems:
            sys.exit(f"Nada foi gravado no {self.path.name}:\n" + "\n".join(f"  - {p}" for p in self.problems))
        text = "\n".join(self.lines)
        if text != self.original:
            self.path.write_bytes(text.encode("utf-8"))
        print(f"{'GRAVADO' if text != self.original else 'JÁ ESTAVA ATUALIZADO'}: {self.path}")
        return text


def check_update(date, days, warnings, name):
    """Para o --update, sem gravar, quando há avisos ou quando a data não é a do estado atual do plano."""
    newest = max(days, default=date)
    if newest > date:
        warnings = warnings + [f"O {name} já tem a linha de {newest:%d/%m/%Y}, mais nova que {date:%d/%m/%Y}: a contagem é "
                               "do estado atual, e as linhas antigas não mudam."]
    if date > datetime.date.today():
        warnings = warnings + [f"{date:%d/%m/%Y} ainda não chegou: confira o --date."]
    if warnings:
        sys.exit(f"Nada foi gravado no {name}. Resolva antes:\n" + "\n".join(f"  - {w}" for w in warnings))


# ------------------------------------------------------------------------------------- saída
def label(name, columns):
    return f"{columns[name]}  {name}" if name in columns else name


def number(cell):
    m = re.match(r"\s*(\d+)", cell or "")
    return int(m.group(1)) if m else None


def main_all(docs, date, update):
    """Avanço do projeto inteiro: soma os itens de todos os planos e conta o registro geral (--all)."""
    for name in (INDEX_FILE, GENERAL_PENDING_FILE):
        if not (docs / name).is_file():
            sys.exit(f"{name} não encontrado em {docs} (confira o --docs)")
    statuses = index_plans((docs / INDEX_FILE).read_text(encoding="utf-8"))
    warnings = []
    for p in statuses:
        if p not in CONFIGS:
            warnings.append(f"O plano {p} está na tabela 'Planos' do {INDEX_FILE}, mas não em CONFIGS: não entrou "
                            "na contagem.")

    # ---- cada plano, pela mesma contagem do --plan (com os adiados e blocos somados como itens comuns)
    plans, links = [], {}  # (plano, status, itens, resolvidos, bloqueados); {plano: link para o avanço dele}
    for p in CONFIGS:
        if p not in statuses:
            warnings.append(f"O plano {p} está em CONFIGS, mas não na tabela 'Planos' do {INDEX_FILE}.")
        use_plan(p)
        links[p] = f"[{p}]({(plan_dir(Path()) / f'{p}-PROGRESS.md').as_posix()})"
        phases, items = read_plan(plan_file(docs, f"{PLAN}.md"))
        warnings.extend(config_warnings(phases, label_plan=True))
        _rows, _blocks, (n, res, blo) = count(phases, items)
        plans.append((p, statuses.get(p, "?"), n, res, blo))
    tot_items, tot_res, tot_blo = (sum(x[i] for x in plans) for i in (2, 3, 4))

    pending_text = (docs / GENERAL_PENDING_FILE).read_text(encoding="utf-8")
    pending = count_pending(pending_text, GENERAL_PENDING_SECTION, GENERAL_PENDING_FILE)
    open_points = count_open_points(pending_text, GENERAL_OPEN_POINTS_SECTION)

    # ---- Avanço do projeto
    total_cols, daily_cols = GENERAL_SHEET["TOTAL_COLUMNS"], GENERAL_SHEET["DAILY_COLUMNS"]
    date_title = f"{GENERAL_SHEET['DATE_CELL']} = " if GENERAL_SHEET["DATE_CELL"] else ""
    print(f"AVANÇO DO PROJETO   ({date_title}{date:%d/%m/%Y})")
    head = tuple(label(c, total_cols) for c in ("Plano", "Status", "Itens", "Resolvidos", "Bloqueados")) + ("Resolvido",)
    table = [(p, st, str(n), str(r), str(b), f"{r}/{n} ({pct(r, n)})") for p, st, n, r, b in plans]
    table.append(("Total", "", str(tot_items), str(tot_res), str(tot_blo),
                  f"{tot_res}/{tot_items} ({pct(tot_res, tot_items)})"))
    widths = [max(len(head[i]), *(len(t[i]) for t in table)) for i in range(len(head))]
    for line in [head] + table:
        print("  ".join(f"{v:<{w}}" if i < 2 else f"{v:>{w}}" for i, (v, w) in enumerate(zip(line, widths))))

    print()
    print(f"REGISTRO GERAL ({GENERAL_PENDING_FILE})")
    general = [(label("Pendências gerais", total_cols), pending), (label("Pontos em aberto", total_cols), open_points)]
    width = max(len(n) for n, _ in general) + 3
    for name, v in general:
        print(f"  {name:<{width}}{v}")

    if daily_cols and not update:
        print()
        print(f"PLANILHA, ABA 'AVANÇO POR DIA'   (linha de {date:%d/%m/%Y})")
        for name, v in (("Data", f"{date:%d/%m/%Y}"), ("Resolvidos", tot_res), ("Itens", tot_items),
                        ("Pendências gerais", pending), ("Pontos em aberto", open_points)):
            print(f"  {label(name, daily_cols):<24}{v}")

    # ---- linha do dia sugerida e conferência com o PROGRESS.md
    diverged = False
    progress_path = docs / GENERAL_PROGRESS_FILE
    header, days = daily_table(progress_path.read_text(encoding="utf-8")) if progress_path.is_file() else (None, {})
    if update and header is None:
        sys.exit(f"Nada foi gravado: {progress_path} não existe ou não tem a tabela 'Avanço por dia' (cabeçalho '| Data |'). "
                 "O modelo está em references/documents.md, seção 13.")
    if not progress_path.is_file():
        warnings.append(f"{GENERAL_PROGRESS_FILE} não encontrado em {docs}: crie-o pelo modelo do padrão de projetos "
                        "(references/documents.md, seção 13).")
    elif header is None:
        print()
        print(f"Sem a tabela 'Avanço por dia' (cabeçalho '| Data |') no {GENERAL_PROGRESS_FILE}.")
    else:
        print()
        earlier = [d for d in days if d < date]
        prev = days[max(earlier)] if earlier else None
        prev_project = (pair(prev[header.index("Projeto")]) if prev and "Projeto" in header
                        and len(prev) > header.index("Projeto") else None) or (0, 0)
        suggestion = []
        for name in header:
            if name == "Data":
                suggestion.append(f"{date:%d/%m/%Y}")
            elif name == "Projeto":
                suggestion.append(f"{tot_res}/{tot_items} ({pct(tot_res, tot_items)})")
            elif name.startswith("Δ") and prev is None:
                suggestion.append("—")  # primeira linha da tabela
            elif name.startswith("Δ"):
                suggestion.append(f"{pct_int(tot_res, tot_items) - pct_int(*prev_project):+d} p.p.")
            elif name == "Pendências gerais":
                suggestion.append(str(pending))
            elif name == "Pontos em aberto":
                suggestion.append(str(open_points))
            else:
                suggestion.append("?")
        if update:
            check_update(date, days, warnings, GENERAL_PROGRESS_FILE)
            progress = ProgressFile(progress_path)
            progress.date(date)
            progress.fill("Plano", [
                (rf"{re.escape(p)}(?![\w-])", links[p], {"Status": st, "Itens": str(n), "Resolvidos": str(r),
                                                         "Bloqueados": str(b), "Resolvido": f"{r}/{n} ({pct(r, n)})"})
                for p, st, n, r, b in plans] + [
                (r"Total\b", "**Total**", {"Status": "", "Itens": f"**{tot_items}**", "Resolvidos": f"**{tot_res}**",
                                           "Bloqueados": f"**{tot_blo}**",
                                           "Resolvido": f"**{tot_res}/{tot_items} ({pct(tot_res, tot_items)})**"})])
            progress.replace(r"(?<=^Registro geral: )(\d+|<n>) pend\w+ gera\w+ e (\d+|<n>) pontos? em aberto",
                             f"{pending} {'pendência geral' if pending == 1 else 'pendências gerais'} e "
                             f"{open_points} {'ponto' if open_points == 1 else 'pontos'} em aberto",
                             "Registro geral: <n> pendências gerais e <n> pontos em aberto")
            progress.day(date, suggestion)
            header, days = daily_table(progress.save())
        else:
            print(f"LINHA DO DIA SUGERIDA (tabela 'Avanço por dia' do {GENERAL_PROGRESS_FILE})")
        print("  | " + " | ".join(suggestion) + " |")

        print()
        print(f"CONFERÊNCIA COM O {GENERAL_PROGRESS_FILE}")
        cel = days.get(date)
        if cel is None:
            print(f"  Sem linha de {date:%d/%m/%Y}. Para gravar os números, rode com --update.")
        else:
            expected = [("projeto", "Projeto", pair, (tot_res, tot_items)),
                        ("pendências gerais", "Pendências gerais", number, pending),
                        ("pontos em aberto", "Pontos em aberto", number, open_points)]
            checked, ok = [], True
            for name, column, read, computed in expected:
                if column not in header:
                    continue
                i = header.index(column)
                in_md = read(cel[i]) if len(cel) > i else None
                checked.append(name)
                if in_md != computed:
                    ok = False
                    diverged = True
                    shown = f"{computed[0]}/{computed[1]}" if isinstance(computed, tuple) else computed
                    print(f"  DIVERGE em {name}: {GENERAL_PROGRESS_FILE} {cel[i] if len(cel) > i else '—'} × "
                          f"contagem {shown}")
            if not checked:
                print("  Nada a conferir: a tabela não tem as colunas 'Projeto', 'Pendências gerais' ou "
                      "'Pontos em aberto'.")
            elif ok:
                print(f"  Confere: {', '.join(checked)}.")

    if warnings:
        print()
        print("AVISOS")
        for v in warnings:
            print(f"  - {v}")
    return 1 if (warnings or diverged) else 0


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    which = ap.add_mutually_exclusive_group()
    which.add_argument("--plan", help="prefixo do plano a contar (dispensável com um plano só)")
    which.add_argument("--all", action="store_true", help="conta o projeto inteiro: todos os planos e o registro geral")
    action = ap.add_mutually_exclusive_group()
    action.add_argument("--read", action="store_true", help="só conta e confere, sem gravar nada (padrão)")
    action.add_argument("--update", action="store_true", help="conta, grava os números no arquivo de avanço e confere")
    ap.add_argument("--date", help="AAAA-MM-DD (padrão: hoje)")
    ap.add_argument("--docs", default="docs", help="pasta dos documentos do projeto, a que tem plans/ (padrão: docs)")
    a = ap.parse_args()
    docs = Path(a.docs).resolve()
    load_config(docs)
    date = datetime.date.fromisoformat(a.date) if a.date else datetime.date.today()
    if a.all:
        return main_all(docs, date, a.update)
    if a.plan is None and len(CONFIGS) != 1:
        sys.exit(f"O projeto tem {len(CONFIGS)} planos em CONFIGS: diga qual contar com --plan "
                 f"({', '.join(CONFIGS)}), ou conte o projeto inteiro com --all.")
    use_plan(a.plan or next(iter(CONFIGS)))
    folder = plan_dir(docs)

    plan = plan_file(docs, f"{PLAN}.md")
    progress = plan_file(docs, f"{PLAN}-PROGRESS.md")
    pending_text = None
    if PENDING_FILE:
        if not (folder / PENDING_FILE).is_file():
            sys.exit(f"{PENDING_FILE} não encontrado em {folder} (confira PENDING_FILE em CONFIGS['{PLAN}']; None "
                     "desliga o módulo A)")
        pending_text = (folder / PENDING_FILE).read_text(encoding="utf-8")

    phases, items = read_plan(plan)
    total_pend = max((p for *_, ps in items.values() for p in ps), default=0)
    if pending_text is None and total_pend:
        sys.exit(f"O {PLAN}.md cita pendências (até P{total_pend:02d}), mas não encontrei o arquivo de pendências: "
                 f"PENDING_FILE está vazio em CONFIGS['{PLAN}'].")

    warnings = config_warnings(phases)
    rows, blocks, (tot_items, tot_res, tot_blo) = count(phases, items)

    # ---- avisos de consistência
    if INITIAL_ITEMS is not None:
        missing = sorted(CREATED_LATER - set(items))
        if missing:
            warnings.append(f"CREATED_LATER cita itens que não existem no {PLAN}.md: {', '.join(missing)}")
        initial = [i for i in items if i not in CREATED_LATER]
        if len(initial) != INITIAL_ITEMS:
            warnings.append(f"{len(initial)} itens fora de CREATED_LATER (esperado {INITIAL_ITEMS}): "
                            "item novo? Acrescente o ID em CREATED_LATER e na lista do PROGRESS.md.")
        res_initial = sum(1 for i in initial if items[i][1] in RESOLVED)
    module_b = MAIN_BLOCK is not None and DEFERRED_PHASE is not None
    for id_, (f, st, note, _p) in items.items():
        if st not in DEFERRED:
            continue
        if not module_b:
            warnings.append(f"{id_} está 'Adiado', mas o projeto não usa o módulo B (adiados): use 'Pendente' ou leve a "
                            "ideia para o ROADMAP.md. Na contagem, ele entrou como pendente.")
        elif f not in MAIN_PHASES:
            warnings.append(f"{id_} está 'Adiado' fora das fases principais: só itens de {', '.join(MAIN_PHASES)} "
                            f"são adiados para a {DEFERRED_PHASE}.")
        elif DEFERRED_MARK and DEFERRED_MARK not in note:
            warnings.append(f"{id_} está 'Adiado' sem a marca '{DEFERRED_MARK}' na observação: acrescente a marca (é ela "
                            "que mantém o item no bloco dos adiados depois de resolvido).")

    # ---- Avanço total
    date_title = f"{DATE_CELL} = " if DATE_CELL else ""
    print(f"AVANÇO TOTAL   ({date_title}{date:%d/%m/%Y})")
    cols = [label(c, TOTAL_COLUMNS) for c in ("Itens", "Resolvidos", "Pendentes", "Bloqueados", "Adiados")]
    cols.append("Resolvido")  # sem blocos, o percentual dela vai na coluna "Resolvidos" do PROGRESS.md
    widths = [max(len(c), *(len(str(rows[f][i])) for f in phases)) + 3 for i, c in enumerate(cols)]
    width = max(len(PHASE_NAMES.get(f, t)) for f, t in phases.items()) + 2
    print(f"{'Fase':<{width}}" + "".join(f"{c:>{w}}" for c, w in zip(cols, widths)))
    for f, t in phases.items():
        print(f"{PHASE_NAMES.get(f, t):<{width}}" + "".join(f"{str(v):>{w}}" for v, w in zip(rows[f], widths)))
    print()
    for name, n, r, _b in blocks:
        print(f"{name:<14}{r}/{n} ({pct(r, n)})")
    print(f"{'Total':<14}{tot_res}/{tot_items} ({pct(tot_res, tot_items)})")

    remaining = count_pending(pending_text) if pending_text is not None else None
    open_points = count_open_points(pending_text) if pending_text is not None else None
    removed = total_pend - remaining if remaining is not None else None
    if remaining is not None and remaining > total_pend:
        warnings.append(f"A tabela de Pendências do {PENDING_FILE} tem {remaining} linhas, mas o plano só cita até "
                        f"P{total_pend:02d}: toda pendência precisa ser citada por algum item.")
    if removed is not None or open_points is not None:
        print()
        print(f"OUTROS INDICADORES (só no {PLAN}-PROGRESS.md)")
        if removed is not None:
            print(f"  Pendências do {PENDING_FILE} removidas  {removed}/{total_pend} ({pct(removed, total_pend)})"
                  f"   (restam {remaining} linhas)")
        if open_points is not None:
            print(f"  Pontos em aberto do {PENDING_FILE}      {open_points}")

    # ---- Avanço por dia
    main_block = blocks[0] if blocks else ("Plano", tot_items, tot_res, tot_blo)
    suffix = main_block[0].lower()
    values = [("Data", f"{date:%d/%m/%Y}")]
    if INITIAL_ITEMS is not None:
        values += [("Resolvidos (inicial)", res_initial), ("Itens (inicial)", INITIAL_ITEMS)]
    values += [("Resolvidos (atual)", tot_res), ("Itens (atual)", tot_items)]
    if blocks:
        values += [(f"Resolvidos ({suffix})", main_block[2]), (f"Itens ({suffix})", main_block[1])]
    values += [("Bloqueados", main_block[3])]
    if removed is not None:
        values += [("Removidas", removed), ("Total de pendências", total_pend)]
    if not a.update:
        print()
        print(f"AVANÇO POR DIA   (linha de {date:%d/%m/%Y})")
        for name, v in values:
            print(f"  {label(name, DAILY_COLUMNS):<28}{v}")

    # ---- linha do dia sugerida e conferência com o PROGRESS.md
    diverged = False
    header, days = daily_table(progress)
    if a.update and header is None:
        sys.exit(f"Nada foi gravado: o {PLAN}-PROGRESS.md não tem a tabela 'Avanço por dia' (cabeçalho '| Data |'). O modelo "
                 "está em references/documents.md, seção 8.")
    print()
    if header is None:
        print(f"Sem a tabela 'Avanço por dia' (cabeçalho '| Data |') no {PLAN}-PROGRESS.md.")
    else:
        earlier = [d for d in days if d < date]
        prev = days[max(earlier)] if earlier else None

        def previous(column):
            return pair(prev[header.index(column)]) if prev and column in header and len(prev) > header.index(column) else None

        main_column = main_block[0] if blocks else "Plano atual"
        prev_current = previous("Plano atual") or (0, 0)
        prev_main = previous(main_column) or (0, 0)
        left = main_block[1] - main_block[2]
        plural = "" if main_block[3] == 1 else "s"
        suggestion = []
        for name in header:
            if name == "Data":
                suggestion.append(f"{date:%d/%m/%Y}")
            elif name == "No dia":
                suggestion.append(str(tot_res - prev_current[0]))
            elif name == "Plano inicial" and INITIAL_ITEMS is not None:
                suggestion.append(f"{res_initial}/{INITIAL_ITEMS} ({pct(res_initial, INITIAL_ITEMS)})")
            elif name == "Plano atual":
                suggestion.append(f"{tot_res}/{tot_items} ({pct(tot_res, tot_items)})")
            elif blocks and name == main_block[0]:
                suggestion.append(f"{main_block[2]}/{main_block[1]} ({pct(main_block[2], main_block[1])})")
            elif name.startswith("Δ") and prev is None:
                suggestion.append("—")  # primeira linha da tabela
            elif name.startswith("Δ"):
                d = pct_int(main_block[2], main_block[1]) - pct_int(*prev_main)
                suggestion.append(f"{d:+d} p.p.")
            elif name.startswith("Falta") or name == "Em aberto":
                suggestion.append(f"{left} ({left - main_block[3]} + {main_block[3]} bloqueado{plural})")
            elif name == "Pendências" and removed is None:
                suggestion.append("—")
            elif name == "Pendências":
                suggestion.append(f"{removed}/{total_pend} ({pct(removed, total_pend)})")
            else:
                suggestion.append("?")
        if a.update:
            check_update(date, days, warnings, f"{PLAN}-PROGRESS.md")
            total_line = f"{tot_res} ({pct(tot_res, tot_items)})"
            table = []
            for f, t in phases.items():
                n, res, pen, blo, dfr, share = rows[f]
                name = PHASE_NAMES.get(f, t)
                table.append((rf"{f}\b|{re.escape(plain(name))}$", name, {
                    "Itens": str(n), "Resolvidos": str(res) if blocks else f"{res} ({pct(res, n)})", "Pendentes": str(pen),
                    "Bloqueados": str(blo), "Adiados": str(dfr), "Resolvido": share}))
            table.append((r"Total\b", "**Total**", {
                "Itens": f"**{tot_items}**", "Resolvidos": f"**{total_line}**",
                "Pendentes": str(sum(r[2] for r in rows.values())), "Bloqueados": str(tot_blo),
                "Adiados": str(sum(r[4] for r in rows.values() if r[4] != "—")), "Resolvido": ""}))
            file = ProgressFile(folder / f"{PLAN}-PROGRESS.md")
            file.date(date)
            file.fill("Fase", table)
            if blocks:
                file.fill("Bloco", [(rf"{re.escape(name)}(?!\w)", name, {"Itens": str(n), "Resolvidos": str(r), "%": pct(r, n)})
                                    for name, n, r, _b in blocks])
            if removed is not None:
                file.fill("Outros indicadores", [
                    (r"Pendências\b", f"Pendências do {PENDING_FILE} (linhas removidas)",
                     {"Total": str(total_pend), "Resolvidos": str(removed), "%": pct(removed, total_pend)}),
                    (r"Pontos em aberto\b", f"Pontos em aberto do {PENDING_FILE} (restantes)",
                     {"Total": str(open_points), "Resolvidos": "—", "%": "—"})])
            file.day(date, suggestion)
            header, days = daily_table(file.save())
        else:
            print(f"LINHA DO DIA SUGERIDA (tabela 'Avanço por dia' do {PLAN}-PROGRESS.md)")
        print("  | " + " | ".join(suggestion) + " |")

        print()
        print(f"CONFERÊNCIA COM O {PLAN}-PROGRESS.md")
        cel = days.get(date)
        if cel is None:
            print(f"  Sem linha de {date:%d/%m/%Y}. Para gravar os números, rode com --update.")
        else:
            expected = {}
            if INITIAL_ITEMS is not None and "Plano inicial" in header:
                expected["plano inicial"] = ("Plano inicial", (res_initial, INITIAL_ITEMS))
            if "Plano atual" in header:
                expected["plano atual"] = ("Plano atual", (tot_res, tot_items))
            if blocks and main_block[0] in header:
                expected[suffix] = (main_block[0], (main_block[2], main_block[1]))
            if removed is not None and "Pendências" in header:
                expected["pendências"] = ("Pendências", (removed, total_pend))
            ok = bool(expected)
            for name, (column, computed) in expected.items():
                i = header.index(column)
                in_md = pair(cel[i]) if len(cel) > i else None
                if in_md != computed:
                    ok = False
                    diverged = True
                    print(f"  DIVERGE em {name}: PROGRESS.md {in_md[0]}/{in_md[1]} × contagem {computed[0]}/{computed[1]}"
                          if in_md else f"  não consegui ler '{name}' na linha do dia")
            if ok:
                print(f"  Confere: {', '.join(expected)}.")
            elif not expected:
                print("  Nada a conferir: a tabela não tem as colunas 'Plano atual', 'Plano inicial' ou 'Pendências'.")

    if warnings:
        print()
        print("AVISOS")
        for v in warnings:
            print(f"  - {v}")
    return 1 if (warnings or diverged) else 0


if __name__ == "__main__":
    sys.exit(main())
