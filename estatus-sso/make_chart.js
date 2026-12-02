// Estatus de SSO CC-146 – small multiples (PNG 3840x2160)
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const MESES = ["ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV"];
const MESES_L = ["abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre"];
// Valores leídos del gráfico original (aprox.). null = sin dato informado.
const DATA = JSON.parse(fs.readFileSync(path.join(__dirname, "data.json"), "utf8"));
const LOGO = "data:image/png;base64," + fs.readFileSync(path.join(__dirname, "../anexoc/docx/word/media/image1.png")).toString("base64");

const W = 800, H = 272, PADL = 74, PADR = 78, PADT = 36, PADB = 40;
const YMIN = 70, YMAX = 100;
const x = (i) => PADL + i * ((W - PADL - PADR) / (MESES.length - 1));
const y = (v) => PADT + (YMAX - v) * ((H - PADT - PADB) / (YMAX - YMIN));
const fmt = (v) => (Number.isInteger(v) ? v : v.toFixed(1).replace(".", ",")) + " %";

function panel(s) {
  const vals = s.values;
  const pts = vals.map((v, i) => (v == null ? null : { i, v }));
  const ok = pts.filter(Boolean);
  const last = ok[ok.length - 1];
  const min = ok.reduce((a, b) => (b.v < a.v ? b : a));
  const avg = ok.reduce((a, b) => a + b.v, 0) / ok.length;
  // segments broken at gaps
  const segs = [];
  let cur = [];
  pts.forEach((p) => { if (p) cur.push(p); else { if (cur.length) segs.push(cur); cur = []; } });
  if (cur.length) segs.push(cur);
  // a gap between two known points is drawn as a faint dotted bridge
  const bridges = [];
  for (let k = 1; k < segs.length; k++) bridges.push([segs[k - 1][segs[k - 1].length - 1], segs[k][0]]);

  const grid = [70, 80, 90, 100].map((g) => `
    <line x1="${PADL}" x2="${W - PADR}" y1="${y(g)}" y2="${y(g)}" stroke="${g === 100 ? "#191919" : "#E6E8EA"}" stroke-width="${g === 100 ? 1.5 : 1}" ${g === 100 ? 'stroke-dasharray="6 5"' : ""}/>
    <text x="${PADL - 12}" y="${y(g) + 6}" text-anchor="end" class="ax">${g} %</text>`).join("");
  const xlab = MESES.map((m, i) => `<text x="${x(i)}" y="${H - 10}" text-anchor="middle" class="ax">${m}</text>`).join("");
  const gaps = vals.map((v, i) => (v == null ? `<text x="${x(i)}" y="${y(YMIN) - 10}" text-anchor="middle" class="sd">s/d</text>` : "")).join("");
  const lines = segs.map((sg) => sg.length > 1
    ? `<polyline fill="none" stroke="${s.color}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" points="${sg.map((p) => `${x(p.i)},${y(p.v)}`).join(" ")}"/>` : "").join("");
  const br = bridges.map(([a, b]) => `<line x1="${x(a.i)}" y1="${y(a.v)}" x2="${x(b.i)}" y2="${y(b.v)}" stroke="${s.color}" stroke-width="2" stroke-dasharray="2 7" stroke-linecap="round" opacity="0.7"/>`).join("");
  const dots = ok.map((p) => `<circle cx="${x(p.i)}" cy="${y(p.v)}" r="6" fill="${s.color}" stroke="#FFFFFF" stroke-width="2.5"/>`).join("");
  const label = (p, above) => `<text x="${x(p.i)}" y="${y(p.v) + (above ? -14 : 28)}" text-anchor="middle" class="lab">${fmt(p.v)}</text>`;
  const lastLab = `<text x="${x(last.i) + 12}" y="${y(last.v) + 7}" text-anchor="start" class="lab">${fmt(last.v)}</text>`;
  const minLab = (min !== last && min.v !== last.v)
    ? `<text x="${x(min.i) + (min.i === 0 ? 10 : 0)}" y="${y(min.v) + 28}" text-anchor="${min.i === 0 ? "start" : "middle"}" class="lab">${fmt(min.v)}</text>` : "";
  const labels = lastLab + minLab;
  const meta = `<text x="${x(0)}" y="${y(100) - 12}" text-anchor="start" class="meta">Meta 100 %</text>`;

  const allMax = ok.every((p) => p.v >= 100);
  const note = allMax ? `100 % en todos los meses con dato` : `Promedio ${MESES_L[ok[0].i]}–${MESES_L[last.i]}: <b>${fmt(Math.round(avg * 10) / 10)}</b>`;
  return `
  <div class="panel">
    <div class="phead">
      <div>
        <div class="pname"><span class="sw" style="background:${s.color}"></span>${s.name}</div>
        <div class="pnote">${note}</div>
      </div>
      <div class="kpi"><div class="kv">${fmt(last.v)}</div><div class="kl">último dato · ${MESES_L[last.i]}</div></div>
    </div>
    <svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}">${grid}${meta}${xlab}${gaps}${br}${lines}${dots}${labels}</svg>
  </div>`;
}

