#!/usr/bin/env python3
"""Conta o avanço de um plano ou do projeto inteiro e atualiza o arquivo de avanço (padrão de projetos).

Roda direto da pasta do skill, sem cópia no projeto. Acha os planos sozinho, pelas pastas docs/plans/<PLAN>/. O
docs/progress_config.py é opcional: diz o que não dá para ver nos arquivos (outra pasta, o nome curto de uma fase...).

O que contar:
  --plan <PLAN>  um plano: as tabelas de fase do <PLAN>.md, as revisões do dia no <PLAN>-HISTORY.md e, se ele existir, o
                 <PLAN>-PENDING.md (Pendências e Pontos em aberto). O avanço dele fica no <PLAN>-PROGRESS.md.
  --all          o projeto: os itens de todos os planos (encerrados inclusive), o status de cada um na tabela "Planos" do
                 INDEX.md e o registro geral do PENDING.md. O avanço fica no docs/PROGRESS.md.

O que fazer:
  --read         (padrão) conta, mostra, sugere a linha do dia e confere a que já estiver lá. Nunca grava.
  --update       faz a mesma contagem, grava no arquivo de avanço a data, o "Avanço total" e a linha do dia, e confere. Se o
                 plano tem a lista de pendências, preenche nela os itens de cada uma e passa as resolvidas para a tabela
                 delas. Não toca em mais nada: textos, parâmetros, linhas dos outros dias, linhas e colunas que não
                 conhece. Para, sem gravar nada, se houver algum aviso.

Uso (Python 3.8+, sem pacotes extras), a partir da raiz do projeto:
    python <pasta do skill>/scripts/count_progress.py --plan MIGRATION
    python <pasta do skill>/scripts/count_progress.py --plan MIGRATION --update
    python <pasta do skill>/scripts/count_progress.py --all --update --docs outra/pasta
    python <pasta do skill>/scripts/count_progress.py --plan MIGRATION --date 2026-12-10

Termina com código 1 quando há avisos (uma pendência citada que não está na lista...) ou divergência na conferência com o
que está gravado. Para, sem contar, quando não encontra um arquivo de que precisa.
"""
import argparse
import datetime
import re
import runpy
import sys
from pathlib import Path

# A configuração do projeto, opcional. O que cada chave quer dizer está em references/rules/counting.md, e o modelo do
# arquivo, em references/documents.md, seção 15. Chave que não aparece na entrada de um plano fica com o valor de DEFAULTS.
CONFIG_FILE = "progress_config.py"
CONFIGS = {}        # {plano: configuração}: os planos do CONFIG_FILE e os das pastas docs/plans/<PLAN>/
GENERAL_SHEET = {}  # células azuis da docs/PROGRESS.xlsx, também do CONFIG_FILE

DEFAULTS = {
    "DIR": None, "PHASE_NAMES": {}, "PENDING_FILE": None, "OPEN_POINTS_SECTION": "## Pontos em aberto",
    # daqui para baixo, só para os planos no formato antigo (old_format)
    "PENDING_SECTION": "## Pendências", "INITIAL_ITEMS": None, "CREATED_LATER": set(),
    "DATE_CELL": None, "TOTAL_COLUMNS": {}, "DAILY_COLUMNS": {},
}
SHEET_DEFAULTS = {"DATE_CELL": None, "TOTAL_COLUMNS": {}, "DAILY_COLUMNS": {}}


def load_config(docs):
    """Monta o CONFIGS e o GENERAL_SHEET: o que está no progress_config.py, se ele existir, e os planos de docs/plans/."""
    path, config = docs / CONFIG_FILE, {}
    if path.is_file():
        try:
            config = runpy.run_path(str(path))
        except Exception as error:
            sys.exit(f"Não consegui ler {path}: {type(error).__name__}: {error}")
    else:
        old = next((name for name in ("count_progress.py", "contar_avanco.py") if (docs / name).is_file()), None)
        if old:
            sys.exit(f"{CONFIG_FILE} não encontrado em {docs}, mas há um {old} lá: o projeto foi montado antes da "
                     "versão 3.0.0 do skill, e a configuração ainda está nesse script. Siga 'Atualizar um projeto já montado', em "
                     "references/rules/setup.md.")
    CONFIGS.clear()
    CONFIGS.update(config.get("CONFIGS") or {})
    for plan in sorted((docs / "plans").glob("*/*.md")):
        if plan.stem == plan.parent.name:
            CONFIGS.setdefault(plan.stem, {})
    GENERAL_SHEET.update(SHEET_DEFAULTS, **(config.get("GENERAL_SHEET") or {}))
    if not CONFIGS:
        sys.exit(f"Nenhum plano encontrado em {docs}: cada um fica em plans/<PLAN>/<PLAN>.md (confira o --docs).")


