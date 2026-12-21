#!/usr/bin/env python3
"""Conta o avanço do plano e confere com o <PLAN>-PROGRESS.md (padrão de projetos).

Lê as tabelas de fase do <PLAN>.md, a tabela de Pendências e os Pontos em aberto do <PLAN>-PENDING.md
(módulo A, se configurado) e a tabela "Avanço por dia" do <PLAN>-PROGRESS.md. Imprime os valores a digitar na
planilha <PLAN>-PROGRESS.xlsx, sugere a linha do dia e confere a linha que já estiver lá.
Só lê os arquivos; não altera nada.

Um script por projeto, em docs/, para todos os planos: cada plano tem a sua configuração em CONFIGS, e os
arquivos dele ficam em docs/plans/<PLAN>/ (ou na pasta indicada em "DIR").

Com --all, conta o projeto inteiro: soma os itens de todos os planos de CONFIGS (encerrados inclusive), lê o status
de cada um na tabela "Planos" do INDEX.md, conta as pendências e os pontos em aberto do docs/PENDING.md e confere a
tabela "Avanço por dia" do docs/PROGRESS.md.

Uso (Python 3.8+, sem pacotes extras; no Windows, se `python` não estiver no PATH, use `py`):
    python docs/count_progress.py                          # projeto com um plano só; data de hoje
    python docs/count_progress.py --plan MIGRATION         # com mais de um plano, diga qual
    python docs/count_progress.py --plan MIGRATION --date 2026-12-10
    python docs/count_progress.py --all                    # o projeto inteiro
    python docs/count_progress.py --docs outra/pasta

Termina com código 1 quando há avisos (item novo fora de CREATED_LATER, adiado sem a marca...) ou divergência na
conferência com o PROGRESS.md. Para, sem contar, quando não encontra um arquivo de que precisa.
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

# ======================================================================== CONFIGURAÇÃO DO PROJETO
# Preencha ao instalar o script no projeto: uma entrada por plano, com o prefixo do plano como chave
# (MIGRATION → MIGRATION.md, MIGRATION-PROGRESS.md). Plano novo: copie uma entrada e ajuste. Chave que
# não aparece numa entrada fica com o valor de DEFAULTS, abaixo.
# A configuração de cada plano anda junto com os "Parâmetros do plano" do <PLAN>-PROGRESS.md dele: quando um
# mudar, mude o outro. As regras de contagem estão no skill regras-de-projeto (rules/counting.md).

CONFIGS = {
    "PLAN": {
        # Pasta dos arquivos do plano, relativa à pasta do script. None = "plans/<PLAN>" (o padrão). "." = ao lado
        # do script, para projetos montados antes das pastas por plano.
        "DIR": None,

        # Plano inicial: quantos itens o plano tinha no primeiro dia. O denominador fica fixo, e isso torna
        # os dias comparáveis. None desliga a métrica. Todo item criado depois do primeiro dia entra em
        # CREATED_LATER (e na lista "Itens criados depois" do PROGRESS.md).
        "INITIAL_ITEMS": None,
        "CREATED_LATER": set(),

        # Nome de cada fase na saída (opcional). Sem ele, vale o título "## F1 — ..." do plano.
        "PHASE_NAMES": {},

        # Módulo A (pendências), opcional. None desliga: sem os indicadores de pendências e de pontos em aberto.
        "PENDING_FILE": None,                        # na pasta do plano, ex.: "PLAN-PENDING.md"
        "PENDING_SECTION": "## Pendências",          # começo do título da seção, ex.: "## Pendências de migração"
        "OPEN_POINTS_SECTION": "## Pontos em aberto",  # começo do título da seção dos pontos em aberto

        # Blocos (opcional). Sem MAIN_BLOCK, o avanço é um bloco só, com todas as fases. O módulo B (adiados) é o
        # bloco com DEFERRED_PHASE; sem ele, o status "Adiado" não existe e, se aparecer, conta como pendente,
        # com aviso. No Sistema Exemplo, a "Lógica" são as fases F1–F7 sem os itens de tela; os itens de tela
        # ficam adiados para a F8 (bloco "GUI"), e a F9 é o "Fechamento".
        "MAIN_BLOCK": None,            # ex.: "Lógica"
        "MAIN_PHASES": [],             # ex.: ["F1", "F2", "F3", "F4", "F5", "F6", "F7"]
        "DEFERRED_PHASE": None,        # fase que recebe os itens adiados das fases principais, ex.: "F8"
        "DEFERRED_NAME": "Adiados",    # nome do bloco dessa fase, ex.: "GUI"
        "DEFERRED_MARK": None,         # texto da observação que marca o item adiado, ex.: "depois de toda a lógica (F8)"
        "OTHERS_NAME": "Demais",       # bloco das fases que sobram, ex.: "Fechamento"

        # Células azuis da planilha (opcional), para a saída dizer onde digitar cada valor.
        "DATE_CELL": None,             # célula da data na aba "Avanço total", ex.: "C4"
        "TOTAL_COLUMNS": {},           # ex.: {"Resolvidos": "D", "Pendentes": "E", "Bloqueados": "F", "Adiados": "G"}
        "DAILY_COLUMNS": {},           # ex.: {"Data": "B", "Resolvidos (inicial)": "D", "Itens (inicial)": "E", ...}
    },
}

# Planilha do projeto inteiro (docs/PROGRESS.xlsx, usada pelo --all), se existir: as células azuis, para a saída dizer
# onde digitar cada valor. Vazio, a saída não cita células. Exemplo, pelo modelo do padrão de projetos:
#   "DATE_CELL": "C4",
#   "TOTAL_COLUMNS": {"Plano": "B", "Status": "C", "Itens": "D", "Resolvidos": "E", "Bloqueados": "F",
#                     "Pendências gerais": "<célula>", "Pontos em aberto": "<célula>"},
#   "DAILY_COLUMNS": {"Data": "B", "Resolvidos": "D", "Itens": "E", "Pendências gerais": "H", "Pontos em aberto": "I"},
GENERAL_SHEET = {
    "DATE_CELL": None,
    "TOTAL_COLUMNS": {},
    "DAILY_COLUMNS": {},
}
# ================================================================================================

DEFAULTS = {
    "DIR": None, "INITIAL_ITEMS": None, "CREATED_LATER": set(), "PHASE_NAMES": {},
    "PENDING_FILE": None, "PENDING_SECTION": "## Pendências", "OPEN_POINTS_SECTION": "## Pontos em aberto",
    "MAIN_BLOCK": None, "MAIN_PHASES": [], "DEFERRED_PHASE": None, "DEFERRED_NAME": "Adiados",
    "DEFERRED_MARK": None, "OTHERS_NAME": "Demais",
    "DATE_CELL": None, "TOTAL_COLUMNS": {}, "DAILY_COLUMNS": {},
}


def use_plan(plan):
    """Carrega a configuração do plano nas constantes globais (PLAN, INITIAL_ITEMS...) usadas pela contagem."""
    if plan not in CONFIGS:
        sys.exit(f"Plano '{plan}' não está em CONFIGS no topo do script (planos configurados: {', '.join(CONFIGS)})")
    unknown = sorted(set(CONFIGS[plan]) - set(DEFAULTS))
    if unknown:
        sys.exit(f"CONFIGS['{plan}'] tem chaves desconhecidas: {', '.join(unknown)} (confira a grafia)")
    globals().update(DEFAULTS, **CONFIGS[plan], PLAN=plan)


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


# ------------------------------------------------------------------------------------- saída
def label(name, columns):
    return f"{columns[name]}  {name}" if name in columns else name


def number(cell):
    m = re.match(r"\s*(\d+)", cell or "")
    return int(m.group(1)) if m else None


def main_all(docs, date):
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
    plans = []  # (plano, status, itens, resolvidos, bloqueados)
    for p in CONFIGS:
        if p not in statuses:
            warnings.append(f"O plano {p} está em CONFIGS, mas não na tabela 'Planos' do {INDEX_FILE}.")
        use_plan(p)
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

    if daily_cols:
        print()
        print(f"PLANILHA, ABA 'AVANÇO POR DIA'   (linha de {date:%d/%m/%Y})")
        for name, v in (("Data", f"{date:%d/%m/%Y}"), ("Resolvidos", tot_res), ("Itens", tot_items),
                        ("Pendências gerais", pending), ("Pontos em aberto", open_points)):
            print(f"  {label(name, daily_cols):<24}{v}")

    # ---- linha do dia sugerida e conferência com o PROGRESS.md
    diverged = False
    progress_path = docs / GENERAL_PROGRESS_FILE
    header, days = daily_table(progress_path.read_text(encoding="utf-8")) if progress_path.is_file() else (None, {})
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
        print(f"LINHA DO DIA SUGERIDA (tabela 'Avanço por dia' do {GENERAL_PROGRESS_FILE})")
        print("  | " + " | ".join(suggestion) + " |")

        print()
        print(f"CONFERÊNCIA COM O {GENERAL_PROGRESS_FILE}")
        cel = days.get(date)
        if cel is None:
            print(f"  Sem linha de {date:%d/%m/%Y}: atualize o Avanço total e acrescente a linha do dia.")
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
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    which = ap.add_mutually_exclusive_group()
    which.add_argument("--plan", help=f"prefixo do plano a contar: {', '.join(CONFIGS)} (dispensável com um plano só)")
    which.add_argument("--all", action="store_true", help="conta o projeto inteiro: todos os planos e o registro geral")
    ap.add_argument("--date", help="AAAA-MM-DD (padrão: hoje)")
    ap.add_argument("--docs", default=str(Path(__file__).resolve().parent),
                    help="pasta dos documentos, a que tem plans/ (padrão: a pasta do script)")
    a = ap.parse_args()
    if not CONFIGS:
        sys.exit("CONFIGS está vazio no topo do script: acrescente ao menos um plano.")
    date = datetime.date.fromisoformat(a.date) if a.date else datetime.date.today()
    if a.all:
        return main_all(Path(a.docs), date)
    if a.plan is None and len(CONFIGS) != 1:
        sys.exit(f"O projeto tem {len(CONFIGS)} planos em CONFIGS: diga qual contar com --plan "
                 f"({', '.join(CONFIGS)}), ou conte o projeto inteiro com --all.")
    use_plan(a.plan or next(iter(CONFIGS)))
    folder = plan_dir(Path(a.docs))

    plan = plan_file(Path(a.docs), f"{PLAN}.md")
    progress = plan_file(Path(a.docs), f"{PLAN}-PROGRESS.md")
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
    print()
    print(f"AVANÇO POR DIA   (linha de {date:%d/%m/%Y})")
    for name, v in values:
        print(f"  {label(name, DAILY_COLUMNS):<28}{v}")

    # ---- linha do dia sugerida e conferência com o PROGRESS.md
    diverged = False
    header, days = daily_table(progress)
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
        print(f"LINHA DO DIA SUGERIDA (tabela 'Avanço por dia' do {PLAN}-PROGRESS.md)")
        print("  | " + " | ".join(suggestion) + " |")

        print()
        print(f"CONFERÊNCIA COM O {PLAN}-PROGRESS.md")
        cel = days.get(date)
        if cel is None:
            print(f"  Sem linha de {date:%d/%m/%Y}: atualize o Avanço total e acrescente a linha do dia.")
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
