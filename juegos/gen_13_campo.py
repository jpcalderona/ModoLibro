"""Libro 13: Campo de evidencias. Buscaminas de lógica: las letras de las evidencias forman el nombre."""
from common import *

def neigh(r, c, n):
    return [(r+dr, c+dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr or dc) and 0 <= r+dr < n and 0 <= c+dc < n]

def count_solutions(n, revealed, total, limit=2):
    unk = [(r, c) for r in range(n) for c in range(n) if (r, c) not in revealed]
    cons = []
    for (r, c), v in revealed.items():
        cells = [x for x in neigh(r, c, n) if x not in revealed]
        cons.append((cells, v))
    deg = {u: 0 for u in unk}
    for cells, v in cons:
        for x in cells: deg[x] += 1
    if any(d == 0 for d in deg.values()): return 99
    order = sorted(unk, key=lambda u: -deg[u])
    idx = {u: i for i, u in enumerate(order)}
    of = {u: [] for u in unk}
    for ci, (cells, v) in enumerate(cons):
        for x in cells: of[x].append(ci)
    assign = {}; cnt = [0]; mines = [0]
    cur = [0]*len(cons); rem = [len(c[0]) for c in cons]
    def bt(i):
        if cnt[0] >= limit: return
        if mines[0] > total or mines[0] + (len(order) - i) < total: return
        if i == len(order):
            if mines[0] == total: cnt[0] += 1
            return
        u = order[i]
        for val in (0, 1):
            ok = True
            for ci in of[u]:
                cur[ci] += val; rem[ci] -= 1
            for ci in of[u]:
                v = cons[ci][1]
                if cur[ci] > v or cur[ci] + rem[ci] < v: ok = False
            mines[0] += val
            if ok: bt(i+1)
            mines[0] -= val
            for ci in of[u]:
                cur[ci] -= val; rem[ci] += 1
    bt(0); return cnt[0]

def make(R, n, name):
    k = len(name)
    while True:
        cells = [(r, c) for r in range(n) for c in range(n)]
        mines = set(R.sample(cells, k))
        nums = {(r, c): sum((x in mines) for x in neigh(r, c, n)) for (r, c) in cells if (r, c) not in mines}
        revealed = dict(nums)
        if count_solutions(n, revealed, k) != 1: continue
        keys = list(revealed); R.shuffle(keys)
        for key in keys:
            v = revealed.pop(key)
            if count_solutions(n, revealed, k) != 1: revealed[key] = v
        # letras: las minas en orden de lectura deletrean el nombre
        letters = {}
        for ch, m in zip(name, sorted(mines)): letters[m] = ch
        pool = 'AEIOULNRSTCDMBP'
        for cc in cells:
            if cc not in letters: letters[cc] = R.choice(pool)
        return mines, revealed, letters