def use_plan(plan):
    """Carrega a configuração do plano nas constantes globais (PLAN, PENDING_FILE...) usadas pela contagem."""
    if plan not in CONFIGS:
        sys.exit(f"Plano '{plan}' não encontrado: não há plans/{plan}/{plan}.md nem uma entrada dele no {CONFIG_FILE} "
                 f"(planos: {', '.join(CONFIGS)})")
    unknown = sorted(set(CONFIGS[plan]) - set(DEFAULTS))
    if unknown:
        print(f"Nota: CONFIGS['{plan}'], no {CONFIG_FILE}, tem chaves que o script não usa: {', '.join(unknown)}. Se são de uma "
              "versão anterior do skill, apague-as; senão, confira a grafia.\n")
    globals().update(DEFAULTS, **{key: value for key, value in CONFIGS[plan].items() if key in DEFAULTS}, PLAN=plan)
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

# As situações do avanço, na ordem das colunas: cada item está em uma só, e elas somam o total.
SITUATIONS = {"Feitos": {"Feito"}, "Pendentes": PENDING, "Bloqueados": BLOCKED, "Adiados": DEFERRED,
              "Cancelados": {"Cancelado"}}


# ------------------------------------------------------------------------------------- leitura
def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def read_plan(text):
    """Devolve (phases, items): phases = {fase: título}, na ordem do arquivo;
    items = {id: (fase, status, observação, coluna P)}, lidos das tabelas com cabeçalho '| ID |'."""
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
        pends = cel[header["p"]] if header["p"] is not None and len(cel) > header["p"] else ""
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


def solves(pends):
    """Números das pendências que o item resolve, na coluna P: 'P07', 'P07 (parte)', 'P53–P57'. O que está entre parênteses
    ou riscado não conta: '(P53)' é só relacionada."""
    found = set()
    for first, last in re.findall(r"P(\d+)(?:\s*[–—-]\s*P?(\d+))?", re.sub(r"\([^)]*\)|~~.*?~~", "", pends)):
        found.update(range(int(first), int(last or first) + 1))
    return found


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


def situations(phases, items):
    """{fase: {situação: quantidade}}, sem as fases que ainda não têm item. Cada item conta na própria fase, uma vez só."""
    table = {f: dict.fromkeys(SITUATIONS, 0) for f in phases if any(item[0] == f for item in items.values())}
    for f, status, _note, _p in items.values():
        table[f][next(name for name, group in SITUATIONS.items() if status in group)] += 1
    return table


def resolved(amounts):
    """Itens resolvidos: os feitos e os cancelados."""
    return amounts["Feitos"] + amounts["Cancelados"]


def reviews(docs, date):
    """Revisões do dia: os títulos '### F1-01 (revisão) — ... (dd/mm/aaaa)' do <PLAN>-HISTORY.md."""
    path = plan_dir(docs) / f"{PLAN}-HISTORY.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    return len(re.findall(rf"(?m)^### F\d+-\d+.*\(revisão\b.*\({date:%d/%m/%Y}\b", text))


def whole_plan(table):
    """{situação: quantidade} do plano inteiro; table = o que situations() devolve."""
    return {s: sum(amounts[s] for amounts in table.values()) for s in SITUATIONS}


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

    def require(self, first, columns):
        """Anota o problema se faltar na tabela uma coluna sem a qual o avanço ficaria errado."""
        head, _end = self._table(first)
        names = [name.split(" (")[0] for name in cells(self.lines[head])] if head is not None else columns
        missing = [name for name in columns if name not in names]
        if missing:
            self.problems.append(f"a tabela '{first}' não tem a coluna '{', '.join(missing)}': ponha-a no formato do modelo "
                                 "(references/documents.md, seção 8)")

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


