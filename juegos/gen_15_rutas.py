"""Libro 15: Rutas del sospechoso. Sigue los registros del GPS en el mapa."""
from common import *

LM = [('🏛️','Museo'),('⛪','Iglesia'),('🏦','Banco'),('🏥','Hospital'),('🏨','Hotel'),('🎭','Teatro'),('🚉','Estación'),('📮','Correo'),
      ('☕','Café Bruma'),('🍞','Panadería'),('💈','Barbería'),('📚','Biblioteca'),('🏫','Colegio'),('🌳','Parque'),('⛲','Fuente'),('🎡','Feria'),
      ('🚓','Comisaría'),('🍷','Bodega'),('🏟️','Estadio'),('🛒','Mercado')]
DIRS = {'norte': (0, -1), 'sur': (0, 1), 'este': (1, 0), 'oeste': (-1, 0)}
MIN = 3  # minutos por cuadra

def fmt(t): return f'{t//60:02d}:{t%60:02d}'

def route(R, start, N, steps):
    x, y = start; out = []; path = [(x, y)]
    for _ in range(steps):
        while True:
            d = R.choice(list(DIRS)); k = R.randint(1, 4)
            dx, dy = DIRS[d]
            if 0 <= x + dx*k < N and 0 <= y + dy*k < N and (not out or out[-1][0] != d): break
        out.append((d, k))
        for _ in range(k): x += dx; y += dy; path.append((x, y))
    return out, path

