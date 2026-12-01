"""Genera la MIPER (SIGO-F-006 Rev.09) de Instalación de Faena PMCHS a partir del
mapa de procesos SIGO-F-011 y de la biblioteca de controles de las MIPER anteriores
(hoja DETALLE del Consolidado_MIPER_SIGO-F-006.xlsx).

Uso: python3 build_miper.py <mapa_SIGO-F-011.xlsx> <Consolidado_MIPER.xlsx> <salida.xlsx>
"""
import sys
from collections import Counter, defaultdict

import openpyxl
from openpyxl.comments import Comment
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

MAPA, CONSOL, OUT = sys.argv[1:4]
F = "Arial"

# ---------------- biblioteca de controles (matrices anteriores) ----------------
det = openpyxl.load_workbook(CONSOL)["DETALLE"]
ROWS = [r for r in det.iter_rows(min_row=2, values_only=True)]


def pick(especifico, peligro_contains=None, medidas_contains=None):
    cand = [r for r in ROWS if r[10] == especifico
            and (peligro_contains is None or peligro_contains.lower() in (r[6] or "").lower())
            and (medidas_contains is None or medidas_contains.lower() in (r[16] or "").lower())]
    if not cand:
        raise KeyError((especifico, peligro_contains, medidas_contains))
    med = Counter(r[16] for r in cand).most_common(1)[0][0]
    r = [x for x in cand if x[16] == med][0]
    return {"peligro": r[6].strip(), "categoria": r[8], "rf": r[9], "esp": r[10],
            "pi": r[11], "ci": r[12], "vepi": r[13], "medidas": med.strip(), "jer": r[17],
            "pr": r[18], "cr": r[19], "vepr": r[20]}


L = {
    "ATROP": pick("(I1) RF27 Atropellos o golpes con vehículos", "Atropello (RF27)"),
    "CMN": pick("(A1) Caídas al mismo nivel", "Caida mismo nivel"),
    "UV": pick("(P5) Exposición a Radiaciones No Ionizantes"),
    "POLVO": pick("(O1) RF20 Exposición a sílice / polvo respirable", medidas_contains="CCP1: SUPRESIÓN"),
    "RUIDO": pick("(P1) Exposición a ruido", medidas_contains="nivel de ruido"),
    "INC": pick("(J) RF06 Incendios", medidas_contains="CCP1: MAPEO"),
    "VEH": pick("(I2) RF10 Choque, colisión o volcamiento", "CAMION TOLVA", "CCP2: INTEGRIDAD"),
    "INCVL": pick("(I2) RF10 Choque, colisión o volcamiento", "INCENDIO EN VEHICULO"),
    "MMC": pick("(R1) Sobrecarga física debido a la manipulación manual de cargas", medidas_contains="Uso de ayudas mecánicas"),
    "POST": pick("(T2) Sobrecarga Postural debido a trabajo sentado"),
    "IZ": pick("(SC) RF03 Aplastamiento por carga suspendida"),
    "ALT": pick("(A3) RF02 Caídas de altura", "CAIDA DESDE ALTURA"),
    "CO": pick("(B2) RF13 Caída de objetos"),
    "ELD": pick("(F1) RF01 Contactos eléctricos directos baja tensión"),
    "ELI": pick("(F3) RF01 Contactos eléctricos indirectos baja tensión"),
    "CORTE": pick("(B3) Cortes por objetos/herramientas cortopunzantes", "CORTADO POR"),
    "CHOQ": pick("(B4) Choque contra objetos"),
    "QUIM": pick("(G2) RF07 Contacto con otras sustancias químicas"),
    "VMB": pick("(T10) Exposición a Vibraciones (brazo/mano)", "Mano Brazo"),
    "VCC": pick("(T9) Exposición a Vibraciones (cuerpo completo)", "VIBRACIÓN CUERPO"),
    "PS_CT": pick("(D1) Dimensión carga de trabajo (CT).", medidas_contains="EST 7"),
    "PS_QL": pick("(D6) Dimensión calidad del \nliderazgo (QL).", medidas_contains="EST 7"),
    "EMI": pick("(N) Otros riesgos", "EMERGENCIAS INDUSTRIALES"),
    "EMN": pick("(N) Otros riesgos", "DESASTRES NATURALES"),
    "EMA": pick("(N) Otros riesgos", "ANTROPICAS"),
    "CLIMA": pick("(N) Otros riesgos", "Condiciones climativas"),
    "ATRM": pick("(N) Otros riesgos", "Atrapamiento de manos"),
    "GOLP": pick("(N) Otros riesgos", "Golpeado por/contra/entre"),
}
# normalización menor de rótulos de peligro
L["CLIMA"]["peligro"] = "Condiciones climáticas adversas"
L["GOLP"]["peligro"] = "Golpeado por / contra / entre"
L["UV"]["peligro"] = "Exposición a radiación UV de origen solar"
L["CMN"]["peligro"] = "Caída al mismo nivel"
L["INCVL"]["esp"] = "(J) RF06 Incendios"  # en la matriz de origen venía con el código de RF10

