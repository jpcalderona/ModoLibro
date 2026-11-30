"""Libro 2: Crimidoku. Sudoku de sospechosos con habitaciones y muebles."""
from common import *

ITEMS_BLOQ = {'planta': '🪴', 'estantería': '📚', 'piano': '🎹', 'caja fuerte': '🧰'}
ITEMS_OK = {'silla': '🪑', 'cama': '🛏️', 'alfombra': '🟫'}
HAB = ['Cocina','Salón','Biblioteca','Comedor','Despacho','Dormitorio','Baño','Vestíbulo','Jardín','Galería','Ático','Bodega']
COLORES = ['#f6e3c5','#d9ead3','#dce6f2','#f4d7d7','#e8ddf0','#fff2b3','#d6efee','#eadbc8','#e2f0cb','#f9dcef','#d8d8f0','#f0e0d0']

def make_rooms(R, n, k):
    """Divide la cuadrícula en k habitaciones conexas."""
    while True:
        lab = [[-1]*n for _ in range(n)]
        seeds = R.sample([(r, c) for r in range(n) for c in range(n)], k)
        front = []
        for i, (r, c) in enumerate(seeds): lab[r][c] = i; front.append((r, c))
        while front:
            r, c = front.pop(R.randrange(len(front)))
            nb = [(r+dr, c+dc) for dr, dc in ((0,1),(1,0),(0,-1),(-1,0)) if 0 <= r+dr < n and 0 <= c+dc < n and lab[r+dr][c+dc] == -1]
            if nb:
                rr, cc = R.choice(nb); lab[rr][cc] = lab[r][c]; front.append((rr, cc)); front.append((r, c))
        sizes = [sum(row.count(i) for row in lab) for i in range(k)]
        if min(sizes) >= 2: return lab

def adj(r, c, n):
    return [(r+dr, c+dc) for dr, dc in ((0,1),(1,0),(0,-1),(-1,0)) if 0 <= r+dr < n and 0 <= c+dc < n]

class Puzzle:
    def __init__(s, R, n):
        s.n = n
        while True:
            k = {4: 3, 5: 4, 6: 5, 7: 6, 8: 7}[n]
            s.rooms = make_rooms(R, n, k); s.k = k
            s.names = R.sample(HAB, k)
            s.items = {}
            cells = [(r, c) for r in range(n) for c in range(n)]
            nb = {4: 3, 5: 5, 6: 7, 7: 10, 8: 13}[n]; no = {4: 3, 5: 4, 6: 6, 7: 8, 8: 10}[n]
            for (r, c) in R.sample(cells, nb + no)[:nb]:
                s.items[(r, c)] = R.choice(list(ITEMS_BLOQ))
            for (r, c) in R.sample([x for x in cells if x not in s.items], no):
                s.items[(r, c)] = R.choice(list(ITEMS_OK))
            s.free = [x for x in cells if s.items.get(x) not in ITEMS_BLOQ]
            sol = s.random_solution(R)
            if not sol: continue
            # sol[i] = celda de la persona i; persona n-1 es la víctima
            vr = s.rooms[sol[-1][0]][sol[-1][1]]
            same = [i for i in range(n-1) if s.rooms[sol[i][0]][sol[i][1]] == vr]
            if len(same) != 1: continue
            s.sol = sol; s.culprit = same[0]
            return

    def random_solution(s, R):
        n = s.n
        for _ in range(200):
            perm = list(range(n)); R.shuffle(perm)
            cells = [(r, perm[r]) for r in range(n)]
            if all(x in s.free for x in cells):
                R.shuffle(cells); return cells
        return None

    def room(s, cell): return s.rooms[cell[0]][cell[1]]

    def facts(s, i, cell):
        """Todas las pistas verdaderas posibles sobre la persona i en cell."""
        n = s.n; r, c = cell; F = []
        F.append(('room', s.room(cell)))
        for k in range(s.k):
            if k != s.room(cell): F.append(('notroom', k))
        it = s.items.get(cell)
        if it: F.append(('on', it))
        else: F.append(('onnothing', None))
        for it2 in set(s.items.values()):
            if any(s.items.get(a) == it2 for a in adj(r, c, n)): F.append(('next', it2))
        F.append(('row', r)); F.append(('col', c))
        if r in (0, n-1) and c in (0, n-1): F.append(('corner', None))
        if 0 < r < n-1 and 0 < c < n-1: F.append(('inner', None))
        others = [j for j in range(n) if j != i and s.room(s.sol[j]) == s.room(cell)]
        if not others and i != n-1: F.append(('alone', None))
        for j in others:
            if j != n-1 and i != n-1: F.append(('with', j))
        return F

    def holds(s, f, cell):
        n = s.n; r, c = cell; t, v = f
        if t == 'room': return s.room(cell) == v
        if t == 'notroom': return s.room(cell) != v
        if t == 'on': return s.items.get(cell) == v
        if t == 'onnothing': return cell not in s.items
        if t == 'next': return any(s.items.get(a) == v for a in adj(r, c, n))
        if t == 'row': return r == v
        if t == 'col': return c == v
        if t == 'corner': return r in (0, n-1) and c in (0, n-1)
        if t == 'inner': return 0 < r < n-1 and 0 < c < n-1
        if t in ('alone', 'with'): return True
        return False

    def count(s, clues, limit=2):
        n = s.n
        dom = [[x for x in s.free if all(s.holds(f, x) for f in clues[i])] for i in range(n)]
        order = sorted(range(n), key=lambda i: len(dom[i]))
        res = [0]; assign = {}
        def bt(j, rows, cols):
            if res[0] >= limit: return
            if j == n:
                for ii in range(n):
                    for (t, v) in clues[ii]:
                        if t == 'alone' and any(s.room(assign[jj]) == s.room(assign[ii]) for jj in range(n) if jj != ii): return
                        if t == 'with' and s.room(assign[v]) != s.room(assign[ii]): return
                vr = s.room(assign[n-1])
                if sum(1 for i in range(n-1) if s.room(assign[i]) == vr) == 1: res[0] += 1
                return
            i = order[j]
            for x in dom[i]:
                if x[0] in rows or x[1] in cols: continue
                assign[i] = x; bt(j+1, rows | {x[0]}, cols | {x[1]})
            assign.pop(i, None)
        bt(0, frozenset(), frozenset())
        return res[0]

