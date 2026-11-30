"""Libro 19: Horarios imposibles. ¿Quién pudo llegar a la escena y volver a tiempo?"""
from common import *

PUEBLOS = ['Puerto Salitre','Valdeniebla','Ciudad Ondina','Villa Cardo','Monteseco','Isla Garza','Punta Lumbre','Cerro Alto']

def fmt(t): return f'{t//60:02d}:{t%60:02d}'

def reach(trips, a, t, b):
    """Llegada más temprana a b saliendo de a no antes de t (con transbordos)."""
    best = {a: t}; changed = True
    while changed:
        changed = False
        for (o, d, dep, arr, _) in trips:
            if o in best and best[o] <= dep and arr < best.get(d, 10**9):
                best[d] = arr; changed = True
    return best.get(b)

def latest_dep(trips, a, b, t):
    """Salida más tardía desde a para estar en b a las t."""
    lat = {b: t}; changed = True
    while changed:
        changed = False
        for (o, d, dep, arr, _) in trips:
            if d in lat and arr <= lat[d] and dep > lat.get(o, -1):
                lat[o] = dep; changed = True
    return lat.get(a)

def main():
    R = rng(1919)
    css = """
@page { size: A4; margin:0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'Inter',sans-serif; color:#1d2733; }
.pg { width:210mm; height:297mm; padding:13mm; position:relative; break-after:page; overflow:hidden; background:#f4f6f8; }
.n { font-size:9pt; letter-spacing:3px; font-weight:800; color:#e67e22; }
h1 { font-size:19pt; margin:1mm 0 2mm; }
p { font-family:'Charter',serif; font-size:10.5pt; line-height:1.45; margin:0 0 2mm; }
table.h { border-collapse:collapse; width:100%; font-size:9pt; margin:2mm 0 4mm; background:#111a24; color:#f5d76e; font-family:'JetBrains Mono',monospace; }
table.h th { background:#0b1118; color:#9fb3c8; font-family:'Inter'; font-size:7.5pt; letter-spacing:1px; padding:1.5mm; text-align:left; }
table.h td { padding:1.2mm 1.5mm; border-top:1px solid #23303d; }
.crime { background:#c0392b; color:#fff; padding:3mm; font-weight:700; margin:2mm 0 3mm; }
.s { background:#fff; border:1px solid #d5dce3; border-left:4px solid #1d2733; padding:2mm 3mm; margin-bottom:2mm; font-family:'Charter',serif; font-size:10pt; }
.q { font-weight:800; margin-top:3mm; }
.ft { position:absolute; bottom:6mm; left:0; right:0; text-align:center; font-size:7.5pt; color:#99a; }
.cover { background:#111a24; color:#f5d76e; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; font-family:'JetBrains Mono'; }
.cover h1 { font-size:40pt; margin:0; font-family:'Inter'; color:#fff; }
.sol { font-family:'Charter',serif; font-size:9.5pt; margin-bottom:2mm; }
"""
    body = ['<div class="pg cover"><div style="letter-spacing:5px;font-size:9pt">MODOLIBRO · SALIDAS / DEPARTURES</div><h1>HORARIOS<br>IMPOSIBLES</h1><p style="font-size:12pt;margin-top:6mm;color:#f5d76e">Todos tienen coartada.<br>Solo uno tiene un tren que la rompe.</p><p style="margin-top:14mm">40 casos · tablas de trenes y autobuses</p></div>']
    body.append('''<div class="pg"><div class="n">INSTRUCCIONES</div><h1>Cómo romper una coartada</h1>
<p>En cada caso hay un crimen en un pueblo y a una hora exactos. Los sospechosos juran que estaban lejos, y es cierto que <b>las cámaras los grabaron en dos momentos</b>: uno antes y otro después del crimen.</p>
<p>El culpable es <b>el único que tuvo tiempo de viajar desde donde lo grabaron primero hasta la escena, estar allí a la hora del crimen y llegar después al lugar donde lo grabaron por segunda vez</b>, usando solo los trenes y autobuses de la tabla.</p>
<p>Reglas del viaje: no hay otro transporte; se puede hacer transbordo si el segundo vehículo sale a la misma hora o después de que llegue el primero; no hace falta tiempo extra para cambiar de andén. Estar en la escena a la hora del crimen significa haber llegado antes (o justo a esa hora) y salir después (o justo a esa hora).</p>
<div class="ft">Horarios imposibles · ModoLibro</div></div>''')
    sols = []
    for k in range(40):
        nt = 10 if k < 12 else 14 if k < 28 else 18
        ns = 3 if k < 12 else 4 if k < 28 else 5
        while True:
            towns = R.sample(PUEBLOS, 5); scene = towns[0]
            trips = []
            for _ in range(nt):
                o, d = R.sample(towns, 2)
                dep = R.randrange(16*60, 22*60, 5); dur = R.choice([20, 25, 30, 35, 40, 45, 50, 60, 70])
                trips.append((o, d, dep, dep + dur, R.choice(['Tren', 'Autobús'])))
            # que haya viajes que pasen por la escena
            if sum(1 for t in trips if scene in (t[0], t[1])) < 4: continue
            T = R.randrange(18*60, 21*60, 5)
            sus = []
            for _ in range(ns):
                p1, p2 = R.choice(towns[1:]), R.choice(towns[1:])
                t1 = R.randrange(16*60, T - 30, 5); t2 = R.randrange(T + 30, 23*60, 5)
                a = reach(trips, p1, t1, scene); l = latest_dep(trips, scene, p2, t2)
                ok = a is not None and l is not None and a <= T <= l
                sus.append((p1, t1, p2, t2, ok, a, l))
            if sum(s[4] for s in sus) == 1: break
        trips.sort(key=lambda t: t[2])
        tb = ''.join(f'<tr><td>{fmt(dep)}</td><td>{esc(o)}</td><td>{esc(d)}</td><td>{fmt(arr)}</td><td>{v}</td></tr>' for o, d, dep, arr, v in trips)
        names = R.sample(NOMBRES, ns); vic = R.choice(VICTIMAS)
        sd = ''.join(f'<div class="s"><b>{esc(n)}</b>: grabado en {esc(p1)} a las {fmt(t1)} y en {esc(p2)} a las {fmt(t2)}.</div>' for n, (p1, t1, p2, t2, *_r) in zip(names, sus))
        body.append(f'''<div class="pg"><div class="n">CASO {k+1:02d}</div><h1>Crimen en {esc(scene)}</h1>
<div class="crime">Atacaron a {esc(vic)} en {esc(scene)} a las {fmt(T)}.</div>
<table class="h"><tr><th>SALIDA</th><th>ORIGEN</th><th>DESTINO</th><th>LLEGADA</th><th>MEDIO</th></tr>{tb}</table>{sd}
<div class="q">Culpable: ______________________</div><div class="ft">— {k+1} —</div></div>''')
        ci = [i for i, s in enumerate(sus) if s[4]][0]; p1, t1, p2, t2, ok, a, l = sus[ci]
        sols.append(f'<div class="sol"><b>Caso {k+1}: {esc(names[ci])}.</b> Desde {esc(p1)} ({fmt(t1)}) pudo llegar a {esc(scene)} a las {fmt(a)}, cometer el crimen a las {fmt(T)} y salir a las {fmt(l)} para estar en {esc(p2)} a las {fmt(t2)}. Los demás no tienen combinación posible.</div>')
    for i in range(0, 40, 14):
        body.append(f'<div class="pg"><div class="n">SOLUCIONES</div>{"".join(sols[i:i+14])}<div class="ft">Soluciones</div></div>')
    build('19-Horarios-imposibles', 'Horarios imposibles', css, ''.join(body))

if __name__ == '__main__':
    main()
