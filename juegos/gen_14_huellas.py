"""Libro 14: Huellas coincidentes. Encuentra la ficha que coincide con la huella de la escena."""
from common import *

def rot(P): n = len(P); return [[P[n-1-c][r] for c in range(n)] for r in range(n)]
def mir(P): return [row[::-1] for row in P]
def variants(P, rotate, mirror):
    out = [P]
    if rotate:
        Q = P
        for _ in range(3): Q = rot(Q); out.append(Q)
    if mirror:
        out += [mir(x) for x in list(out)]
    return out
def key(P): return tuple(tuple(r) for r in P)

def blob(R, n):
    while True:
        P = [[0]*n for _ in range(n)]
        r, c = n//2, n//2
        for _ in range(n*n//2):
            P[r][c] = 1
            r = min(n-1, max(0, r + R.choice((-1, 0, 1)))); c = min(n-1, max(0, c + R.choice((-1, 0, 1))))
        f = sum(map(sum, P))
        if 0.35 < f/(n*n) < 0.6 and all(key(v) != key(P) for v in variants(P, True, True)[1:]): return P

def matches(scene, P, rotate, mirror):
    for V in variants(P, rotate, mirror):
        if all(scene[r][c] in ('?', V[r][c]) for r in range(len(P)) for c in range(len(P))): return True
    return False

def svg(P, s=4.2, color='#1b2a4a'):
    n = len(P); cells = ''
    for r in range(n):
        for c in range(n):
            v = P[r][c]
            if v == '?': cells += f'<rect x="{c*10+1}" y="{r*10+1}" width="8" height="8" fill="#e8c9c9"/>'
            elif v: cells += f'<rect x="{c*10+1}" y="{r*10+1}" width="8" height="8" rx="2.5" fill="{color}"/>'
            else: cells += f'<rect x="{c*10+1}" y="{r*10+1}" width="8" height="8" rx="2.5" fill="none" stroke="#c9cfdb" stroke-width=".8"/>'
    return f'<svg viewBox="0 0 {n*10} {n*10}" width="{n*s}mm" height="{n*s}mm">{cells}</svg>'

def main():
    R = rng(1414)
    plan = [(5, 4, False, False, 0)]*8 + [(6, 6, True, False, 0)]*10 + [(6, 6, True, True, 0)]*10 + [(7, 8, True, True, 6)]*12
    css = """
@page { size: A4; margin:0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'Inter',sans-serif; color:#1b2a4a; }
.pg { width:210mm; height:297mm; padding:14mm; position:relative; break-after:page; overflow:hidden; background:#f7f8fb; }
.n { font-size:9pt; letter-spacing:3px; font-weight:800; color:#3d5a99; }
h1 { font-size:19pt; margin:1mm 0 2mm; }
p { font-family:'Charter',serif; font-size:11pt; line-height:1.45; margin:0 0 2mm; }
.scene { display:flex; gap:6mm; align-items:center; background:#fff; border:2px solid #1b2a4a; padding:4mm; margin:3mm 0 5mm; }
.scene .lab { font-weight:800; font-size:10pt; letter-spacing:1px; }
.grid { display:grid; grid-template-columns:repeat(4, 1fr); gap:4mm; }
.card { background:#fff; border:1px solid #c9cfdb; border-radius:2mm; padding:2.5mm; text-align:center; }
.card b { display:block; font-size:9pt; margin-top:1.5mm; }
.rules { font-size:9pt; background:#e6ebf5; padding:2.5mm 3mm; border-radius:2mm; }
.q { position:absolute; bottom:16mm; left:14mm; right:14mm; font-weight:800; border-top:2px solid #1b2a4a; padding-top:3mm; }
.ft { position:absolute; bottom:7mm; left:0; right:0; text-align:center; font-size:8pt; color:#889; }
.cover { background:#1b2a4a; color:#f7f8fb; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.cover h1 { font-size:44pt; margin:0; }
.sol { font-size:10pt; font-family:'Charter',serif; margin-bottom:1.6mm; }
"""
    body = ['<div class="pg cover"><div class="n" style="color:#9fb4e6">MODOLIBRO · ARCHIVO DACTILAR</div><h1>HUELLAS<br>COINCIDENTES</h1><p style="color:#f7f8fb;font-size:13pt;margin-top:6mm">Una huella en la escena. Ocho fichas en el archivo.<br>Solo una coincide.</p></div>']
    body.append('''<div class="pg"><div class="n">INSTRUCCIONES</div><h1>Cómo comparar huellas</h1>
<p>En cada caso, el laboratorio levantó una huella en la escena del crimen y la convirtió en una cuadrícula de puntos. Debajo están las fichas de los sospechosos. <b>Solo una coincide.</b> Las demás se parecen... pero tienen una, dos o tres diferencias.</p>
<p>Ojo: la huella de la escena no siempre está en la misma posición que la ficha.</p>
<ul><li><b>Casos 1-8:</b> la huella está en la misma posición.</li><li><b>Casos 9-18:</b> la huella puede estar girada (un cuarto de vuelta, media vuelta o tres cuartos).</li>
<li><b>Casos 19-28:</b> además puede estar reflejada como en un espejo.</li><li><b>Casos 29-40:</b> girada, reflejada y con zonas borrosas (en rosa) que no sabemos si tienen punto o no.</li></ul>
<p><b>Consejo:</b> cuenta los puntos de cada fila y cada columna. Es la forma más rápida de descartar fichas.</p>
<div class="ft">Huellas coincidentes · ModoLibro</div></div>''')
    sols = []
    for k, (n, ns, rotate, mirror, blur) in enumerate(plan):
        while True:
            P = blob(R, n)
            # escena
            V = R.choice(variants(P, rotate, mirror))
            scene = [row[:] for row in V]
            for (r, c) in R.sample([(r, c) for r in range(n) for c in range(n)], blur): scene[r][c] = '?'
            cands = [P]
            tries = 0
            while len(cands) < ns and tries < 500:
                tries += 1
                Q = [row[:] for row in P]
                for (r, c) in R.sample([(r, c) for r in range(n) for c in range(n)], R.randint(1, 3)): Q[r][c] ^= 1
                if matches(scene, Q, rotate, mirror): continue
                if any(key(Q) == key(x) for x in cands): continue
                cands.append(Q)
            if len(cands) == ns: break
        # mostrar fichas en una orientación aleatoria (si se permite girar)
        shown = [R.choice(variants(Q, rotate, False)) if rotate else Q for Q in cands]
        assert sum(matches(scene, Q, rotate, mirror) for Q in shown) == 1
        names = R.sample(NOMBRES, ns)
        order = list(range(ns)); R.shuffle(order)
        cards = ''.join(f'<div class="card">{svg(shown[i], 36/n)}<b>{esc(names[j])}</b></div>' for j, i in enumerate(order))
        culp = names[order.index(0)]
        modo = 'Sin giros.' if not rotate else ('Puede estar girada.' if not mirror else ('Puede estar girada y reflejada.' + (' Las zonas rosas están borrosas.' if blur else '')))
        lugar = R.choice(ESCENARIOS); vic = R.choice(VICTIMAS)
        body.append(f'''<div class="pg"><div class="n">CASO {k+1:02d}</div><h1>Huella en {esc(lugar)}</h1>
<p>Atacaron a {esc(vic)}. El laboratorio encontró esta huella en el arma.</p>
<div class="scene">{svg(scene, 60/n)}<div><div class="lab">HUELLA DE LA ESCENA</div><div class="rules" style="margin-top:2mm">{modo}</div></div></div>
<div class="grid">{cards}</div><div class="q">La huella pertenece a: ______________________</div><div class="ft">— {k+1} —</div></div>''')
        sols.append(f'<div class="sol"><b>Caso {k+1}:</b> {esc(culp)}.</div>')
    body.append(f'<div class="pg"><div class="n">SOLUCIONES</div><h1>Soluciones</h1><div style="columns:2">{"".join(sols)}</div><div class="ft">Soluciones</div></div>')
    build('14-Huellas-coincidentes', 'Huellas coincidentes', css, ''.join(body))

if __name__ == '__main__':
    main()
