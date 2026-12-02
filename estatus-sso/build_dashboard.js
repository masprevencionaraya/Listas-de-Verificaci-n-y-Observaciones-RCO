// Dashboard histórico reportes preventivos e ICAM + Plataforma Zyght – PPTX editable
const pptxgen = require("pptxgenjs");
const React = require("react");
const RDS = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const fs = require("fs");
const path = require("path");

const OUT = process.argv[2];
const LOGO = "image/png;base64," + fs.readFileSync(path.join(__dirname, "../anexoc/docx/word/media/image1.png")).toString("base64");
const LOGO_AR = 164 / 1136;

const C = {
  navy: "16335E", navy2: "1F4E8C", red: "D93A3F", redDk: "B3262B", green: "2E9E48",
  tNavy: "EAF0F7", tGreen: "E6F4EA", tRed: "FCE8E8", tGray: "EEF1F4",
  text: "1B2733", muted: "5C6670", line: "D5DCE3", white: "FFFFFF", gray: "9AA5B1", tableHead: "D9E1EA",
};
const F = "Arial";

async function icon(Comp, color, px = 256) {
  const svg = RDS.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: px }));
  return "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
}

// ---------------- datos ----------------
const REPORTES = [
  ["Preventivo", "30-05-2026", "RF 6", "Cerrado"],
  ["Preventivo", "04-08-2026", "RF 27", "Cerrado"],
  ["Relevante", "26-08-2026", "RF 3", "Cerrado"],
  ["Relevante", "28-09-2026", "RF 27", "Cerrado"],
  ["Preventivo", "14-10-2026", "RF 4", "Cerrado"],
];
const ZYGHT = [
  [fa.FaChartBar, "Tasa de frecuencia", "0"],
  [fa.FaShieldAlt, "Tasa de gravedad", "0"],
  [fa.FaClipboardList, "N° acc. con días perdidos (CTP)", "0"],
  [fa.FaExclamationCircle, "N° acc. sin días perdidos (STP)", "1"],
  [fa.FaExclamationTriangle, "Tasa ev. signif. con lesión (TESLI)", "0"],
  [fa.FaBriefcaseMedical, "N° E.S. con lesión", "0"],
  [fa.FaUsers, "N° de trabajadores", "116"],
  [fa.FaUserShield, "Días sin accidentes", "285"],
  [fa.FaTrophy, "Récord días sin accidentes", "285"],
];
const cerrados = REPORTES.filter((r) => r[3] === "Cerrado").length;
const abiertos = REPORTES.length - cerrados;
const porTipo = ["Preventivo", "Relevante"].map((t) => REPORTES.filter((r) => r[0] === t).length);
const rfs = ["RF 3", "RF 4", "RF 6", "RF 27"];
const porRF = rfs.map((rf) => REPORTES.filter((r) => r[2] === rf).length);

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
  pres.title = "Dashboard histórico reportes preventivos, ICAM y Plataforma Zyght";
  pres.author = "SSOMA Salfa Montajes";
  const s = pres.addSlide();
  s.background = { color: "F6F8FA" };
  const T = (text, o) => s.addText(text, Object.assign({ isTextBox: true, margin: 0, fontFace: F, color: C.text, valign: "middle" }, o));
  const R = (x, y, w, h, o) => s.addShape(pres.shapes.RECTANGLE, Object.assign({ x, y, w, h, line: { type: "none" } }, o));
  const RR = (x, y, w, h, o) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, Object.assign({ x, y, w, h, rectRadius: 0.08, line: { type: "none" } }, o));
  const circ = async (Comp, x, y, d, fill, name, ic = C.white) => {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, objectName: name + " (círculo)" });
    const p = d * 0.24;
    s.addImage({ data: await icon(Comp, ic), x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p, objectName: name + " (ícono)", altText: name });
  };
  const panelHead = async (x, y, w, title, Comp, name) => {
    RR(x, y, w, 0.38, { fill: { color: C.navy }, rectRadius: 0.06, objectName: name + " (cabecera)" });
    R(x, y + 0.2, w, 0.18, { fill: { color: C.navy }, objectName: name + " (cabecera base)" });
    s.addImage({ data: await icon(Comp, C.white), x: x + 0.16, y: y + 0.08, w: 0.22, h: 0.22, objectName: name + " (ícono)", altText: title });
    T(title, { x: x + 0.5, y, w: w - 0.6, h: 0.38, fontSize: 13, bold: true, color: C.white });
  };
  const panelBody = (x, y, w, h, name) => RR(x, y, w, h, { fill: { color: C.white }, line: { color: C.line, width: 0.75 }, rectRadius: 0.06, objectName: name + " (fondo)" });

  // ---------------- encabezado ----------------
  R(0, 0, 13.333, 0.8, { fill: { color: C.navy }, objectName: "Encabezado" });
  s.addShape(pres.shapes.RIGHT_TRIANGLE, { x: 12.55, y: 0, w: 0.78, h: 0.8, fill: { color: C.red }, line: { type: "none" }, flipH: true, objectName: "Acento encabezado" });
  s.addImage({ data: await icon(fa.FaFileContract, C.white), x: 0.3, y: 0.14, w: 0.52, h: 0.52, objectName: "Ícono título", altText: "Reportes" });
  T("DASHBOARD HISTÓRICO REPORTES PREVENTIVOS E ICAM", { x: 1.0, y: 0.1, w: 7.6, h: 0.38, fontSize: 17, bold: true, color: C.white });
  T("Seguimiento de eventos reportados e indicadores de la Plataforma Zyght", { x: 1.0, y: 0.46, w: 7.6, h: 0.26, fontSize: 12, color: "C9D6E6" });
  s.addImage({ data: await icon(fa.FaCalendarAlt, C.white), x: 8.75, y: 0.2, w: 0.38, h: 0.38, objectName: "Ícono período", altText: "Período" });
  T([{ text: "Reportes: ", options: { color: "C9D6E6" } }, { text: "may – oct 2026", options: { bold: true, breakLine: true } },
     { text: "Zyght al: ", options: { color: "C9D6E6" } }, { text: "30-11-2026", options: { bold: true } }],
    { x: 9.2, y: 0.14, w: 1.95, h: 0.52, fontSize: 10, color: C.white, lineSpacing: 15 });
  RR(11.2, 0.17, 1.42, 0.46, { fill: { color: C.white }, rectRadius: 0.06, objectName: "Fondo logo" });
  s.addImage({ data: LOGO, x: 11.28, y: 0.4 - (1.26 * LOGO_AR) / 2, w: 1.26, h: 1.26 * LOGO_AR, objectName: "Logo Salfa Montajes", altText: "Salfa Montajes" });

  // ---------------- fila A: KPI reportes ----------------
  const ka = [
    [fa.FaFileAlt, "Total reportes", String(REPORTES.length), "", C.tNavy, C.navy],
    [fa.FaCheck, "Cerrados", String(cerrados), "", C.tGreen, C.green],
    [fa.FaExclamationTriangle, "Abiertos", String(abiertos), "", abiertos ? C.tRed : C.tGray, abiertos ? C.red : C.gray],
    [fa.FaChartBar, "RF con mayor frecuencia", "RF 27", "(2 casos)", C.tGray, C.navy],
  ];
  const kw = (12.733 - 0.45) / 4;
  for (let i = 0; i < ka.length; i++) {
    const [ic, lab, val, sub, tint, col] = ka[i];
    const x = 0.3 + i * (kw + 0.15), y = 0.92;
    RR(x, y, kw, 0.82, { fill: { color: tint }, objectName: "KPI " + lab });
    await circ(ic, x + 0.16, y + 0.13, 0.56, col, "KPI " + lab);
    T(lab, { x: x + 0.86, y: y + 0.1, w: kw - 0.95, h: 0.26, fontSize: 12, bold: true });
    T([{ text: val, options: { fontSize: 28, bold: true, color: C.navy } }, ...(sub ? [{ text: "  " + sub, options: { fontSize: 11, color: C.text } }] : [])],
      { x: x + 0.86, y: y + 0.36, w: kw - 0.95, h: 0.42 });
  }

  // ---------------- fila B: Plataforma Zyght ----------------
  const yb = 1.86, hb = 1.08;
  RR(0.3, yb, 1.55, hb, { fill: { color: C.navy }, objectName: "Zyght (rótulo)" });
  s.addImage({ data: await icon(fa.FaShieldAlt, C.white), x: 0.45, y: yb + 0.14, w: 0.3, h: 0.3, objectName: "Zyght (ícono)", altText: "Zyght" });
  T([{ text: "PLATAFORMA ZYGHT", options: { bold: true, fontSize: 11, breakLine: true } }, { text: "al 30-11-2026", options: { fontSize: 10, color: "F2C94C", bold: true } }],
    { x: 0.45, y: yb + 0.5, w: 1.35, h: 0.48, color: C.white, valign: "top", lineSpacing: 14 });
  const zx0 = 1.95, zw = (13.033 - zx0 - 8 * 0.08) / 9;
  for (let i = 0; i < ZYGHT.length; i++) {
    const [ic, lab, val] = ZYGHT[i];
    const x = zx0 + i * (zw + 0.08);
    const hl = val !== "0" && i < 6; // indicador de accidentabilidad distinto de cero
    RR(x, yb, zw, hb, { fill: { color: C.white }, line: { color: hl ? C.red : C.line, width: hl ? 1.5 : 0.75 }, objectName: "Zyght " + lab });
    s.addImage({ data: await icon(ic, C.navy), x: x + zw / 2 - 0.13, y: yb + 0.08, w: 0.26, h: 0.26, objectName: "Zyght " + lab + " (ícono)", altText: lab });
    T(lab, { x: x + 0.05, y: yb + 0.36, w: zw - 0.1, h: 0.36, fontSize: 8.5, bold: true, align: "center", color: C.muted, fit: "shrink" });
    T(val, { x: x + 0.05, y: yb + 0.72, w: zw - 0.1, h: 0.32, fontSize: 20, bold: true, align: "center", color: C.navy });
  }

  // ---------------- fila C: tabla + estado ----------------
  const yc = 3.06, hc = 1.96;
  const tw = 7.9;
  panelBody(0.3, yc, tw, hc, "Histórico de reportes");
  await panelHead(0.3, yc, tw, "Histórico de reportes", fa.FaFileAlt, "Histórico de reportes");
  const hcell = (t) => ({ text: t, options: { bold: true, fill: { color: C.tableHead }, color: C.text } });
  const stat = (e) => e === "Cerrado"
    ? { text: "CERRADO", options: { bold: true, color: C.white, fill: { color: C.green } } }
    : { text: "ABIERTO", options: { bold: true, color: C.white, fill: { color: C.red } } };
  const rows = [["Tipo", "Fecha", "RF asociado", "Estado"].map(hcell),
    ...REPORTES.map((r) => [{ text: r[0] }, { text: r[1] }, { text: r[2] }, stat(r[3])])];
  s.addTable(rows, { x: 0.38, y: yc + 0.44, w: tw - 0.16, colW: [2.0, 1.9, 1.75, 2.09], rowH: 0.24, fontFace: F, fontSize: 10.5,
    color: C.text, align: "center", valign: "middle", border: { type: "solid", pt: 0.75, color: C.line }, margin: 0.02 });

  const dx = 0.3 + tw + 0.15, dw = 13.033 - dx;
  panelBody(dx, yc, dw, hc, "Estado de reportes");
  await panelHead(dx, yc, dw, "Estado de reportes", fa.FaChartPie, "Estado de reportes");
  s.addChart(pres.charts.DOUGHNUT, [{ name: "Estado", labels: ["Cerrados", "Abiertos"], values: [cerrados, abiertos] }], {
    x: dx + 0.15, y: yc + 0.42, w: 1.95, h: 1.5, holeSize: 58, chartColors: [C.green, C.red], dataBorder: { pt: abiertos && cerrados ? 2 : 0, color: abiertos && cerrados ? "FFFFFF" : C.green },
    showLegend: false, showValue: false, showPercent: false, showLabel: false, firstSliceAng: 0, objectName: "Gráfico estado de reportes",
  });
  T([{ text: String(REPORTES.length), options: { fontSize: 20, bold: true, color: C.navy, breakLine: true } }, { text: "reportes", options: { fontSize: 9, color: C.muted } }],
    { x: dx + 0.15 + 0.975 - 0.45, y: yc + 0.42 + 0.75 - 0.3, w: 0.9, h: 0.6, align: "center", lineSpacing: 13 });
  await circ(fa.FaCheck, dx + 2.3, yc + 0.68, 0.36, C.green, "Leyenda cerrados");
  T([{ text: `Cerrados: ${cerrados}`, options: { bold: true, breakLine: true } }, { text: `${Math.round((cerrados / REPORTES.length) * 100)} % del total`, options: { color: C.muted, fontSize: 10 } }],
    { x: dx + 2.78, y: yc + 0.62, w: dw - 2.9, h: 0.48, fontSize: 12, lineSpacing: 15 });
  await circ(fa.FaExclamationTriangle, dx + 2.3, yc + 1.3, 0.36, abiertos ? C.red : C.gray, "Leyenda abiertos");
  T([{ text: `Abiertos: ${abiertos}`, options: { bold: true, breakLine: true } }, { text: `${Math.round((abiertos / REPORTES.length) * 100)} % del total`, options: { color: C.muted, fontSize: 10 } }],
    { x: dx + 2.78, y: yc + 1.24, w: dw - 2.9, h: 0.48, fontSize: 12, lineSpacing: 15 });

  // ---------------- fila D: gráficos + conclusiones ----------------
  const yd = 5.14, hd = 1.86, pw = (12.733 - 0.3) / 3;
  const axis = { catAxisLabelFontFace: F, valAxisLabelFontFace: F, catAxisLabelFontSize: 10, valAxisLabelFontSize: 9,
    catAxisLabelColor: C.text, valAxisLabelColor: C.muted, valGridLine: { color: "E3E7EB", size: 0.75 }, catGridLine: { style: "none" },
    valAxisMinVal: 0, valAxisMajorUnit: 1, showValue: true, dataLabelPosition: "outEnd", dataLabelFontFace: F, dataLabelFontSize: 11,
    dataLabelFontBold: true, dataLabelColor: C.text, showLegend: false, barGapWidthPct: 70, valAxisLineShow: false };

  const p1 = 0.3;
  panelBody(p1, yd, pw, hd, "Distribución por tipo");
  await panelHead(p1, yd, pw, "Distribución por tipo", fa.FaChartBar, "Distribución por tipo");
  s.addChart(pres.charts.BAR, [{ name: "Reportes", labels: ["Preventivo", "Relevante"], values: porTipo }], Object.assign({}, axis, {
    x: p1 + 0.1, y: yd + 0.42, w: pw - 0.2, h: hd - 0.48, barDir: "col", chartColors: [C.navy2], valAxisMaxVal: 4, objectName: "Gráfico distribución por tipo",
  }));

  const p2 = p1 + pw + 0.15;
  panelBody(p2, yd, pw, hd, "RF asociado");
  await panelHead(p2, yd, pw, "RF asociado", fa.FaChartBar, "RF asociado");
  const mx = Math.max(...porRF);
  s.addChart(pres.charts.BAR, [{ name: "Reportes", labels: rfs, values: porRF }], Object.assign({}, axis, {
    x: p2 + 0.1, y: yd + 0.42, w: pw - 0.2, h: hd - 0.48, barDir: "col", valAxisMaxVal: 3,
    chartColors: porRF.map((v) => (v === mx ? C.navy : C.gray)), objectName: "Gráfico RF asociado",
  }));

  const p3 = p2 + pw + 0.15;
  RR(p3, yd, pw, hd, { fill: { color: C.tNavy }, line: { color: C.line, width: 0.75 }, rectRadius: 0.06, objectName: "Conclusiones (fondo)" });
  await panelHead(p3, yd, pw, "Conclusiones", fa.FaLightbulb, "Conclusiones");
  const b = (t, last) => ({ text: t, options: { bullet: { indent: 12 }, breakLine: !last } });
  T([
    b("5 reportes en el período (mayo – octubre 2026)."),
    b("100 % cerrados (5 de 5); sin casos abiertos."),
    b("RF 27 es el riesgo más recurrente (2 casos)."),
    b("Zyght: 0 CTP, 1 STP y tasas de frecuencia y gravedad en 0."),
    b("285 días sin accidentes, igual al récord registrado.", true),
  ], { x: p3 + 0.18, y: yd + 0.48, w: pw - 0.3, h: hd - 0.56, fontSize: 10.5, valign: "top", paraSpaceAfter: 4 });

  // ---------------- pie ----------------
  R(0, 7.12, 13.333, 0.38, { fill: { color: C.navy }, objectName: "Pie" });
  s.addShape(pres.shapes.RIGHT_TRIANGLE, { x: 12.85, y: 7.12, w: 0.48, h: 0.38, fill: { color: C.red }, line: { type: "none" }, flipH: true, objectName: "Acento pie" });
  s.addImage({ data: await icon(fa.FaCog, C.white), x: 0.3, y: 7.2, w: 0.22, h: 0.22, objectName: "Ícono pie", altText: "" });
  T("Dashboard de seguimiento preventivo, ICAM y Plataforma Zyght · Salfa Montajes · Contrato CC-146", { x: 0.62, y: 7.12, w: 10, h: 0.38, fontSize: 10, color: C.white });

  await pres.writeFile({ fileName: OUT });
  console.log("ok", OUT);
})();
