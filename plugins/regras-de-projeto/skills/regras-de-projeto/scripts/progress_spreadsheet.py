#!/usr/bin/env python3
"""Cria e atualiza a planilha de avanço de um plano ou do projeto inteiro (padrão de projetos), só a pedido do usuário.

Roda direto da pasta do skill, sem cópia no projeto, e usa a leitura e a contagem do count_progress.py, ao lado dele.

Qual planilha:
  --plan <PLAN>  a <PLAN>-PROGRESS.xlsx, na pasta do plano, com uma linha por fase.
  --all          a docs/PROGRESS.xlsx, do projeto inteiro, com uma linha por plano.

O que fazer:
  --create   monta a planilha: abas "Avanço total", "Avanço por dia" e, na de um plano, "Avanço por fase", com as fórmulas, as
             tabelas do Excel (tblAvancoDia e tblAvancoFase), a conferência entre as duas primeiras e os gráficos. Os
             números entram pelo mesmo código do --update. Se a planilha já existe, para.
  --update   põe os números na planilha que existe: reescreve os valores azuis do "Avanço total" (pela contagem dos itens)
             e do "Avanço por dia" e as células das fases, com a cor delas (pelas tabelas do PROGRESS.md dela), acrescenta
             os dias que faltam e estende os gráficos. Altera só isso: formatação, gráficos, colunas e abas do usuário ficam.

Para, sem gravar nada, quando:
- a contagem não bate com a última linha das tabelas do PROGRESS.md, ou ele não segue o modelo;
- a planilha está aberta no Excel, ou não é a do modelo (falta uma aba, a tabela, uma coluna, uma fase ou um plano).

Uso (Python 3.8+, sem pacotes extras), a partir da raiz do projeto:
    python <pasta do skill>/scripts/progress_spreadsheet.py --create --plan REPORTS
    python <pasta do skill>/scripts/progress_spreadsheet.py --create --plan REPORTS --title "Relatórios v4.1.0"
    python <pasta do skill>/scripts/progress_spreadsheet.py --update --all --docs outra/pasta
"""
import argparse
import datetime
import os
import posixpath
import re
import sys
import zipfile
from collections import namedtuple
from pathlib import Path
from xml.dom import minidom
from xml.sax.saxutils import escape

sys.dont_write_bytecode = True  # importar o count_progress.py não deve deixar um __pycache__ na pasta do skill
import count_progress as cp

MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE_NS = "http://schemas.openxmlformats.org/package/2006"
DRAWING_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
CHART_NS = "http://schemas.openxmlformats.org/drawingml/2006/chart"
SHEET_DRAWING_NS = "http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing"
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'

TOTAL, DAILY, TABLE = "Avanço total", "Avanço por dia", "tblAvancoDia"
PHASES, PHASE_TABLE = "Avanço por fase", "tblAvancoFase"  # só na planilha de um plano
FIRST = 7  # primeira linha de dados, em todas as abas

NAVY, GREEN, GREY, YELLOW, SKY, RED = "1F3864", "70AD47", "7F7F7F", "FFC000", "9DC3E6", "C00000"
BLUE, ORANGE, PURPLE = "4472C4", "ED7D31", "7030A0"
# A cor de cada situação, na ordem das colunas. Elas se distinguem também com daltonismo: se trocar uma, confira de novo.
SITUATIONS = dict(zip(cp.SITUATIONS, (GREEN, GREY, YELLOW, SKY, RED)))
INPUT, BLACK, NOTE, WHITE = "0000FF", "000000", "595959", "FFFFFF"  # fontes: azul digita, preto e cinza calculam
F_INT, F_PCT = '#,##0;\\(#,##0\\);"-"', '0.0%;\\(0.0%\\);"-"'
F_DIFF, F_PP = '\\+#,##0;\\-#,##0;""', '\\+0.0" p.p.";\\-0.0" p.p.";""'  # variações: vazias quando nada mudou
F_DATE, F_SHARE, F_DEFERRED, F_BLOCKED = "date", "0%", '0%" (adiado)"', '0%" (bloqueado)"'
NUMBER_FORMATS = {None: 0, F_SHARE: 9, F_DATE: 14, F_INT: 164, F_PCT: 165, F_PP: 166, F_DIFF: 167, F_DEFERRED: 168,
                  F_BLOCKED: 169}  # de 164 em diante, próprios
# O que falta numa fase: (texto da legenda, cor da célula, cor do ponto no gráfico, formato do %).
STATES = {"pronta": ("nada: fase pronta", "C6E0B4", GREEN, F_SHARE),
          "": ("itens que já dá para fazer", "F2F2F2", NAVY, F_SHARE),
          "adiado": ("só o que foi adiado", "BDD7EE", SKY, F_DEFERRED),
          "bloqueado": ("uma decisão (bloqueado)", "FFE699", YELLOW, F_BLOCKED)}

CENTER = 'horizontal="center"'
HEADER = 'horizontal="center" vertical="center" wrapText="1"'


def attr(text):
    """Texto escapado para um atributo entre aspas duplas."""
    return escape(text, {'"': "&quot;", "\n": "&#10;", "\r": "&#13;", "\t": "&#9;"})


def ratio(a, b):
    return a / b if b else 0


def stop(message):
    sys.exit(f"Nada foi gravado: {message}")


# ------------------------------------------------------------------------------------- estilos
class Styles:
    """Registra os estilos à medida que as abas os usam e devolve o índice de cada um."""

    def __init__(self):
        self.fonts, self.fills, self.borders, self.xfs, self.dxfs = [], [], [], [], []
        self.xf()  # o índice 0 é o estilo padrão
        self.fills.append('<fill><patternFill patternType="gray125"/></fill>')  # o Excel reserva o preenchimento 1

    @staticmethod
    def _index(items, xml):
        if xml not in items:
            items.append(xml)
        return items.index(xml)

    def _font(self, color, bold, italic, size):
        fill = f'<color rgb="FF{color}"/>' if color else '<color theme="1"/>'
        return self._index(self.fonts, f'<font>{"<b/>" * bold}{"<i/>" * italic}<sz val="{size}"/>{fill}'
                                       '<name val="Calibri"/><family val="2"/><scheme val="minor"/></font>')

    def _fill(self, color):
        if color is None:
            return self._index(self.fills, '<fill><patternFill patternType="none"/></fill>')
        return self._index(self.fills, f'<fill><patternFill patternType="solid"><fgColor rgb="FF{color}"/>'
                                       '<bgColor indexed="64"/></patternFill></fill>')

    def _border(self, border):
        body = ""
        for side in ("left", "right", "top", "bottom"):
            if side in border:
                style, color = border[side]
                body += f'<{side} style="{style}"><color rgb="FF{color}"/></{side}>'
            else:
                body += f"<{side}/>"
        return self._index(self.borders, f"<border>{body}<diagonal/></border>")

    def xf(self, fmt=None, color=None, bold=False, italic=False, size=11, fill=None, border=None, align=""):
        """Estilo de célula; border = {lado: (estilo, cor)}, align = atributos de <alignment>."""
        font, fill, border = self._font(color, bold, italic, size), self._fill(fill), self._border(border or {})
        return self._index(self.xfs, f'<xf numFmtId="{NUMBER_FORMATS[fmt]}" fontId="{font}" fillId="{fill}" '
                                     f'borderId="{border}" xfId="0" applyNumberFormat="1" applyFont="1" '
                                     'applyFill="1" applyBorder="1"'
                                     + (f' applyAlignment="1"><alignment {align}/></xf>' if align else "/>"))

    def dxf(self, xml):
        """Estilo diferencial (formatação condicional e tabela)."""
        self.dxfs.append(f"<dxf>{xml}</dxf>")
        return len(self.dxfs) - 1

    def column_dxf(self, fmt, color, bold):
        """Formato de uma coluna da tabela, que a linha inserida herda."""
        number, code = (19, "dd/mm/yyyy") if fmt == F_DATE else (NUMBER_FORMATS[fmt], fmt)
        return self.dxf(f'<font><b val="{int(bold)}"/><sz val="11"/><color rgb="FF{color}"/><name val="Calibri"/>'
                        f'<scheme val="minor"/></font><numFmt numFmtId="{number}" formatCode="{attr(code)}"/>'
                        f"<alignment {CENTER}/>")

    def xml(self):
        def group(tag, items):
            return f'<{tag} count="{len(items)}">{"".join(items)}</{tag}>'
        own = [f'<numFmt numFmtId="{n}" formatCode="{attr(code)}"/>' for code, n in NUMBER_FORMATS.items() if n >= 164]
        return (f'{HEAD}<styleSheet xmlns="{MAIN_NS}">' + group("numFmts", own) + group("fonts", self.fonts)
                + group("fills", self.fills) + group("borders", self.borders)
                + '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
                + group("cellXfs", self.xfs)
                + '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
                + group("dxfs", self.dxfs) + '<tableStyles count="0"/></styleSheet>')


def theme():
    """Tema mínimo: sem ele, o Excel troca a Calibri pela fonte padrão da versão instalada."""
    palette = {"dk1": "000000", "lt1": "FFFFFF", "dk2": "44546A", "lt2": "E7E6E6", "accent1": "5B9BD5",
               "accent2": "ED7D31", "accent3": "A5A5A5", "accent4": "FFC000", "accent5": "4472C4", "accent6": "70AD47",
               "hlink": "0563C1", "folHlink": "954F72"}
    colors = "".join(f'<a:{name}><a:srgbClr val="{color}"/></a:{name}>' for name, color in palette.items())
    fonts = "".join(f'<a:{kind}Font><a:latin typeface="{face}"/><a:ea typeface=""/><a:cs typeface=""/></a:{kind}Font>'
                    for kind, face in (("major", "Calibri Light"), ("minor", "Calibri")))
    fill = '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
    borders = "".join(f'<a:ln w="{width}">{fill}</a:ln>' for width in (6350, 12700, 19050))
    effects = "<a:effectStyle><a:effectLst/></a:effectStyle>" * 3
    return (f'{HEAD}<a:theme xmlns:a="{DRAWING_NS}" name="Office"><a:themeElements><a:clrScheme name="Office">{colors}'
            f'</a:clrScheme><a:fontScheme name="Office">{fonts}</a:fontScheme><a:fmtScheme name="Office">'
            f"<a:fillStyleLst>{fill * 3}</a:fillStyleLst><a:lnStyleLst>{borders}</a:lnStyleLst>"
            f"<a:effectStyleLst>{effects}</a:effectStyleLst><a:bgFillStyleLst>{fill * 3}</a:bgFillStyleLst>"
            "</a:fmtScheme></a:themeElements></a:theme>")


# ------------------------------------------------------------------------------------- células
def serial(date):
    """Data no número de série do Excel."""
    return (date - datetime.date(1899, 12, 30)).days