def make(R, n):
    while True:
        P = Puzzle(R, n)
        pool = []
        for i in range(n):
            for f in P.facts(i, P.sol[i]):
                w = {'room': 3, 'notroom': 1, 'on': 3, 'onnothing': 1, 'next': 3, 'row': 1, 'col': 1, 'corner': 2, 'inner': 1, 'alone': 3, 'with': 3}[f[0]]
                pool += [(i, f)] * w
        R.shuffle(pool)
        clues = [[] for _ in range(n)]
        for (i, f) in pool:
            if f in clues[i]: continue
            clues[i].append(f)
            if P.count(clues) == 1: break
        if P.count(clues) != 1: continue
        # quitar pistas redundantes
        flat = [(i, f) for i in range(n) for f in clues[i]]; R.shuffle(flat)
        for (i, f) in flat:
            clues[i].remove(f)
            if P.count(clues) != 1: clues[i].append(f)
        for i in range(n):
            if not clues[i]:
                opts = [f for f in P.facts(i, P.sol[i]) if f[0] in ('room','on','next','corner','alone','with')] or P.facts(i, P.sol[i])
                clues[i].append(R.choice(opts))
        if sum(len(c) for c in clues) > n * 3: continue
        P.clues = clues
        return P

AVAT = ['👩‍🦰','🧔','👵','👨‍🦳','👩','🧑‍🍳','👨‍💼','👩‍🎤','🧕','👮']
ART = {'planta': 'una planta', 'estantería': 'una estantería', 'piano': 'un piano', 'caja fuerte': 'una caja fuerte',
       'silla': 'una silla', 'cama': 'una cama', 'alfombra': 'una alfombra'}
ORD = ['primera','segunda','tercera','cuarta','quinta','sexta','séptima','octava']

def frase(P, who, f, R, labels=None):
    return _frase(P, who, f, R, labels).replace(' La víctima', ' la víctima')

