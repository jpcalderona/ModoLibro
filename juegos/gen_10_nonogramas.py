"""Libro 10: Nonogramas forenses. La imagen oculta es la prueba que delata al culpable."""
from common import *
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache

FONT = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
OBJ = [('🔪','un cuchillo'),('🔑','una llave'),('🔫','una pistola de agua'),('🔨','un martillo'),('🪓','un hacha'),('✂️','unas tijeras'),
       ('🍷','una copa de vino'),('☕','una taza de café'),('🎩','un sombrero de copa'),('👓','unas gafas'),('🌂','un paraguas'),('⏰','un despertador'),
       ('💍','un anillo'),('📱','un teléfono'),('🔦','una linterna'),('🕯️','una vela'),('🧪','un frasco'),('💊','una pastilla'),('🎻','un violín'),
       ('⚓','un ancla'),('🗝️','una llave antigua'),('🎲','un dado'),('♟️','un peón de ajedrez'),('🦴','un hueso'),('🐾','unas huellas de animal'),
       ('👞','un zapato'),('🧤','unos guantes'),('🪥','un cepillo de dientes'),('📷','una cámara'),('🎸','una guitarra'),('🔔','una campana'),
       ('💼','un maletín'),('🧲','un imán'),('🪝','un gancho'),('⛏️','un pico'),('🔧','una llave inglesa'),('🪚','un serrucho'),('🏺','una vasija'),
       ('🍎','una manzana'),('🐟','un pez'),('🦜','un loro'),('🕷️','una araña'),('🐍','una serpiente'),('🌹','una rosa'),('🍄','una seta')]

