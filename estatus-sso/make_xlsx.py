import json, sys
import openpyxl
from openpyxl.chart import LineChart, Reference
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.chart.marker import Marker
from openpyxl.drawing.line import LineProperties
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

DATA = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
MESES = ["Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre"]
F = "Arial"
thin = Side(style="thin", color="BFBFBF")
B = Border(left=thin, right=thin, top=thin, bottom=thin)
HDR = PatternFill("solid", fgColor="1F2A30")
INP = PatternFill("solid", fgColor="FFF2CC")

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Datos"
ws["A1"] = "Estatus de SSO · Contrato CC-146 – Cumplimiento mensual (meta 100 %)"
ws["A1"].font = Font(name=F, size=14, bold=True)
ws["A2"] = ("Celdas amarillas: valores editables. Los valores cargados se leyeron del gráfico original y son "
            "aproximados: reemplácelos por los oficiales. Deje la celda vacía si el mes no tiene dato.")
ws["A2"].font = Font(name=F, size=9, italic=True, color="595959")
ws.merge_cells("A2:G2")
ws.row_dimensions[2].height = 30
ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")

heads = ["Mes"] + [d["name"] for d in DATA] + ["Meta"]
for j, h in enumerate(heads, 1):
    c = ws.cell(4, j, h)
    c.font = Font(name=F, bold=True, color="FFFFFF", size=10)
    c.fill = HDR
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    c.border = B
ws.row_dimensions[4].height = 32
for i, m in enumerate(MESES):
    r = 5 + i
    c = ws.cell(r, 1, m); c.font = Font(name=F, size=10); c.border = B
    for j, d in enumerate(DATA, 2):
        v = d["values"][i]
        c = ws.cell(r, j, None if v is None else v / 100)
        c.number_format = "0.0%"
        c.font = Font(name=F, size=10, color="0000FF")
        c.fill = INP
        c.border = B
        c.alignment = Alignment(horizontal="center")
    c = ws.cell(r, 2 + len(DATA), 1)
    c.number_format = "0%"; c.font = Font(name=F, size=10); c.border = B; c.alignment = Alignment(horizontal="center")
last = 4 + len(MESES)
ws.cell(last + 1, 1, "Promedio").font = Font(name=F, bold=True, size=10)
for j in range(2, 2 + len(DATA)):
    col = openpyxl.utils.get_column_letter(j)
    c = ws.cell(last + 1, j, f'=IFERROR(AVERAGE({col}5:{col}{last}),"")')
    c.number_format = "0.0%"; c.font = Font(name=F, bold=True, size=10); c.border = B; c.alignment = Alignment(horizontal="center")
ws.cell(last + 1, 1).border = B
ws["B5"].comment = Comment("Valores aproximados leídos del gráfico original. Reemplazar por los oficiales.", "SSOMA")
ws.column_dimensions["A"].width = 14
for col in "BCDE":
    ws.column_dimensions[col].width = 22
ws.column_dimensions["F"].width = 9

# un gráfico por indicador (pequeños múltiplos), escala 70 %–100 % y meta punteada
cats = Reference(ws, min_col=1, min_row=5, max_row=last)
anchors = ["H4", "Q4", "H23", "Q23"]
for k, d in enumerate(DATA):
    ch = LineChart()
    ch.title = d["name"]
    ch.title.overlay = False
    ch.style = 2
    ch.height, ch.width = 8.5, 15.5
    ch.y_axis.scaling.min = 0.7
    ch.y_axis.scaling.max = 1.0
    ch.y_axis.majorUnit = 0.1
    ch.y_axis.number_format = "0%"
    ch.y_axis.delete = False
    ch.x_axis.delete = False
    ch.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill="E6E8EA"))
    ch.legend = None
    ch.add_data(Reference(ws, min_col=2 + k, min_row=4, max_row=last), titles_from_data=True)
    ch.add_data(Reference(ws, min_col=2 + len(DATA), min_row=4, max_row=last), titles_from_data=True)
    ch.set_categories(cats)
    s0, s1 = ch.series
    s0.graphicalProperties.line.solidFill = d["color"].lstrip("#").upper()
    s0.graphicalProperties.line.width = 28575
    s0.marker = Marker(symbol="circle", size=7)
    s0.marker.graphicalProperties = GraphicalProperties(solidFill=d["color"].lstrip("#").upper())
    s0.marker.graphicalProperties.line.solidFill = "FFFFFF"
    s0.smooth = False
    s1.graphicalProperties.line.solidFill = "404040"
    s1.graphicalProperties.line.dashStyle = "dash"
    s1.graphicalProperties.line.width = 12700
    s1.marker = Marker(symbol="none")
    s1.smooth = False
    ch.display_blanks = "gap"
    ch.roundedCorners = False
    ws.add_chart(ch, anchors[k])

wb.save(OUT)
print("ok", OUT)