class Sheet:
    def __init__(self):
        self.rows, self.heights = {}, {}

    def put(self, col, row, style, value=None, formula=None):
        """Texto, fórmula ou célula vazia: os números entram depois, pelo mesmo caminho do --update."""
        if formula is not None:
            kind, body = "", f"<f>{escape(formula)}</f>"
        elif value is not None:
            kind, body = ' t="inlineStr"', f'<is><t xml:space="preserve">{escape(value)}</t></is>'
        else:
            kind, body = "", ""
        self.rows.setdefault(row, {})[col] = f'<c r="{col}{row}" s="{style}"{kind}>{body}</c>'

    def xml(self, widths, base, merges, conditional="", table=False, selected=False):
        """widths = larguras a partir da coluna A; as colunas até a Z, pelo menos, ficam com o estilo `base`."""
        cols = "".join(f'<col min="{i}" max="{i}" width="{w}" style="{base}" customWidth="1"/>'
                       for i, w in enumerate(widths, 1))
        cols += f'<col min="{len(widths) + 1}" max="{max(26, len(widths) + 1)}" width="8.88671875" style="{base}"/>'
        rows = ""
        for r in sorted(self.rows):
            height = f' ht="{self.heights[r]}" customHeight="1"' if r in self.heights else ""
            in_order = sorted(self.rows[r], key=lambda col: (len(col), col))  # Z antes de AA
            rows += f'<row r="{r}"{height}>' + "".join(self.rows[r][c] for c in in_order) + "</row>"
        return (f'{HEAD}<worksheet xmlns="{MAIN_NS}" xmlns:r="{REL_NS}"><sheetViews><sheetView showGridLines="0"'
                + (' tabSelected="1"' if selected else "")
                + f' workbookViewId="0"><pane ySplit="{FIRST - 1}" topLeftCell="A{FIRST}" activePane="bottomLeft" '
                  f'state="frozen"/><selection pane="bottomLeft" activeCell="B{FIRST}" sqref="B{FIRST}"/></sheetView>'
                  f'</sheetViews><sheetFormatPr defaultRowHeight="14.4"/><cols>{cols}</cols><sheetData>{rows}</sheetData>'
                  f'<mergeCells count="{len(merges)}">' + "".join(f'<mergeCell ref="{m}"/>' for m in merges)
                + f'</mergeCells>{conditional}<pageMargins left="0.7" right="0.7" top="0.75" bottom="0.75" header="0.3" '
                  'footer="0.3"/><drawing r:id="rId1"/>'
                + ('<tableParts count="1"><tablePart r:id="rId2"/></tableParts>' if table else "") + "</worksheet>")


# ------------------------------------------------------------------------------------ gráficos
AXIS_IDS = '<c:axId val="1421796143"/><c:axId val="1342086927"/>'  # categorias e valores
NO_FILL = "<c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>"


def solid(color):
    return f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'


def tinted(mod):
    """Cor do texto do tema clareada: mod = 65 nos textos, 15 nas linhas."""
    return (f'<a:solidFill><a:schemeClr val="tx1"><a:lumMod val="{mod}000"/><a:lumOff val="{100 - mod}000"/>'
            "</a:schemeClr></a:solidFill>")


FRAME = f'<a:ln w="9525">{tinted(15)}<a:round/></a:ln>'


def text_format(size, fill, bold=False, rotation=0):
    """Começo de um corpo de texto, com o parágrafo aberto: quem chama põe o texto e fecha o </a:p>."""
    return (f'<a:bodyPr rot="{rotation}" vert="horz"/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="{size}" b="{int(bold)}">'
            f'{fill}<a:latin typeface="+mn-lt"/></a:defRPr></a:pPr>')


def text_properties(size, fill, bold=False, rotation=0):
    return f'<c:txPr>{text_format(size, fill, bold, rotation)}<a:endParaRPr lang="pt-BR"/></a:p></c:txPr>'


def data_labels(color, fmt="", position="", bold=True, backdrop=False):
    """Números dos pontos; backdrop: com um fundo branco translúcido, para se lerem também sobre uma barra escura."""
    box = ('<c:spPr><a:solidFill><a:srgbClr val="FFFFFF"><a:alpha val="72000"/></a:srgbClr></a:solidFill><a:ln><a:noFill/>'
           "</a:ln></c:spPr>") if backdrop else NO_FILL
    return ("<c:dLbls>" + (f'<c:numFmt formatCode="{fmt}" sourceLinked="0"/>' if fmt else "") + box
            + text_properties(900, solid(color), bold) + (f'<c:dLblPos val="{position}"/>' if position else "")
            + '<c:showLegendKey val="0"/><c:showVal val="1"/><c:showCatName val="0"/><c:showSerName val="0"/>'
              '<c:showPercent val="0"/><c:showBubbleSize val="0"/></c:dLbls>')


def reference(sheet, col, count, fmt=None):
    """Intervalo de uma coluna, com `count` linhas a partir da FIRST; sem `fmt`, é de textos."""
    kind = "num" if fmt else "str"
    return (f"<c:{kind}Ref><c:f>'{sheet}'!${col}${FIRST}:${col}${FIRST + count - 1}</c:f><c:{kind}Cache>"
            + (f"<c:formatCode>{escape(fmt)}</c:formatCode>" if fmt else "")
            + f'<c:ptCount val="{count}"/></c:{kind}Cache></c:{kind}Ref>')


def dot(fill, edge, size=6):
    """O marcador de uma linha."""
    return (f'<c:marker><c:symbol val="circle"/><c:size val="{size}"/><c:spPr>{solid(fill)}<a:ln w="9525">{solid(edge)}</a:ln>'
            "</c:spPr></c:marker>")


def series(i, name, color, categories, values, width=0, labels="", stacked=False, dots=True):
    """Uma série: linha, com `width` (em EMU), ou barra, sem ele. stacked: barra com um filete entre as partes; dots: linha com
    marcadores."""
    if width:
        shape = (f'<c:spPr><a:ln w="{width}" cap="rnd">{solid(color)}<a:round/></a:ln></c:spPr>'
                 + (dot(color, color) if dots else '<c:marker><c:symbol val="none"/></c:marker>'))
    else:
        edge = f'<a:ln w="6350">{solid(WHITE)}</a:ln>' if stacked else "<a:ln><a:noFill/></a:ln>"
        shape = f'<c:spPr>{solid(color)}{edge}</c:spPr><c:invertIfNegative val="0"/>'
    return (f'<c:ser><c:idx val="{i}"/><c:order val="{i}"/><c:tx><c:v>{escape(name)}</c:v></c:tx>{shape}{labels}'
            f"<c:cat>{categories}</c:cat><c:val>{values}</c:val>" + ('<c:smooth val="0"/>' if width else "")
            + "</c:ser>")


def bars(all_series, direction, grouping, gap, overlap=None):
    return (f'<c:barChart><c:barDir val="{direction}"/><c:grouping val="{grouping}"/><c:varyColors val="0"/>{all_series}'
            f'<c:gapWidth val="{gap}"/>' + (f'<c:overlap val="{overlap}"/>' if overlap is not None else "")
            + f"{AXIS_IDS}</c:barChart>")


def lines(all_series):
    return (f'<c:lineChart><c:grouping val="standard"/><c:varyColors val="0"/>{all_series}<c:marker val="1"/>{AXIS_IDS}'
            "</c:lineChart>")


def chart(title, plots, horizontal=False, category_fmt="General", value_fmt="0", minimum=0, maximum=None, unit=None,
          legend=True, small=False):
    title_size, text_size = (1000, 800) if small else (1300, 900)
    category_id, value_id = re.findall(r"<[^>]+>", AXIS_IDS)
    category_cross, value_cross = (value_id.replace("axId", "crossAx"), category_id.replace("axId", "crossAx"))
    category_side, value_side, order = ("l", "t", "maxMin") if horizontal else ("b", "l", "minMax")
    limits = "".join(f'<c:{tag} val="{v}"/>' for tag, v in (("max", maximum), ("min", minimum)) if v is not None)
    major = f'<c:majorUnit val="{unit}"/>' if unit is not None else ""
    linked = int(category_fmt == "General")
    ticks = '<c:majorTickMark val="none"/><c:minorTickMark val="none"/><c:tickLblPos val="nextTo"/>'
    axis_text = text_properties(text_size, tinted(65), rotation=-60000000)
    skip = '<c:tickLblSkip val="1"/>' if small else ""  # de quantas em quantas datas o eixo mostra; o --update ajusta
    legend_xml = (f'<c:legend><c:legendPos val="b"/><c:overlay val="0"/>{NO_FILL}{text_properties(900, tinted(65))}'
                  "</c:legend>") if legend else ""
    return (f'{HEAD}<c:chartSpace xmlns:a="{DRAWING_NS}" xmlns:c="{CHART_NS}" xmlns:r="{REL_NS}"><c:date1904 val="0"/>'
            '<c:lang val="pt-BR"/><c:roundedCorners val="0"/><c:chart><c:title><c:tx><c:rich>'
            f'{text_format(title_size, solid(NAVY))}<a:r><a:rPr lang="pt-BR"/><a:t>{escape(title)}</a:t></a:r></a:p></c:rich>'
            f'</c:tx><c:overlay val="0"/>{NO_FILL}</c:title><c:autoTitleDeleted val="0"/><c:plotArea><c:layout/>{plots}'
            f'<c:catAx>{category_id}<c:scaling><c:orientation val="{order}"/></c:scaling><c:delete val="0"/>'
            f'<c:axPos val="{category_side}"/><c:numFmt formatCode="{category_fmt}" sourceLinked="{linked}"/>{ticks}'
            f'<c:spPr><a:noFill/>{FRAME}</c:spPr>{axis_text}{category_cross}<c:crosses val="autoZero"/><c:auto val="0"/>'
            f'<c:lblAlgn val="ctr"/><c:lblOffset val="100"/>{skip}<c:noMultiLvlLbl val="0"/></c:catAx>'
            f'<c:valAx>{value_id}<c:scaling><c:orientation val="minMax"/>{limits}</c:scaling><c:delete val="0"/>'
            f'<c:axPos val="{value_side}"/><c:majorGridlines><c:spPr><a:ln w="9525">{solid("E7E6E6")}<a:round/></a:ln>'
            f'</c:spPr></c:majorGridlines><c:numFmt formatCode="{value_fmt}" sourceLinked="0"/>{ticks}{NO_FILL}{axis_text}'
            f'{value_cross}<c:crosses val="autoZero"/><c:crossBetween val="between"/>{major}</c:valAx>{NO_FILL}'
            f'</c:plotArea>{legend_xml}<c:plotVisOnly val="1"/><c:dispBlanksAs val="gap"/></c:chart><c:spPr>'
            f'<a:solidFill><a:schemeClr val="bg1"/></a:solidFill>{FRAME}</c:spPr></c:chartSpace>')