def main():
    R = rng(1313)
    css = """
@page { size: A4; margin:0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'Inter',sans-serif; color:#222; }
.pg { width:210mm; height:297mm; padding:14mm; position:relative; break-after:page; overflow:hidden; background:#eef1ec; }
.n { font-size:9pt; letter-spacing:3px; font-weight:800; color:#5b7c2a; }
h1 { font-size:19pt; margin:1mm 0 2mm; }
p { font-family:'Charter',serif; font-size:11pt; line-height:1.45; margin:0 0 2mm; }
table.m { border-collapse:separate; border-spacing:1.2px; background:#8f9c80; margin:5mm auto; }
table.m td { width:14mm; height:14mm; text-align:center; position:relative; background:#d7dfcd; }
.s10 td { width:13mm; height:13mm; } .s12 td { width:11.5mm; height:11.5mm; }
table.m td.r { background:#fff; font-weight:800; font-size:15pt; color:#3a5a10; }
table.m td i { position:absolute; bottom:.6mm; right:1mm; font-size:7pt; font-style:normal; color:#7b8a6a; font-weight:600; }
table.m td.x { background:#c0392b; color:#fff; } table.m td.x i { color:#fff; }
.q { font-weight:800; margin-top:4mm; } .ln span { display:inline-block; width:9mm; height:9mm; border-bottom:2px solid #222; margin-right:1.5mm; }
.ft { position:absolute; bottom:7mm; left:0; right:0; text-align:center; font-size:8pt; color:#889; }
.cover { background:#3a5a10; color:#eef1ec; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.cover h1 { font-size:44pt; margin:0; }
.sols { display:grid; grid-template-columns:1fr 1fr 1fr; gap:4mm; } .sols table.m td { width:5mm; height:5mm; font-size:6pt; } .sols table.m td i { display:none; } .sols .c { font-size:8.5pt; }
"""
    body = ['<div class="pg cover"><div class="n" style="color:#cfe6a8">MODOLIBRO · UNIDAD DE RASTREO</div><h1>CAMPO DE<br>EVIDENCIAS</h1><p style="color:#eef1ec;font-size:13pt;margin-top:6mm">Un buscaminas de lógica pura.<br>Cada evidencia esconde una letra del culpable.</p><p style="margin-top:14mm;color:#cfe6a8">50 terrenos · 7×7 a 12×12</p></div>']
    body.append('''<div class="pg"><div class="n">REGLAS</div><h1>Cómo se rastrea</h1>
<p>El terreno está dividido en casillas. En algunas hay <b>evidencias enterradas</b> (una por casilla como máximo). Las casillas blancas con un número no esconden nada, pero el número dice <b>cuántas evidencias hay en las 8 casillas que la rodean</b> (incluidas las diagonales).</p>
<p>También sabes cuántas evidencias hay en total en cada terreno. Con esos datos, deduce exactamente dónde están. Cada terreno tiene una sola solución y se resuelve sin adivinar.</p>
<p>Cada casilla tiene una letra pequeña en la esquina. <b>Las letras de las casillas con evidencia, leídas de izquierda a derecha y de arriba abajo, forman una frase con el nombre del culpable</b> y el lugar o el arma del crimen.</p>
<p><b>Consejo:</b> un 0 libera a todas sus vecinas; un número igual a sus casillas grises vecinas obliga a que todas tengan evidencia.</p>
<div class="ft">Campo de evidencias · ModoLibro</div></div>''')
    PLACES = ['EL FARO','LA BODEGA','EL SOTANO','EL ATICO','LA TORRE','EL MUELLE','LA COCINA','EL JARDIN','LA CAPILLA','EL GARAJE','LA BIBLIOTECA','EL OBSERVATORIO','LA LAVANDERIA','EL INVERNADERO']
    ARMS2 = ['LA DAGA','EL HACHA','LA CUERDA','EL VENENO','EL MARTILLO','EL CANDELABRO','LA BALLESTA','EL ATIZADOR','LA ESTATUILLA','EL PISAPAPELES']
    NAMES = ['ANA','LUIS','SARA','PABLO','ELENA','BRUNO','IRENE','DARIO','OLGA','CIRO','MARTA','HUGO','LIDIA','RAUL','NORA','TEO','CLARA','IVAN','SONIA','PEDRO','ROSA','JULIA','MATEO','INES','ALBA','LEO','DALIA','EMILIO','FLORA','GLORIA']
    sols = []
    plan = [7]*12 + [8]*13 + [10]*13 + [12]*12
    for k, n in enumerate(plan):
        target = round(n * n * 0.14)
        name0 = NAMES[(k * 7) % len(NAMES)]
        opts = [f'{name0} EN {p}' for p in PLACES] + [f'FUE {name0} EN {p}' for p in PLACES] + [f'{name0} CON {a}' for a in ARMS2] + [f'FUE {name0} CON {a}' for a in ARMS2]
        best = min(abs(len(t.replace(' ', '')) - target) for t in opts); name = R.choice([t for t in opts if abs(len(t.replace(' ', '')) - target) <= best + 1])
        msg = name; name = name.replace(' ', '')
        mines, rev, let = make(R, n, name)
        def tb(show):
            h = f'<table class="m s{n}">'
            for r in range(n):
                h += '<tr>' + ''.join(
                    f'<td class="{"r" if (r, c) in rev else ("x" if show and (r, c) in mines else "")}">{rev[(r, c)] if (r, c) in rev else ""}<i>{let[(r, c)]}</i></td>' for c in range(n)) + '</tr>'
            return h + '</table>'
        lugar = R.choice(ESCENARIOS); vic = R.choice(VICTIMAS)
        body.append(f'''<div class="pg"><div class="n">TERRENO {k+1:02d} · {n}×{n} · {len(name)} EVIDENCIAS</div><h1>Rastreo en {esc(lugar)}</h1>
<p>Los perros de la unidad marcaron el terreno donde desapareció {esc(vic)}. Hay <b>{len(name)} evidencias</b> enterradas.</p>
{tb(False)}<div class="q">Letras de las evidencias:</div><div class="ln">{"<span></span>" * len(name)}</div><div class="ft">— {k+1} —</div></div>''')
        sols.append(f'<div class="c"><b>{k+1}.</b> {msg.capitalize()}{tb(True)}</div>')
    for i in range(0, len(sols), 9):
        body.append(f'<div class="pg"><div class="n">SOLUCIONES</div><div class="sols" style="margin-top:4mm">{"".join(sols[i:i+9])}</div><div class="ft">Soluciones</div></div>')
    build('13-Campo-de-evidencias', 'Campo de evidencias', css, ''.join(body))

if __name__ == '__main__':
    main()
