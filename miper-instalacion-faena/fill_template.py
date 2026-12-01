"""Llena la plantilla MIPER SIGO-F-006 (.xlsm, versión anterior) con las tareas del mapa de
procesos SIGO-F-011 vigente, editando directamente el XML de la hoja MIPER para conservar
logo (EMF), macros, validaciones (incluidas las x14), formato condicional y hojas auxiliares.

Uso: python3 fill_template.py <plantilla.xlsm> <mapa_SIGO-F-011.xlsx> <salida.xlsm>
"""
import copy
import re
import sys
import warnings
import zipfile

import openpyxl
from lxml import etree

warnings.filterwarnings("ignore")
TPL, MAPA, OUT = sys.argv[1:4]
NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
q = lambda t: f"{{{NS}}}{t}"
FIRST, LAST = 10, 202          # zona de datos de la plantilla
COLS = "BCDEFGHIJKLMNOPQRST"

# ---------- 1. filas de la versión anterior, agrupadas por tarea ----------
wbt = openpyxl.load_workbook(TPL, keep_vba=True)
wt = wbt["MIPER"]
prev, cur = {}, None
for r in range(FIRST, LAST + 1):
    d = wt.cell(r, 4).value
    if d:
        cur = d.split(" ", 1)[0]
        prev[cur] = []
    if wt.cell(r, 7).value:
        prev[cur].append({c: wt[f"{c}{r}"].value for c in "GHIJKLNOPQRT"})
M_FORMULA = wt["M10"].value[1:].replace("10", "{r}")
S_FORMULA = wt["S10"].value[1:].replace("10", "{r}")
assert "{r}" in M_FORMULA and "H{r}" in M_FORMULA and "NIVELES" in S_FORMULA


def P(task, *idx):
    """Peligros de la tarea `task` de la versión anterior (todos, o los índices indicados)."""
    rows = prev[task]
    return [copy.deepcopy(rows[i]) for i in (idx or range(len(rows)))]


def find(task, code_prefix):
    for p in prev[task]:
        if p["I"].startswith(code_prefix):
            return copy.deepcopy(p)
    raise KeyError((task, code_prefix))


# tarea del mapa vigente -> peligros (reutilizando la versión anterior)
PEL = {
    "1.1": P("1.1"), "1.2": P("1.2"), "1.3": P("1.3"), "1.4": P("1.4"), "1.5": P("1.5"),
    "1.6": [find("1.1", "(T2)"), find("1.1", "(A1)")],                      # nueva: codificación de radios
    "1.7": P("1.7"),
    "2.1": P("2.1"),
    "2.2": [find("2.1", "(I2)"), find("10.2", "(Q2)"), find("2.7", "(G2)"), find("2.7", "(R1)")],  # nueva: baños químicos
    "2.3": P("2.3"), "2.4": P("2.5"), "2.5": P("2.6"), "2.6": P("2.7"),
    "3.1": P("14.1"), "3.2": P("3.2"), "3.3": P("3.7"),
    "4.1": P("7.1"), "4.2": P("7.4"),
    "5.1": P("9.1") + [find("8.1", "(F2)")],
    "5.2": [find("9.3", "(F1)"), find("9.2", "(A2)"), find("9.2", "(B3)")],
    "5.3": P("9.3"),
    "6.1": P("12.1"), "6.2": P("12.2"),
    "7.1": P("13.1"),
    "7.2": [find("13.1", "(R1)"), find("13.1", "(B1)"), find("13.2", "(F1)"), find("13.2", "(A2)")],  # nueva: sala de cambio
    "7.3": [find("15.4", "(A2)"), find("15.4", "(B3)"), find("15.4", "(F3)"), find("2.7", "(G2)")],   # nueva: terminaciones
    "8.1": P("15.1"), "8.2": P("15.2"), "8.3": P("15.3"), "8.4": P("15.4"),
}
NUEVAS = {"1.6", "2.2", "7.2", "7.3"}

# ---------- 2. mapa de procesos vigente ----------
mp = openpyxl.load_workbook(MAPA)["FORMATO"]
proceso = mp["C10"].value.strip()
tareas, act = [], None
for r in range(16, 46):
    if mp.cell(r, 3).value:
        act = f"{mp.cell(r, 2).value}. {mp.cell(r, 3).value.strip()}"
    if mp.cell(r, 5).value is None:
        continue
    n = str(mp.cell(r, 5).value).strip()
    tareas.append({"act": act, "n": n, "tarea": f"{n} {mp.cell(r, 6).value.strip()}",
                   "cargo": mp.cell(r, 9).value.strip(), "ntrab": int(mp.cell(r, 11).value)})
assert len(tareas) == 30 and all(t["n"] in PEL for t in tareas)

