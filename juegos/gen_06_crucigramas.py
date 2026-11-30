"""Libro 6: Crucigramas del crimen. Las casillas marcadas revelan culpable, arma y lugar."""
from common import *
from defs import DEFS

def gen_cross(R, words_pool, target, size=15):
    best = None
    for attempt in range(120):
        grid = {}; placed = []
        pool = words_pool[:]; R.shuffle(pool)
        first = max(pool[:8], key=len); pool.remove(first)
        r0, c0 = size // 2, (size - len(first)) // 2
        def put(w, r, c, d):
            for i, ch in enumerate(w):
                grid[(r + (i if d == 'V' else 0), c + (i if d == 'H' else 0))] = ch
            placed.append((w, r, c, d))
        put(first, r0, c0, 'H')
        def can(w, r, c, d):
            dr, dc = (1, 0) if d == 'V' else (0, 1)
            inter = 0
            if (r - dr, c - dc) in grid or (r + dr*len(w), c + dc*len(w)) in grid: return -1
            for i, ch in enumerate(w):
                rr, cc = r + dr*i, c + dc*i
                if not (0 <= rr < size and 0 <= cc < size): return -1
                g = grid.get((rr, cc))
                if g is not None:
                    if g != ch: return -1
                    inter += 1
                else:
                    # sin vecinos paralelos
                    if (rr + dc, cc + dr) in grid or (rr - dc, cc - dr) in grid: return -1
            return inter
        for w in pool:
            if len(placed) >= target: break
            if w in [p[0] for p in placed]: continue
            opts = []
            for (pr, pc), ch in list(grid.items()):
                for i, wc in enumerate(w):
                    if wc != ch: continue
                    for d in 'HV':
                        r, c = (pr - i, pc) if d == 'V' else (pr, pc - i)
                        k = can(w, r, c, d)
                        if k >= 1: opts.append((k, R.random(), r, c, d))
            if opts:
                opts.sort(reverse=True); _, _, r, c, d = opts[0]; put(w, r, c, d)
        if len(placed) >= target:
            return grid, placed
        if best is None or len(placed) > len(best[1]): best = (grid, placed)
    return best

def number(grid, placed):
    starts = sorted({(r, c) for _, r, c, _ in placed})
    num = {s: i + 1 for i, s in enumerate(starts)}
    return num

def pick_marks(R, grid, word, taken):
    cells = []
    for ch in word:
        opts = [p for p, g in grid.items() if g == ch and p not in taken and p not in cells]
        if not opts: return None
        cells.append(R.choice(opts))
    return cells

ACC = {'BASTON':'bastón','PUNAL':'puñal','SALON':'salón','JARDIN':'jardín','ATICO':'ático','SOTANO':'sótano','ESTACION':'estación'}
DISP = {'DARIO':'Darío','HECTOR':'Héctor','JULIAN':'Julián','MONICA':'Mónica','NICOLAS':'Nicolás','INES':'Inés'}