def main():
    R = rng(1515)
    css = """
@page { size: A4 landscape; margin:0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'Inter',sans-serif; color:#222; }
.pg { width:297mm; height:210mm; padding:10mm 12mm; position:relative; break-after:page; overflow:hidden; background:#fdf9f0; display:flex; gap:8mm; }
.map { flex:none; width:150mm; }
.info { flex:1; }
.n { font-size:9pt; letter-spacing:3px; font-weight:800; color:#d35400; }
h1 { font-size:17pt; margin:1mm 0 2mm; }
p { font-family:'Charter',serif; font-size:10pt; line-height:1.4; margin:0 0 2mm; }
.log { background:#fff; border:1px solid #ddd; border-left:4px solid #d35400; padding:2mm 3mm; margin-bottom:2mm; font-size:8.8pt; line-height:1.35; }
.log b { font-size:9.5pt; }
.crime { background:#222; color:#fff; padding:2.5mm 3mm; font-size:9.5pt; margin:2mm 0 3mm; }
.q { font-weight:800; margin-top:2mm; }
.ft { position:absolute; bottom:4mm; left:0; right:0; text-align:center; font-size:7.5pt; color:#999; }
.cover { background:#d35400; color:#fff; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.cover h1 { font-size:46pt; margin:0; }
.sol { font-size:9.5pt; font-family:'Charter',serif; margin-bottom:2mm; }
"""
    body = ['<div class="pg cover"><div class="n" style="color:#ffe0c7">MODOLIBRO · UNIDAD DE SEGUIMIENTO</div><h1>RUTAS DEL<br>SOSPECHOSO</h1><p style="color:#fff;font-size:13pt;margin-top:5mm">Un mapa, cuatro registros de GPS<br>y una hora exacta.</p></div>']
    body.append(f'''<div class="pg" style="display:block"><div class="n">INSTRUCCIONES</div><h1>Cómo seguir una ruta</h1>
<p>Cada caso tiene un plano de la ciudad. Las calles forman una cuadrícula: las verticales se llaman con letras (A, B, C...) y las horizontales con números (1, 2, 3...). Los lugares importantes están en los cruces.</p>
<p>La policía consiguió el registro del GPS de cada sospechoso: desde dónde salió, a qué hora, y cuántas cuadras caminó en cada dirección. <b>Todos caminan a la misma velocidad: {MIN} minutos por cuadra</b>, sin detenerse.</p>
<p>Sabemos dónde y a qué hora exacta ocurrió el crimen. <b>El culpable es el único sospechoso que estaba en ese cruce a esa hora</b>, ya sea pasando o al final de su recorrido. Cuidado: alguno pasa por el lugar del crimen... pero a otra hora.</p>
<p>Usa un lápiz para dibujar cada ruta sobre el mapa y anota las horas en cada cruce.</p><p>Norte es arriba.</p><div class="ft">Rutas del sospechoso · ModoLibro</div></div>''')
    sols = []
    for k in range(40):
        N = 7 if k < 15 else 9 if k < 30 else 11
        ns = 3 if k < 15 else 4 if k < 30 else 5
        steps = 3 if k < 15 else 4 if k < 30 else 6
        while True:
            nodes = [(x, y) for x in range(N) for y in range(N)]
            spots = R.sample(nodes, 12 if N < 11 else 16)
            lms = R.sample(LM, len(spots)); where = dict(zip(spots, lms))
            people = R.sample(NOMBRES, ns)
            logs = []
            for p in people:
                st = R.choice(spots); t0 = 20*60 + R.choice(range(0, 60, 5))
                moves, path = route(R, st, N, steps)
                logs.append((p, st, t0, moves, path))
            # escena: un punto con hito visitado por el culpable
            ci = R.randrange(ns); _, _, t0, _, path = logs[ci]
            idx = [i for i, pt in enumerate(path) if pt in where and i > 0]
            if not idx: continue
            i = R.choice(idx); scene = path[i]; T = t0 + i*MIN
            def at(log):
                _, _, t0, _, path = log
                return any(pt == scene and t0 + j*MIN == T for j, pt in enumerate(path))
            if sum(at(l) for l in logs) != 1: continue
            # que al menos otro pase por la escena a otra hora (despiste), en niveles 2+
            others = sum(1 for j, l in enumerate(logs) if j != ci and scene in l[4])
            if k >= 15 and others == 0: continue
            break
        cell = 140 / (N - 1 + 1.2)
        def X(x): return 10 + x*cell
        def Y(y): return 10 + y*cell
        S = f'<svg viewBox="0 0 {X(N-1)+12} {Y(N-1)+12}" width="150mm">'
        S += f'<rect width="100%" height="100%" fill="#efe6d2"/>'
        for x in range(N): S += f'<line x1="{X(x)}" y1="{Y(0)}" x2="{X(x)}" y2="{Y(N-1)}" stroke="#fff" stroke-width="{cell*0.28}"/>'
        for y in range(N): S += f'<line x1="{X(0)}" y1="{Y(y)}" x2="{X(N-1)}" y2="{Y(y)}" stroke="#fff" stroke-width="{cell*0.28}"/>'
        for x in range(N): S += f'<text x="{X(x)}" y="5.5" font-size="4" text-anchor="middle" font-family="Inter" font-weight="700" fill="#d35400">{"ABCDEFGHIJK"[x]}</text>'
        for y in range(N): S += f'<text x="3" y="{Y(y)+1.5}" font-size="4" text-anchor="middle" font-family="Inter" font-weight="700" fill="#d35400">{y+1}</text>'
        for (x, y), (ic, nm) in where.items():
            S += f'<circle cx="{X(x)}" cy="{Y(y)}" r="{cell*0.33}" fill="#fff" stroke="#222" stroke-width=".4"/><text x="{X(x)}" y="{Y(y)+cell*0.13}" font-size="{cell*0.36}" text-anchor="middle">{ic}</text>'
            S += f'<text x="{X(x)}" y="{Y(y)+cell*0.52}" font-size="{max(2.2, cell*0.17)}" text-anchor="middle" font-family="Inter" font-weight="600" fill="#222">{nm}</text>'
        S += '</svg>'
        def lname(pt): return where[pt][1] if pt in where else f'{"ABCDEFGHIJK"[pt[0]]}{pt[1]+1}'
        lg = ''
        for p, st, t0, moves, path in logs:
            mv = ', '.join(f'{c} cuadra{"s" if c > 1 else ""} al {d}' for d, c in moves)
            lg += f'<div class="log"><b>{esc(p)}</b> · sale de <b>{esc(lname(st))}</b> a las {fmt(t0)}: {mv}.</div>'
        vic = R.choice(VICTIMAS)
        body.append(f'''<div class="pg"><div class="map">{S}</div><div class="info"><div class="n">CASO {k+1:02d}</div><h1>Persecución por la ciudad</h1>
<div class="crime">Atacaron a {esc(vic)} en <b>{esc(lname(scene))}</b> a las <b>{fmt(T)}</b> en punto.</div>
<p>Registros del GPS ({MIN} min por cuadra):</p>{lg}<div class="q">Culpable: ______________________</div></div><div class="ft">— {k+1} —</div></div>''')
        p, st, t0, moves, path = logs[ci]
        sols.append(f'<div class="sol"><b>Caso {k+1}:</b> {esc(p)}. Salió a las {fmt(t0)} y llegó a {esc(lname(scene))} tras {path.index(scene) if path.count(scene) == 1 else [j for j, pt in enumerate(path) if pt == scene and t0 + j*MIN == T][0]} cuadras, justo a las {fmt(T)}.</div>')
    for i in range(0, 40, 20):
        body.append(f'<div class="pg" style="display:block"><div class="n">SOLUCIONES</div><div style="columns:2;margin-top:3mm">{"".join(sols[i:i+20])}</div><div class="ft">Soluciones</div></div>')
    build('15-Rutas-del-sospechoso', 'Rutas del sospechoso', css, ''.join(body))

if __name__ == '__main__':
    main()
