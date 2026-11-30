"""Libro 9: Laberintos del crimen. El camino correcto deletrea el nombre del culpable."""
from common import *
import sys
sys.setrecursionlimit(10000)

def maze(R, W, H):
    walls = {(x, y): {'N', 'S', 'E', 'W'} for x in range(W) for y in range(H)}
    seen = {(0, 0)}; st = [(0, 0)]
    D = {'N': (0, -1, 'S'), 'S': (0, 1, 'N'), 'E': (1, 0, 'W'), 'W': (-1, 0, 'E')}
    while st:
        x, y = st[-1]
        nb = [(d, x+dx, y+dy, o) for d, (dx, dy, o) in D.items() if (x+dx, y+dy) in walls and (x+dx, y+dy) not in seen]
        if not nb: st.pop(); continue
        d, nx, ny, o = R.choice(nb)
        walls[(x, y)].discard(d); walls[(nx, ny)].discard(o); seen.add((nx, ny)); st.append((nx, ny))
    return walls

def path(walls, W, H, a, b):
    D = {'N': (0, -1), 'S': (0, 1), 'E': (1, 0), 'W': (-1, 0)}
    prev = {a: None}; q = [a]
    while q:
        c = q.pop(0)
        if c == b: break
        for d, (dx, dy) in D.items():
            if d not in walls[c]:
                n = (c[0]+dx, c[1]+dy)
                if n not in prev: prev[n] = c; q.append(n)
    p = []; c = b
    while c: p.append(c); c = prev[c]
    return p[::-1]

def svg(walls, W, H, cell, letters, sol=None, color='#222'):
    w, h = W*cell, H*cell; o = []
    for (x, y), ws in walls.items():
        X, Y = x*cell, y*cell
        if 'N' in ws and not (x == 0 and y == 0): o.append(f'M{X} {Y}h{cell}')
        if 'W' in ws: o.append(f'M{X} {Y}v{cell}')
        if 'S' in ws and not (x == W-1 and y == H-1): o.append(f'M{X} {Y+cell}h{cell}')
        if 'E' in ws: o.append(f'M{X+cell} {Y}v{cell}')
    d = ''.join(o)
    lt = ''.join(f'<text x="{x*cell+cell/2}" y="{y*cell+cell*0.68}" font-size="{cell*0.55}" text-anchor="middle" font-family="Inter" font-weight="800" fill="#b3261e">{ch}</text>' for (x, y), ch in letters.items())
    sp = ''
    if sol:
        pts = ' '.join(f'{x*cell+cell/2},{y*cell+cell/2}' for x, y in sol)
        sp = f'<polyline points="{pts}" fill="none" stroke="#2e7d32" stroke-width="{cell*0.25}" stroke-linecap="round" stroke-linejoin="round" opacity=".55"/>'
    return f'<svg viewBox="-3 -3 {w+6} {h+6}" width="100%"><rect x="-3" y="-3" width="{w+6}" height="{h+6}" fill="#fff"/>{sp}<path d="{d}" stroke="{color}" stroke-width="{max(1.2, cell*0.09)}" stroke-linecap="square" fill="none"/>{lt}</svg>'