# ---------------- tareas del mapa de procesos -> peligros ----------------
PEL = {
    "1.1": ["CMN", "ATROP", "UV", "PS_CT"],
    "1.2": ["POST", "PS_CT", "CMN"],
    "1.3": ["CMN", "ATROP", "UV", "CLIMA"],
    "1.4": ["CMN", "ATROP", "UV", "POLVO"],
    "1.5": ["ATROP", "ATRM", "CMN", "UV"],
    "1.6": ["POST", "PS_CT"],
    "1.7": ["MMC", "CO", "CMN"],
    "2.1": ["VEH", "INCVL", "VCC", "CLIMA"],
    "2.2": ["VEH", "QUIM", "MMC", "ATROP"],
    "2.3": ["IZ", "VEH", "ATROP", "CO", "ATRM"],
    "2.4": ["VEH", "ATROP"],
    "2.5": ["MMC", "ATRM", "CORTE", "ATROP", "CMN"],
    "2.6": ["MMC", "CO", "CMN"],
    "3.1": ["CMN", "POLVO", "CORTE", "MMC", "UV"],
    "3.2": ["ATROP", "GOLP", "CMN", "UV"],
    "3.3": ["ATROP", "GOLP", "MMC", "UV"],
    "4.1": ["INC", "CORTE", "RUIDO", "VMB", "ELI"],
    "4.2": ["INC", "UV"],
    "5.1": ["ELD", "MMC", "GOLP", "ATRM"],
    "5.2": ["ELD", "ELI", "CMN"],
    "5.3": ["ELD", "ELI"],
    "6.1": ["ATROP", "GOLP", "CMN", "UV"],
    "6.2": ["MMC", "ATROP", "GOLP"],
    "7.1": ["MMC", "ATRM", "CHOQ", "CMN"],
    "7.2": ["MMC", "ELI", "GOLP", "ATRM"],
    "7.3": ["ALT", "QUIM", "GOLP", "VMB", "CMN"],
    "8.1": ["CMN", "ATROP", "UV"],
    "8.2": ["GOLP", "MMC", "CORTE", "CMN"],
    "8.3": ["CMN", "ATROP"],
    "8.4": ["ELI", "GOLP", "MMC", "CMN"],
}
TODAS = ["EMI", "EMN", "EMA", "PS_QL"]

mapa = openpyxl.load_workbook(MAPA, data_only=False)["FORMATO"]
proceso = mapa["C10"].value.strip()
tareas, act = [], None
for r in range(16, 46):
    if mapa.cell(r, 3).value:
        act = mapa.cell(r, 3).value.strip()
    nt = mapa.cell(r, 5).value
    if nt is None:
        continue
    tareas.append({"act_n": None, "act": act, "n": str(nt).strip(), "tarea": mapa.cell(r, 6).value.strip(),
                   "rnr": mapa.cell(r, 8).value, "cargo": mapa.cell(r, 9).value.strip(),
                   "lugar": mapa.cell(r, 10).value, "ntrab": int(mapa.cell(r, 11).value)})
assert len(tareas) == 30, len(tareas)
missing = [t["n"] for t in tareas if t["n"] not in PEL]
assert not missing, missing
cab = {"centro": mapa["B5"].value, "gerencia": mapa["E5"].value, "superint": mapa["G5"].value,
       "area": mapa["I5"].value, "eecc": mapa["L5"].value}