def drawing(row, height, frames):
    """Gráficos lado a lado a partir da linha `row` (de 0); frames = [(nome, (coluna, recuo) inicial, final[, linhas abaixo])]."""
    anchors = ""
    for i, (name, start, end, *down) in enumerate(frames, 1):
        top = row + sum(down)
        corners = "".join(f"<xdr:{tag}><xdr:col>{col}</xdr:col><xdr:colOff>{offset}</xdr:colOff><xdr:row>{r}</xdr:row>"
                          f"<xdr:rowOff>{row_offset}</xdr:rowOff></xdr:{tag}>"
                          for tag, (col, offset), r, row_offset in (("from", start, top, 0),
                                                                    ("to", end, top + height, 152400)))
        anchors += (f'<xdr:twoCellAnchor>{corners}<xdr:graphicFrame macro=""><xdr:nvGraphicFramePr>'
                    f'<xdr:cNvPr id="{i + 1}" name="{name}"/><xdr:cNvGraphicFramePr/></xdr:nvGraphicFramePr><xdr:xfrm>'
                    '<a:off x="0" y="0"/><a:ext cx="0" cy="0"/></xdr:xfrm><a:graphic>'
                    f'<a:graphicData uri="{CHART_NS}"><c:chart xmlns:c="{CHART_NS}" xmlns:r="{REL_NS}" r:id="rId{i}"/>'
                    "</a:graphicData></a:graphic></xdr:graphicFrame><xdr:clientData/></xdr:twoCellAnchor>")
    return f'{HEAD}<xdr:wsDr xmlns:xdr="{SHEET_DRAWING_NS}" xmlns:a="{DRAWING_NS}">{anchors}</xdr:wsDr>'


# ------------------------------------------------------------------------- aba "Avanço total"
CHECK_LABEL = "Total = linha do dia"


def total_formulas(rows, total, cols, date_cell, check_cell):
    """{célula: fórmula}: rows = linhas das fases ou dos planos, total = linha do Total, cols = {título: letra da coluna}."""
    items, share, done, cancelled = (cols[n] for n in ("Itens", "% resolvido", "Feitos", "Cancelados"))
    counts = [cols[name] for name in SITUATIONS]
    found = {}
    for r in list(rows) + [total]:
        found[f"{items}{r}"] = f"SUM({counts[0]}{r}:{counts[-1]}{r})"
        found[f"{share}{r}"] = f"IFERROR(({done}{r}+{cancelled}{r})/{items}{r},0)"
    for col in [items] + counts:
        found[f"{col}{total}"] = f"SUM({col}{min(rows)}:{col}{max(rows)})"
    same = ",".join(f"{cols[name]}{total}=_xlfn.XLOOKUP({date_cell},{TABLE}[Data],{TABLE}[{name}])" for name in SITUATIONS)
    found[check_cell] = f'IFERROR(IF(AND({same}),"OK","Divergente"),"Sem linha do dia")'
    return found


def build_total(styles, kind, title, source, rows):
    """Aba sem os números; source = de onde eles vêm, rows = nomes das fases ou dos planos. Devolve, como as outras, (aba, tabela
    do Excel ou None, gráficos, desenho)."""
    s, last, total = Sheet(), FIRST + len(rows) - 1, FIRST + len(rows)
    check, rules = total + 3, total + 5
    base, note = styles.xf(), styles.xf(color=NOTE, italic=True)
    heading = dict(color=WHITE, bold=True, fill=NAVY)
    cols = dict(zip(("Itens", *SITUATIONS, "% resolvido"), "CDEFGHI"))
    formulas = total_formulas(range(FIRST, total), total, cols, "$C$4", f"C{check}")

    s.put("B", 2, styles.xf(color=NAVY, bold=True, size=16), f"{title} — {TOTAL}")
    s.put("B", 3, note, f"Retrato do {kind.whole.lower()} por {kind.row.lower()}. Os valores em azul vêm {source}, pelo "
                        "--update ou digitados; o resto é calculado.")
    s.put("B", 4, styles.xf(bold=True), "Atualizado em")
    s.put("C", 4, styles.xf(F_DATE, INPUT, align=CENTER))
    s.put("B", 6, styles.xf(align=HEADER.replace("center", "left", 1), **heading), kind.row)
    for name, col in cols.items():
        s.put(col, 6, styles.xf(align=HEADER, **heading), name)

    line = ("thin", "D9D9D9")
    for i, name in enumerate(rows):
        r = FIRST + i
        border = {} if i == 0 else {"top": line}
        if r == last:
            border["bottom"] = line
        look = dict(fill="F2F2F2" if i % 2 else WHITE, border=border)
        s.put("B", r, styles.xf(color=BLACK, **look), name)
        s.put("C", r, styles.xf(F_INT, BLACK, align=CENTER, **look), formula=formulas[f"C{r}"])
        for col in "DEFGH":
            s.put(col, r, styles.xf(F_INT, INPUT, align=CENTER, **look))
        s.put("I", r, styles.xf(F_PCT, BLACK, bold=True, align=CENTER, **look), formula=formulas[f"I{r}"])

    look = dict(color=BLACK, bold=True, border={"top": ("medium", NAVY), "bottom": ("double", NAVY)})
    s.put("B", total, styles.xf(**look), "Total")
    for col in "CDEFGHI":
        s.put(col, total, styles.xf(F_PCT if col == "I" else F_INT, align=CENTER, **look), formula=formulas[f"{col}{total}"])

    s.put("B", total + 1, styles.xf(color=BLACK))
    s.put("B", total + 2, styles.xf(color=NAVY, bold=True), "Conferência com o Avanço por dia (mesma data)")
    s.put("B", check, styles.xf(color=NOTE), CHECK_LABEL)
    s.put("C", check, styles.xf(color=BLACK, align=CENTER), formula=formulas[f"C{check}"])
    for col in "BCDEFGHI":
        s.put(col, rules, styles.xf(color=NOTE, italic=True, align='vertical="top" wrapText="1"'),
              "Regras: Itens = soma das cinco situações; Pendentes inclui Em análise e Aprovado. % resolvido = (Feitos + "
              "Cancelados) ÷ Itens." if col == "B" else None)
    s.heights = {6: 31.95, total: 15, total + 1: 15, rules: 28}

    green, red = (styles.dxf(f'<font><b/><i val="0"/><color rgb="FF{color}"/></font>') for color in ("008000", RED))
    conditional = (f'<conditionalFormatting sqref="C{check}"><cfRule type="notContainsText" dxfId="{red}" priority="1" '
                   f'operator="notContains" text="OK"><formula>ISERROR(SEARCH("OK",C{check}))</formula></cfRule>'
                   f'<cfRule type="containsText" dxfId="{green}" priority="2" operator="containsText" text="OK">'
                   f'<formula>NOT(ISERROR(SEARCH("OK",C{check})))</formula></cfRule></conditionalFormatting>')
    longest = min(50, max(32, *(len(name) + 1 for name in rows)))  # a coluna B se ajusta aos nomes
    xml = s.xml([2.21875, longest] + [14.44140625] * 8, base, [f"B{rules}:I{rules}"], conditional, selected=True)

    names, count = reference(TOTAL, "B", len(rows)), len(rows)
    status = "".join(series(k, name, color, names, reference(TOTAL, cols[name], count, F_INT), stacked=True)
                     for k, (name, color) in enumerate(SITUATIONS.items()))
    resolved = series(0, "% resolvido", NAVY, names, reference(TOTAL, "I", count, F_PCT),
                      labels=data_labels(NAVY, "0%", bold=False))
    by = kind.row.lower()
    charts = [chart(f"Status dos itens por {by}", bars(status, "bar", "stacked", 150, 100), horizontal=True, minimum=None),
              chart(f"% resolvido por {by}", bars(resolved, "bar", "clustered", 60), horizontal=True, value_fmt="0%",
                    maximum=1.1, unit=0.2, legend=False)]
    return xml, None, charts, drawing(rules + 1, 19, [(f"chtStatus{kind.row}", (1, 0), (5, 100000)),
                                                      (f"chtPct{kind.row}", (5, 300000), (9, 400000))])


# ----------------------------------------------------------------------- aba "Avanço por dia"
def change(column, times=""):
    """Fórmula da variação de uma coluna em relação à linha de cima; no primeiro dia, um traço."""
    return f'IF(ROW()=ROW({TABLE}[#Headers])+1,"—",(@[{column}]-N(^[{column}])){times})'


def daily_columns(done, own):
    """As colunas da tabela: (coluna, largura, título, formato, negrito, fórmula); done = a fórmula do "Δ feitos", own = as
    colunas próprias da planilha. Sem fórmula, é valor digitado (azul). Nas fórmulas, @[Coluna] é a coluna na mesma linha da
    tabela, e ^[Coluna], a célula dela na linha de cima."""
    return [
        ("B", 12.5546875, "Data", F_DATE, False, None),
        ("C", 10.5, "Feitos", F_INT, False, None),
        ("D", 11, "Δ feitos", F_DIFF, False, done),
        ("E", 10.5, "Pendentes", F_INT, False, None),
        ("F", 11.5, "Δ pendentes", F_DIFF, False, change("Pendentes")),
        ("G", 10.5, "Bloqueados", F_INT, False, None),
        ("H", 12.5, "Δ bloqueados", F_DIFF, False, change("Bloqueados")),
        ("I", 10.5, "Adiados", F_INT, False, None),
        ("J", 11, "Δ adiados", F_DIFF, False, change("Adiados")),
        ("K", 10.5, "Cancelados", F_INT, False, None),
        ("L", 12.5, "Δ cancelados", F_DIFF, False, change("Cancelados")),
        ("M", 9, "Total", F_INT, True, "+".join(f"@[{name}]" for name in SITUATIONS)),
        ("N", 9.5, "Δ total", F_DIFF, False, change("Total")),
        ("O", 10.5, "Em aberto", F_INT, True, "@[Pendentes]+@[Bloqueados]"),
        ("P", 11.5, "Δ em aberto", F_DIFF, False, change("Em aberto")),
        ("Q", 12, "% resolvido", F_PCT, True, "(@[Feitos]+@[Cancelados])/@[Total]"),
        ("R", 11, "Δ %", F_PP, False, change("% resolvido", "*100")),
        ("S", 9, "Fases prontas", F_INT, False, None),
        ("T", 7, "Fases", F_INT, False, None),
        ("U", 8.5, "% fases", F_PCT, False, "IF(@[Fases]>0,@[Fases prontas]/@[Fases],NA())"),  # sem o dado, fora do gráfico
    ] + own