class PendingList:
    """A lista de pendências do plano: as tabelas Abertas e Resolvidas do <PLAN>-PENDING.md.

    O que a pessoa escreveu numa linha nunca muda. O script só preenche as duas últimas colunas, pelo status dos itens que
    citam a pendência, e passa a linha para a tabela certa, na ordem dos números. A linha que não muda fica byte a byte
    igual."""

    OPEN, DONE = ("Itens que resolvem", "Faltam"), ("Itens que resolveram", "Resolvida em")

    def __init__(self, path, items, date):
        self.path, self.problems, self.changed, self.done = path, [], [], 0
        self.notes = {"Resolvidas agora": [], "Reabertas": [], "Sem item no plano": []}
        self.original = path.read_bytes().decode("utf-8")
        self.lines = self.original.split("\n")  # com CRLF, cada linha guarda o seu "\r"
        tables, rows = self._read()
        by_number = {}
        for id_, (_f, status, _note, pends) in items.items():
            for n in solves(pends):
                by_number.setdefault(n, []).append((id_, status))
        unknown = [f"P{n:02d} ({', '.join(id_ for id_, _st in by_number[n])})" for n in sorted(set(by_number) - set(rows))]
        if unknown and not self.problems:
            self._problem(f"falta na lista a pendência que um item do plano cita: {', '.join(unknown)}")

        bodies = {kind: [] for kind in tables}
        for n, (kind, values, line) in sorted(rows.items()):
            who = by_number.get(n, [])
            missing = [id_ for id_, status in who if status not in RESOLVED]
            if missing or not (who or kind is self.DONE):  # sem item, a linha fica onde a pessoa a pôs
                goal, last = self.OPEN, ", ".join(missing) or "sem item"
            else:
                goal, last = self.DONE, values.get("Resolvida em") or f"{date:%d/%m/%Y}"
            if goal is not kind:
                self.notes["Resolvidas agora" if goal is self.DONE else "Reabertas"].append(n)
            if goal is self.OPEN and not who:
                self.notes["Sem item no plano"].append(n)
            names = ", ".join(id_ + (" (cancelado)" if status == "Cancelado" else "") for id_, status in who) or "—"
            new = dict(zip(goal, (names, last)))
            if goal is not kind or any(values[c] != v for c, v in new.items()):
                self.changed.append(n)
                line = self._line(n, {**values, **new}, tables, goal)
            bodies.get(goal, []).append(line)
            self.done += goal is self.DONE
        self.total = len(rows)
        for kind, (head, end, _names) in sorted(tables.items(), key=lambda t: -t[1][0]):  # de baixo para cima
            self.lines[head + 2:end] = bodies[kind]

    def _problem(self, text):
        self.problems.append(f"{self.path.name}: {text}")

    @staticmethod
    def _cells(line):
        return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]

    def _read(self):
        """({tabela: (cabeçalho, fim, colunas)}, {número: (tabela, {coluna: texto}, linha)})."""
        tables, rows = {}, {}
        for head, line in enumerate(self.lines):
            names = self._cells(line) if line.startswith("|") else []
            kind = next((k for k in (self.OPEN, self.DONE) if names[:1] == ["Nº"] and set(k) <= set(names)), None)
            if kind is None:
                continue
            if kind in tables:
                self._problem(f"há duas tabelas com a coluna '{kind[0]}': junte-as numa só")
                continue
            if len(set(names)) < len(names):
                self._problem(f"a tabela da coluna '{kind[0]}' tem duas colunas com o mesmo nome")
            end = head + 1
            while end < len(self.lines) and self.lines[end].startswith("|"):
                end += 1
            tables[kind] = (head, end, names)
            for text in self.lines[head + 2:end]:
                values = self._cells(text)
                number = re.fullmatch(r"P(\d+)", values[0]) if values else None
                if not number:
                    self._problem(f"linha sem número na coluna Nº (ex.: P07): {text.strip()[:70]}")
                elif len(values) != len(names):
                    self._problem(f"a linha da {values[0]} tem {len(values)} colunas, e a tabela, {len(names)} (dentro de um texto, "
                                  "escreva \\| no lugar de |)")
                elif int(number.group(1)) in rows:
                    self._problem(f"a {values[0]} está repetida")
                else:
                    rows[int(number.group(1))] = (kind, dict(zip(names, values)), text)
        if len(tables) == 1:
            self._problem(f"falta a tabela '{'Resolvidas' if self.OPEN in tables else 'Abertas'}' da lista de pendências (modelo em "
                          "references/documents.md, seção 4)")
        elif not tables and table_rows(section(self.original, PENDING_SECTION) or []):
            self._problem("a tabela de pendências não tem as colunas do modelo (references/documents.md, seção 4). Uma lista de "
                          "antes de 23/12/2026 se converte como diz references/rules/setup.md, em 'Atualizar um projeto já "
                          "montado'")
        return tables, rows

    def _line(self, n, values, tables, goal):
        """A linha da pendência na tabela `goal`, com o texto dela e as colunas calculadas."""
        names = tables[goal][2] if goal in tables else []
        lost = [c for c, v in values.items() if v and c not in names and c not in self.OPEN + self.DONE]
        if lost and names:
            self._problem(f"a P{n:02d} muda de tabela, e a outra não tem a coluna '{', '.join(lost)}': acrescente-a lá, para o "
                          "texto não se perder")
        return "|" + "|".join(f" {values[c]} " if values.get(c) else " " for c in names) + "|" + (
            "\r" if "\r\n" in self.original else "")

    def save(self):
        text = "\n".join(self.lines)
        if text != self.original:
            self.path.write_bytes(text.encode("utf-8"))
        print(f"{'GRAVADO' if text != self.original else 'JÁ ESTAVA ATUALIZADO'}: {self.path}")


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
            warnings.append(f"O plano {p} está na tabela 'Planos' do {INDEX_FILE}, mas não encontrei plans/{p}/{p}.md: não "
                            "entrou na contagem.")

    # ---- cada plano, pela mesma contagem do --plan (com os adiados somados como itens comuns)
    plans, links = [], {}  # (plano, status, itens, resolvidos, bloqueados); {plano: link para o avanço dele}
    for p in CONFIGS:
        if p not in statuses:
            warnings.append(f"O plano {p} existe, mas não está na tabela 'Planos' do {INDEX_FILE}.")
        use_plan(p)
        links[p] = f"[{p}]({(plan_dir(Path()) / f'{p}-PROGRESS.md').as_posix()})"
        phases, items = read_plan(plan_file(docs, f"{PLAN}.md"))
        total = whole_plan(situations(phases, items))
        plans.append((p, statuses.get(p, "?"), len(items), resolved(total), total["Bloqueados"]))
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