RESP = "ADMINISTRADOR DE CONTRATO\nJEFE GENERAL DE TERRENO\nSSOMA TERRENO\nSUPERVISOR"

# ---------------- estilos ----------------
thin = Side(style="thin", color="808080")
B = Border(left=thin, right=thin, top=thin, bottom=thin)
HDR = PatternFill("solid", fgColor="1F3864")
SUB = PatternFill("solid", fgColor="D9E2F3")
GRP = PatternFill("solid", fgColor="F2F2F2")
INPUT = PatternFill("solid", fgColor="FFFF00")
WRAP = Alignment(wrap_text=True, vertical="center")
CEN = Alignment(wrap_text=True, vertical="center", horizontal="center")
LEFT_TOP = Alignment(wrap_text=True, vertical="top")
NIV_FILL = {"INTOLERABLE": "FF7C80", "IMPORTANTE": "FFC000", "MODERADO": "FFFF99", "TOLERABLE": "A9D08E"}


def put(ws, ref, v, bold=False, fill=None, align=WRAP, size=9, color="000000", border=True, italic=False):
    c = ws[ref]
    c.value = v
    c.font = Font(name=F, size=size, bold=bold, color=color, italic=italic)
    c.alignment = align
    if fill:
        c.fill = fill
    if border:
        c.border = B
    return c


def box(ws, rng, v, **kw):
    if ":" not in rng:
        return put(ws, rng, v, **kw)
    ws.merge_cells(rng)
    first = rng.split(":")[0]
    for row in ws[rng]:
        for c in row:
            c.border = B
            if kw.get("fill"):
                c.fill = kw["fill"]
    return put(ws, first, v, **kw)


wb = openpyxl.Workbook()
ws = wb.active
ws.title = "MIPER"

# ---------------- CRITERIOS ----------------
cr = wb.create_sheet("CRITERIOS")
cr.column_dimensions["A"].width = 52
cr.column_dimensions["B"].width = 18
cr.column_dimensions["C"].width = 60
put(cr, "A1", "Criterios de evaluación – MIPER SIGO-F-006 Rev.09", bold=True, size=12, border=False)
put(cr, "A2", "Mismos criterios usados en las matrices MIPER anteriores del contrato (ver hoja HOMOLOGACION del Consolidado MIPER).",
    italic=True, color="595959", border=False)
put(cr, "A4", "Seguridad / Emergencia: VEP = P × C (P y C en escala 1 – 2 – 4)", bold=True, border=False)
for i, h in enumerate(["VEP mínimo", "Nivel", "Criterio"]):
    put(cr, f"{'ABC'[i]}5", h, bold=True, fill=SUB, align=CEN)
vep_tab = [(16, "INTOLERABLE", "VEP 16"), (8, "IMPORTANTE", "VEP 8"), (4, "MODERADO", "VEP 4"), (1, "TOLERABLE", "VEP 1 – 2")]
for i, (v, n, t) in enumerate(vep_tab):
    put(cr, f"A{6+i}", v, align=CEN)
    put(cr, f"B{6+i}", n, align=CEN, fill=PatternFill("solid", fgColor=NIV_FILL[n]))
    put(cr, f"C{6+i}", t)
put(cr, "A11", "Higiene, Músculo-esquelético y Psicosocial: el nivel se obtiene del criterio de magnitud", bold=True, border=False)
for i, h in enumerate(["Criterio de magnitud (columna M / S)", "Nivel", "Escala"]):
    put(cr, f"{'ABC'[i]}12", h, bold=True, fill=SUB, align=CEN)