def _frase(P, who, f, R, labels=None):
    t, v = f
    if t == 'alone': return f'{who} era la única persona en su habitación.'
    if t == 'with': return f'{who} estaba en la misma habitación que {labels[v]}.'
    if t == 'room': return R.choice([f'{who} estaba en {art_room(P.names[v])}.', f'Alguien vio a {who} en {art_room(P.names[v])}.'])
    if t == 'notroom': return f'{who} no entró en {art_room(P.names[v])} en toda la noche.'
    if t == 'on':
        sx = 'sentada' if (who in FEM or who == 'La víctima') else 'sentado'
        return {'silla': f'{who} estaba {sx} en una silla.', 'cama': f'{who} estaba sobre una cama.',
                'alfombra': f'{who} estaba de pie sobre una alfombra.'}[v]
    if t == 'onnothing': return f'{who} no estaba sobre ningún mueble ni alfombra.'
    if t == 'next': return f'{who} estaba justo al lado de {ART[v]}.'
    if t == 'row': return f'{who} estaba en la {ORD[v]} fila.'
    if t == 'col': return f'{who} estaba en la columna {"ABCDEFGH"[v]}.'
    if t == 'corner': return f'{who} estaba en una esquina de la casa.'
    if t == 'inner': return f'{who} no tocaba ninguna pared exterior.'

def art_room(nm):
    return {'Salón':'el salón','Comedor':'el comedor','Despacho':'el despacho','Dormitorio':'el dormitorio','Baño':'el baño',
            'Vestíbulo':'el vestíbulo','Jardín':'el jardín','Ático':'el ático'}.get(nm, 'la ' + nm.lower())

def grid_html(P, cls, show=None):
    n = P.n; rows = []
    for r in range(n):
        tds = []
        for c in range(n):
            rm = P.rooms[r][c]
            b = []
            b.append('border-top:3px solid #222' if r == 0 or P.rooms[r-1][c] != rm else 'border-top:1px dashed #999')
            b.append('border-left:3px solid #222' if c == 0 or P.rooms[r][c-1] != rm else 'border-left:1px dashed #999')
            b.append('border-bottom:3px solid #222' if r == n-1 or P.rooms[r+1][c] != rm else 'border-bottom:1px dashed #999')
            b.append('border-right:3px solid #222' if c == n-1 or P.rooms[r][c+1] != rm else 'border-right:1px dashed #999')
            it = P.items.get((r, c)); icon = (ITEMS_BLOQ.get(it) or ITEMS_OK.get(it) or '') if it else ''
            first = min((rr, cc) for rr in range(n) for cc in range(n) if P.rooms[rr][cc] == rm) == (r, c)
            label = f'<span class="rl">{esc(P.names[rm])}</span>' if first else ''
            who = ''
            if show:
                for i, x in enumerate(P.sol):
                    if x == (r, c): who = f'<span class="who {"v" if i == n-1 else ("k" if i == P.culprit else "")}">{show[i][0]}</span>'
            tds.append(f'<td style="background:{COLORES[rm]};{";".join(b)}">{label}<span class="ic">{icon}</span>{who}</td>')
        rows.append(f'<tr><th>{r+1}</th>' + ''.join(tds) + '</tr>')
    head = '<tr><th></th>' + ''.join(f'<th>{"ABCDEFGH"[c]}</th>' for c in range(n)) + '</tr>'
    return f'<table class="{cls}">{head}{"".join(rows)}</table>'