def main():
    R = rng(909)
    css = """
@page { size: A4 landscape; margin:0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'Inter',sans-serif; color:#222; }
.pg { width:297mm; height:210mm; padding:10mm 14mm; position:relative; break-after:page; overflow:hidden; background:#f6f1e7; display:flex; gap:8mm; }
.side { width:72mm; flex:none; }
.side .n { font-size:9pt; letter-spacing:3px; color:#b3261e; font-weight:800; }
.side h1 { font-size:20pt; margin:1mm 0 3mm; line-height:1.05; }
.side p { font-family:'Charter',serif; font-size:10.5pt; line-height:1.45; }
.mz { flex:1; display:flex; align-items:center; justify-content:center; }
.mz svg { max-height:188mm; }
.box { border:2px solid #222; padding:3mm; margin-top:4mm; font-size:9pt; }
.box .ln { display:flex; gap:1.2mm; margin-top:2mm; } .box .ln span { width:6mm; height:7mm; border-bottom:2px solid #222; }
.lab { font-size:8pt; font-weight:800; letter-spacing:1px; }
.cover { background:#222; color:#f6f1e7; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.cover h1 { font-size:46pt; margin:0; }
.sols { display:grid; grid-template-columns:1fr 1fr 1fr; gap:4mm; width:100%; } .sols .c { font-size:8pt; }
.ft { position:absolute; bottom:4mm; left:0; right:0; text-align:center; font-size:7.5pt; color:#888; }
"""
    body = ['<div class="pg cover"><div style="letter-spacing:6px;font-size:9pt">MODOLIBRO</div><h1>LABERINTOS<br>DEL CRIMEN</h1><p style="font-size:13pt;margin-top:6mm">El culpable huyó por el único camino posible.<br>Sigue sus pasos y lee su nombre.</p><p style="margin-top:12mm">40 laberintos · de 12×9 a 34×24</p></div>']
    body.append('''<div class="pg" style="display:block"><div class="side" style="width:auto"><div class="n">CÓMO SE JUEGA</div><h1>Reglas del perseguidor</h1>
<p>Cada laberinto es el plano de un edificio por donde escapó el culpable. Entra por la <b>esquina superior izquierda</b> y sal por la <b>esquina inferior derecha</b>.</p>
<p>Hay letras rojas repartidas por todo el plano. <b>Las que están en el único camino correcto, leídas en el orden en que las encuentras, forman el nombre del culpable.</b> Las letras de los pasillos sin salida son trampas puestas para despistarte.</p>
<p>Escribe las letras en las casillas de cada caso y comprueba que el nombre esté entre los sospechosos. Si no está, tomaste un desvío equivocado.</p>
<p><b>Niveles:</b> 1-10 pequeños, 11-20 medianos, 21-30 grandes, 31-40 gigantes.</p></div><div class="ft">Laberintos del crimen · ModoLibro</div></div>''')
    sizes = [(12, 9)]*10 + [(18, 13)]*10 + [(26, 18)]*10 + [(34, 24)]*10
    sols = []
    for k, (W, H) in enumerate(sizes):
        sus = R.sample(['BRUNO','CAMILA','DARIO','ELENA','FAUSTO','GLORIA','HECTOR','IRENE','JULIAN','KARINA','LEANDRO','MONICA','NICOLAS','OLGA','PABLO','REBECA','SERGIO','TAMARA','ULISES','VALERIA','RAMIRO','SONIA','TERESA','EMILIO'], 4)
        culp = R.choice(sus)
        while True:
            walls = maze(R, W, H)
            p = path(walls, W, H, (0, 0), (W-1, H-1))
            if len(p) > len(culp) * 3: break
        idx = sorted(R.sample(range(1, len(p) - 1), len(culp)))
        letters = {p[i]: ch for i, ch in zip(idx, culp)}
        onp = set(p)
        # señuelos en callejones: letras de otros sospechosos
        decoy_src = ''.join(s for s in sus if s != culp)
        off = [c for c in walls if c not in onp]
        for c in R.sample(off, min(len(off), len(culp) * 2 + W // 3)):
            letters[c] = R.choice(decoy_src)
        cell = 10
        disp = {'DARIO':'Darío','HECTOR':'Héctor','JULIAN':'Julián','MONICA':'Mónica','NICOLAS':'Nicolás'}
        vic = R.choice(VICTIMAS); lugar = R.choice(ESCENARIOS)
        boxes = '<span></span>' * len(culp)
        body.append(f'''<div class="pg"><div class="side"><div class="n">LABERINTO {k+1:02d}</div><h1>La huida {esc(("de " + lugar).replace("de el ", "del "))}</h1>
<p>Atacaron a {esc(vic)} y el culpable escapó por los pasillos. Sigue el único camino de la entrada a la salida.</p>
<div class="box"><div class="lab">SOSPECHOSOS</div>{", ".join(disp.get(s, s.capitalize()) for s in sus)}</div>
<div class="box"><div class="lab">LETRAS DEL CAMINO ({len(culp)})</div><div class="ln">{boxes}</div></div>
<p style="margin-top:6mm;font-size:9pt">▶ Entrada: arriba a la izquierda<br>■ Salida: abajo a la derecha</p></div>
<div class="mz">{svg(walls, W, H, cell, letters)}</div><div class="ft">— {k+1} —</div></div>''')
        sols.append(f'<div class="c"><b>{k+1}.</b> {disp.get(culp, culp.capitalize())}{svg(walls, W, H, cell, letters, p)}</div>')
    for i in range(0, 40, 6):
        body.append(f'<div class="pg" style="display:block"><div class="side" style="width:auto"><div class="n">SOLUCIONES</div></div><div class="sols">{"".join(sols[i:i+6])}</div><div class="ft">Soluciones</div></div>')
    build('09-Laberintos-del-crimen', 'Laberintos del crimen', css, ''.join(body))

if __name__ == '__main__':
    main()