crit = [
    ("VRE>LP (Otros Agentes Físicos y Agentes biológicos)", "CRE", "Higiene – con riesgo de exposición"),
    ("VRE≤LP (Otros Agentes Físicos y Agentes biológicos)", "SRE", "Higiene – sin riesgo de exposición"),
    ("VRE>LP (Agente Químico)", "NIVEL 4", "Higiene – agente químico"),
    ("0,5 LP ≤ VRE ≤ LP (Agente Químico)", "NIVEL 3", "Higiene – agente químico"),
    ("0,25 LP ≤VRE<0,5 LP (Agente Químico)", "NIVEL 2", "Higiene – agente químico"),
    ("VRE< 0,25 LP (Agente Químico)", "NIVEL 1", "Higiene – agente químico"),
    ("DRD > 1 (Ruido)", "NIVEL 4", "Higiene – ruido"),
    ("0,5 < DRD ≤ 1 (Ruido)", "NIVEL 3", "Higiene – ruido"),
    ("0,33 ≤ DRD ≤ 0,5 (Ruido)", "NIVEL 2", "Higiene – ruido"),
    ("DRD < 0,33 (Ruido)", "NIVEL 1", "Higiene – ruido"),
    ("CONDICIÓN CRÍTICA", "ALTO", "Músculo-esquelético"),
    ("CONDICIÓN MEDIA", "MEDIO", "Músculo-esquelético"),
    ("CONDICIÓN ACEPTABLE", "BAJO", "Músculo-esquelético"),
    ("+2 o más puntos", "ALTO", "Psicosocial"),
    ("+1 (Alerta)", "Medio-Alerta", "Psicosocial"),
    ("De -1 a 0 punto", "BAJO", "Psicosocial"),
]
c0 = 13
for i, (a, b, c) in enumerate(crit):
    put(cr, f"A{c0+i}", a)
    put(cr, f"B{c0+i}", b, align=CEN)
    put(cr, f"C{c0+i}", c)
CRIT_RNG = f"CRITERIOS!$A${c0}:$B${c0+len(crit)-1}"
lg = c0 + len(crit) + 1
put(cr, f"A{lg}", "Cómo usar la hoja MIPER", bold=True, border=False)
notes = [
    "Celdas editables: P y C (columnas K-L inicial, Q-R residual) en filas de Seguridad / Emergencia; criterio de magnitud (M / S) en filas de Higiene, Músculo-esquelético y Psicosocial; Peligro, Medidas, Jerarquía y Responsable.",
    "Columnas calculadas (no editar): VEP (M / S) en filas de Seguridad y Nivel (N / T) en todas las filas.",
    "Celdas con fondo amarillo: datos que faltan en el mapa de procesos y deben completarse (dotación total).",
    "Los controles CCP/CCM y los valores P/C provienen de las MIPER SIGO-F-006 Rev.09 anteriores del contrato; validarlos con la línea de mando antes de aprobar.",
]
for i, n in enumerate(notes):
    put(cr, f"A{lg+1+i}", "• " + n, border=False)
    cr.merge_cells(f"A{lg+1+i}:C{lg+1+i}")
    cr.row_dimensions[lg + 1 + i].height = 28

# ---------------- MIPER: encabezado ----------------
widths = {"A": 5, "B": 16, "C": 20, "D": 26, "E": 18, "F": 7, "G": 22, "H": 14, "I": 18, "J": 26,
          "K": 5, "L": 5, "M": 13, "N": 13, "O": 60, "P": 16, "Q": 5, "R": 5, "S": 13, "T": 13, "U": 20}
for k, v in widths.items():
    ws.column_dimensions[k].width = v

box(ws, "B2:D3", "SALFA MONTAJES", bold=True, size=12, align=CEN)
box(ws, "E2:Q3", "MATRIZ DE IDENTIFICACIÓN DE PELIGROS Y EVALUACIÓN DE RIESGOS (MIPER)\n" + proceso.upper(),
    bold=True, size=12, align=CEN, fill=HDR, color="FFFFFF")
box(ws, "R2:U3", "Código: SIGO-F-006\nRevisión: 09\nPágina 1 de 1", size=9, align=CEN)
ws.row_dimensions[2].height = 22
ws.row_dimensions[3].height = 22

