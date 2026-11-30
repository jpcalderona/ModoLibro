"""Libro 12: Sudoku del crimen. Las casillas sombreadas dan el número de habitación del culpable."""
from common import *

def full(R):
    G = [[0]*9 for _ in range(9)]
    def ok(r, c, v):
        if v in G[r]: return False
        if any(G[i][c] == v for i in range(9)): return False
        br, bc = r//3*3, c//3*3
        return all(G[br+i][bc+j] != v for i in range(3) for j in range(3))
    def bt(i):
        if i == 81: return True
        r, c = divmod(i, 9); vs = list(range(1, 10)); R.shuffle(vs)
        for v in vs:
            if ok(r, c, v):
                G[r][c] = v
                if bt(i+1): return True
                G[r][c] = 0
        return False
    bt(0); return G

def count(G, limit=2):
    G = [row[:] for row in G]
    rows = [set(r) for r in G]; cols = [set(G[r][c] for r in range(9)) for c in range(9)]
    box = [set(G[r][c] for r in range(b//3*3, b//3*3+3) for c in range(b%3*3, b%3*3+3)) for b in range(9)]
    empt = [(r, c) for r in range(9) for c in range(9) if G[r][c] == 0]
    n = [0]
    def bt():
        if n[0] >= limit: return
        best = None; bo = None
        for (r, c) in empt:
            if G[r][c]: continue
            o = [v for v in range(1, 10) if v not in rows[r] and v not in cols[c] and v not in box[r//3*3 + c//3]]
            if best is None or len(o) < len(bo): best, bo = (r, c), o
            if len(o) <= 1: break
        if best is None: n[0] += 1; return
        r, c = best; b = r//3*3 + c//3
        for v in bo:
            G[r][c] = v; rows[r].add(v); cols[c].add(v); box[b].add(v)
            bt()
            G[r][c] = 0; rows[r].discard(v); cols[c].discard(v); box[b].discard(v)
    bt(); return n[0]

def puzzle(R, givens):
    S = full(R); P = [row[:] for row in S]
    cells = [(r, c) for r in range(9) for c in range(9)]; R.shuffle(cells)
    filled = 81
    for (r, c) in cells:
        if filled <= givens: break
        v = P[r][c]; P[r][c] = 0
        if count(P) != 1: P[r][c] = v
        else: filled -= 1
    return S, P, filled

def table(P, marks, S=None, cls='sd'):
    h = f'<table class="{cls}">'
    for r in range(9):
        h += '<tr>'
        for c in range(9):
            b = []
            if c % 3 == 0: b.append('bl')
            if r % 3 == 0: b.append('bt')
            if c == 8: b.append('br')
            if r == 8: b.append('bb')
            m = (r, c) in marks
            v = P[r][c] or (S[r][c] if S else '')
            given = P[r][c] != 0
            h += f'<td class="{" ".join(b)}{" mk" if m else ""}{" gv" if given else ""}">{v if v else ""}{f"<i>{marks.index((r, c))+1}</i>" if m else ""}</td>'
        h += '</tr>'
    return h + '</table>'

INTROS = ['A medianoche alguien entró en la habitación de {v}. El número de la habitación del culpable quedó anotado en el registro, en clave.',
 'Encontraron a {v} sin conocimiento en el pasillo. El portero vio salir a alguien de una habitación, pero solo recuerda que el número estaba escondido en este sudoku.',
 'La caja fuerte de {v} fue vaciada durante la cena. El ladrón dejó un sudoku a medio hacer en el ascensor. ¿Una firma?',
 'Alguien puso veneno en la cena de {v}. El servicio de habitaciones registró el pedido... con el número cifrado.',
 'Las cámaras fallaron justo cuando atacaron a {v}. Solo quedó este sudoku en la libreta del vigilante.']

def main():
    R = rng(1212)
    css = """
@page { size: 8.5in 11in; margin:0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'Inter',sans-serif; color:#1d2b1f; }
.pg { width:8.5in; height:11in; padding:15mm; position:relative; break-after:page; overflow:hidden; background:#fbfaf3; }
.n { font-size:9pt; letter-spacing:3px; font-weight:800; color:#8a5a00; }
h1 { font-size:20pt; margin:1mm 0 2mm; }
p { font-family:'Charter',serif; font-size:11pt; line-height:1.45; margin:0 0 2mm; }
table.sd { border-collapse:collapse; margin:6mm auto; }
table.sd td { width:15mm; height:15mm; border:1px solid #9a9a8a; text-align:center; font-size:20pt; position:relative; font-family:'Charter',serif; }
td.bl { border-left:2.5px solid #1d2b1f !important; } td.bt { border-top:2.5px solid #1d2b1f !important; } td.br { border-right:2.5px solid #1d2b1f !important; } td.bb { border-bottom:2.5px solid #1d2b1f !important; }
td.gv { font-weight:700; font-family:'Inter',sans-serif; } td.mk { background:#f5d77a; }
td i { position:absolute; top:.5mm; left:1mm; font-size:7pt; font-style:normal; color:#8a5a00; font-family:'Inter'; }
.rooms { display:grid; grid-template-columns:repeat(3, 1fr); gap:1.5mm 5mm; font-size:10pt; border:1.5px solid #1d2b1f; padding:3mm; font-family:'Charter',serif; }
.q { margin-top:4mm; font-weight:800; }
.ft { position:absolute; bottom:7mm; left:0; right:0; text-align:center; font-size:8pt; color:#998; }
.cover { background:#1d2b1f; color:#fbfaf3; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.cover h1 { font-size:48pt; margin:0; }
.sols { display:grid; grid-template-columns:1fr 1fr 1fr; gap:5mm; } .sols table.sd { margin:1mm 0; } .sols table.sd td { width:5.6mm; height:5.6mm; font-size:7.5pt; } .sols td i { display:none; } .sols .c { font-size:8.5pt; }
"""
    body = ['<div class="pg cover"><div class="n" style="color:#f5d77a">MODOLIBRO</div><h1>SUDOKU<br>DEL CRIMEN</h1><p style="color:#fbfaf3;font-size:13pt;margin-top:6mm">Completa el sudoku. Lee las casillas doradas.<br>Llama a la puerta del culpable.</p><p style="color:#f5d77a;margin-top:14mm">60 casos · 4 niveles</p></div>']
    body.append('''<div class="pg"><div class="n">REGLAS</div><h1>Cómo se juega</h1>
<p>Completa la cuadrícula para que cada fila, cada columna y cada bloque de 3×3 tenga los números del 1 al 9 sin repetir. Cada sudoku tiene una única solución.</p>
<p>Tres casillas están pintadas de dorado y numeradas ①, ② y ③. Cuando termines, lee sus números en ese orden: forman un <b>número de habitación de tres cifras</b>.</p>
<p>Debajo de cada sudoku está la lista del hotel: qué huésped dormía en cada habitación. El que ocupa la habitación que descubriste es el culpable.</p>
<p><b>Niveles:</b> 1-15 fácil (38 pistas) · 16-30 medio (32) · 31-45 difícil (28) · 46-60 experto (lo mínimo posible).</p>
<div class="ft">Sudoku del crimen · ModoLibro</div></div>''')
    sols = []
    for k in range(60):
        givens = [38, 32, 28, 24][k // 15]
        S, P, got = puzzle(R, givens)
        empties = [(r, c) for r in range(9) for c in range(9) if P[r][c] == 0]
        marks = R.sample(empties, 3)
        room = ''.join(str(S[r][c]) for r, c in marks)
        people = R.sample(NOMBRES, 9)
        rooms = set([room])
        while len(rooms) < 9: rooms.add(''.join(R.sample('123456789', 3)))
        rooms = sorted(rooms)
        R.shuffle(people)
        lst = ''.join(f'<div>Hab. <b>{rm}</b> · {esc(p)}</div>' for rm, p in zip(rooms, people))
        culp = people[rooms.index(room)]
        lugar = R.choice(ESCENARIOS); vic = R.choice(VICTIMAS)
        body.append(f'''<div class="pg"><div class="n">CASO {k+1:02d} · NIVEL {k//15+1}</div><h1>Noche en {esc(lugar)}</h1>
<p>{esc(R.choice(INTROS).format(v=vic))}</p>
{table(P, marks)}<div class="rooms">{lst}</div><div class="q">Habitación ① ② ③: ______ · Culpable: ____________________</div><div class="ft">— {k+1} —</div></div>''')
        sols.append(f'<div class="c"><b>{k+1}.</b> Hab. {room} → <b>{esc(culp)}</b>{table(P, marks, S)}</div>')
    for i in range(0, 60, 9):
        body.append(f'<div class="pg"><div class="n">SOLUCIONES</div><div class="sols" style="margin-top:4mm">{"".join(sols[i:i+9])}</div><div class="ft">Soluciones</div></div>')
    build('12-Sudoku-del-crimen', 'Sudoku del crimen', css, ''.join(body))

if __name__ == '__main__':
    main()