rows = []  # (fila, dict col->valor)
for t in tareas:
    for k, p in enumerate(PEL[t["n"]]):
        seg = p["H"] == "SEGURIDAD_EMERGENCIA"
        if seg:  # VEP consistente con P x C (la plantilla guarda el VEP como valor)
            p["L"] = int(p["J"]) * int(p["K"])
            p["R"] = int(p["P"]) * int(p["Q"])
        rows.append({"first": k == 0, "t": t, "p": p})
n_rows = len(rows)
assert n_rows <= LAST - FIRST + 1, n_rows

# ---------- 3. edición XML de la hoja MIPER ----------
zin = zipfile.ZipFile(TPL)
xml = zin.read("xl/worksheets/sheet1.xml")
root = etree.fromstring(xml)
sd = root.find(q("sheetData"))
rowmap = {int(r.get("r")): r for r in sd.findall(q("row"))}


def col_of(ref):
    return re.match(r"[A-Z]+", ref).group(0)


def set_cell(c, value, formula=None):
    for ch in list(c):
        c.remove(ch)
    for a in ("t",):
        if a in c.attrib:
            del c.attrib[a]
    if formula is not None:
        c.set("t", "str")
        f = etree.SubElement(c, q("f"))
        f.text = formula
    elif value is None or value == "":
        pass
    elif isinstance(value, (int, float)) or (isinstance(value, str) and re.fullmatch(r"\d+", value)):
        v = etree.SubElement(c, q("v"))
        v.text = str(int(value))
    else:
        c.set("t", "inlineStr")
        is_ = etree.SubElement(c, q("is"))
        tt = etree.SubElement(is_, q("t"))
        tt.text = str(value)
        tt.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")


for i, rr in enumerate(range(FIRST, LAST + 1)):
    row = rowmap[rr]
    cells = {col_of(c.get("r")): c for c in row.findall(q("c"))}
    for col in COLS:
        assert col in cells, (rr, col)
    if i >= n_rows:   # fila libre: se vacía y se oculta (queda disponible para agregar peligros)
        for col in COLS:
            set_cell(cells[col], None)
        row.set("hidden", "1")
        continue
    d = rows[i]
    t, p = d["t"], d["p"]
    vals = {c: None for c in COLS}
    if i == 0:
        vals["B"] = proceso
    if d["first"]:
        if i == 0 or rows[i - 1]["t"]["act"] != t["act"]:
            vals["C"] = t["act"]
        vals["D"], vals["E"], vals["F"] = t["tarea"], t["cargo"], t["ntrab"]
    for c in "GHIJKLNOPQRT":
        vals[c] = p[c]
    for col in COLS:
        if col == "M":
            set_cell(cells[col], None, M_FORMULA.format(r=rr))
        elif col == "S":
            set_cell(cells[col], None, S_FORMULA.format(r=rr))
        else:
            set_cell(cells[col], vals[col])
    if "hidden" in row.attrib:
        del row.attrib["hidden"]
    lines = sum(1 + len(x) // 85 for x in str(p["N"]).split("\n"))
    row.set("ht", str(max(45, min(200, 15 * lines + 10))))
    row.set("customHeight", "1")

# combinaciones: quitar las de la zona de datos (B..F) y crear las nuevas
mc = root.find(q("mergeCells"))
for m in list(mc):
    a, b = m.get("ref").split(":")
    r1 = int(re.search(r"\d+", a).group(0))
    if FIRST <= r1 <= LAST and col_of(a) in "BCDEF":
        mc.remove(m)
new = [f"B{FIRST}:B{FIRST + n_rows - 1}"]
spans_act, spans_task = [], []
for i, d in enumerate(rows):
    rr = FIRST + i
    if i == 0 or rows[i - 1]["t"]["act"] != d["t"]["act"]:
        spans_act.append([rr, rr])
    else:
        spans_act[-1][1] = rr
    if d["first"]:
        spans_task.append([rr, rr])
    else:
        spans_task[-1][1] = rr
for a, b in spans_act:
    if b > a:
        new.append(f"C{a}:C{b}")
for a, b in spans_task:
    if b > a:
        new += [f"{c}{a}:{c}{b}" for c in "DEF"]
for ref in new:
    etree.SubElement(mc, q("mergeCell")).set("ref", ref)
mc.set("count", str(len(mc)))

# dotación del proceso (R7:T7 = Femenino / Masculino / No binario) según mapa SIGO-F-011
r7 = {col_of(c.get("r")): c for c in rowmap[7].findall(q("c"))}
if "R" in r7:
    set_cell(r7["R"], 0)
if "T" in r7:
    set_cell(r7["T"], 0)

# vista: seleccionar B10
out_xml = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

# ---------- 4. reempaquetar sin tocar el resto del paquete ----------
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = out_xml if item.filename == "xl/worksheets/sheet1.xml" else zin.read(item.filename)
        zout.writestr(item, data)
print("filas", n_rows, "tareas", len(tareas), "nuevas", sorted(NUEVAS), "merges", len(new))