def bitmap(emoji, n):
    im = Image.new('RGBA', (140, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((5, 5), emoji, font=FONT, embedded_color=True)
    bb = im.getbbox(); im = im.crop(bb)
    w, h = im.size; s = max(w, h)
    sq = Image.new('RGBA', (s, s), (0, 0, 0, 0)); sq.paste(im, ((s-w)//2, (s-h)//2))
    sm = sq.resize((n, n), Image.LANCZOS)
    return [[1 if sm.getpixel((x, y))[3] > 110 else 0 for x in range(n)] for y in range(n)]

BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def glyph(txt, n):
    f = ImageFont.truetype(BOLD, 200)
    im = Image.new('L', (600, 300), 0); d = ImageDraw.Draw(im); d.text((10, 10), txt, font=f, fill=255)
    im = im.crop(im.getbbox()); w, h = im.size
    pad = 1; inner = n - 2*pad
    sc = min(inner / w, inner / h); nw, nh = max(1, round(w*sc)), max(1, round(h*sc))
    im = im.resize((nw, nh), Image.LANCZOS)
    out = [[0]*n for _ in range(n)]
    ox, oy = (n - nw)//2, (n - nh)//2
    for y in range(nh):
        for x in range(nw):
            if im.getpixel((x, y)) > 120: out[oy+y][ox+x] = 1
    return out

def clues(line):
    out = []; c = 0
    for v in line:
        if v: c += 1
        elif c: out.append(c); c = 0
    if c: out.append(c)
    return out or [0]

def line_solve(cl, cur):
    n = len(cur); cl = [x for x in cl if x]
    @lru_cache(None)
    def ok(i, j):
        # ¿se pueden colocar los bloques j.. desde la posición i?
        if j == len(cl): return all(cur[k] != 1 for k in range(i, n))
        b = cl[j]; res = False
        for s in range(i, n - b + 1):
            if any(cur[k] == 1 for k in range(i, s)): break
            if all(cur[k] != 0 for k in range(s, s+b)) and (s+b == n or cur[s+b] != 1):
                if ok(min(n, s+b+1), j+1): return True
        return False
    can1 = [False]*n; can0 = [False]*n
    @lru_cache(None)
    def walk(i, j):
        if j == len(cl):
            if all(cur[k] != 1 for k in range(i, n)):
                for k in range(i, n): can0[k] = True
                return True
            return False
        b = cl[j]; any_ok = False
        for s in range(i, n - b + 1):
            if any(cur[k] == 1 for k in range(i, s)): break
            if all(cur[k] != 0 for k in range(s, s+b)) and (s+b == n or cur[s+b] != 1):
                if walk(min(n, s+b+1), j+1):
                    any_ok = True
                    for k in range(i, s): can0[k] = True
                    for k in range(s, s+b): can1[k] = True
                    if s+b < n: can0[s+b] = True
        return any_ok
    if not walk(0, 0): return None
    return [1 if can1[k] and not can0[k] else 0 if can0[k] and not can1[k] else cur[k] for k in range(n)]

def solvable(rows, cols, n):
    G = [[-1]*n for _ in range(n)]
    changed = True
    while changed:
        changed = False
        for r in range(n):
            new = line_solve(tuple(rows[r]), tuple(G[r]))
            if new is None: return False
            if new != G[r]: G[r] = new; changed = True
        for c in range(n):
            col = tuple(G[r][c] for r in range(n))
            new = line_solve(tuple(cols[c]), col)
            if new is None: return False
            if list(new) != list(col):
                for r in range(n): G[r][c] = new[r]
                changed = True
    return all(v != -1 for row in G for v in row)

def grid_html(bm, rows, cols, n, cell, show):
    mr = max(len(r) for r in rows); mc = max(len(c) for c in cols)
    h = '<table class="nn">'
    for i in range(mc):
        h += '<tr>' + '<td class="e"></td>' * mr
        for c in range(n):
            col = cols[c]; k = i - (mc - len(col))
            thick = ' tl' if c % 5 == 0 else ''
            h += f'<td class="ch{thick}">{col[k] if k >= 0 and col[k] else ""}</td>'
        h += '</tr>'
    for r in range(n):
        row = rows[r]
        h += '<tr>' + ''.join(f'<td class="rh">{row[i-(mr-len(row))] if i-(mr-len(row)) >= 0 and row[i-(mr-len(row))] else ""}</td>' for i in range(mr))
        for c in range(n):
            cls = 'g' + (' tl' if c % 5 == 0 else '') + (' tt' if r % 5 == 0 else '') + (' f' if show and bm[r][c] else '')
            h += f'<td class="{cls}"></td>'
        h += '</tr>'
    return h + '</table>'

def main():
    R = rng(1010)
    css = """
@page { size: A4; margin:0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'Inter',sans-serif; color:#0e2a2a; }
.pg { width:210mm; height:297mm; padding:13mm; position:relative; break-after:page; overflow:hidden; background:#f0f7f6; }
.n { font-size:9pt; letter-spacing:3px; font-weight:800; color:#0f7c74; }
h1 { font-size:19pt; margin:1mm 0 2mm; }
p { font-family:'Charter',serif; font-size:10.5pt; line-height:1.45; margin:0 0 2mm; }
.sus { display:grid; grid-template-columns:1fr 1fr; gap:1mm 6mm; font-size:9.5pt; margin:2mm 0 3mm; font-family:'Charter',serif; }
table.nn { border-collapse:collapse; margin:2mm auto; }
table.nn td { padding:0; text-align:center; font-size:7.5pt; font-weight:600; }
.s10 td { width:9mm; height:9mm; font-size:9pt; } .s15 td { width:7.2mm; height:7.2mm; } .s20 td { width:6mm; height:6mm; font-size:6.5pt; }
td.g { border:.6px solid #9fbfbc; background:#fff; } td.tl { border-left:1.8px solid #0e2a2a; } td.tt { border-top:1.8px solid #0e2a2a; }
td.ch { vertical-align:bottom; background:#dceeed; } td.rh { text-align:right; padding-right:1mm; background:#dceeed; }
td.f { background:#0e2a2a; }
.q { border-top:2px solid #0e2a2a; padding-top:2mm; font-weight:800; margin-top:3mm; }
.ft { position:absolute; bottom:6mm; left:0; right:0; text-align:center; font-size:7.5pt; color:#7a9; }
.cover { background:#0e2a2a; color:#f0f7f6; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.cover h1 { font-size:42pt; margin:0; }
.sols { display:grid; grid-template-columns:1fr 1fr 1fr; gap:4mm; } .sols table.nn td { width:2.6mm !important; height:2.6mm !important; font-size:0; } .sols .c { font-size:8pt; }
.sols td.ch, .sols td.rh, .sols td.e { display:none; }
"""
    body = ['<div class="pg cover"><div class="n" style="color:#7fd6cf">MODOLIBRO · LABORATORIO FORENSE</div><h1>NONOGRAMAS<br>FORENSES</h1><p style="color:#f0f7f6;font-size:13pt;margin-top:6mm">Pinta las casillas. Revela la prueba.<br>Atrapa al culpable.</p><p style="color:#7fd6cf;margin-top:14mm">45 casos · 10×10, 15×15 y 20×20</p></div>']
    body.append('''<div class="pg"><div class="n">INSTRUCCIONES</div><h1>Cómo se resuelve un nonograma</h1>
<p>Cada número indica un grupo de casillas pintadas seguidas en esa fila (a la izquierda) o en esa columna (arriba). Si una fila dice <b>3 1</b>, hay un grupo de tres casillas pintadas, al menos una casilla en blanco y después una casilla pintada, en ese orden. Una fila o columna sin números queda totalmente en blanco.</p>
<p>Marca con un punto las casillas que seguro quedan en blanco. Empieza por los números grandes: en una fila de 10 casillas, un <b>8</b> obliga a pintar las seis del centro.</p>
<p>Todos los nonogramas de este libro se resuelven <b>solo con lógica</b>, sin adivinar. Lo comprobamos uno por uno.</p>
<p><b>El caso:</b> la imagen que aparece es una prueba borrosa que el laboratorio logró reconstruir: un número de taquilla, la inicial de un pañuelo o un número de habitación. Compárala con los datos de los sospechosos y encontrarás al culpable.</p>
<div class="ft">Nonogramas forenses · ModoLibro</div></div>''')
    plan = [10]*15 + [15]*18 + [20]*12
    sols = []
    LETRAS = 'ABCDEFGHIJKLMNOPRSTUVZ'
    for k, n in enumerate(plan):
        people = R.sample(NOMBRES, 6)
        while True:
            if n == 10:
                vals = R.sample(range(1, 10), 6); culp = R.randrange(6); txt = str(vals[culp])
                attr = [f'taquilla {v}' for v in vals]; prueba = 'el número de la taquilla donde se escondió el arma'
            elif n == 15:
                while len({p[0] for p in people}) < 6: people = R.sample(NOMBRES, 6)
                culp = R.randrange(6); txt = people[culp][0]
                attr = ['' for _ in people]; prueba = 'la inicial bordada en el pañuelo encontrado junto a la víctima'
            else:
                vals = R.sample(range(10, 100), 6); culp = R.randrange(6); txt = str(vals[culp])
                attr = [f'habitación {v}' for v in vals]; prueba = 'el número de la habitación desde donde se hizo la llamada'
            bm = glyph(txt, n)
            rows = [clues(r) for r in bm]; cols = [clues([bm[r][c] for r in range(n)]) for c in range(n)]
            if solvable(rows, cols, n): break
        sus = ''.join(f'<div><b>{esc(p)}</b>{": " + esc(a) if a else ""}</div>' for p, a in zip(people, attr))
        vic = R.choice(VICTIMAS); lugar = R.choice(ESCENARIOS)
        body.append(f'''<div class="pg"><div class="n">CASO {k+1:02d} · {n}×{n}</div><h1>{esc(vic[0].upper()+vic[1:])} · {esc(lugar)}</h1>
<p>El laboratorio reconstruyó una prueba borrosa: <b>{prueba}</b>. Resuelve el nonograma para verla. Los sospechosos:</p><div class="sus">{sus}</div>
{grid_html(bm, rows, cols, n, 0, False).replace('class="nn"', f'class="nn s{n}"')}
<div class="q">La prueba muestra ________ · El culpable es ____________________</div><div class="ft">— {k+1} —</div></div>''')
        sols.append(f'<div class="c"><b>{k+1}.</b> «{esc(txt)}» → <b>{esc(people[culp])}</b>{grid_html(bm, rows, cols, n, 0, True)}</div>')
    for i in range(0, len(sols), 12):
        body.append(f'<div class="pg"><div class="n">SOLUCIONES</div><div class="sols" style="margin-top:4mm">{"".join(sols[i:i+12])}</div><div class="ft">Soluciones</div></div>')
    build('10-Nonogramas-forenses', 'Nonogramas forenses', css, ''.join(body))

if __name__ == '__main__':
    main()