def total_cells(amounts):
    """{coluna: texto} de uma linha do Avanço total: a de uma fase ou a do plano."""
    n = sum(amounts.values())
    return {"Itens": str(n), **{s: str(v) for s, v in amounts.items()}, "% resolvido": pct(resolved(amounts), n)}


def day_text(column, value):
    """Valor de uma coluna da linha do dia, sem a variação: 95, 78% ou 5/9."""
    if isinstance(value, tuple):
        return f"{value[0]}/{value[1]}"
    return f"{value}%" if column.startswith("%") else str(value)


def day_cell(column, value, before):
    """Célula da linha do dia, com a variação em relação à linha anterior da tabela: '95 (+2)', '78% (+1 p.p.)'.

    before = a célula da linha anterior, ou None na primeira linha. Nela, só os feitos variam: foram todos feitos no dia."""
    text, old = day_text(column, value), number(before)
    if before is None and column == "Feitos":
        old = 0
    if old is None or old == value or isinstance(value, tuple) or column == "Revisões":
        return text
    return f"{text} ({value - old:+d}{' p.p.' if column.startswith('%') else ''})"


def by_situation(docs, date, update, phases, items, progress, pending_text):
    """Avanço de um plano pela situação dos itens: conta, mostra, grava (update) e confere. Devolve o código de saída."""
    name, table = f"{PLAN}-PROGRESS.md", situations(phases, items)
    total = whole_plan(table)
    pending = PendingList(plan_dir(docs) / PENDING_FILE, items, date) if pending_text is not None else None
    solved, total_pend = (pending.done, pending.total) if pending else (0, 0)
    warnings = list(pending.problems) if pending else []
    today = {**total, "Total": len(items), "Em aberto": total["Pendentes"] + total["Bloqueados"],
             "% resolvido": pct_int(resolved(total), len(items)),
             "Fases prontas": (sum(resolved(amounts) == sum(amounts.values()) for amounts in table.values()), len(table)),
             "Pendências": (solved, total_pend), "Revisões": reviews(docs, date)}

    # ---- Avanço total
    lines = [(f, PHASE_NAMES.get(f, phases[f]), total_cells(amounts)) for f, amounts in table.items()]
    columns, width = list(total_cells(total)), max(len(title) for _f, title, _values in lines) + 2
    print(f"AVANÇO TOTAL   ({date:%d/%m/%Y})")
    print(f"{'Fase':<{width}}" + "".join(f"{c:>{len(c) + 3}}" for c in columns))
    for _f, title, values in lines + [("", "Total", total_cells(total))]:
        print(f"{title:<{width}}" + "".join(f"{values[c]:>{len(c) + 3}}" for c in columns))
    others = []
    if pending:
        open_points = count_open_points(pending_text)
        others = [(r"Pendências\b", f"Pendências do {PENDING_FILE}",
                   {"Total": str(total_pend), "Resolvidos": str(solved), "%": pct(solved, total_pend)}),
                  (r"Pontos em aberto\b", f"Pontos em aberto do {PENDING_FILE} (restantes)",
                   {"Total": str(open_points), "Resolvidos": "—", "%": "—"})]
        print()
        print(f"PENDÊNCIAS ({PENDING_FILE})")
        print(f"  {'Resolvidas':<19}{solved}/{total_pend} ({pct(solved, total_pend)})")
        for title, numbers in pending.notes.items():
            if numbers:
                print(f"  {title:<19}{', '.join(f'P{n:02d}' for n in numbers)}")
        print(f"  {'Pontos em aberto':<19}{open_points}")

    # ---- linha do dia e conferência com o PROGRESS.md
    diverged = False
    header, days = daily_table(progress)
    if update and header is None:
        sys.exit(f"Nada foi gravado: o {name} não tem a tabela 'Avanço por dia' (cabeçalho '| Data |'). O modelo está em "
                 "references/documents.md, seção 8.")
    print()
    if header is None:
        print(f"Sem a tabela 'Avanço por dia' (cabeçalho '| Data |') no {name}.")
    else:
        earlier = [d for d in days if d < date]
        before = dict(zip(header, days[max(earlier)])) if earlier else {}
        row = [f"{date:%d/%m/%Y}" if c == "Data" else day_cell(c, today[c], before.get(c)) if c in today else "?"
               for c in header]
        if update:
            check_update(date, days, warnings, name)
            file = ProgressFile(plan_dir(docs) / name)
            file.require("Fase", list(SITUATIONS))
            file.require("Data", list(SITUATIONS))
            file.date(date)
            file.fill("Fase", [(rf"{f}\b|{re.escape(plain(title))}$", title, values) for f, title, values in lines] + [
                (r"Total\b", "**Total**", {c: f"**{v}**" if c in ("Itens", "% resolvido") else v
                                           for c, v in total_cells(total).items()})])
            if others:
                file.fill("Outros indicadores", others)
            file.day(date, row)
            header, days = daily_table(file.save())  # com algum problema, para aqui, antes de gravar a lista
            if pending:
                pending.save()
        else:
            print(f"LINHA DO DIA SUGERIDA (tabela 'Avanço por dia' do {name})")
        print("  | " + " | ".join(row) + " |")

        print()
        print(f"CONFERÊNCIA COM O {name}")
        written = dict(zip(header, days.get(date, [])))
        checked = [c for c in header if c in today]
        wrong = [c for c in checked if (pair if isinstance(today[c], tuple) else number)(written.get(c)) != today[c]]
        if not written:
            print(f"  Sem linha de {date:%d/%m/%Y}. Para gravar os números, rode com --update.")
        elif not checked:
            print(f"  Nada a conferir: a tabela não tem nenhuma das colunas que o script conta ({', '.join(today)}).")
        elif wrong:
            diverged = True
            for c in wrong:
                print(f"  DIVERGE em {c}: PROGRESS.md {written.get(c) or '—'} × contagem {day_text(c, today[c])}")
        else:
            print(f"  Confere: {', '.join(checked)}.")
        if written and pending and pending.changed and not update:
            diverged = True
            print(f"  DIVERGE no {PENDING_FILE}: {', '.join(f'P{n:02d}' for n in pending.changed)}. Para atualizar a lista, rode com "
                  "--update.")

    if warnings:
        print()
        print("AVISOS")
        for v in warnings:
            print(f"  - {v}")
    return 1 if (warnings or diverged) else 0