# O que muda entre a planilha de um plano e a do projeto: row = o que é cada linha do "Avanço total"; key = como achar essa
# linha pelo nome; whole = o conjunto delas; daily = as colunas do "Avanço por dia"; note = o que são as colunas próprias.
# No primeiro dia de um plano, os feitos são todos daquele dia; os do projeto podem ser de antes.
Kind = namedtuple("Kind", "row key whole daily note")
PLAN = Kind("Fase", r"F\d+\b", "Plano", daily_columns("@[Feitos]-N(^[Feitos])", [
    ("V", 11, "Pendências resolvidas", F_INT, False, None),
    ("W", 11, "Pendências", F_INT, False, None),
    ("X", 11.5, "% pendências", F_PCT, False, "IFERROR(@[Pendências resolvidas]/@[Pendências],0)"),
    ("Y", 9.5, "Revisões", F_INT, False, None),
]), "as pendências são as do plano, se ele tiver a lista")
PROJECT = Kind("Plano", r"[A-Z][A-Z0-9_-]*$", "Projeto", daily_columns(change("Feitos"), [
    ("V", 12.5, "Pendências gerais", F_INT, False, None),
    ("W", 12.5, "Pontos em aberto", F_INT, False, None),
    ("X", 12, "Revisões", F_INT, False, None),
]), "as pendências gerais e os pontos em aberto são os que restam no PENDING.md")
# No PROGRESS.md, "5/9" é uma coluna; na planilha, são duas.
PAIRS = {"Fases prontas": ("Fases prontas", "Fases"), "Pendências": ("Pendências resolvidas", "Pendências")}


def typed_columns(kind):
    """Os títulos das colunas digitadas do "Avanço por dia"."""
    return [name for _col, _width, name, _fmt, _bold, formula in kind.daily if not formula]


def daily_formula(formula, row, cols):
    """Fórmula da linha `row`; cols = {título: letra da coluna}."""
    formula = re.sub(r"\^\[([^\]]+)\]", lambda m: f"{cols[m.group(1)]}{row - 1}", formula)
    return re.sub(r"@\[([^\]]+)\]", lambda m: f"{TABLE}[[#This Row],[{m.group(1)}]]", formula)


def daily_values(kind, day, before):
    """{título: valor} de uma linha da tabela; day = item do read_days, before = o do dia anterior (ou None)."""
    now, old = ({**d, "Total": sum(d[name] for name in SITUATIONS), "Em aberto": d["Pendentes"] + d["Bloqueados"]}
                if d else None for d in (day, before))

    def share(d):
        return ratio(d["Feitos"] + d["Cancelados"], d["Total"])
    values = {**now, "Data": serial(day["Data"]), "% resolvido": share(now),
              "Δ %": (share(now) - share(old)) * 100 if old else "—",
              "% fases": ratio(day["Fases prontas"], day["Fases"]) if day["Fases"] else "#N/A",
              "% pendências": ratio(day.get("Pendências resolvidas"), day.get("Pendências"))}
    for name in (*SITUATIONS, "Total", "Em aberto"):
        first = now[name] if name == "Feitos" and kind is PLAN else "—"
        values[f"Δ {name.lower()}"] = now[name] - old[name] if old else first
    return values


def build_daily(styles, kind, title, progress):
    """Aba sem os números, com uma linha em branco na tabela; progress = nome do PROGRESS.md."""
    s, letters = Sheet(), {name: col for col, _width, name, *_ in kind.daily}
    base, note, last = styles.xf(), styles.xf(color=NOTE, italic=True), kind.daily[-1][0]

    s.put("B", 2, styles.xf(color=NAVY, bold=True, size=16), f"{title} — {DAILY}")
    s.put("B", 3, note, f"Uma linha por dia de trabalho. Os valores em azul vêm do {progress}, pelo --update ou "
                        "digitados; o resto é calculado.")
    others = "".join(col for col in letters.values() if col >= "S")
    for cols, text in (("CDEFGHIJKL", "Situação dos itens"), ("MNOPQR", f"{kind.whole} todo"), (others, "Outros dados")):
        for col in cols:
            border = {side: ("thick", WHITE) for side, edge in (("left", cols[0]), ("right", cols[-1])) if col == edge}
            s.put(col, 5, styles.xf(color=NAVY, bold=True, fill="D9E1F2", border=border, align=CENTER),
                  text if col == cols[0] else None)
    s.heights = {6: 31.95}

    header_style = styles.xf(color=WHITE, bold=True, fill=NAVY, align=HEADER)
    header_dxf = styles.dxf(f'<font><b/><sz val="11"/><color rgb="FF{WHITE}"/><name val="Calibri"/><scheme val="minor"/>'
                            f'</font><fill><patternFill patternType="solid"><bgColor rgb="FF{NAVY}"/></patternFill></fill>'
                            f"<alignment {HEADER}/>")
    columns = ""
    for i, (col, _width, name, fmt, bold, formula) in enumerate(kind.daily, 1):
        color, filled = (NOTE if name[0] == "Δ" else BLACK, daily_formula(formula, FIRST, letters)) if formula else (INPUT, None)
        s.put(col, 6, header_style, name)
        s.put(col, FIRST, styles.xf(fmt, color, bold, align=CENTER), formula=filled)
        columns += f'<tableColumn id="{i}" name="{attr(name)}" dataDxfId="{styles.column_dxf(fmt, color, bold)}"'
        columns += (f"><calculatedColumnFormula>{escape(filled)}</calculatedColumnFormula></tableColumn>"
                    if formula else "/>")
    s.put("B", FIRST + 1, note, "Para preencher à mão: insira uma linha no fim da tabela (clique direito → Inserir) e digite só as "
                                "colunas em azul; as demais se calculam sozinhas.")
    s.put("B", FIRST + 2, note, "Δ = variação em relação à linha de cima, vazia quando nada mudou. Total = soma das cinco situações. "
                                "Em aberto = Pendentes + Bloqueados. % resolvido = (Feitos + Cancelados) ÷ Total.")
    s.put("B", FIRST + 3, note, f"Outros dados: fase pronta tem todos os itens resolvidos; {kind.note}; revisões são as entradas do "
                                "dia no HISTORY marcadas com (revisão).")
    hidden_error = styles.dxf(f'<font><color rgb="FF{WHITE}"/></font>')
    conditional = (f'<conditionalFormatting sqref="U{FIRST}:U{FIRST}"><cfRule type="containsErrors" dxfId="{hidden_error}" '
                   f'priority="1"><formula>ISERROR(U{FIRST})</formula></cfRule></conditionalFormatting>')
    xml = s.xml([2.21875] + [width for _col, width, *_ in kind.daily], base, ["C5:L5", "M5:R5", f"S5:{last}5"], conditional,
                table=True)

    area = f"B6:{last}{FIRST}"
    hidden = "".join(f'<filterColumn colId="{i}" hiddenButton="1"/>' for i in range(len(kind.daily)))
    table = (f'{HEAD}<table xmlns="{MAIN_NS}" id="1" name="{TABLE}" displayName="{TABLE}" ref="{area}" totalsRowShown="0" '
             f'headerRowDxfId="{header_dxf}"><autoFilter ref="{area}">{hidden}</autoFilter>'
             f'<tableColumns count="{len(kind.daily)}">{columns}</tableColumns><tableStyleInfo name="TableStyleLight9" '
             'showFirstColumn="0" showLastColumn="0" showRowStripes="1" showColumnStripes="0"/></table>')

    dates = reference(DAILY, "B", 1, "m/d/yyyy")

    def column(name, fmt=F_INT):
        return reference(DAILY, letters[name], 1, fmt)
    evolution = lines(series(0, "% resolvido", NAVY, dates, column("% resolvido", F_PCT), 38100, data_labels(NAVY, "0%", "t"))
                      + series(1, "% de fases prontas", ORANGE, dates, column("% fases", F_PCT), 25400,
                               data_labels(NOTE, "0%", "b", bold=False)))
    left = (bars("".join(series(k, name, SITUATIONS[name], dates, column(name), stacked=True)
                         for k, name in enumerate(("Pendentes", "Bloqueados", "Cancelados"))), "col", "stacked", 50, 100)
            + lines(series(3, "Em aberto", NAVY, dates, column("Em aberto"), 22225, data_labels(NAVY, "0", "t", backdrop=True))))
    status = "".join(series(k, name, color, dates, column(name), stacked=True)
                     for k, (name, color) in enumerate(SITUATIONS.items()))
    pace = "".join(series(k, name, color, dates, column(source, F_DIFF),
                          labels=data_labels(NOTE, "0;\\-0;", "outEnd", bold=False))
                   for k, (name, color, source) in enumerate((("Feitos", GREEN, "Δ feitos"), ("Itens novos", BLUE, "Δ total"),
                                                              ("Revisões", PURPLE, "Revisões"))))
    charts = [chart("% resolvido × % de fases prontas", evolution, category_fmt="dd/mm", value_fmt="0%", maximum=1.1, unit=0.2),
              chart("Em aberto e cancelados por dia", left, category_fmt="dd/mm"),
              chart("Status dos itens por dia", bars(status, "col", "stacked", 50, 100), category_fmt="dd/mm"),
              chart("Feitos, novos e revisões por dia", bars(pace, "col", "clustered", 60, 0), category_fmt="dd/mm")]
    return xml, table, charts, drawing(FIRST + 4, 20, [
        ("chtEvolucaoPct", (1, 0), (6, 400000)), ("chtEmAberto", (6, 550000), (12, 200000)),
        ("chtStatusDia", (12, 350000), (18, 300000)), ("chtRitmoDiario", (18, 450000), (len(kind.daily) + 1, 0))])


# ---------------------------------------------------------------------- aba "Avanço por fase"
WHOLE_PLAN = f"_xlfn.XLOOKUP({PHASE_TABLE}[[#This Row],[Data]],{TABLE}[Data],{TABLE}[% resolvido])"
# Três gráficos por linha: (coluna, recuo) em que cada um começa e termina.
SPANS = (((1, 0), (4, 700000)), ((4, 800000), (8, 350000)), ((8, 450000), (12, 0)))