put(ws, "B5", "DIVISIÓN / CENTRO DE TRABAJO", bold=True, fill=SUB)
ws.merge_cells("B5:F5")
put(ws, "G5", "GERENCIA", bold=True, fill=SUB)
ws.merge_cells("G5:M5")
put(ws, "N5", "SUPERINTENDENCIA / DIRECCIÓN", bold=True, fill=SUB)
ws.merge_cells("N5:R5")
box(ws, "S5:U5", "DOTACIÓN", bold=True, fill=SUB, align=CEN)
box(ws, "B6:F6", cab["centro"])
box(ws, "G6:M6", cab["gerencia"])
box(ws, "N6:R6", cab["superint"])
for col, t in zip("STU", ("M", "F", "NB")):
    put(ws, f"{col}6", t, bold=True, align=CEN, fill=SUB)
put(ws, "S7", None, align=CEN, fill=INPUT)
ws["S7"].comment = Comment("Completar con la dotación total del frente. El mapa de procesos SIGO-F-011 indica el N° de personas por tarea, no la dotación total.", "SSOMA")
put(ws, "T7", 0, align=CEN)
put(ws, "U7", 0, align=CEN)
ws["T7"].comment = Comment("Según mapa SIGO-F-011: 0 mujeres y 0 no binarios en todas las tareas.", "SSOMA")
box(ws, "B7:R7", f"ÁREA: {cab['area']}   |   EE.CC / N° CONTRATO: {cab['eecc']}   |   PROCESO: {proceso}   |   Fuente: Mapa de procesos SIGO-F-011 Rev.03",
    size=9)

# encabezados de columnas (filas 8-9)
heads = {"A": "N°", "B": "PROCESO", "C": "ACTIVIDAD", "D": "TAREA", "E": "PUESTO DE TRABAJO", "F": "N° TRAB.",
         "G": "PELIGRO", "H": "CATEGORÍA", "I": "RIESGO DE FATALIDAD", "J": "RIESGO ESPECÍFICO",
         "O": "MEDIDAS DE CONTROL (CCP / CCM)", "P": "JERARQUÍA DE CONTROL", "U": "RESPONSABLE"}
for col, h in heads.items():
    box(ws, f"{col}8:{col}9", h, bold=True, fill=HDR, color="FFFFFF", align=CEN, size=8)
box(ws, "K8:N8", "EVALUACIÓN RIESGO INICIAL", bold=True, fill=HDR, color="FFFFFF", align=CEN, size=8)
box(ws, "Q8:T8", "EVALUACIÓN RIESGO RESIDUAL", bold=True, fill=HDR, color="FFFFFF", align=CEN, size=8)
for cols in ("KLMN", "QRST"):
    for col, h in zip(cols, ("P", "C", "VEP / MAGNITUD", "NIVEL")):
        put(ws, f"{col}9", h, bold=True, fill=SUB, align=CEN, size=8)
ws.row_dimensions[9].height = 24

# ---------------- MIPER: filas ----------------
filas = []
for t in tareas:
    for k in PEL[t["n"]]:
        filas.append((t, L[k]))
todas = {"act": "TODAS LAS ACTIVIDADES", "n": "", "tarea": "Todas las tareas del proceso", "cargo": "Todos los cargos",
         "ntrab": None}
for k in TODAS:
    filas.append((todas, L[k]))

