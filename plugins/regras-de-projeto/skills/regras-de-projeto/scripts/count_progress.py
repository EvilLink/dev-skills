#!/usr/bin/env python3
"""Conta o avanço de um plano ou do projeto inteiro e atualiza o arquivo de avanço (padrão de projetos).

Roda direto da pasta do skill, sem cópia nem configuração no projeto: acha os planos pelas pastas docs/plans/<PLAN>/.

O que contar:
  --plan <PLAN>  um plano, fase por fase: as tabelas de fase do <PLAN>.md, as revisões do dia no <PLAN>-HISTORY.md e, se ele
                 existir, o <PLAN>-PENDING.md (pendências e pontos em aberto). O avanço fica no <PLAN>-PROGRESS.md.
  --all          o projeto, plano por plano, encerrados inclusive: os itens de cada <PLAN>.md, o status dele na tabela
                 "Planos" do INDEX.md e o registro geral do PENDING.md. O avanço fica no docs/PROGRESS.md.

O que fazer:
  --read         (padrão) conta, mostra, sugere a linha do dia e confere a que já estiver lá. Nunca grava.
  --update       faz a mesma contagem, grava no arquivo de avanço a data, o "Avanço total" e a linha de hoje (no plano, também
                 a do "Avanço por fase"), e confere. Se o plano tem a lista de pendências, preenche nela os itens de cada uma
                 e passa as resolvidas para a tabela delas. Não toca em mais nada: textos, linhas dos outros dias, linhas e
                 colunas que não conhece. Dia que passou sem linha continua sem ela. Para, sem gravar nada, se houver algum
                 aviso.

Uso (Python 3.8+, sem pacotes extras), a partir da raiz do projeto:
    python <pasta do skill>/scripts/count_progress.py --plan MIGRATION
    python <pasta do skill>/scripts/count_progress.py --plan MIGRATION --update
    python <pasta do skill>/scripts/count_progress.py --all --update --docs outra/pasta
    python <pasta do skill>/scripts/count_progress.py --plan MIGRATION --read --date 2026-12-10

Termina com código 1 quando há avisos (uma pendência citada que não está na lista...) ou divergência na conferência com o
que está gravado, e quando para porque falta um arquivo ou ele não segue o modelo. Só lê o formato atual dos arquivos.
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

# As situações do avanço, na ordem das colunas: cada item está em uma só, e elas somam o total.
SITUATIONS = {"Feitos": {"Feito"}, "Pendentes": {"Pendente", "Em análise", "Aprovado"}, "Bloqueados": {"Bloqueado"},
              "Adiados": {"Adiado"}, "Cancelados": {"Cancelado"}}
STATUS = set().union(*SITUATIONS.values())
RESOLVED = SITUATIONS["Feitos"] | SITUATIONS["Cancelados"]

PENDING_SECTION, OPEN_POINTS_SECTION = "## Pendências", "## Pontos em aberto"
OUTDATED = ("Se o projeto é de uma versão anterior do skill, atualize-o antes, como diz references/rules/setup.md, em "
            "'Atualizar um projeto já montado'.")


# ------------------------------------------------------------------------------------ arquivos
def find_plans(docs):
    """Os planos do projeto: cada pasta docs/plans/<PLAN>/ com o seu <PLAN>.md."""
    found = sorted(file.stem for file in (docs / "plans").glob("*/*.md") if file.stem == file.parent.name)
    if not found:
        sys.exit(f"Nenhum plano encontrado em {docs}: cada um fica em plans/<PLAN>/<PLAN>.md (confira o --docs). {OUTDATED}")
    return found


def choose_plan(docs, plan):
    """O plano do --plan ou, sem ele, o único do projeto."""
    found = find_plans(docs)
    if plan is None and len(found) > 1:
        sys.exit(f"O projeto tem {len(found)} planos: diga qual com --plan ({', '.join(found)}), ou use --all para o projeto "
                 "inteiro.")
    if plan is not None and plan not in found:
        sys.exit(f"Plano '{plan}' não encontrado: não há plans/{plan}/{plan}.md em {docs} (planos: {', '.join(found)}).")
    return plan or found[0]


def plan_path(docs, plan, ending):
    """Um arquivo do plano: plan_path(docs, "ROLES", "-PROGRESS.md")."""
    return docs / "plans" / plan / f"{plan}{ending}"


def read(path):
    """Texto de um arquivo; para, com uma mensagem clara, se ele não existir."""
    if not path.is_file():
        sys.exit(f"{path.name} não encontrado em {path.parent} (confira o --docs).")
    return path.read_text(encoding="utf-8")


# ------------------------------------------------------------------------------------- leitura
def cells(line):
    """As células de uma linha de tabela, sem os espaços em volta. Dentro de um texto, '\\|' não separa as colunas."""
    found = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:]]
    return found[:-1] if len(found) > 1 and not found[-1] else found  # depois da última barra não há célula


def read_plan(path):
    """Devolve (phases, items) de um <PLAN>.md: phases = {fase: título}, na ordem do arquivo; items = {id: (fase, status,
    coluna P)}, lidos das tabelas com cabeçalho '| ID |'. Para numa linha delas que não é um item: pulada, ela sumiria da
    conta."""
    phases, items, header, inside = {}, {}, None, False
    for n, line in enumerate(read(path).splitlines(), 1):
        row = cells(line) if line.startswith("|") else []
        inside = inside and bool(row)  # numa tabela de itens
        m = re.match(r"## (F\d+)\s*[—–-]\s*(.+?)\s*$", line)
        if m:
            phases[m.group(1)] = f"{m.group(1)} — {m.group(2)}"
            continue
        if row[:1] == ["ID"]:
            header, inside = row, True
            if "Status" not in header:
                sys.exit(f"{path.name} linha {n}: tabela de itens sem a coluna 'Status'")
            continue
        m = re.fullmatch(r"(F\d+)-\d+", row[0]) if row else None
        if not m:
            if inside and not re.fullmatch(r"[\s|:-]+", line):
                sys.exit(f"{path.name} linha {n}: '{row[0]}' não é o ID de um item (ex.: F1-01, sem riscar nem destacar)")
            continue
        if header is None:
            sys.exit(f"{path.name} linha {n}: item fora de uma tabela com cabeçalho '| ID | ... | Status | ...'")
        item = dict(zip(header, row))
        id_, status = item["ID"], item.get("Status", "")
        if status not in STATUS:
            sys.exit(f"{path.name} linha {n}: status '{status}' desconhecido em {id_}")
        if id_ in items:
            sys.exit(f"{path.name} linha {n}: {id_} repetido")
        items[id_] = (m.group(1), status, item.get("P", ""))
        phases.setdefault(m.group(1), m.group(1))
    if not items:
        sys.exit(f"Nenhum item de fase encontrado no {path.name}")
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
    """As linhas de dados da primeira tabela de `lines` (nenhuma, se não houver tabela)."""
    header = next((i for i, l in enumerate(lines) if l.startswith("|")), len(lines))
    rows = lines[header + 2:]  # pula o cabeçalho e o separador
    return rows[:next((i for i, l in enumerate(rows) if not l.startswith("|")), len(rows))]


def open_points(text):
    """Tópicos ('- ') da seção de pontos em aberto (0 se ela não existir)."""
    return sum(1 for l in section(text, OPEN_POINTS_SECTION) or [] if l.startswith("- "))


def solves(pends):
    """Números das pendências que o item resolve, na coluna P: 'P07', 'P07 (parte)', 'P53–P57'. O que está entre parênteses
    ou riscado não conta: '(P53)' é só relacionada."""
    found = set()
    for first, last in re.findall(r"P(\d+)(?:\s*[–—-]\s*P?(\d+))?", re.sub(r"\([^)]*\)|~~.*?~~", "", pends)):
        found.update(range(int(first), int(last or first) + 1))
    return found


def index_plans(text):
    """{plano: status} da tabela da seção "Planos" do INDEX.md (a primeira coluna é o prefixo, com ou sem link)."""
    lines, plans = section(text, "## Planos"), {}
    if lines is None:
        sys.exit("INDEX.md: seção '## Planos' não encontrada")
    for line in table_rows(lines):
        cel = cells(line)
        m = re.match(r"\[?([A-Z][A-Z0-9_-]*)\]?", cel[0])
        if not m:
            sys.exit(f"INDEX.md: não consegui ler o prefixo do plano em '{cel[0]}' (tabela '## Planos')")
        plans[m.group(1)] = cel[-1]
    return plans


def daily_table(text, first="Data"):
    """(cabeçalho, {data: células}) da tabela de um PROGRESS.md com uma linha por dia: a que começa com '| Data |' é o "Avanço
    por dia"; com '| Dia |', o "Avanço por fase"."""
    lines = text.splitlines()
    ini = next((i for i, l in enumerate(lines) if l.startswith("|") and cells(l)[:1] == [first]), None)
    if ini is None:
        return None, {}
    days = {}
    for l in table_rows(lines[ini:]):
        cel = cells(l)
        try:
            days[datetime.datetime.strptime(cel[0], "%d/%m/%Y").date()] = cel
        except ValueError:
            continue
    return cells(lines[ini]), days