def main():
    R = rng(202)
    css = """
@page { size: 200mm 250mm; margin: 0; }
* { box-sizing: border-box; }
body { margin:0; font-family:'Inter',sans-serif; color:#222; }
.pg { width:200mm; height:250mm; padding:14mm 16mm; position:relative; break-after:page; overflow:hidden; background:#fffdf8; }
.top { display:flex; justify-content:space-between; align-items:center; border-bottom:3px solid #222; padding-bottom:2mm; }
.top .n { font-size:26pt; font-weight:900; } .top .lv { font-size:9pt; letter-spacing:2px; }
.dots { color:#c0392b; font-size:13pt; letter-spacing:2px; }
h2 { font-size:15pt; margin:3mm 0 1mm; }
.intro { font-family:'Caladea',serif; font-size:10.5pt; line-height:1.4; margin:1mm 0 3mm; }
.wrap { display:flex; gap:6mm; align-items:flex-start; }
table.g { border-collapse:collapse; }
table.g th { font-size:8pt; color:#777; font-weight:600; padding:0 1mm; }
table.g td { position:relative; text-align:center; vertical-align:middle; }
.s4 td { width:24mm; height:24mm; } .s5 td { width:19.5mm; height:19.5mm; } .s6 td { width:16.5mm; height:16.5mm; } .s7 td { width:14mm; height:14mm; }
.ic { font-size:14pt; } .s4 .ic { font-size:20pt; }
.rl { position:absolute; top:0.6mm; left:1mm; font-size:6pt; font-weight:700; text-transform:uppercase; color:#444; letter-spacing:.3px; }
.who { position:absolute; inset:0; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:14pt; color:#222; }
.who.v { color:#c0392b; } .who.k { background:rgba(192,57,43,.25); }
.sus { flex:1; font-size:9pt; }
.p { display:flex; gap:2mm; margin-bottom:2.5mm; break-inside:avoid; }
.av { width:10mm; height:10mm; border-radius:50%; background:#f1e7d6; border:2px solid #222; font-size:15pt; display:flex; align-items:center; justify-content:center; font-weight:900; flex:none; }
.av.v { background:#f3c9c3; border-color:#c0392b; }
.p ul { margin:0; padding-left:4mm; } .p li { margin-bottom:.6mm; font-family:'Caladea',serif; font-size:9.5pt; }
.side { flex:1; } .notas { font-size:7pt; margin-top:3mm; } .sus2 { columns:2; column-gap:6mm; margin-top:4mm; } .nt td { width:6mm !important; height:6mm !important; background:#fff !important; } .nt .ic, .nt .rl { display:none; } .nt th { font-size:5pt !important; }
.leg { position:absolute; bottom:28mm; left:16mm; right:16mm; font-size:8pt; color:#555; margin-top:3mm; border-top:1px solid #ccc; padding-top:2mm; }
.q { position:absolute; bottom:14mm; left:16mm; right:16mm; border:2px solid #222; padding:3mm; font-weight:700; display:flex; justify-content:space-between; }
.ftr { position:absolute; bottom:6mm; left:0; right:0; text-align:center; font-size:8pt; color:#888; }
.cover { background:#c0392b; color:#fff; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.cover h1 { font-size:54pt; font-weight:900; margin:0; letter-spacing:-2px; }
.mini { display:grid; grid-template-columns:repeat(4, 22mm); gap:0; margin:10mm 0; }
.mini div { height:22mm; border:2px solid #fff; display:flex; align-items:center; justify-content:center; font-size:22pt; font-weight:900; }
.txt p, .txt li { font-family:'Caladea',serif; font-size:11pt; line-height:1.5; }
.sols { display:grid; grid-template-columns:1fr 1fr; gap:6mm; margin-top:4mm; }
.sols .c { font-size:8pt; } .sols td { width:9mm !important; height:9mm !important; } .sols .ic { font-size:8pt; } .sols .rl { display:none; } .sols .who { font-size:9pt; }
"""
    body = ['''<div class="pg cover"><div style="letter-spacing:6px;font-size:10pt">MODOLIBRO PRESENTA</div><h1>CRIMIDOKU</h1>
<div style="font-size:14pt">El sudoku donde alguien no sale con vida</div>
<div class="mini"><div>A</div><div></div><div></div><div></div><div></div><div></div><div>C</div><div></div><div></div><div>✝</div><div></div><div></div><div></div><div></div><div></div><div>B</div></div>
<div style="font-size:11pt">40 casos · de 4×4 a 7×7</div></div>''']
    body.append('''<div class="pg txt"><div class="top"><span class="n">Reglas</span><span class="lv">CÓMO SE JUEGA</span></div>
<p>Cada caso es un plano de una casa dividido en habitaciones (líneas gruesas). Debes ubicar a <b>todos los sospechosos y a la víctima</b>, uno por casilla, siguiendo estas reglas:</p>
<ol><li><b>Una persona por fila y una por columna.</b> Como en un sudoku: en cada fila y en cada columna hay exactamente una persona.</li>
<li><b>Nadie puede estar sobre un mueble que ocupa el espacio:</b> 🪴 planta, 📚 estantería, 🎹 piano o 🧰 caja fuerte.</li>
<li><b>Sí se puede estar</b> sobre 🪑 una silla (sentado), 🛏️ una cama o 🟫 una alfombra.</li>
<li><b>«Al lado de»</b> significa en una casilla vecina arriba, abajo, a la izquierda o a la derecha (no en diagonal).</li>
<li>Cada declaración de los testigos es cierta.</li></ol>
<p><b>La regla del crimen:</b> el asesino es la <b>única persona que estaba en la misma habitación que la víctima</b>. Cuando ubiques a todos, mira quién comparte habitación con la víctima: ese es el culpable. Puedes usar esta regla para razonar durante el juego.</p>
<p><b>Consejo:</b> empieza por las pistas más concretas (una habitación pequeña, un mueble único) y tacha casillas a lápiz.</p>
<p><b>Niveles:</b> casos 1-10 en 4×4 (fácil) · 11-20 en 5×5 (medio) · 21-30 en 6×6 (difícil) · 31-40 en 7×7 (experto).</p>
<div class="ftr">Crimidoku · ModoLibro</div></div>''')
    sols = []
    titles = ['La cena interrumpida','Una visita inesperada','El último invitado','La herencia del abuelo','Noche de tormenta',
              'La fiesta de compromiso','El ama de llaves','Té a las cinco','El cuadro robado','Apagón en la casa grande',
              'El cumpleaños de la tía Rosa','Juego de cartas','El baile del sábado','La partida de ajedrez','Visita del notario',
              'El chef desaparecido','Silencio en la biblioteca','El retrato del capitán','La llave de plata','Velada musical',
              'El testamento escondido','La reunión de antiguos alumnos','Un invitado de más','La última función','El reloj de pie',
              'Té con veneno','La casa del lago','Fin de semana en el campo','El aniversario','La noche de los disfraces',
              'El coleccionista','La subasta privada','El crucero de lujo','La mansión del acantilado','El hotel cerrado',
              'El tren detenido','El castillo en la niebla','El último brindis','La cripta familiar','El caso final']
    for k in range(40):
        n = 4 + k // 10
        P = make(R, n)
        ppl = R.sample(NOMBRES, n - 1)
        vic = R.choice(['Víctima'])
        labels = [p for p in ppl] + ['Víctima']
        letters = [p[0] for p in ppl]
        # evitar iniciales repetidas
        while len(set(letters)) < len(letters):
            ppl = R.sample(NOMBRES, n - 1); letters = [p[0] for p in ppl]
        labels = ppl + ['Víctima']
        items_txt = sorted(set(P.items.values()))
        sus = []
        for i in range(n):
            nm = labels[i] if i < n-1 else 'La víctima'
            lis = ''.join(f'<li>{esc(frase(P, nm, f, R, labels))}</li>' for f in P.clues[i]) or '<li><i>Sin declaraciones.</i></li>'
            av = '💀' if i == n-1 else AVAT[i % len(AVAT)]
            sus.append(f'<div class="p"><div class="av {"v" if i == n-1 else ""}">{av}</div><div><b>{esc(labels[i] if i < n-1 else "La víctima")}</b><ul>{lis}</ul></div></div>')
        dots = '●' * (k // 10 + 1) + '○' * (3 - k // 10)
        vname = R.choice(VICTIMAS); vname = vname[0].upper() + vname[1:]
        intro = f'{vname} apareció sin vida en la casa. Había {n-1} personas más. Cada una dejó su declaración.'
        layout = 'wrap' if n <= 5 else ''
        body.append(f'''<div class="pg"><div class="top"><span class="n">Caso {k+1}</span><span class="dots">{dots}</span></div>
<h2>{esc(titles[k])}</h2><div class="intro">{esc(intro)}</div>
<div class="wrap">{grid_html(P, "g s"+str(n))}<div class="side">{(''.join(sus)) if n <= 5 else ''}<div class="notas"><b>BORRADOR</b>{grid_html(P, "g nt")}</div></div></div>
{('<div class="sus2">' + ''.join(sus) + '</div>') if n > 5 else ''}
<div class="leg">Se puede estar en: 🪑 silla · 🛏️ cama · 🟫 alfombra &nbsp;|&nbsp; No se puede estar en: 🪴 planta · 📚 estantería · 🎹 piano · 🧰 caja fuerte &nbsp;|&nbsp; «Al lado» = arriba, abajo, izquierda o derecha.</div>
<div class="q"><span>¿Quién es el asesino?</span><span>______________________</span></div>
<div class="ftr">Crimidoku · {k+1}</div></div>''')
        sols.append(f'<div class="c"><b>Caso {k+1}.</b> Asesino: <b>{esc(labels[P.culprit])}</b>{grid_html(P, "g", labels)}</div>')
    for i in range(0, 40, 4):
        body.append(f'<div class="pg"><div class="top"><span class="n">Soluciones</span><span class="lv">CASOS {i+1}–{i+4}</span></div>'
                    f'<p style="font-size:9pt">La víctima aparece en rojo; la casilla del asesino, sombreada.</p><div class="sols">{"".join(sols[i:i+4])}</div><div class="ftr">Crimidoku · Soluciones</div></div>')
    build('02-Crimidoku', 'Crimidoku', css, ''.join(body))

if __name__ == '__main__':
    main()