r0 = 10
r = r0
groups_act, groups_task = [], []
prev_act = prev_task = None
for i, (t, h) in enumerate(filas):
    seg = h["categoria"] == "Seguridad / Emergencia"
    tarea_txt = f"{t['n']} {t['tarea']}".strip()
    vals = {"A": i + 1, "B": proceso, "C": t["act"], "D": tarea_txt, "E": t["cargo"], "F": t["ntrab"],
            "G": h["peligro"], "H": h["categoria"], "I": h["rf"], "J": h["esp"],
            "O": h["medidas"], "P": h["jer"], "U": RESP}
    for col, v in vals.items():
        put(ws, f"{col}{r}", v, align=LEFT_TOP if col == "O" else (CEN if col in "AF" else WRAP), size=8)
    for (pc, cc, mc, nc, P, Cv, V) in (("K", "L", "M", "N", h["pi"], h["ci"], h["vepi"]),
                                       ("Q", "R", "S", "T", h["pr"], h["cr"], h["vepr"])):
        if seg:
            put(ws, f"{pc}{r}", P, align=CEN, size=8)
            put(ws, f"{cc}{r}", Cv, align=CEN, size=8)
            put(ws, f"{mc}{r}", f'=IF(AND(ISNUMBER({pc}{r}),ISNUMBER({cc}{r})),{pc}{r}*{cc}{r},"")', align=CEN, size=8)
        else:
            put(ws, f"{pc}{r}", "NA", align=CEN, size=8)
            put(ws, f"{cc}{r}", "NA", align=CEN, size=8)
            put(ws, f"{mc}{r}", V, align=CEN, size=7)
        put(ws, f"{nc}{r}",
            f'=IF(ISNUMBER({mc}{r}),IF({mc}{r}>=16,"INTOLERABLE",IF({mc}{r}>=8,"IMPORTANTE",IF({mc}{r}>=4,"MODERADO","TOLERABLE"))),'
            f'IFERROR(VLOOKUP({mc}{r},{CRIT_RNG},2,FALSE),"Sin evaluar"))', align=CEN, size=8, bold=True)
    ws.row_dimensions[r].height = max(60, 11 * (h["medidas"].count("\n") + 1 + len(h["medidas"]) // 90))
    # agrupaciones para combinar celdas
    if t["act"] != prev_act:
        groups_act.append([r, r])
        prev_act = t["act"]
    else:
        groups_act[-1][1] = r
    if tarea_txt != prev_task:
        groups_task.append([r, r])
        prev_task = tarea_txt
    else:
        groups_task[-1][1] = r
    r += 1
last = r - 1

ws.merge_cells(f"B{r0}:B{last - len(TODAS)}")
ws[f"B{r0}"].alignment = CEN
for a, b in groups_act:
    if b > a:
        ws.merge_cells(f"C{a}:C{b}")
for a, b in groups_task:
    if b > a:
        for col in "DEF":
            ws.merge_cells(f"{col}{a}:{col}{b}")
        ws.merge_cells(f"U{a}:U{b}")

# validaciones y formato condicional
dv_pc = DataValidation(type="list", formula1='"1,2,4,NA"', allow_blank=True)
dv_jer = DataValidation(type="list", formula1='"ELIMINACIÓN,SUSTITUCIÓN,CONTROLES DE INGENIERÍA,CONTROLES ADMINISTRATIVOS,EQUIPOS DE PROTECCIÓN PERSONAL"', allow_blank=True)
ws.add_data_validation(dv_pc)
ws.add_data_validation(dv_jer)
for col in "KLQR":
    dv_pc.add(f"{col}{r0}:{col}{last}")
dv_jer.add(f"P{r0}:P{last}")
lvl_fill = {"INTOLERABLE": "FF7C80", "CRE": "FF7C80", "NIVEL 4": "FF7C80",
            "IMPORTANTE": "FFC000", "NIVEL 3": "FFC000", "ALTO": "FFC000",
            "MODERADO": "FFFF99", "NIVEL 2": "FFFF99", "MEDIO": "FFFF99", "Medio-Alerta": "FFFF99",
            "TOLERABLE": "A9D08E", "NIVEL 1": "A9D08E", "BAJO": "A9D08E", "SRE": "A9D08E"}
for col in "NT":
    for lvl, colr in lvl_fill.items():
        ws.conditional_formatting.add(f"{col}{r0}:{col}{last}",
                                      CellIsRule(operator="equal", formula=[f'"{lvl}"'], fill=PatternFill("solid", fgColor=colr)))
ws.freeze_panes = "G10"
ws.auto_filter.ref = f"A9:U{last}"
ws.sheet_view.zoomScale = 85
ws.page_setup.orientation = "landscape"
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.print_title_rows = "8:9"

# firmas
fr = last + 2
box(ws, f"B{fr}:U{fr}", "TRAZABILIDAD", bold=True, fill=SUB, align=CEN)
for i, h in enumerate(["ITEM", "NOMBRE", "CARGO", "SAP / RUT", "FECHA", "FIRMA"]):
    rng = [f"B{fr+1}:C{fr+1}", f"D{fr+1}:E{fr+1}", f"G{fr+1}:J{fr+1}", f"K{fr+1}:N{fr+1}", f"O{fr+1}", f"P{fr+1}:U{fr+1}"][i]
    box(ws, rng, h, bold=True, fill=GRP, align=CEN)
for j, item in enumerate(["REALIZADO POR", "REVISADO POR", "APROBADO POR"]):
    rr = fr + 2 + j
    src = 67 + j
    vals = [item, mapa[f"D{src}"].value, mapa[f"E{src}"].value, mapa[f"G{src}"].value, None, None]
    for i, v in enumerate(vals):
        rng = [f"B{rr}:C{rr}", f"D{rr}:E{rr}", f"G{rr}:J{rr}", f"K{rr}:N{rr}", f"O{rr}", f"P{rr}:U{rr}"][i]
        box(ws, rng, v, bold=(i == 0), align=CEN)
    ws.row_dimensions[rr].height = 28

# ---------------- RESUMEN ----------------
rs = wb.create_sheet("RESUMEN", 1)
rs.column_dimensions["A"].width = 34
for c in "BCDE":
    rs.column_dimensions[c].width = 16
put(rs, "A1", f"Resumen de niveles de riesgo – MIPER {proceso}", bold=True, size=12, border=False)
put(rs, "A2", "Calculado con fórmulas desde la hoja MIPER.", italic=True, color="595959", border=False)
NIV4 = [("Intolerable / crítico", ["INTOLERABLE", "CRE", "NIVEL 4"]),
        ("Importante / alto", ["IMPORTANTE", "NIVEL 3", "ALTO"]),
        ("Moderado / medio", ["MODERADO", "NIVEL 2", "MEDIO", "Medio-Alerta"]),
        ("Tolerable / bajo", ["TOLERABLE", "NIVEL 1", "BAJO", "SRE"])]
for i, h in enumerate(["Nivel homologado", "Riesgo inicial", "Riesgo residual"]):
    put(rs, f"{'ABC'[i]}4", h, bold=True, fill=HDR, color="FFFFFF", align=CEN)
fills4 = ["FF7C80", "FFC000", "FFFF99", "A9D08E"]
for i, (n, lst) in enumerate(NIV4):
    rr = 5 + i
    put(rs, f"A{rr}", n, fill=PatternFill("solid", fgColor=fills4[i]))
    for col, src in (("B", "N"), ("C", "T")):
        f = "+".join(f'COUNTIF(MIPER!${src}${r0}:${src}${last},"{x}")' for x in lst)
        put(rs, f"{col}{rr}", "=" + f, align=CEN)
put(rs, "A9", "Total evaluado", bold=True)
put(rs, "B9", "=SUM(B5:B8)", bold=True, align=CEN)
put(rs, "C9", "=SUM(C5:C8)", bold=True, align=CEN)

put(rs, "A11", "Riesgos de fatalidad presentes (filas de Seguridad / Emergencia)", bold=True, border=False)
for i, h in enumerate(["Riesgo de fatalidad", "N° filas", "Inicial Intolerable", "Residual Intolerable", "Residual Importante"]):
    put(rs, f"{'ABCDE'[i]}12", h, bold=True, fill=HDR, color="FFFFFF", align=CEN)
rfs = sorted({h["rf"] for _, h in filas if h["rf"] and h["rf"].startswith("RF")})
for i, rf in enumerate(rfs):
    rr = 13 + i
    put(rs, f"A{rr}", rf)
    put(rs, f"B{rr}", f'=COUNTIF(MIPER!$I${r0}:$I${last},A{rr})', align=CEN)
    put(rs, f"C{rr}", f'=COUNTIFS(MIPER!$I${r0}:$I${last},A{rr},MIPER!$N${r0}:$N${last},"INTOLERABLE")', align=CEN)
    put(rs, f"D{rr}", f'=COUNTIFS(MIPER!$I${r0}:$I${last},A{rr},MIPER!$T${r0}:$T${last},"INTOLERABLE")', align=CEN)
    put(rs, f"E{rr}", f'=COUNTIFS(MIPER!$I${r0}:$I${last},A{rr},MIPER!$T${r0}:$T${last},"IMPORTANTE")', align=CEN)

wb.save(OUT)
print("rows", len(filas), "last", last, "tasks", len(tareas), "rfs", rfs)