def read_daily(path):
    """(cabeçalho, {data: células}) do "Avanço por dia" de um PROGRESS.md; para, com uma mensagem clara, se ele não segue o
    modelo."""
    header, days = daily_table(path.read_text(encoding="utf-8")) if path.is_file() else (None, {})
    missing = [c for c in SITUATIONS if c not in (header or ())]
    if missing:
        problem = (f"falta a coluna {', '.join(missing)} na tabela 'Avanço por dia'" if header else
                   "falta a tabela 'Avanço por dia' (cabeçalho '| Data |')" if path.is_file() else "o arquivo não existe")
        sys.exit(f"{path}: {problem}. O modelo está em references/documents.md, seção {13 if path.name == 'PROGRESS.md' else 8}. "
                 f"{OUTDATED}")
    return header, days


def pair(cell):
    m = re.match(r"\s*(\d+)/(\d+)", cell or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


def number(cell):
    m = re.match(r"\s*(\d+)", cell or "")
    return int(m.group(1)) if m else None


# --------------------------------------------------------------------------------------- conta
def pct_int(a, b):
    """Percentual inteiro. O meio sobe, como no Excel: 10 de 16 são 63%."""
    return (200 * a + b) // (2 * b) if b else 0


def pct(a, b):
    return f"{pct_int(a, b)}%" if b else "—"


def situations(phases, items):
    """{fase: {situação: quantidade}}, sem as fases que ainda não têm item. Cada item conta na própria fase, uma vez só."""
    table = {f: dict.fromkeys(SITUATIONS, 0) for f in phases if any(item[0] == f for item in items.values())}
    for f, status, _p in items.values():
        table[f][next(name for name, group in SITUATIONS.items() if status in group)] += 1
    return table


def add_up(parts):
    """{situação: quantidade} de várias fases ou planos somados."""
    parts = list(parts)
    return {s: sum(amounts[s] for amounts in parts) for s in SITUATIONS}


def resolved(amounts):
    """Itens resolvidos: os feitos e os cancelados."""
    return amounts["Feitos"] + amounts["Cancelados"]


def waits_for(amounts):
    """O que a fase espera, quando nada dela dá para fazer agora: 'bloqueado' (uma decisão), 'adiado' ou ''."""
    return "" if amounts["Pendentes"] else "bloqueado" if amounts["Bloqueados"] else "adiado" if amounts["Adiados"] else ""


def reviews(docs, plan, date):
    """Revisões do dia: os títulos '### F1-01 (revisão) — ... (dd/mm/aaaa)' do <PLAN>-HISTORY.md."""
    path = plan_path(docs, plan, "-HISTORY.md")
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    return len(re.findall(rf"(?m)^### F\d+-\d+.*\(revisão\b.*\({date:%d/%m/%Y}\b", text))


def day_numbers(phases):
    """{coluna: valor} da linha do dia, no que o plano e o projeto têm em comum; phases = a contagem de cada fase."""
    phases = list(phases)
    total = add_up(phases)
    n = sum(total.values())
    return {**total, "Total": n, "Em aberto": total["Pendentes"] + total["Bloqueados"],
            "% resolvido": pct_int(resolved(total), n),
            "Fases prontas": (sum(resolved(amounts) == sum(amounts.values()) for amounts in phases), len(phases))}


# --------------------------------------------------------------------------------------- texto
def plain(cell):
    """Texto da célula sem o negrito, as crases e o link."""
    return re.sub(r"\]\([^)]*\)|[*`\[]", "", cell)


def total_cells(amounts):
    """{coluna: texto} de uma linha do Avanço total: a de uma fase, a de um plano ou a do Total."""
    n = sum(amounts.values())
    return {"Itens": str(n), **{s: str(v) for s, v in amounts.items()}, "% resolvido": pct(resolved(amounts), n)}


def phase_cell(amounts):
    """Célula do "Avanço por fase": os itens resolvidos sobre os da fase e o que ela espera: '28/33', '10/16 (bloqueado)'."""
    wait = waits_for(amounts)
    return f"{resolved(amounts)}/{sum(amounts.values())}" + (f" ({wait})" if wait else "")


def day_text(column, value):
    """Valor de uma coluna da linha do dia, sem a variação: 95, 78% ou 5/9."""
    if isinstance(value, tuple):
        return f"{value[0]}/{value[1]}"
    return f"{value}%" if column.startswith("%") else str(value)


def day_cell(column, value, before):
    """Célula da linha do dia, com a variação em relação a `before`, a célula da linha anterior da tabela: '95 (+2)',
    '78% (+1 p.p.)'. Sem ela, só o número."""
    text, old = day_text(column, value), number(before)
    if old is None or old == value or isinstance(value, tuple) or column == "Revisões":
        return text
    return f"{text} ({value - old:+d}{' p.p.' if column.startswith('%') else ''})"


# ----------------------------------------------------------------------------------- gravação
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
        self.problems.append(f"não encontrei a tabela '| {first} | ... |': acrescente-a pelo modelo (references/documents.md)")
        return None, None

    def _put(self, index, values, insert=False):
        line = "|" + "|".join(f" {v} " if v else " " for v in values) + "|"
        if insert:
            self.lines.insert(index, line + ("\r" if "\r\n" in self.original else ""))
        elif cells(self.lines[index]) != values:
            self.lines[index] = line + ("\r" if self.lines[index].endswith("\r") else "")

    def date(self, date):
        for i, line in enumerate(self.lines):
            new = re.sub(r"(?<=^Atualizado em: \*\*)(\d\d/\d\d/\d{4}|DD/MM/AAAA)(?=\*\*)", f"{date:%d/%m/%Y}", line)
            if new != line or line.startswith(f"Atualizado em: **{date:%d/%m/%Y}**"):
                self.lines[i] = new
                return
        self.problems.append("não encontrei a linha 'Atualizado em: **DD/MM/AAAA**'")

    def fill(self, first, rows):
        """Preenche uma tabela. rows = [(padrão da primeira célula, primeira célula de uma linha nova, {coluna: valor})].

        A linha que falta entra antes do Total. As linhas e as colunas que o script não conhece ficam como estão. Uma coluna
        de situação que falta é um problema: sem ela, o avanço ficaria errado."""
        head, end = self._table(first)
        if head is None:
            return
        names = [name.split(" (")[0] for name in cells(self.lines[head])]
        missing = [name for name in SITUATIONS if name in rows[0][2] and name not in names]
        if missing:
            self.problems.append(f"a tabela '{first}' não tem a coluna '{', '.join(missing)}': ponha-a no formato do modelo "
                                 "(references/documents.md)")
            return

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

    def _day(self, head, end, date):
        """Linha do arquivo em que está o dia, ou None."""
        return next((i for i in range(head + 2, end) if cells(self.lines[i])[0] == f"{date:%d/%m/%Y}"), None)

    def day(self, date, row):
        """Corrige a linha do dia ou a acrescenta no fim da tabela "Avanço por dia"."""
        head, end = self._table("Data")
        if "?" in row:
            unknown = [name for name, value in zip(cells(self.lines[head]), row) if value == "?"]
            self.problems.append(f"não sei preencher a coluna '{', '.join(unknown)}' da tabela 'Avanço por dia'")
            return
        index = self._day(head, end, date)
        self._put(end if index is None else index, row, insert=index is None)

    def phases(self, date, values):
        """O mesmo, na tabela "Avanço por fase"; values = {fase: célula}. A fase que ainda não tem coluna ganha uma no fim, com
        "—" nos dias em que ela não existia."""
        head, end = self._table("Dia")
        if head is None:
            return
        names = cells(self.lines[head])
        new = [phase for phase in values if phase not in names]
        if new:
            names += new
            self._put(head, names)
            line = self.lines[head + 1]
            self.lines[head + 1] = line.rstrip() + "---|" * len(new) + ("\r" if line.endswith("\r") else "")
            for i in range(head + 2, end):
                self._put(i, cells(self.lines[i]) + ["—"] * len(new))
        index = self._day(head, end, date)
        old = dict(zip(names, cells(self.lines[index]))) if index is not None else {}
        self._put(end if index is None else index, [f"{date:%d/%m/%Y}"] + [values.get(n, old.get(n, "")) for n in names[1:]],
                  insert=index is None)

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
        for id_, (_f, status, pends) in items.items():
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

    def _read(self):
        """({tabela: (cabeçalho, fim, colunas)}, {número: (tabela, {coluna: texto}, linha)})."""
        tables, rows = {}, {}
        for head, line in enumerate(self.lines):
            names = cells(line) if line.startswith("|") else []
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
                values = cells(text)
                found = re.fullmatch(r"P(\d+)", values[0]) if values else None
                if not found:
                    self._problem(f"linha sem número na coluna Nº (ex.: P07): {text.strip()[:70]}")
                elif len(values) != len(names):
                    self._problem(f"a linha da {values[0]} tem {len(values)} colunas, e a tabela, {len(names)} (dentro de um "
                                  "texto, escreva \\| no lugar de |)")
                elif int(found.group(1)) in rows:
                    self._problem(f"a {values[0]} está repetida")
                else:
                    rows[int(found.group(1))] = (kind, dict(zip(names, values)), text)
        if len(tables) == 1:
            self._problem(f"falta a tabela '{'Resolvidas' if self.OPEN in tables else 'Abertas'}' da lista de pendências "
                          "(modelo em references/documents.md, seção 4)")
        elif not tables and table_rows(section(self.original, PENDING_SECTION) or []):
            self._problem(f"a tabela de pendências não tem as colunas do modelo (references/documents.md, seção 4). {OUTDATED}")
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
    """Para o --update, sem gravar, quando há avisos ou uma linha com data depois de hoje."""
    newest = max(days, default=date)
    if newest > date:
        warnings = warnings + [f"O {name} tem uma linha de {newest:%d/%m/%Y}, e hoje é {date:%d/%m/%Y}: corrija a data dela ou "
                               "o relógio da máquina."]
    if warnings:
        sys.exit(f"Nada foi gravado no {name}. Resolva antes:\n" + "\n".join(f"  - {w}" for w in warnings))


# ------------------------------------------------------------------------------------- comandos
def report(path, first, lines, today, extra, warnings, date, update, others=(), pending=None, phases=None):
    """Mostra o avanço, grava (update) e confere, do mesmo jeito para um plano e para o projeto. Devolve o código de saída.

    path = o PROGRESS.md; first = título da primeira coluna do Avanço total; lines = as linhas dele, como no
    ProgressFile.fill(); today = {coluna: valor} da linha do dia; extra = (título, {nome: texto}) do que mais mostrar. Só do
    plano: others = linhas de "Outros indicadores"; pending = a lista de pendências, gravada junto; phases = {fase: célula} da
    linha do "Avanço por fase"."""
    columns = [first, *lines[0][2]]
    total = {**dict.fromkeys(columns[1:], ""), **total_cells({s: today[s] for s in SITUATIONS})}
    table = [columns, *([plain(cell), *values.values()] for _pattern, cell, values in lines), ["Total", *total.values()]]
    widths = [max(map(len, column)) for column in zip(*table)]
    print(f"AVANÇO TOTAL   ({date:%d/%m/%Y})")
    for row in table:
        print("   ".join(f"{text:<{w}}" if name in (first, "Status") else f"{text:>{w}}"
                         for name, text, w in zip(columns, row, widths)))
    if extra:
        print(f"\n{extra[0]}")
        for name, text in extra[1].items():
            print(f"  {name:<19}{text}")
    print()

    header, days = read_daily(path)
    earlier = [d for d in days if d < date]
    # Na primeira linha, os feitos de um plano são todos do dia, porque ele nasceu nele; os do projeto podem ser de antes.
    before = dict(zip(header, days[max(earlier)])) if earlier else {"Feitos": "0"} if first == "Fase" else {}
    row = [f"{date:%d/%m/%Y}" if c == "Data" else day_cell(c, today[c], before.get(c)) if c in today else "?" for c in header]
    if update:
        check_update(date, days, warnings, path.name)
        file = ProgressFile(path)
        file.date(date)
        bold = {c: f"**{v}**" if c in ("Itens", "% resolvido") else v for c, v in total.items()}
        file.fill(first, [*lines, (r"Total\b", "**Total**", bold)])
        if others:
            file.fill("Outros indicadores", others)
        file.day(date, row)
        if phases:
            file.phases(date, phases)
        header, days = daily_table(file.save())  # com algum problema, para aqui, antes de gravar a lista
        if pending:
            pending.save()
    else:
        print(f"LINHA DO DIA SUGERIDA (tabela 'Avanço por dia' do {path.name})")
    print(f"  | {' | '.join(row)} |")
    if phases:
        print(f"  Por fase: {', '.join(f'{phase} {cell}' for phase, cell in phases.items())}")

    print(f"\nCONFERÊNCIA COM O {path.name}")
    written, counted, diverged = dict(zip(header, days.get(date, ()))), [c for c in header if c in today], []
    if written:
        diverged = [f"em {c}: {path.name} {written.get(c) or '—'} × contagem {day_text(c, today[c])}" for c in counted
                    if (pair if isinstance(today[c], tuple) else number)(written.get(c)) != today[c]]
        if phases:
            names, saved = daily_table(path.read_text(encoding="utf-8"), "Dia")
            saved = dict(zip(names or (), saved.get(date, ())))
            diverged += [f"no 'Avanço por fase', em {phase}: {saved.get(phase) or '—'} × contagem {cell}"
                         for phase, cell in phases.items() if saved.get(phase) != cell]
        if pending and pending.changed and not update:
            diverged.append(f"no {pending.path.name}: {', '.join(f'P{n:02d}' for n in pending.changed)}. Para atualizar a lista, "
                            "rode com --update.")
    if not written:
        print(f"  Sem linha de {date:%d/%m/%Y}."
              + (" Para gravar os números, rode com --update." if date == datetime.date.today() else ""))
    elif not diverged:
        print(f"  Confere: {', '.join(counted)}.")
    for text in diverged:
        print(f"  DIVERGE {text}")
    if warnings:
        print("\nAVISOS")
        for text in warnings:
            print(f"  - {text}")
    return 1 if warnings or diverged else 0


def count_plan(docs, plan, date, update):
    """Avanço de um plano (--plan), fase por fase."""
    phases, items = read_plan(plan_path(docs, plan, ".md"))
    table, path = situations(phases, items), plan_path(docs, plan, "-PENDING.md")
    pending, extra, others = None, (), ()
    if path.is_file():
        pending, points = PendingList(path, items, date), str(open_points(path.read_text(encoding="utf-8")))
        share = pct(pending.done, pending.total)
        moves = {title: ", ".join(f"P{n:02d}" for n in numbers) for title, numbers in pending.notes.items() if numbers}
        extra = (f"PENDÊNCIAS ({path.name})", {"Resolvidas": f"{pending.done}/{pending.total} ({share})", **moves,
                                               "Pontos em aberto": points})
        others = [(r"Pendências\b", f"Pendências do {path.name}",
                   {"Total": str(pending.total), "Resolvidos": str(pending.done), "%": share}),
                  (r"Pontos em aberto\b", f"Pontos em aberto do {path.name} (restantes)",
                   {"Total": points, "Resolvidos": "—", "%": "—"})]
    elif any(solves(pends) for _f, _status, pends in items.values()):
        sys.exit(f"O {plan}.md cita pendências na coluna P, mas não há {path.name} em {path.parent}.")
    today = {**day_numbers(table.values()), "Pendências": (pending.done, pending.total) if pending else (0, 0),
             "Revisões": reviews(docs, plan, date)}
    lines = [(rf"{f}\b", phases[f], total_cells(amounts)) for f, amounts in table.items()]
    return report(plan_path(docs, plan, "-PROGRESS.md"), "Fase", lines, today, extra, list(pending.problems) if pending else [],
                  date, update, others, pending, {f: phase_cell(amounts) for f, amounts in table.items()})


def project_plans(docs):
    """({plano: contagem de cada fase}, {plano: status}, avisos), na ordem da tabela "Planos" do INDEX.md."""
    statuses, found = index_plans(read(docs / "INDEX.md")), find_plans(docs)
    warnings = [f"O plano {p} está na tabela 'Planos' do INDEX.md, mas não há plans/{p}/{p}.md: não entrou na contagem."
                for p in statuses if p not in found]
    warnings += [f"O plano {p} existe, mas não está na tabela 'Planos' do INDEX.md." for p in found if p not in statuses]
    order = [p for p in statuses if p in found] + [p for p in found if p not in statuses]
    return {p: situations(*read_plan(plan_path(docs, p, ".md"))) for p in order}, statuses, warnings


def count_project(docs, date, update):
    """Avanço do projeto inteiro (--all), plano por plano, com o registro geral."""
    tables, statuses, warnings = project_plans(docs)
    text = read(docs / "PENDING.md")
    pending = section(text, PENDING_SECTION)
    if pending is None:
        sys.exit(f"PENDING.md: seção '{PENDING_SECTION}' não encontrada (com a tabela esvaziada, deixe a seção, sem a tabela).")
    general = {"Pendências gerais": len(table_rows(pending)), "Pontos em aberto": open_points(text)}
    today = {**day_numbers(amounts for table in tables.values() for amounts in table.values()), **general,
             "Revisões": sum(reviews(docs, p, date) for p in tables)}
    lines = [(rf"{re.escape(p)}(?![\w-])", f"[{p}](plans/{p}/{p}-PROGRESS.md)",
              {"Status": statuses.get(p, "?"), **total_cells(add_up(table.values()))}) for p, table in tables.items()]
    return report(docs / "PROGRESS.md", "Plano", lines, today, ("REGISTRO GERAL (PENDING.md)", general), warnings, date, update)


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
    ap.add_argument("--date", metavar="AAAA-MM-DD", type=datetime.date.fromisoformat,
                    help="só com o --read: confere a linha de outro dia (padrão: hoje)")
    ap.add_argument("--docs", default="docs", help="pasta dos documentos do projeto, a que tem plans/ (padrão: docs)")
    a = ap.parse_args()
    if a.update and a.date:
        ap.error("o --update grava só a linha de hoje; o --date vale só com o --read")
    docs = Path(a.docs).resolve()
    date = a.date or datetime.date.today()
    if a.all:
        return count_project(docs, date, a.update)
    return count_plan(docs, choose_plan(docs, a.plan), date, a.update)


if __name__ == "__main__":
    sys.exit(main())
