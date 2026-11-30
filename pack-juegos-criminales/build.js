// Genera los PDF del pack "Juegos criminales".
// Uso: node pack-juegos-criminales/build.js
// Requiere: pandoc y Playwright (Chromium).
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const dir = __dirname;
const out = path.join(dir, 'pdf');
fs.mkdirSync(out, { recursive: true });

const read = (f) => fs.readFileSync(path.join(dir, f), 'utf8');
const md2html = (md) =>
  execFileSync('pandoc', ['-f', 'markdown-smart', '-t', 'html'], { input: md }).toString();

const css = `
@page { size: A5; margin: 16mm 14mm 18mm 14mm; }
:root { --tinta:#1d1a17; --sangre:#8b1e1e; --papel:#fbf7ef; --gris:#6b6259; }
html { background: var(--papel); }
body { font-family: 'Caladea','Bitstream Charter',serif; font-size: 10.5pt; line-height: 1.5;
  color: var(--tinta); background: var(--papel); margin:0; }
h1 { font-family:'Inter',sans-serif; font-weight:800; font-size:18pt; color:var(--sangre);
  margin:0 0 4mm; letter-spacing:-0.3px; break-after: avoid; }
h2 { font-family:'Inter',sans-serif; font-weight:700; font-size:11.5pt; text-transform:uppercase;
  letter-spacing:1px; margin:6mm 0 2mm; border-bottom:1px solid #d8cdbb; padding-bottom:1mm; break-after: avoid; }
p { margin: 0 0 2.5mm; }
blockquote { margin: 1mm 0 3mm; padding: 2mm 4mm; background:#f1e9da; border-left:3px solid var(--sangre);
  font-style: italic; break-inside: avoid; }
blockquote p { margin:0; }
ul, ol { padding-left: 6mm; margin: 0 0 3mm; }
li { margin-bottom: 1.2mm; }
table { width:100%; border-collapse: collapse; margin: 2mm 0 4mm; font-size: 9.5pt; break-inside: avoid; }
th, td { border:1px solid #cbbfa9; padding: 1.6mm 2mm; text-align:left; vertical-align: top; }
th { background:#efe5d3; font-family:'Inter',sans-serif; font-size:8.5pt; }
td { height: 7mm; }
hr { border:0; border-top:1px dashed #cbbfa9; margin: 6mm 0; }
.ficha { font-family:'Inter',sans-serif; font-size:8.5pt; color:var(--gris); text-transform:uppercase;
  letter-spacing:1px; margin-top:-2mm; margin-bottom:5mm; }
.salto { break-after: page; }
.portada, .portada-sec, .cierre { height: 150mm; box-sizing: border-box; display:flex; flex-direction:column; justify-content:center;
  align-items:center; text-align:center; }
.portada { border: 2px solid var(--tinta); box-shadow: inset 0 0 0 3mm var(--papel), inset 0 0 0 3.3mm var(--tinta); padding: 10mm; }
.sello { font-family:'Inter',sans-serif; font-weight:800; color:var(--sangre); border:2px solid var(--sangre);
  padding:1mm 4mm; transform: rotate(-6deg); letter-spacing:3px; font-size:9pt; }
.titulo { font-family:'Inter Display','Inter',sans-serif; font-weight:900; font-size:34pt; line-height:1.05;
  color:var(--tinta); margin:10mm 0 3mm; letter-spacing:-1px; }
.subtitulo { font-size:14pt; font-style:italic; margin-bottom: 10mm; }
.niveles { font-family:'Inter',sans-serif; font-size:9pt; color:var(--gris); }
.autor { font-family:'Inter',sans-serif; font-weight:700; letter-spacing:4px; text-transform:uppercase;
  margin-top: 14mm; font-size:10pt; }
.titulo-cierre { font-family:'Inter',sans-serif; font-weight:800; font-size:16pt; color:var(--sangre); }
.legal { font-size:7.5pt; color:var(--gris); margin-top: 10mm; }
.cta { border:2px solid var(--sangre); padding:5mm; text-align:center; margin-top:6mm; break-inside: avoid; }
`;

const page = (title, body) => `<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>${title}</title><style>${css}</style></head><body>${body}</body></html>`;

async function toPdf(html, file) {
  const browser = await chromium.launch();
  const p = await browser.newPage();
  await p.setContent(html, { waitUntil: 'load' });
  await p.pdf({
    path: path.join(out, file), format: 'A5', printBackground: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: `<div style="width:100%;font-size:7pt;font-family:Inter,sans-serif;color:#6b6259;text-align:center;">
      Juegos criminales · ModoLibro · <span class="pageNumber"></span></div>`,
    margin: { top: '16mm', bottom: '18mm', left: '14mm', right: '14mm' },
  });
  await browser.close();
  console.log('PDF generado:', path.join(out, file));
}

(async () => {
  const files = ['00-introduccion.md', '01-casos-faciles.md', '02-casos-medios.md',
    '03-casos-dificiles.md', '04-soluciones.md', '05-extras.md'];
  const full = files.map((f) => md2html(read(f))).join('\n');
  await toPdf(page('Juegos criminales', full), 'Juegos-criminales-ModoLibro.pdf');

  // Muestra gratis: portada + caso 1 + su solución + llamada a la acción.
  const intro = read('00-introduccion.md');
  const portada = intro.split('<div class="salto"></div>')[0] + '<div class="salto"></div>\n';
  const caso1 = read('01-casos-faciles.md').split('<div class="salto"></div>')[0] + '<div class="salto"></div>\n';
  const sol = read('04-soluciones.md');
  const sol1 = sol.slice(sol.indexOf('## Caso 1'), sol.indexOf('---', sol.indexOf('## Caso 1')));
  const cta = `
<div class="cta">

**¿Te gustó? Esto es solo el caso 1 de 10.**

El pack completo *Juegos criminales* trae 10 casos (fáciles, medios y difíciles), las soluciones explicadas paso a paso, fichas de investigación para imprimir y una guía para organizar tu propia noche de misterio.

**Escríbenos por mensaje directo y te lo enviamos al instante.**

</div>`;
  const muestra = md2html(portada + '# Muestra gratis\n\nAquí tienes el primer caso del archivo de la inspectora Vera Lumen. Léelo con calma, encuentra al culpable y después mira la solución.\n\n<div class="salto"></div>\n' + caso1 + '# Solución\n\n' + sol1.replace('## Caso 1', '## Caso 1') + cta);
  await toPdf(page('Juegos criminales · Muestra gratis', muestra), 'Juegos-criminales-MUESTRA-GRATIS.pdf');
})();