def old_format(docs, date, update, phases, items, progress, pending_text, total_pend):
    """O mesmo, para o plano que ainda não converteu a tabela "Avanço por dia", com "Plano inicial" e "Plano atual". Plano novo
    não usa nada daqui."""
    warnings, table = [], situations(phases, items)
    total = whole_plan(table)
    tot_items, tot_res, tot_blo = len(items), resolved(total), total["Bloqueados"]
    rows = {}  # por fase: (itens, resolvidos, pendentes, bloqueados, adiados, fração resolvida); aqui não há adiados
    for f in phases:
        amounts = table.get(f) or dict.fromkeys(SITUATIONS, 0)
        n, res = sum(amounts.values()), resolved(amounts)
        rows[f] = (n, res, amounts["Pendentes"] + amounts["Adiados"], amounts["Bloqueados"], 0, f"{res}/{n} ({pct(res, n)})")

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
    for id_, (_f, st, _note, _p) in items.items():
        if st in DEFERRED:
            warnings.append(f"{id_} está 'Adiado', e o {PLAN}-PROGRESS.md ainda é do formato antigo, que não tem essa situação: "
                            "converta as tabelas dele, como diz references/rules/setup.md ('Atualizar um projeto já "
                            "montado'). Na contagem, ele entrou como pendente.")

    # ---- Avanço total
    date_title = f"{DATE_CELL} = " if DATE_CELL else ""
    print(f"AVANÇO TOTAL   ({date_title}{date:%d/%m/%Y})")
    cols = [label(c, TOTAL_COLUMNS) for c in ("Itens", "Resolvidos", "Pendentes", "Bloqueados", "Adiados")]
    cols.append("Resolvido")  # o percentual dela vai na coluna "Resolvidos" do PROGRESS.md
    widths = [max(len(c), *(len(str(rows[f][i])) for f in phases)) + 3 for i, c in enumerate(cols)]
    width = max(len(PHASE_NAMES.get(f, t)) for f, t in phases.items()) + 2
    print(f"{'Fase':<{width}}" + "".join(f"{c:>{w}}" for c, w in zip(cols, widths)))
    for f, t in phases.items():
        print(f"{PHASE_NAMES.get(f, t):<{width}}" + "".join(f"{str(v):>{w}}" for v, w in zip(rows[f], widths)))
    print()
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
    values = [("Data", f"{date:%d/%m/%Y}")]
    if INITIAL_ITEMS is not None:
        values += [("Resolvidos (inicial)", res_initial), ("Itens (inicial)", INITIAL_ITEMS)]
    values += [("Resolvidos (atual)", tot_res), ("Itens (atual)", tot_items), ("Bloqueados", tot_blo)]
    if removed is not None:
        values += [("Removidas", removed), ("Total de pendências", total_pend)]
    if not update:
        print()
        print(f"AVANÇO POR DIA   (linha de {date:%d/%m/%Y})")
        for name, v in values:
            print(f"  {label(name, DAILY_COLUMNS):<28}{v}")

    # ---- linha do dia sugerida e conferência com o PROGRESS.md
    diverged = False
    header, days = daily_table(progress)
    if update and header is None:
        sys.exit(f"Nada foi gravado: o {PLAN}-PROGRESS.md não tem a tabela 'Avanço por dia' (cabeçalho '| Data |'). O modelo "
                 "está em references/documents.md, seção 8.")
    print()
    if header is None:
        print(f"Sem a tabela 'Avanço por dia' (cabeçalho '| Data |') no {PLAN}-PROGRESS.md.")
    else:
        earlier = [d for d in days if d < date]
        prev = dict(zip(header, days[max(earlier)])) if earlier else None
        prev_current = pair(prev.get("Plano atual")) if prev else None
        prev_current = prev_current or (0, 0)
        left, plural = tot_items - tot_res, "" if tot_blo == 1 else "s"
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
            elif name == "Δ" and prev is None:
                suggestion.append("—")  # primeira linha da tabela
            elif name == "Δ":
                suggestion.append(f"{pct_int(tot_res, tot_items) - pct_int(*prev_current):+d} p.p.")
            elif name == "Em aberto":
                suggestion.append(f"{left} ({left - tot_blo} + {tot_blo} bloqueado{plural})")
            elif name == "Pendências" and removed is None:
                suggestion.append("—")
            elif name == "Pendências":
                suggestion.append(f"{removed}/{total_pend} ({pct(removed, total_pend)})")
            else:
                suggestion.append("?")
        if update:
            check_update(date, days, warnings, f"{PLAN}-PROGRESS.md")
            lines = []
            for f, t in phases.items():
                n, res, pen, blo, _later, _share = rows[f]
                name = PHASE_NAMES.get(f, t)
                lines.append((rf"{f}\b|{re.escape(plain(name))}$", name, {
                    "Itens": str(n), "Resolvidos": f"{res} ({pct(res, n)})", "Pendentes": str(pen), "Bloqueados": str(blo)}))
            lines.append((r"Total\b", "**Total**", {
                "Itens": f"**{tot_items}**", "Resolvidos": f"**{tot_res} ({pct(tot_res, tot_items)})**",
                "Pendentes": str(sum(r[2] for r in rows.values())), "Bloqueados": str(tot_blo)}))
            file = ProgressFile(plan_dir(docs) / f"{PLAN}-PROGRESS.md")
            file.date(date)
            file.fill("Fase", lines)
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
        sys.exit(f"O projeto tem {len(CONFIGS)} planos: diga qual contar com --plan ({', '.join(CONFIGS)}), ou conte o "
                 "projeto inteiro com --all.")
    use_plan(a.plan or next(iter(CONFIGS)))
    folder = plan_dir(docs)

    plan = plan_file(docs, f"{PLAN}.md")
    progress = plan_file(docs, f"{PLAN}-PROGRESS.md")
    if PENDING_FILE is None and (folder / f"{PLAN}-PENDING.md").is_file():
        globals()["PENDING_FILE"] = f"{PLAN}-PENDING.md"
    pending_text = None
    if PENDING_FILE:
        if not (folder / PENDING_FILE).is_file():
            sys.exit(f"{PENDING_FILE} não encontrado em {folder} (confira PENDING_FILE em CONFIGS['{PLAN}'])")
        pending_text = (folder / PENDING_FILE).read_text(encoding="utf-8")

    phases, items = read_plan(plan)
    total_pend = max((int(p) for *_, pends in items.values() for p in re.findall(r"P(\d+)", pends)), default=0)
    if pending_text is None and total_pend:
        sys.exit(f"O {PLAN}.md cita pendências (até P{total_pend:02d}), mas não há {PLAN}-PENDING.md em {folder}.")

    if "Plano atual" in (daily_table(progress)[0] or []):
        return old_format(docs, date, a.update, phases, items, progress, pending_text, total_pend)
    return by_situation(docs, date, a.update, phases, items, progress, pending_text)


if __name__ == "__main__":
    sys.exit(main())