def main():
    R = rng(606)
    pool_all = [w for w in DEFS if 4 <= len(w) <= 9]
    SUS = ['ADELA','BRUNO','CAMILA','DARIO','ELENA','FAUSTO','GLORIA','HECTOR','IRENE','JULIAN','KARINA','LEANDRO','MONICA',
           'NICOLAS','OLGA','PABLO','REBECA','SERGIO','TAMARA','ULISES','VALERIA','BERTA','CIRO','DALIA','EMILIO','FLORA','INES','RAMIRO','SONIA','TERESA','LORENZO','MARTA','ROSARIO','NOELIA']
    ARM = ['VENENO','DAGA','CUERDA','MARTILLO','TIJERAS','BASTON','HACHA','PALA','CADENA','ANCLA','CANDELABRO','ATIZADOR','BOTELLA','TROFEO','PUNAL']
    LUG = ['COCINA','BODEGA','SALON','TORRE','JARDIN','CAPILLA','ATICO','SOTANO','GARAJE','MUELLE','FARO','TEATRO','ESTACION','HOTEL','MUSEO','BIBLIOTECA']
    css = """
@page { size: A4; margin: 0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'JetBrains Mono',monospace; color:#1c1c1c; }
.pg { width:210mm; height:297mm; padding:14mm; position:relative; break-after:page; overflow:hidden; background:#f2f2ee; }
.hdr { text-align:center; letter-spacing:6px; font-size:9pt; }
h1 { font-family:'Inter',sans-serif; font-weight:900; text-align:center; font-size:22pt; margin:1mm 0 3mm; text-transform:uppercase; }
.meta { display:grid; grid-template-columns:28mm 1fr; gap:1.5mm; font-size:10pt; margin-bottom:3mm; }
.meta b { background:#1c1c1c; color:#fff; padding:.8mm 2mm; font-size:8pt; letter-spacing:1px; }
.inf { border:2px solid #1c1c1c; padding:3mm; font-size:10pt; line-height:1.45; background:#fff; }
table.x { border-collapse:separate; border-spacing:0; margin:6mm auto; table-layout:fixed; }
table.x td { width:9.5mm; min-width:9.5mm; height:9.5mm; position:relative; padding:0; }
table.x td.b { background:transparent; }
table.x td.w { background:#fff; box-shadow: inset 0 0 0 0.7px #1c1c1c, 0 0 0 0.7px #1c1c1c; }
.nm { position:absolute; top:0; left:.5mm; font-size:5.5pt; font-family:'Inter',sans-serif; }
.mk { position:absolute; bottom:0; right:.6mm; font-size:6.5pt; }
.lt { position:absolute; inset:0; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:12pt; font-family:'Inter',sans-serif; }
.cl { display:grid; grid-template-columns:1fr 1fr; gap:8mm; font-size:9pt; line-height:1.35; }
.cl h3 { font-family:'Inter',sans-serif; font-size:9pt; letter-spacing:2px; margin:0 0 1mm; }
.dec { display:flex; flex-direction:column; gap:2mm; margin-top:3mm; font-family:'Inter',sans-serif; font-size:9pt; }
.dec .r { display:flex; align-items:center; gap:1.5mm; }
.dec .bx { width:7mm; height:7mm; border:1.5px solid #1c1c1c; background:#fff; position:relative; }
.dec .bx i { position:absolute; bottom:-.2mm; right:.5mm; font-size:5pt; font-style:normal; }
.ft { position:absolute; bottom:7mm; left:0; right:0; text-align:center; font-size:8pt; }
.cover { background:#1c1c1c; color:#f2f2ee; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.cover h1 { font-size:46pt; }
.txt p, .txt li { font-family:'Charter',serif; font-size:11.5pt; line-height:1.5; }
.sols { display:grid; grid-template-columns:1fr 1fr; gap:4mm; } .sols table.x td { width:4.6mm; min-width:4.6mm; height:4.6mm; } .sols .lt { font-size:6.5pt; } .sols .nm, .sols .mk { display:none; }
.sols .c { font-size:8pt; font-family:'Inter',sans-serif; }
td.m1 { background:#ffd9d9 !important; } td.m2 { background:#d9e8ff !important; } td.m3 { background:#e0f5d9 !important; }
"""
    body = ['<div class="pg cover"><div class="hdr">MODOLIBRO</div><h1>CRUCIGRAMAS<br>DEL CRIMEN</h1><p style="font-size:13pt">El asesino está escondido entre las líneas.</p><p style="font-size:11pt;margin-top:20mm">40 casos · 4 niveles</p></div>']
    body.append('''<div class="pg txt"><div class="hdr">INSTRUCCIONES DE INVESTIGACIÓN</div><h1>Cómo resolver un caso</h1>
<ol><li><b>Lee el informe.</b> Cada caso tiene su historia, su víctima y su lista de sospechosos.</li>
<li><b>Resuelve el crucigrama.</b> Las definiciones son pistas de la policía. Las palabras no llevan tildes.</li>
<li><b>Busca las casillas marcadas.</b> Algunas casillas tienen un símbolo y un número pequeño: <b>●</b> para el asesino, <b>▲</b> para el arma y <b>■</b> para el lugar.</li>
<li><b>Usa el decodificador.</b> Copia cada letra marcada en la casilla del decodificador con el mismo símbolo y número. Leídas en orden, forman el nombre del asesino, el arma y el lugar del crimen.</li></ol>
<p>Comprueba que el nombre del asesino está entre los sospechosos. Si no, revisa tus respuestas: alguna palabra está mal.</p>
<p><b>Niveles:</b> casos 1 a 10 con 8 palabras; 11 a 20 con 10; 21 a 30 con 12; 31 a 40 con 14.</p>
<div class="ft">Crucigramas del crimen · ModoLibro</div></div>''')
    sols = []
    titles = ['Bajo el telón','Hielo quebrado','La masa madre','El último vagón','El faro apagado','Cena para seis','La llave maestra','El cuadro falso',
              'Tinta roja','La sombra del muelle','Brindis amargo','El sótano cerrado','La viuda negra','Doble fondo','El sobre lacrado','El reloj de arena',
              'Noche de gala','Partida final','El testigo mudo','Cartas marcadas','Lluvia de abril','El hotel vacío','El collar robado','La isla',
              'Silencio en la sala','El jardinero','Un disparo en la niebla','La caja fuerte','El retrato','Tormenta en la torre','El chófer','El ático',
              'Veneno en la copa','El túnel','La bodega','El testamento','Huellas en la nieve','El espejo roto','Fuga de medianoche','El último caso']
    for k in range(40):
        target = 8 + (k // 10) * 2
        tries = 0
        while True:
            tries += 1
            pool = [w for w in pool_all]
            grid, placed = gen_cross(R, pool, target, 13 if target <= 10 else 15)
            if len(placed) < target: continue
            culp = SUS[(k * 7 + tries // 30) % len(SUS)]; sus = R.sample([x for x in SUS if x != culp], 3) + [culp]; R.shuffle(sus)
            arma = ARM[(k + tries // 10) % len(ARM)]; lugar = LUG[(k * 3 + tries // 10) % len(LUG)]
            taken = []
            m1 = pick_marks(R, grid, culp, taken)
            if not m1: continue
            m2 = pick_marks(R, grid, arma, m1)
            if not m2: continue
            m3 = pick_marks(R, grid, lugar, m1 + m2)
            if not m3: continue
            break
        num = number(grid, placed)
        rs = [p[0] for p in grid]; cs = [p[1] for p in grid]
        r0, r1, c0, c1 = min(rs), max(rs), min(cs), max(cs)
        marks = {}
        for sym, lst in (('●', m1), ('▲', m2), ('■', m3)):
            for i, p in enumerate(lst): marks[p] = (sym, i + 1)
        def table(show):
            out = ''
            for r in range(r0, r1 + 1):
                out += '<tr>'
                for c in range(c0, c1 + 1):
                    if (r, c) in grid:
                        n = f'<span class="nm">{num[(r, c)]}</span>' if (r, c) in num else ''
                        mk = f'<span class="mk">{marks[(r, c)][0]}{marks[(r, c)][1]}</span>' if (r, c) in marks else ''
                        lt = f'<span class="lt">{grid[(r, c)]}</span>' if show else ''
                        cls = 'w' + ({'●': ' m1', '▲': ' m2', '■': ' m3'}[marks[(r, c)][0]] if show and (r, c) in marks else '')
                        out += f'<td class="{cls}">{n}{mk}{lt}</td>'
                    else:
                        out += '<td class="b"></td>'
                out += '</tr>'
            return f'<table class="x">{out}</table>'
        hz = sorted([(num[(r, c)], w) for w, r, c, d in placed if d == 'H'])
        vt = sorted([(num[(r, c)], w) for w, r, c, d in placed if d == 'V'])
        clues = '<div><h3>HORIZONTALES</h3>' + ''.join(f'<div><b>{n}.</b> {esc(DEFS[w])} ({len(w)})</div>' for n, w in hz) + '</div>' + \
                '<div><h3>VERTICALES</h3>' + ''.join(f'<div><b>{n}.</b> {esc(DEFS[w])} ({len(w)})</div>' for n, w in vt) + '</div>'
        dec = ''.join(f'<div class="r"><b style="width:18mm">{lab}</b>' + ''.join(f'<span class="bx"><i>{sym}{i+1}</i></span>' for i in range(len(wd))) + '</div>'
                      for lab, sym, wd in (('Asesino', '●', culp), ('Arma', '▲', arma), ('Lugar', '■', lugar)))
        vic = R.choice(VICTIMAS); esc_ = R.choice(ESCENARIOS)
        story = f'{vic[0].upper()+vic[1:]} fue {"encontrada" if vic.startswith("la ") else "encontrado"} sin vida en {esc_}. La policía interrogó a cuatro personas. Ninguna confesó, pero una de ellas miente. El informe del inspector quedó incompleto: solo sabemos que las respuestas están en el crucigrama.'
        body.append(f'''<div class="pg"><div class="hdr">— CRUCIGRAMA —</div><h1>Caso {k+1:03d} · {esc(titles[k])}</h1>
<div class="meta"><b>VÍCTIMA</b><span>{esc(vic[0].upper()+vic[1:])}</span><b>SOSPECHOSOS</b><span>{", ".join(DISP.get(s, s.capitalize()) for s in sus)}</span><b>NIVEL</b><span>{k//10+1} de 4</span></div>
<div class="inf">{esc(story)}</div>{table(False)}<div class="ft">— {k+1} —</div></div>''')
        body.append(f'''<div class="pg"><div class="hdr">— CASO {k+1:03d} · PISTAS DE LA POLICÍA —</div><div class="cl" style="margin-top:4mm">{clues}</div>
<div style="margin-top:6mm;border-top:2px solid #1c1c1c;padding-top:3mm;font-family:Inter;font-weight:800;letter-spacing:2px;font-size:9pt">DECODIFICADOR</div><div class="dec">{dec}</div><div class="ft">— {k+1} —</div></div>''')
        sols.append(f'<div class="c"><b>Caso {k+1}.</b> Asesino: <b>{DISP.get(culp, culp.capitalize())}</b> · Arma: <b>{ACC.get(arma, arma.lower())}</b> · Lugar: <b>{ACC.get(lugar, lugar.lower())}</b>{table(True)}</div>')
    for i in range(0, 40, 4):
        body.append(f'<div class="pg"><div class="hdr">SOLUCIONES</div><div class="sols" style="margin-top:4mm">{"".join(sols[i:i+4])}</div><div class="ft">Soluciones</div></div>')
    build('06-Crucigramas-del-crimen', 'Crucigramas del crimen', css, ''.join(body))

if __name__ == '__main__':
    main()
