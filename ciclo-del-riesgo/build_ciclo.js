// Ciclo del Riesgo – Gestión SSO (PPTX editable)
const pptxgen = require("pptxgenjs");
const React = require("react");
const RDS = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const gi = require("react-icons/gi");
const fs = require("fs");
const path = require("path");

const OUT = process.argv[2];
const LOGO = "image/png;base64," + fs.readFileSync(path.join(__dirname, "../anexoc/docx/word/media/image1.png")).toString("base64");
const LOGO_AR = 164 / 1136;
const GRUA = "image/png;base64," + fs.readFileSync(path.join(__dirname, "grua_fade.png")).toString("base64");

const C = { navy: "14305C", red: "D7262E", yellow: "F6C443", yellowTint: "FFF7DC", yellowLine: "EBC24A",
  text: "14305C", muted: "4A5A6E", bg: "EEF3F9", white: "FFFFFF", arrow: "D7262E" };
const F = "Arial";

async function icon(Comp, color, px = 256) {
  const svg = RDS.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: px }));
  return "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.title = "Ciclo del Riesgo – Gestión de Seguridad y Salud Ocupacional";
  pres.author = "SSOMA Salfa Montajes";
  const s = pres.addSlide();
  s.background = { color: C.bg };
  const T = (text, o) => s.addText(text, Object.assign({ isTextBox: true, margin: 0, fontFace: F, color: C.text, valign: "middle" }, o));
  const shadow = () => ({ type: "outer", color: "8090A8", opacity: 0.35, blur: 4, offset: 2, angle: 90 });
  const box = (x, y, w, h, name, o = {}) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, Object.assign({ x, y, w, h, rectRadius: 0.1,
    fill: { color: C.white }, line: { color: C.red, width: 1.75 }, shadow: shadow(), objectName: name }, o));
  const line = (x1, y1, x2, y2, arrow, name) => s.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2),
    w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), line: { color: C.arrow, width: 2.5, endArrowType: arrow ? "triangle" : undefined }, objectName: name });
  const img = async (Comp, x, y, sz, color, name) => s.addImage({ data: await icon(Comp, color), x, y, w: sz, h: sz, objectName: name + " (ícono)", altText: name });

  // ---------- encabezado ----------
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 13.333, h: 0.82, fill: { color: C.white }, line: { type: "none" }, objectName: "Banda encabezado" });
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0.82, w: 13.333, h: 0.06, fill: { color: C.red }, line: { type: "none" }, objectName: "Línea roja encabezado" });
  s.addImage({ data: LOGO, x: 0.35, y: 0.41 - (2.5 * LOGO_AR) / 2, w: 2.5, h: 2.5 * LOGO_AR, objectName: "Logo Salfa Montajes", altText: "Salfa Montajes" });
  s.addShape(pres.shapes.RECTANGLE, { x: 3.7, y: 0, w: 5.4, h: 0.88, fill: { color: C.navy }, line: { type: "none" }, objectName: "Bloque título" });
  await img(fa.FaHardHat, 3.95, 0.16, 0.56, C.white, "Casco título");
  T("CICLO DEL RIESGO", { x: 4.7, y: 0.1, w: 4.3, h: 0.42, fontSize: 24, bold: true, color: C.white });
  T("Gestión de Seguridad y Salud Ocupacional", { x: 4.7, y: 0.5, w: 4.3, h: 0.28, fontSize: 12.5, color: "D6E0EE" });
  s.addImage({ data: GRUA, x: 9.35, y: 0.95, w: 3.9, h: 1.95, objectName: "Ilustración grúa", altText: "Grúa Salfa Montajes" });

  const CX = 6.667;
  // ---------- 1. Planificación ----------
  const b1 = { x: CX - 2.15, y: 1.08, w: 4.3, h: 0.56 };
  box(b1.x, b1.y, b1.w, b1.h, "Paso 1 – Planificación de la tarea con ID");
  await img(fa.FaClipboardList, b1.x + 0.18, b1.y + 0.1, 0.36, C.navy, "Planificación");
  T("PLANIFICACIÓN DE LA TAREA CON ID", { x: b1.x + 0.65, y: b1.y, w: b1.w - 0.75, h: b1.h, fontSize: 13, bold: true });
  line(CX, b1.y + b1.h, CX, 1.86, true, "Flecha 1-2");

  // ---------- 2. Mapa de procesos ----------
  const b2 = { x: CX - 2.75, y: 1.88, w: 5.5, h: 0.66 };
  box(b2.x, b2.y, b2.w, b2.h, "Paso 2 – Mapa de procesos");
  await img(fa.FaSitemap, b2.x + 0.2, b2.y + 0.13, 0.4, "E2A400", "Mapa de procesos");
  T("MAPA DE PROCESOS", { x: b2.x + 0.75, y: b2.y, w: 2.5, h: b2.h, fontSize: 15, bold: true });
  s.addShape(pres.shapes.LINE, { x: b2.x + 3.3, y: b2.y + 0.14, w: 0, h: b2.h - 0.28, line: { color: C.red, width: 1.5 }, objectName: "Separador mapa" });
  T("Análisis de las tareas de cada actividad del negocio", { x: b2.x + 3.45, y: b2.y, w: 1.95, h: b2.h, fontSize: 10.5, color: C.muted });

  // ---------- subprocesos ----------
  const sp = [
    [fa.FaCogs, "MANTENIMIENTO DE EQUIPOS DE LEVANTE", C.navy],
    [fa.FaSearchPlus, "DETECCIÓN Y ANÁLISIS DE FALLA DE EQUIPOS", C.red],
    [gi.GiWireCoil, "CAMBIO DE CABLE", C.navy],
    [gi.GiCargoCrane, "TRASLADO Y POSICIONAMIENTO DE MAN LIFT", C.navy],
    [fa.FaTasks, "TAREAS NO RUTINARIAS", C.red],
  ];
  const ys = 2.98, hs = 0.8, x0 = 1.95, gap = 0.14, ws = (13.08 - x0 - gap * 4) / 5;
  const cxs = sp.map((_, i) => x0 + i * (ws + gap) + ws / 2);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.22, y: ys + 0.2, w: 1.58, h: 0.4, rectRadius: 0.2, fill: { color: C.navy }, line: { type: "none" }, objectName: "Rótulo subprocesos" });
  T("SUBPROCESOS »", { x: 0.22, y: ys + 0.2, w: 1.58, h: 0.4, fontSize: 11, bold: true, color: C.white, align: "center" });
  line(CX, b2.y + b2.h, CX, 2.76, false, "Bajada mapa");
  line(cxs[0], 2.76, cxs[4], 2.76, false, "Distribución subprocesos");
  for (let i = 0; i < sp.length; i++) {
    const [ic, lab, col] = sp[i];
    const x = x0 + i * (ws + gap);
    line(cxs[i], 2.76, cxs[i], ys - 0.01, true, "Flecha a subproceso " + (i + 1));
    box(x, ys, ws, hs, "Subproceso " + (i + 1) + " – " + lab);
    await img(ic, x + 0.13, ys + 0.2, 0.4, col, "Subproceso " + (i + 1));
    T(lab, { x: x + 0.62, y: ys + 0.04, w: ws - 0.7, h: hs - 0.08, fontSize: 10, bold: true });
    line(cxs[i], ys + hs, cxs[i], 3.95, false, "Salida subproceso " + (i + 1));
  }
  line(cxs[0], 3.95, cxs[4], 3.95, false, "Reunión subprocesos");
  line(CX, 3.95, CX, 4.13, true, "Flecha a MIPER");

  // ---------- 3. MIPER ----------
  const ym = 4.15;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 2.35, y: ym + 0.26, w: 8.63, h: 1.3, rectRadius: 0.12, fill: { color: C.yellowTint },
    line: { color: C.yellowLine, width: 2 }, objectName: "MIPER (contenedor)" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: CX - 3.6, y: ym, w: 7.2, h: 0.52, rectRadius: 0.1, fill: { color: C.yellow },
    line: { color: "D9A72B", width: 1 }, shadow: shadow(), objectName: "MIPER (cabecera)" });
  await img(fa.FaClipboardCheck, CX - 3.4, ym + 0.08, 0.36, C.navy, "MIPER");
  T("MIPER (IPER)", { x: CX - 2.9, y: ym, w: 1.9, h: 0.52, fontSize: 17, bold: true });
  s.addShape(pres.shapes.LINE, { x: CX - 0.95, y: ym + 0.1, w: 0, h: 0.32, line: { color: C.red, width: 1.5 }, objectName: "Separador MIPER" });
  T("Identificación de Peligros, Evaluación y Control de Riesgos", { x: CX - 0.8, y: ym, w: 4.3, h: 0.52, fontSize: 10.5, bold: true, color: C.muted });
  const yi = ym + 0.68, hi = 0.68;
  const m1 = { x: 3.0, w: 3.15 }, m2 = { x: 7.2, w: 3.15 };
  box(m1.x, yi, m1.w, hi, "MIPER – Tareas de cada actividad", { line: { color: C.navy, width: 1.25 } });
  await img(fa.FaTasks, m1.x + 0.18, yi + 0.15, 0.38, C.navy, "Tareas de cada actividad");
  T("TAREAS DE CADA ACTIVIDAD", { x: m1.x + 0.7, y: yi, w: m1.w - 0.8, h: hi, fontSize: 12, bold: true });
  line(m1.x + m1.w + 0.05, yi + hi / 2, m2.x - 0.05, yi + hi / 2, true, "Flecha tareas-magnitud");
  box(m2.x, yi, m2.w, hi, "MIPER – Magnitud del riesgo y medidas de control", { line: { color: C.navy, width: 1.25 } });
  await img(fa.FaTachometerAlt, m2.x + 0.18, yi + 0.15, 0.38, "E2A400", "Magnitud del riesgo");
  T("MAGNITUD DEL RIESGO Y MEDIDAS DE CONTROL", { x: m2.x + 0.7, y: yi, w: m2.w - 0.8, h: hi, fontSize: 11.5, bold: true });
  line(CX, ym + 1.56, CX, 5.88, true, "Flecha MIPER-procedimientos");

  // ---------- 4. Procedimientos o instructivos ----------
  const b4 = { x: CX - 2.6, y: 5.9, w: 5.2, h: 0.56 };
  box(b4.x, b4.y, b4.w, b4.h, "Paso 4 – Procedimientos o instructivos");
  await img(fa.FaFileSignature, b4.x + 0.22, b4.y + 0.1, 0.36, C.navy, "Procedimientos o instructivos");
  T("PROCEDIMIENTOS O INSTRUCTIVOS", { x: b4.x + 0.75, y: b4.y, w: b4.w - 0.85, h: b4.h, fontSize: 15, bold: true });
  line(CX, b4.y + b4.h, CX, 6.62, true, "Flecha procedimientos-ART/RIT");

  // ---------- 5. ART y RIT en terreno ----------
  const b5 = { x: CX - 3.3, y: 6.64, w: 6.6, h: 0.7 };
  box(b5.x, b5.y, b5.w, b5.h, "Paso 5 – ART y RIT en terreno", { line: { color: C.red, width: 2.25 } });
  await img(fa.FaHardHat, b5.x + 0.22, b5.y + 0.13, 0.44, C.red, "ART en terreno");
  await img(fa.FaUsers, b5.x + b5.w - 0.66, b5.y + 0.13, 0.44, C.navy, "RIT en terreno");
  T([{ text: "ART Y RIT EN TERRENO", options: { fontSize: 18, bold: true, breakLine: true } },
     { text: "RIT (Reunión de Inicio de Turno) y ART antes de iniciar la tarea", options: { fontSize: 10.5, color: C.muted } }],
    { x: b5.x + 0.8, y: b5.y + 0.02, w: b5.w - 1.6, h: b5.h - 0.04, align: "center", lineSpacing: 19 });

  // acentos de esquina
  s.addShape(pres.shapes.RIGHT_TRIANGLE, { x: 0, y: 6.75, w: 0.8, h: 0.75, fill: { color: C.red }, line: { type: "none" }, objectName: "Acento inferior izquierdo" });
  s.addShape(pres.shapes.RIGHT_TRIANGLE, { x: 12.53, y: 6.75, w: 0.8, h: 0.75, fill: { color: C.red }, line: { type: "none" }, flipH: true, objectName: "Acento inferior derecho" });

  await pres.writeFile({ fileName: OUT });
  console.log("ok", OUT);
})();
