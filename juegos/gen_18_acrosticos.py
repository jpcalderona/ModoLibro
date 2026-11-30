"""Libro 18: Palabra oculta. Responde las definiciones; la columna sombreada revela al culpable."""
from common import *
from defs import DEFS

def main():
    R = rng(1818)
    words = [w for w in DEFS if 3 <= len(w) <= 10]
    css = """
@page { size: 160mm 230mm; margin:0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'Inter',sans-serif; color:#3b1f1f; }
.pg { width:160mm; height:230mm; padding:12mm; position:relative; break-after:page; overflow:hidden; background:#fff5ef; }
.n { font-size:8.5pt; letter-spacing:3px; font-weight:800; color:#b0413e; }
h1 { font-size:17pt; margin:1mm 0 2mm; }
p { font-family:'Charter',serif; font-size:10pt; line-height:1.4; margin:0 0 2mm; }
.row { display:flex; align-items:center; margin-bottom:.9mm; }
.num { width:6mm; font-size:8pt; color:#b0413e; font-weight:800; }
.cells { display:flex; } .cells i { width:5.6mm; height:5.6mm; border:1px solid #3b1f1f; margin-left:-1px; background:#fff; }
.cells i.k { background:#f7c6b9; border-width:1.6px; } .cells i.sp { border:none; background:none; }
.def { font-family:'Charter',serif; font-size:8.6pt; margin-left:4mm; flex:1; }
.q { margin-top:3mm; font-weight:800; border-top:2px solid #3b1f1f; padding-top:2mm; }
.ft { position:absolute; bottom:5mm; left:0; right:0; text-align:center; font-size:7.5pt; color:#a88; }
.cover { background:#b0413e; color:#fff5ef; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.cover h1 { font-size:40pt; margin:0; }
.sol { font-size:9pt; font-family:'Charter',serif; margin-bottom:1.6mm; }
"""
    body = ['<div class="pg cover"><div class="n" style="color:#ffd9cf">MODOLIBRO</div><h1>PALABRA<br>OCULTA</h1><p style="color:#fff5ef;font-size:12pt;margin-top:5mm">Responde las definiciones.<br>En la columna rosa, el culpable firma su crimen.</p><p style="color:#ffd9cf;margin-top:14mm">40 casos · 3 niveles</p></div>']
    body.append('''<div class="pg"><div class="n">INSTRUCCIONES</div><h1>Cómo se juega</h1>
<p>Cada caso tiene una lista de definiciones. Escribe cada respuesta en su fila, una letra por casilla (sin tildes).</p>
<p>Las filas están desplazadas para que una columna quede alineada y pintada de rosa. <b>Leída de arriba abajo, esa columna forma el nombre del culpable y el lugar del crimen</b> (un pequeño espacio separa las partes).</p>
<p><b>Nivel 1 (casos 1-12):</b> la columna rosa es la primera letra de cada palabra y revela el culpable y el lugar. <b>Nivel 2 (13-26):</b> la columna rosa cae en cualquier posición. <b>Nivel 3 (27-40):</b> además del culpable y el lugar, revela el arma.</p>
<p>El número de casillas te dice cuántas letras tiene cada respuesta. Si dudas entre dos palabras, la columna te ayudará a decidir.</p>
<div class="ft">Palabra oculta · ModoLibro</div></div>''')
    NAMES = ['ELENA','BRUNO','CAMILA','DARIO','GLORIA','HECTOR','IRENE','JULIAN','MONICA','NICOLAS','OLGA','PABLO','REBECA','SERGIO','TAMARA','ULISES','VALERIA','RAMIRO','SONIA','TERESA','EMILIO','FLORA','LIDIA','MARTA','INES','CLARA','ROSARIO','NOELIA','PAULA','VICENTE']
    ARMS = ['DAGA','HACHA','PALA','SOGA','VENENO','CUERDA','BASTON','TIJERAS','MARTILLO']
    sols = []
    LUGS = ['FARO','TORRE','BODEGA','SOTANO','ATICO','COCINA','JARDIN','MUELLE','CAPILLA','TEATRO','GARAJE','SALON']
    for k in range(40):
        lvl = 1 if k < 12 else 2 if k < 26 else 3
        while True:
            name = NAMES[(k * 11 + R.randrange(3)) % len(NAMES)]; lug = R.choice(LUGS); arma = R.choice(ARMS)
            parts = [name, lug] + ([arma] if lvl == 3 else [])
            msg = ''.join(parts)
            chosen = []; poss = []; ok = True
            for ch in msg:
                if lvl == 1: opts = [(w, 0) for w in words if w[0] == ch and w not in chosen]
                else: opts = [(w, j) for w in words if w not in chosen for j in range(len(w)) if w[j] == ch]
                if not opts: ok = False; break
                w, j = R.choice(opts); chosen.append(w); poss.append(j)
            if ok: break
        off = max(poss)
        rows = ''; idx = 0; bounds = set()
        acc = 0
        for p in parts[:-1]: acc += len(p); bounds.add(acc)
        for i, (w, j) in enumerate(zip(chosen, poss)):
            pad = off - j
            cells = '<i class="sp"></i>' * pad + ''.join(f'<i class="{"k" if c == j else ""}"></i>' for c in range(len(w)))
            sep = ' style="margin-top:2.5mm"' if i in bounds else ''
            rows += f'<div class="row"{sep}><span class="num">{i+1}</span><div class="cells" style="width:{(off + 11) * 5.6}mm">{cells}</div><span class="def">{esc(DEFS[w])}</span></div>'
        lugar = R.choice(ESCENARIOS); vic = R.choice(VICTIMAS)
        what = 'el nombre del culpable y el lugar del crimen' if lvl < 3 else 'el nombre del culpable, el lugar del crimen y el arma'
        body.append(f'''<div class="pg"><div class="n">CASO {k+1:02d} · NIVEL {lvl}</div><h1>{esc(lugar[0].upper()+lugar[1:])}</h1>
<p>Atacaron a {esc(vic)}. La columna rosa esconde {what}, en ese orden (un espacio separa cada parte).</p>{rows}
<div class="q">Culpable: ______________ · Lugar: ______________{" · Arma: ______________" if lvl == 3 else ""}</div><div class="ft">— {k+1} —</div></div>''')
        sols.append(f'<div class="sol"><b>Caso {k+1}:</b> {name.capitalize()} · {lug.lower()}{" · " + arma.lower() if lvl == 3 else ""} — {", ".join(chosen).lower()}.</div>')
    for i in range(0, 40, 20):
        body.append(f'<div class="pg"><div class="n">SOLUCIONES</div>{"".join(sols[i:i+25])}<div class="ft">Soluciones</div></div>')
    build('18-Palabra-oculta', 'Palabra oculta', css, ''.join(body))

if __name__ == '__main__':
    main()