def build_phases(styles, title, progress, names):
    """Aba sem os números, só do plano, com uma linha em branco na tabela: uma coluna e um gráfico para cada fase."""
    s, letters = Sheet(), {name: letters_of(3 + i) for i, name in enumerate(names)}
    whole = letters_of(3 + len(names))  # a coluna do plano todo, para comparar
    base, note, heading = styles.xf(), styles.xf(color=NOTE, italic=True), dict(color=WHITE, bold=True, fill=NAVY)
    border = dict.fromkeys(("left", "right", "top", "bottom"), ("thin", WHITE))
    looks = {state: styles.xf(fmt, BLACK, fill=fill, border=border, align=CENTER)
             for state, (_text, fill, _dot, fmt) in STATES.items()}

    s.put("B", 2, styles.xf(color=NAVY, bold=True, size=16), f"{title} — {PHASES}")
    s.put("B", 3, note, f"% resolvido de cada fase no fim do dia: (Feitos + Cancelados) ÷ itens dela. Vem do {progress}, pelo "
                        "--update. Se o % cai, a fase ganhou itens ou um item dela reabriu.")
    s.put("B", 4, styles.xf(bold=True), "O que falta")
    for col, (state, (text, *_)) in zip("CEGI", STATES.items()):  # o --update copia daqui o estilo de cada célula
        s.put(col, 4, looks[state], text)
        s.put(chr(ord(col) + 1), 4, looks[state])
    for col, name in (("B", "Data"), *((col, name) for name, col in letters.items()), (whole, "Plano todo")):
        s.put(col, 6, styles.xf(align=HEADER, **heading), name)
    s.put("B", FIRST, styles.xf(F_DATE, BLACK, align=CENTER))
    for col in letters.values():
        s.put(col, FIRST, looks[""])
    s.put(whole, FIRST, styles.xf(F_SHARE, BLACK, bold=True, align=CENTER), formula=WHOLE_PLAN)
    s.put("B", FIRST + 1, note, "Nos gráficos, a linha escura é a fase, e a cinza, o plano todo. O ponto tem a cor do que falta "
                                "na fase naquele dia.")
    s.heights = {4: 18, 6: 60}
    xml = s.xml([2.21875, 13] + [17.5] * max(len(names) + 1, 10), base, ["C4:D4", "E4:F4", "G4:H4", "I4:J4"], table=True)

    area, titles = f"B6:{whole}{FIRST}", ["Data", *names, "Plano todo"]
    columns = "".join(f'<tableColumn id="{i}" name="{attr(name)}"' + (
        f"><calculatedColumnFormula>{WHOLE_PLAN}</calculatedColumnFormula></tableColumn>" if name == "Plano todo" else "/>")
        for i, name in enumerate(titles, 1))
    hidden = "".join(f'<filterColumn colId="{i}" hiddenButton="1"/>' for i in range(len(titles)))
    table = (f'{HEAD}<table xmlns="{MAIN_NS}" id="2" name="{PHASE_TABLE}" displayName="{PHASE_TABLE}" ref="{area}" '
             f'totalsRowShown="0"><autoFilter ref="{area}">{hidden}</autoFilter><tableColumns count="{len(titles)}">{columns}'
             '</tableColumns><tableStyleInfo showFirstColumn="0" showLastColumn="0" showRowStripes="0" showColumnStripes="0"/>'
             "</table>")

    dates, plan = reference(PHASES, "B", 1, "m/d/yyyy"), reference(PHASES, whole, 1, F_SHARE)
    charts, frames = [], []
    for k, (name, col) in enumerate(letters.items()):
        both = (series(0, "Plano todo", "A6A6A6", dates, plan, 15875, dots=False)
                + series(1, name.split(" ")[0], NAVY, dates, reference(PHASES, col, 1, F_SHARE), 28575))
        charts.append(chart(name, lines(both), category_fmt="dd/mm", value_fmt="0%", maximum=1, unit=0.5, legend=False,
                            small=True))
        frames.append((f"chtFase{name.split(' ')[0]}", *SPANS[k % 3], k // 3 * 12))
    return xml, table, charts, drawing(FIRST + 2, 10, frames)


# ------------------------------------------------------------------------------------- arquivo
def relationships(*targets):
    links = "".join(f'<Relationship Id="rId{i}" Type="{REL_NS}/{kind}" Target="{path}"/>'
                    for i, (kind, path) in enumerate(targets, 1))
    return f'{HEAD}<Relationships xmlns="{PACKAGE_NS}/relationships">{links}</Relationships>'


def skeleton(kind, title, source, progress, rows):
    """{caminho dentro do .xlsx: conteúdo} de uma planilha nova, com as fórmulas e os gráficos, sem os números."""
    styles = Styles()
    tabs = {TOTAL: build_total(styles, kind, title, source, rows), DAILY: build_daily(styles, kind, title, progress)}
    if kind is PLAN:
        tabs[PHASES] = build_phases(styles, title, progress, rows)
    typed, links, charts, tables = {}, {}, 0, 0  # {caminho: (tipo de conteúdo, conteúdo)}, {caminho: ligações da parte}
    for k, (xml, table, tab_charts, draw) in enumerate(tabs.values(), 1):
        typed[f"xl/worksheets/sheet{k}.xml"] = ("spreadsheetml.worksheet", xml)
        typed[f"xl/drawings/drawing{k}.xml"] = ("drawing", draw)
        targets = [("drawing", f"../drawings/drawing{k}.xml")]
        if table:
            tables += 1
            typed[f"xl/tables/table{tables}.xml"] = ("spreadsheetml.table", table)
            targets.append(("table", f"../tables/table{tables}.xml"))
        links[f"xl/worksheets/_rels/sheet{k}.xml.rels"] = relationships(*targets)
        targets = []
        for charts, chart_xml in enumerate(tab_charts, charts + 1):
            typed[f"xl/charts/chart{charts}.xml"] = ("drawingml.chart", chart_xml)
            targets.append(("chart", f"../charts/chart{charts}.xml"))
        links[f"xl/drawings/_rels/drawing{k}.xml.rels"] = relationships(*targets)
    sheets = "".join(f'<sheet name="{name}" sheetId="{k}" r:id="rId{k}"/>' for k, name in enumerate(tabs, 1))
    typed["xl/workbook.xml"] = ("spreadsheetml.sheet.main", (  # sem bookViews, o Excel não deixa acrescentar uma aba
        f'{HEAD}<workbook xmlns="{MAIN_NS}" xmlns:r="{REL_NS}"><bookViews><workbookView/></bookViews><sheets>{sheets}</sheets>'
        '<calcPr calcId="191029"/></workbook>'))
    typed["xl/styles.xml"] = ("spreadsheetml.styles", styles.xml())
    typed["xl/theme/theme1.xml"] = ("theme", theme())
    overrides = "".join(f'<Override PartName="/{path}" ContentType="application/vnd.openxmlformats-officedocument.{kind}+xml"/>'
                        for path, (kind, _xml) in typed.items())
    return {
        "[Content_Types].xml": f'{HEAD}<Types xmlns="{PACKAGE_NS}/content-types"><Default Extension="rels" ContentType='
                               '"application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" '
                               f'ContentType="application/xml"/>{overrides}</Types>',
        "_rels/.rels": relationships(("officeDocument", "xl/workbook.xml")),
        "xl/_rels/workbook.xml.rels": relationships(
            *(("worksheet", f"worksheets/sheet{k}.xml") for k in range(1, len(tabs) + 1)), ("styles", "styles.xml"),
            ("theme", "theme/theme1.xml")),
        **links,
        **{path: xml for path, (_kind, xml) in typed.items()},
    }


# ----------------------------------------------------------------- referências das fórmulas
REF = r"\$?[A-Z]{1,3}\$?\d{1,7}"
TOKEN = re.compile(r'"(?:[^"]|"")*"|\[(?:[^\[\]]|\[[^\[\]]*\])*\]'  # textos e colunas de tabela: ficam como estão
                   r"|(?P<sheet>(?:'(?:[^']|'')+'|[^\W\d][\w.]*)!)?(?<![\w.$])"
                   rf"(?P<a>{REF})(?::(?P<b>{REF}))?(?![\w(.!])")


def split(ref):
    """'$B$7' → ('$', número da coluna, '$', 7)."""
    fixed_col, letters, fixed_row, row = re.match(r"(\$?)([A-Z]+)(\$?)(\d+)$", ref).groups()
    number = 0
    for letter in letters:
        number = number * 26 + ord(letter) - 64
    return fixed_col, number, fixed_row, int(row)


def letters_of(number):
    text = ""
    while number:
        number, rest = divmod(number - 1, 26)
        text = chr(65 + rest) + text
    return text


def rewrite(formula, change):
    """Troca cada referência da fórmula por change(aba ou None, início, fim ou None) → (início, fim)."""
    def one(m):
        if not m.group("a"):
            return m.group(0)
        sheet = m.group("sheet") or ""
        a, b = change(sheet[:-1].strip("'").replace("''", "'") or None, m.group("a"), m.group("b"))
        return sheet + a + (f":{b}" if b else "")
    return TOKEN.sub(one, formula)


def copied(formula, rows, cols=0):
    """A fórmula como fica ao ser copiada para `rows` linhas abaixo e `cols` colunas à direita."""
    def move(ref):
        fixed_col, col, fixed_row, row = split(ref)
        return f"{fixed_col}{letters_of(col if fixed_col else col + cols)}{fixed_row}{row if fixed_row else row + rows}"
    return rewrite(formula, lambda _sheet, a, b: (move(a), b and move(b)))


class Growth:
    """`count` linhas novas depois da `last`, a última da tabela, na aba `sheet`. Como o Excel faz: o que está abaixo desce,
    e o intervalo que vai até o último dia, desde o primeiro, cresce."""

    def __init__(self, sheet, first, last, count):
        self.sheet, self.first, self.last, self.count = sheet, first, last, count

    def fix(self, formula, own=True, stretch=True):
        """own: referência sem nome de aba é desta aba. stretch=False: só desce, não cresce."""
        def down(ref, always=False):
            fixed_col, col, fixed_row, row = split(ref)
            return f"{fixed_col}{letters_of(col)}{fixed_row}{row + self.count}" if always or row > self.last else ref

        def change(sheet, a, b):
            if sheet != self.sheet and not (sheet is None and own):
                return a, b
            if b and stretch and split(a)[3] <= self.first and split(b)[3] == self.last:
                return a, down(b, always=True)
            return down(a), b and down(b)
        return rewrite(formula, change)


# --------------------------------------------------------------------- planilha que já existe
WORKBOOK, CONTENT_TYPES = "xl/workbook.xml", "[Content_Types].xml"


def nodes(parent, name):
    return parent.getElementsByTagNameNS("*", name)


def children(parent, name):
    return [n for n in parent.childNodes if n.nodeType == n.ELEMENT_NODE and n.localName == name]


def child(parent, name):
    return next(iter(children(parent, name)), None)


def text_of(node):
    return "".join(n.data for n in node.childNodes if n.nodeType in (n.TEXT_NODE, n.CDATA_SECTION_NODE))


def set_text(node, text):
    for n in list(node.childNodes):
        node.removeChild(n)
    node.appendChild(node.ownerDocument.createTextNode(text))


def add(parent, name, before=None):
    """Elemento novo, com o mesmo prefixo de namespace do pai."""
    node = parent.ownerDocument.createElementNS(parent.namespaceURI, f"{parent.prefix}:{name}" if parent.prefix else name)
    return parent.insertBefore(node, before)


def drop_attributes(node, *names):
    for name in names:
        if node.hasAttribute(name):
            node.removeAttribute(name)


def serialize(node):
    """XML do nó. O toxml() do minidom perderia as quebras de linha dentro dos atributos."""
    if node.nodeType == node.ELEMENT_NODE:
        start = node.tagName + "".join(f' {name}="{attr(value)}"' for name, value in node.attributes.items())
        body = "".join(serialize(n) for n in node.childNodes)
        return f"<{start}>{body}</{node.tagName}>" if body else f"<{start}/>"
    if node.nodeType in (node.TEXT_NODE, node.CDATA_SECTION_NODE):
        return escape(node.data, {"\r": "&#13;"})
    return node.toxml()


class Package:
    """As partes de um .xlsx. Só as que o script abre são regravadas; as outras passam como estão."""

    def __init__(self, parts):
        self.parts, self._doms = parts, {}

    def dom(self, path):
        if path not in self._doms:
            self._doms[path] = minidom.parseString(self.parts[path])
        return self._doms[path]

    def rels(self, path):
        """{id: (tipo, caminho)} das ligações internas de uma parte."""
        folder, name = posixpath.split(path)
        file = f"{folder}/_rels/{name}.rels"
        if file not in self.parts:
            return {}
        return {r.getAttribute("Id"): (r.getAttribute("Type").rsplit("/", 1)[-1],
                                       posixpath.normpath(posixpath.join("/", folder, r.getAttribute("Target")))[1:])
                for r in nodes(self.dom(file), "Relationship") if r.getAttribute("TargetMode") != "External"}

    def sheets(self):
        """{nome da aba: caminho}, só das planilhas de células."""
        rels = self.rels(WORKBOOK)
        found = {s.getAttribute("name"): rels.get(s.getAttributeNS(REL_NS, "id"))
                 for s in children(child(self.dom(WORKBOOK).documentElement, "sheets"), "sheet")}
        return {name: rel[1] for name, rel in found.items() if rel and rel[0] == "worksheet"}

    def strings(self):
        path = "xl/sharedStrings.xml"
        if path not in self.parts:
            return []
        return ["".join(text_of(t) for t in nodes(item, "t") if t.parentNode.localName != "rPh")
                for item in nodes(self.dom(path), "si")]

    def recalculate_on_open(self):
        """O Excel recalcula tudo ao abrir; a ordem de cálculo guardada cita as células antigas, e ele a refaz."""
        root = self.dom(WORKBOOK).documentElement
        calc = child(root, "calcPr")
        if calc is None:
            after = [n for name in ("sheets", "functionGroups", "externalReferences", "definedNames")
                     for n in children(root, name)][-1]
            calc = add(root, "calcPr", after.nextSibling)
        calc.setAttribute("fullCalcOnLoad", "1")
        for rel in list(nodes(self.dom("xl/_rels/workbook.xml.rels"), "Relationship")):
            if rel.getAttribute("Type").endswith("/calcChain"):
                rel.parentNode.removeChild(rel)
        for part in list(nodes(self.dom(CONTENT_TYPES), "Override")):
            if part.getAttribute("PartName") == "/xl/calcChain.xml":
                part.parentNode.removeChild(part)
        self.parts.pop("xl/calcChain.xml", None)

    def write(self, target):
        """Grava num arquivo temporário e só então troca: uma falha no meio não estraga a planilha."""
        for path, dom in self._doms.items():
            if path in self.parts:
                self.parts[path] = (HEAD + serialize(dom.documentElement)).encode("utf-8")
        temporary = target.with_name(f"{target.name}.tmp")
        try:
            with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as z:
                for path, content in self.parts.items():
                    z.writestr(path, content)
            os.replace(temporary, target)
        except PermissionError:
            stop(f"não consegui gravar {target}. Se a planilha está aberta no Excel, feche-a e rode de novo.")
        finally:
            if temporary.exists():
                temporary.unlink()


class Grid:
    """As células de uma aba, lidas e alteradas no próprio XML."""

    def __init__(self, package, path):
        self.dom, self.strings = package.dom(path), package.strings()
        self.data = nodes(self.dom, "sheetData")[0]
        self.index()
        self._unshare()

    def index(self):
        self.rows = {int(r.getAttribute("r")): r for r in children(self.data, "row")}
        self.cells = {c.getAttribute("r"): c for row in self.rows.values() for c in children(row, "c")}

    def value(self, ref):
        """Texto, número (float) ou None, se a célula está vazia."""
        cell = self.cells.get(ref)
        if cell is None:
            return None
        kind = cell.getAttribute("t")
        if kind == "inlineStr":
            return "".join(text_of(t) for t in nodes(cell, "t"))
        raw = text_of(child(cell, "v")) if child(cell, "v") else ""
        if not raw:
            return None
        return self.strings[int(raw)] if kind == "s" else float(raw) if kind in ("", "n") else raw

    def formula(self, ref):
        f = child(self.cells[ref], "f") if ref in self.cells else None
        return None if f is None else text_of(f)

    def repair(self, ref, formula):
        """Conserta a referência à linha de cima, que o Excel deixa errada quando se insere ou apaga uma linha no meio da
        tabela. Só mexe na fórmula do modelo, e não na que o usuário trocou. Devolve se consertou."""
        def shape(text):
            return re.sub(r"\bN\((?:#REF!|[A-Z]+\d+)\)", "N()", text or "")
        old = self.formula(ref)
        if old == formula or shape(old) != shape(formula):
            return False
        set_text(child(self.cells[ref], "f"), formula)
        return True

    def find(self, text):
        """(coluna, linha) da primeira célula com o texto, ou None."""
        for ref in self.cells:
            value = self.value(ref)
            if isinstance(value, str) and value.strip() == text:
                return letters_of(split(ref)[1]), split(ref)[3]
        return None

    def _store(self, cell, value):
        for v in children(cell, "v") + children(cell, "is"):
            cell.removeChild(v)
        drop_attributes(cell, "t")
        if value is not None:
            if isinstance(value, str):
                cell.setAttribute("t", "str")
            set_text(add(cell, "v"), str(value))

    def put(self, ref, value):
        """Escreve um valor azul e devolve se ele mudou. Célula em que o usuário pôs uma fórmula fica como está."""
        if self.formula(ref) is not None or self.value(ref) == value:
            return False
        if ref not in self.cells:
            _fixed, col, _fixed, number = split(ref)
            if number not in self.rows:
                after = next((self.rows[r] for r in sorted(self.rows) if r > number), None)
                self.rows[number] = add(self.data, "row", after)
                self.rows[number].setAttribute("r", str(number))
            row = self.rows[number]
            after = next((c for c in children(row, "c") if split(c.getAttribute("r"))[1] > col), None)
            self.cells[ref] = add(row, "c", after)
            self.cells[ref].setAttribute("r", ref)
        self._store(self.cells[ref], value)
        return True

    def refresh(self, known):
        """Resultados guardados das fórmulas: known = {célula: (fórmula do modelo, valor)}. As outras ficam sem, para nenhum
        programa mostrar um número velho; o Excel calcula todas ao abrir."""
        for ref, cell in self.cells.items():
            formula = self.formula(ref)
            if formula is not None:
                self._store(cell, known[ref][1] if ref in known and known[ref][0] == formula else None)

    def _unshare(self):
        """Dá a cada célula a sua fórmula: o Excel pode guardar uma só para várias células."""
        shared = {ref: child(cell, "f") for ref, cell in self.cells.items() if self.formula(ref) is not None
                  and child(cell, "f").getAttribute("t") == "shared"}
        masters = {f.getAttribute("si"): (split(ref), text_of(f)) for ref, f in shared.items() if text_of(f)}
        for ref, f in shared.items():
            if f.getAttribute("si") not in masters:
                continue
            (_c, col, _r, row), formula = masters[f.getAttribute("si")]
            if not text_of(f):
                set_text(f, copied(formula, split(ref)[3] - row, split(ref)[1] - col))
            drop_attributes(f, "t", "ref", "si")


# ------------------------------------------------------------------------------- atualização
RANGES = {"mergeCell": "ref", "conditionalFormatting": "sqref", "dataValidation": "sqref", "hyperlink": "ref",
          "ignoredError": "sqref", "protectedRange": "sqref", "dimension": "ref"}


def shown(date):
    return f"{date:%d/%m/%Y}"


def insert_rows(package, path, table_path, grid, growth):
    """Insere na tabela as linhas de `growth`, com o formato e as fórmulas da última, e ajusta o que depende delas."""
    last, count = growth.last, growth.count
    table = package.dom(table_path).documentElement
    left, right = (split(ref)[1] for ref in table.getAttribute("ref").split(":"))
    for _kind, target in package.rels(path).values():
        rows = re.findall(rb'\bref="\$?[A-Z]+\$?(\d+)', package.parts.get(target, b""))
        if target != table_path and any(int(r) > last for r in rows):
            stop(f"há outra tabela ou comentários abaixo da tabela {table.getAttribute('displayName')}, e o script não sabe "
                 f"movê-los. Insira {count} linha(s) no fim da tabela pelo Excel, deixe-as em branco, salve e rode de novo.")

    for ref, cell in grid.cells.items():
        f = child(cell, "f")
        if f is not None:
            _c, col, _r, row = split(ref)
            inside = left <= col <= right and row <= last
            set_text(f, growth.fix(text_of(f), stretch=not inside))
            if f.hasAttribute("ref"):
                f.setAttribute("ref", growth.fix(f.getAttribute("ref"), stretch=False))
    model, below = grid.rows[last], [r for r in sorted(grid.rows) if r > last]
    for r in below:
        grid.rows[r].setAttribute("r", str(r + count))
        for cell in children(grid.rows[r], "c"):
            cell.setAttribute("r", f"{letters_of(split(cell.getAttribute('r'))[1])}{r + count}")
    before = grid.rows[below[0]] if below else None
    for k in range(1, count + 1):
        row = model.cloneNode(False)
        row.setAttribute("r", str(last + k))
        drop_attributes(row, "hidden")
        for cell in children(model, "c"):
            col = split(cell.getAttribute("r"))[1]
            if left <= col <= right:
                new = row.appendChild(cell.cloneNode(True))
                new.setAttribute("r", f"{letters_of(col)}{last + k}")
                grid._store(new, None)
                if child(new, "f"):
                    set_text(child(new, "f"), copied(text_of(child(new, "f")), k))
        grid.data.insertBefore(row, before)
    grid.index()

    for node in nodes(grid.dom, "*"):  # o resto da aba: mesclas, formatação condicional, validações, quebras de página
        name = node.localName
        if name in RANGES:
            node.setAttribute(RANGES[name], growth.fix(node.getAttribute(RANGES[name])))
        elif name in ("formula", "formula1", "formula2", "sqref") or (name == "f" and node.parentNode.localName != "c"):
            if text_of(node).strip():
                set_text(node, growth.fix(text_of(node)))
        elif name == "brk" and node.parentNode.localName == "rowBreaks" and int(node.getAttribute("id")) > last:
            node.setAttribute("id", str(int(node.getAttribute("id")) + count))
    for node in [table] + list(nodes(table, "*")):
        if node.hasAttribute("ref"):
            node.setAttribute("ref", growth.fix(node.getAttribute("ref")))
    for kind, target in package.rels(path).values():
        if kind == "drawing":
            for corner in list(nodes(package.dom(target), "from")) + list(nodes(package.dom(target), "to")):
                row = child(corner, "row")
                if int(text_of(row)) >= last:  # conta de 0
                    set_text(row, str(int(text_of(row)) + count))

    for name in nodes(package.dom(WORKBOOK), "definedName"):  # e o que fica fora dela: nomes, outras abas e gráficos
        set_text(name, growth.fix(text_of(name), own=False))
    for other in package.sheets().values():
        if other != path:
            for f in nodes(package.dom(other), "f"):
                if text_of(f):
                    set_text(f, growth.fix(text_of(f), own=False))
    for part in chart_parts(package):
        for node in list(nodes(package.dom(part), "f")) + list(nodes(package.dom(part), "sqref")):
            set_text(node, growth.fix(text_of(node), own=False))


def chart_parts(package):
    return [p for p in package.parts if re.match(r"xl/charts/chart[^/]*\.xml$", p)]


def refresh_charts(package, grids):
    """Valores guardados nos gráficos, para quem os mostra sem recalcular; grids = {nome da aba: Grid}."""
    for part in chart_parts(package):
        for kind in ("num", "str"):
            for reference_node in nodes(package.dom(part), f"{kind}Ref"):
                m = TOKEN.fullmatch(text_of(child(reference_node, "f")))
                cache = child(reference_node, f"{kind}Cache")
                sheet = (m and m.group("sheet") or "")[:-1].strip("'")
                if cache is None or sheet not in grids or not m.group("b"):
                    continue
                (_c, col, _r, top), (_c, right, _r, bottom) = split(m.group("a")), split(m.group("b"))
                if col != right:
                    continue
                for old in children(cache, "pt") + children(cache, "ptCount"):
                    cache.removeChild(old)
                after = child(cache, "extLst")
                add(cache, "ptCount", after).setAttribute("val", str(bottom - top + 1))
                for i in range(bottom - top + 1):
                    value = grids[sheet].value(f"{letters_of(col)}{top + i}")
                    if value is not None and isinstance(value, str) == (kind == "str"):
                        point = add(cache, "pt", after)
                        point.setAttribute("idx", str(i))
                        set_text(add(point, "v"), str(value))


def place_days(package, name, path, table_path, dates, needed=()):
    """Acha a linha de cada dia na tabela de uma aba e cria no fim as que faltam. Devolve (Grid, {título: coluna}, {data: linha},
    datas novas), com as datas no número de série do Excel. Para, se faltar uma das colunas `needed`."""
    table, grid = package.dom(table_path).documentElement, Grid(package, path)
    start, end = (split(ref) for ref in table.getAttribute("ref").split(":"))
    first, last = start[3] + 1, end[3] - int(table.getAttribute("totalsRowCount") or 0)
    cols = {c.getAttribute("name"): letters_of(start[1] + i) for i, c in enumerate(nodes(table, "tableColumn"))}
    missing = [c for c in ("Data", *needed) if c not in cols]
    if missing:
        stop(f"a tabela {table.getAttribute('displayName')} não tem a coluna '{', '.join(missing)}'. Ponha-a de volta ou, se a "
             "planilha não é a deste modelo, renomeie-a e crie outra com o --create: os dias voltam todos, do PROGRESS.md.")

    rows, blank = {}, []  # {data: linha}; linhas em branco no fim da tabela
    for r in range(first, last + 1):
        date = grid.value(f"{cols['Data']}{r}")
        if date is None:
            blank.append(r)
        elif not isinstance(date, float):
            stop(f"na aba '{name}', a data da linha {r} ('{date}') é um texto, e não uma data. Digite-a de novo, como data.")
        elif blank:
            stop(f"na aba '{name}', a linha {blank[-1]} da tabela não tem data.")
        elif rows and date <= max(rows):
            stop(f"na aba '{name}', a data da linha {r} está repetida ou fora de ordem.")
        else:
            rows[date] = r
    wanted = {serial(date): date for date in dates}
    extra = [r for date, r in rows.items() if date not in wanted]
    if extra:
        stop(f"na aba '{name}', o dia da linha {extra[0]} não está na tabela dela no PROGRESS.md.")
    new = [date for date in wanted if date not in rows]
    if new and rows and min(new) < max(rows):
        stop(f"falta na aba '{name}' o dia {shown(wanted[min(new)])}, anterior ao último dela. Insira a linha no lugar certo "
             "pelo Excel, digite só a data, salve e rode de novo.")

    if len(new) > len(blank):
        growth = Growth(name, first, last, len(new) - len(blank))
        insert_rows(package, path, table_path, grid, growth)
        blank += range(last + 1, last + growth.count + 1)
    rows.update(zip(new, blank))
    return grid, cols, rows, new


def update_phases(package, name, path, table_path, phases, days):
    """Aba "Avanço por fase"; phases = o que read_phases() devolve. Devolve (Grid, {célula: (fórmula, valor)}, se mudou)."""
    titles = [c.getAttribute("name") for c in nodes(package.dom(table_path), "tableColumn")]
    ids = {title.split(" ")[0]: title for title in titles if re.match(PLAN.key, title)}
    missing = [phase for phase in phases[max(phases)] if phase not in ids]
    if missing:
        stop(f"a aba '{name}' não tem a coluna da {', '.join(missing)}. Se a fase é nova, renomeie a planilha e crie outra com o "
             "--create, que põe a coluna e o gráfico dela: os dias voltam todos, do PROGRESS.md.")
    grid, cols, rows, _new = place_days(package, name, path, table_path, list(phases))
    looks = {None: "0"}  # {estado: estilo da célula}; None: a fase ainda não existia, e a célula fica em branco
    for state, (text, *_) in STATES.items():
        cell = grid.find(text)
        if not cell:
            stop(f"a legenda da aba '{name}' não tem '{text}', a célula de onde vem a cor. Escreva-o de volta, com a cor que "
                 "quiser.")
        looks[state] = grid.cells[f"{cell[0]}{cell[1]}"].getAttribute("s") or "0"

    changed, states = [], {cols[title]: [] for title in ids.values()}
    for date, cells in phases.items():
        changed.append(grid.put(f"{cols['Data']}{rows[serial(date)]}", serial(date)))
        for phase, title in ids.items():
            ref, (done, items, wait) = f"{cols[title]}{rows[serial(date)]}", cells.get(phase, (None, None, None))
            state = "pronta" if items and done == items else wait
            changed.append(grid.put(ref, done / items if items else None))
            if ref in grid.cells and (grid.cells[ref].getAttribute("s") or "0") != looks[state]:
                grid.cells[ref].setAttribute("s", looks[state])
                changed.append(True)
            states[cols[title]].append(state)
    paint(package, name, path, states)

    known, whole = {}, cols.get("Plano todo")
    for day in days:
        if whole and day["Data"] in phases:
            share = ratio(day["Feitos"] + day["Cancelados"], sum(day[s] for s in SITUATIONS))
            known[f"{whole}{rows[serial(day['Data'])]}"] = (WHOLE_PLAN, share)
    return grid, known, any(changed)


def paint(package, name, path, states):
    """Nos gráficos das fases, põe em cada ponto a cor do que faltava naquele dia; states = {coluna da fase: [estado de cada
    dia, ou None se ela não existia]}. Os gráficos do usuário ficam como estão."""
    draws = [target for link, target in package.rels(path).values() if link == "drawing"]
    for draw, frame in ((draw, frame) for draw in draws for frame in nodes(package.dom(draw), "graphicFrame")):
        if not nodes(frame, "cNvPr")[0].getAttribute("name").startswith("chtFase"):
            continue
        part = package.dom(package.rels(draw)[nodes(frame, "chart")[0].getAttributeNS(REL_NS, "id")][1])
        for skip in nodes(part, "tickLblSkip"):  # no máximo sete datas no eixo
            skip.setAttribute("val", str(-(-max(map(len, states.values())) // 7)))
        for line in nodes(part, "ser"):
            m = TOKEN.fullmatch(text_of(nodes(child(line, "val"), "f")[0]))
            sheet = (m and m.group("sheet") or "")[:-1].strip("'")
            points = states.get(letters_of(split(m.group("a"))[1])) if sheet == name else None
            if not points:
                continue
            for old in children(line, "dPt"):
                line.removeChild(old)
            after = next(n for n in line.childNodes if n.localName in ("dLbls", "trendline", "errBars", "cat"))
            for i, state in enumerate(points):
                if state is not None:
                    point = (f'<c:dPt xmlns:c="{CHART_NS}" xmlns:a="{DRAWING_NS}"><c:idx val="{i}"/>'
                             f'{dot(STATES[state][2], NAVY, 7)}<c:bubble3D val="0"/></c:dPt>')
                    line.insertBefore(part.importNode(minidom.parseString(point).documentElement, True), after)


def update_daily(package, kind, name, path, table_path, days):
    """Aba "Avanço por dia". Devolve (Grid, {célula: (fórmula, valor)}, dias acrescentados, dias corrigidos)."""
    grid, cols, rows, new = place_days(package, name, path, table_path, [day["Data"] for day in days], SITUATIONS)
    typed = [column for column in typed_columns(kind) if column in cols]  # as de "Outros dados", o usuário pode apagar
    known, fixed = {}, 0
    for i, day in enumerate(days):
        date = serial(day["Data"])
        values = daily_values(kind, day, days[i - 1] if i else None)
        changed = [grid.put(f"{cols[c]}{rows[date]}", values[c]) for c in typed]
        for _col, _width, column, _fmt, _bold, formula in kind.daily:
            if formula and column in cols:
                ref, formula = f"{cols[column]}{rows[date]}", daily_formula(formula, rows[date], cols)
                changed.append(grid.repair(ref, formula))
                known[ref] = (formula, values[column])
        fixed += any(changed) and date not in new
    return grid, known, len(new), fixed


def update_total(package, kind, path, lines, date):
    """Aba "Avanço total"; lines = [(nome da fase ou do plano, {situação: quantidade})]. Devolve (Grid, fórmulas, se mudou)."""
    grid = Grid(package, path)
    header, label, check = grid.find(kind.row), grid.find("Atualizado em"), grid.find(CHECK_LABEL)
    if not header or not label:
        stop(f"a aba '{TOTAL}' não tem a célula '{'Atualizado em' if header else kind.row}' do modelo.")
    cols = {}
    for ref in grid.cells:
        if split(ref)[3] == header[1] and isinstance(grid.value(ref), str):
            cols[grid.value(ref).strip()] = letters_of(split(ref)[1])
    typed = tuple(SITUATIONS)
    missing = [c for c in typed if c not in cols]
    if missing:
        stop(f"a aba '{TOTAL}' não tem a coluna '{', '.join(missing)}'.")

    rows, total = {}, header[1] + 1  # {ID da fase ou nome do plano: linha}
    while grid.value(f"{header[0]}{total}") != "Total":
        m = re.match(kind.key, str(grid.value(f"{header[0]}{total}") or "").strip())
        if m:
            rows[m.group(0)] = total
        total += 1
        if total > max(grid.rows):
            stop(f"a aba '{TOTAL}' não tem a linha 'Total' embaixo das outras.")
    wanted = {name.split(" ")[0]: [amounts[c] for c in typed] for name, amounts in lines}
    if set(rows) != set(wanted):
        added, removed = sorted(set(wanted) - set(rows)), sorted(set(rows) - set(wanted))
        stop(f"as linhas da aba '{TOTAL}' não são as do {kind.whole.lower()} (" + "; ".join(
            f"{what}: {', '.join(ids)}" for what, ids in (("falta", added), ("sobra", removed)) if ids)
            + "). Ajuste-as pelo Excel, como diz references/rules/spreadsheet.md ('Fase ou plano novo'), e rode de novo.")

    def right_of(place):
        return letters_of(split(f"{place[0]}1")[1] + 1)
    date_cell = f"{right_of(label)}{label[1]}"
    changed = [grid.put(date_cell, serial(date))]
    values = {}
    for line, counts in wanted.items():
        changed += [grid.put(f"{cols[c]}{rows[line]}", v) for c, v in zip(typed, counts)]
        values[rows[line]] = counts
    values[total] = [sum(counts) for counts in zip(*wanted.values())]

    known = {}
    if check and "Itens" in cols and "% resolvido" in cols:
        check_cell = f"{right_of(check)}{check[1]}"
        fixed_date = "${}${}".format(right_of(label), label[1])
        done, cancelled = typed.index("Feitos"), typed.index("Cancelados")
        by_column = {cols["Itens"]: sum, cols["% resolvido"]: lambda v: ratio(v[done] + v[cancelled], sum(v)),
                     **{cols[c]: (lambda v, k=k: v[k]) for k, c in enumerate(typed)}}
        for ref, formula in total_formulas(rows.values(), total, cols, fixed_date, check_cell).items():
            _c, col, _r, row = split(ref)
            known[ref] = (formula, "OK" if ref == check_cell else by_column[letters_of(col)](values[row]))
    return grid, known, any(changed)


def update(package, kind, lines, days, phases):
    """Põe os números na planilha. Devolve (dias acrescentados, dias corrigidos, se alguma outra aba mudou)."""
    sheets = package.sheets()
    tables = {package.dom(target).documentElement.getAttribute("displayName"): (name, path, target)
              for name, path in sheets.items() for link, target in package.rels(path).values() if link == "table"}
    if TOTAL not in sheets or TABLE not in tables:
        stop(f"a planilha não tem {f'a tabela {TABLE}' if TOTAL in sheets else f'a aba {TOTAL!r}'} do modelo.")
    grids, others = {}, []
    if phases and PHASE_TABLE in tables:  # a aba das fases, o usuário pode apagar
        *grids[tables[PHASE_TABLE][0]], changed = update_phases(package, *tables[PHASE_TABLE], phases, days)
        others.append(changed)
    *grids[tables[TABLE][0]], added, fixed = update_daily(package, kind, *tables[TABLE], days)
    *grids[TOTAL], changed = update_total(package, kind, sheets[TOTAL], lines, days[-1]["Data"])
    for grid, known in grids.values():
        grid.refresh(known)
    refresh_charts(package, {name: grid for name, (grid, _known) in grids.items()})
    package.recalculate_on_open()
    return added, fixed, any(others) or changed


# ------------------------------------------------------------------------------------- leitura
def read_days(path, kind):
    """[{título: valor}] do "Avanço por dia" de um PROGRESS.md, por data, com as colunas digitadas da aba. O dado que falta
    ("—") vira None."""
    header, table = cp.read_daily(path)
    if not table:
        stop(f"a tabela 'Avanço por dia' do {path.name} não tem linhas. Rode antes o count_progress.py com --update.")
    days, typed = [], typed_columns(kind)
    for date in sorted(table):
        row = dict(zip(header, table[date]))
        day = {**{c: cp.number(row.get(c)) for c in typed}, "Data": date}
        for column, both in PAIRS.items():
            if both[0] in typed:
                day.update(zip(both, cp.pair(row.get(column)) or (None, None)))
        if None in [day[c] for c in SITUATIONS]:
            stop(f"não consegui ler a linha de {shown(date)} da tabela 'Avanço por dia' do {path.name} (esperado um número em "
                 "cada situação, como '95 (+2)').")
        days.append(day)
    return days


def read_phases(path):
    """{data: {fase: (resolvidos, itens, o que ela espera)}} do "Avanço por fase" de um <PLAN>-PROGRESS.md, por data. A fase
    que não existia no dia ("—" ou vazio) fica de fora."""
    header, table = cp.daily_table(path.read_text(encoding="utf-8"), "Dia")
    if not table:
        stop(f"a tabela 'Avanço por fase' do {path.name} não existe ou não tem linhas. Rode antes o count_progress.py com "
             "--update.")
    found = {}
    for date in sorted(table):
        found[date] = {}
        for phase, cell in zip(header[1:], table[date][1:]):
            m = re.fullmatch(r"(\d+)/(\d+)(?: \((adiado|bloqueado)\))?", cell)
            if m:
                found[date][phase] = (int(m.group(1)), int(m.group(2)), m.group(3) or "")
            elif cell not in ("", "—") and re.match(PLAN.key, phase):
                stop(f"não consegui ler a {phase} em {shown(date)}, na tabela 'Avanço por fase' do {path.name}: '{cell}' "
                     "(esperado algo como '28/33' ou '10/16 (adiado)').")
    return found


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    action = ap.add_mutually_exclusive_group(required=True)
    action.add_argument("--create", action="store_true", help="cria a planilha, já com os números")
    action.add_argument("--update", action="store_true", help="põe os números de hoje na planilha que já existe")
    which = ap.add_mutually_exclusive_group()
    which.add_argument("--plan", help="prefixo do plano (dispensável com um plano só)")
    which.add_argument("--all", action="store_true", help="a planilha do projeto inteiro, com uma linha por plano")
    ap.add_argument("--title", help="com --create: título das abas (padrão: o do <PLAN>-PROGRESS.md, sem o ': avanço', ou, "
                                    "com --all, o nome da pasta do projeto)")
    ap.add_argument("--docs", default="docs", help="pasta dos documentos do projeto, a que tem plans/ (padrão: docs)")
    a = ap.parse_args()
    if a.title and a.update:
        ap.error("o --title só vale com o --create")
    docs = Path(a.docs).resolve()
    if a.all:
        kind, progress, source = PROJECT, docs / "PROGRESS.md", "da contagem de cada plano"
        lines = [(plan, cp.add_up(table.values())) for plan, table in cp.project_plans(docs)[0].items()]
    else:
        plan = cp.choose_plan(docs, a.plan)
        kind, progress, source = PLAN, cp.plan_path(docs, plan, "-PROGRESS.md"), f"do {plan}.md"
        phases, items = cp.read_plan(cp.plan_path(docs, plan, ".md"))
        lines = [(phases[f].replace("`", ""), amounts) for f, amounts in cp.situations(phases, items).items()]

    target = progress.with_suffix(".xlsx")
    if a.create and target.exists():
        stop(f"{target} já existe. Para pôr nela os números de hoje, use o --update.")
    if a.update and not target.exists():
        stop(f"{target} não existe. Para criá-la, use o --create.")
    if target.with_name(f"~${target.name}").exists():
        stop(f"{target.name} parece estar aberta no Excel. Feche-a e rode de novo (se já está fechada, apague o arquivo "
             f"'~${target.name}', que o Excel deixou para trás).")

    days, counted = read_days(progress, kind), cp.add_up(amounts for _name, amounts in lines)
    date, by_phase = days[-1]["Data"], read_phases(progress) if kind is PLAN else {}
    differs = [f"{s} {days[-1][s]} × {counted[s]}" for s in SITUATIONS if days[-1][s] != counted[s]]
    if kind is PLAN:
        now = {name.split(" ")[0]: (cp.resolved(a), sum(a.values()), cp.waits_for(a)) for name, a in lines}
        differs += [f"{phase} no 'Avanço por fase'" for phase in now if by_phase.get(date, {}).get(phase) != now[phase]]
    if differs:
        stop(f"a linha de {shown(date)} do {progress.name} não bate com a contagem ({', '.join(differs)}). Rode antes o "
             "count_progress.py com --update.")

    if a.create:
        heading = re.search(r"^# (.+?)(?:: avanço)?\s*$", progress.read_text(encoding="utf-8"), re.M)
        title = a.title or (docs.parent.name if a.all else heading.group(1) if heading else plan)
        parts = skeleton(kind, title, source, progress.name, [name for name, _amounts in lines])
        package = Package({path: xml.encode("utf-8") for path, xml in parts.items()})
    else:
        try:
            with zipfile.ZipFile(target) as z:
                package = Package({name: z.read(name) for name in z.namelist()})
        except (zipfile.BadZipFile, PermissionError) as error:
            stop(f"não consegui abrir {target} ({error}).")
    added, fixed, changed = update(package, kind, lines, days, by_phase)
    if a.update and not (added or fixed or changed):
        print(f"JÁ ESTAVA ATUALIZADA: {target}")
        return 0
    package.write(target)
    print(f"{'CRIADA' if a.create else 'ATUALIZADA'}: {target}")
    print(f"  {len(lines)} {kind.row.lower()}s, {len(days)} dias, {cp.resolved(counted)}/{sum(counted.values())} resolvidos em "
          f"{shown(date)}"
          + (f"; {added} dia(s) acrescentado(s) e {fixed} corrigido(s)." if a.update else "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