const html = `<!doctype html><html><head><meta charset="utf-8"><style>
  *{box-sizing:border-box;margin:0;padding:0}
  body{width:1920px;height:1080px;background:#FFFFFF;font-family:Arial,"Liberation Sans",Helvetica,sans-serif;color:#191919;position:relative}
  .top{position:absolute;left:80px;right:80px;top:50px;display:flex;justify-content:space-between;align-items:flex-start}
  h1{font-size:52px;font-weight:800;letter-spacing:-.5px}
  .sub{font-size:25px;color:#666666;margin-top:10px}
  .logo{width:300px;margin-top:8px}
  .grid{position:absolute;left:80px;right:80px;top:190px;display:grid;grid-template-columns:1fr 1fr;gap:26px 40px}
  .panel{border:1.5px solid #E6E8EA;border-radius:18px;padding:22px 28px 10px}
  .phead{display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:6px}
  .pname{font-size:27px;font-weight:700;display:flex;align-items:center;gap:14px}
  .sw{width:20px;height:20px;border-radius:5px;display:inline-block}
  .pnote{font-size:21px;color:#666666;margin-top:8px;margin-left:34px}
  .pnote b{color:#191919}
  .kpi{text-align:right}
  .kv{font-size:52px;font-weight:800;line-height:1}
  .kl{font-size:18px;color:#666666;margin-top:6px}
  svg{display:block}
  .ax{font-size:17px;fill:#666666}
  .sd{font-size:17px;fill:#9C9C9C;font-style:italic}
  .lab{font-size:19px;font-weight:700;fill:#191919;paint-order:stroke;stroke:#FFFFFF;stroke-width:5px}
  .meta{font-size:16px;fill:#191919;font-weight:700}
  .foot{position:absolute;left:80px;right:80px;bottom:26px;font-size:18px;color:#666666}
</style></head><body>
  <div class="top">
    <div><h1>Estatus de SSO · Contrato CC-146</h1>
      <div class="sub">Cumplimiento mensual de indicadores, abril a noviembre · Meta: 100 %</div></div>
    <img class="logo" src="${LOGO}" alt="Salfa Montajes">
  </div>
  <div class="grid">${DATA.map(panel).join("")}</div>
  <div class="foot">s/d = sin dato informado en el mes. Línea punteada fina: tramo sin dato entre dos meses informados. Etiquetas: último valor y valor más bajo de cada indicador.</div>
</body></html>`;

(async () => {
  const out = process.argv[2];
  fs.writeFileSync(path.join(__dirname, "chart.html"), html);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
  await p.setContent(html);
  await p.screenshot({ path: out });
  await b.close();
  console.log("ok", out);
})();
