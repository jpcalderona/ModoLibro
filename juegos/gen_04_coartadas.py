"""Libro 4: Coartadas cruzadas. Problemas de lógica tipo tabla con solución única."""
from common import *
import itertools

CATS = {
 'lugar': dict(t='Lugar', v=['el patio','la sala','la terraza','la cocina','el jardín','el ático','la bodega'], ord=False),
 'bebida': dict(t='Bebida', v=['té','café','limonada','chocolate','agua mineral','jugo de naranja','infusión'], ord=False),
 'objeto': dict(t='Objeto', v=['un paraguas','una linterna','un libro','unos guantes','una libreta','un reloj','una llave'], ord=False),
 'abrigo': dict(t='Abrigo', v=['rojo','azul','verde','negro','gris','marrón','amarillo'], ord=False),
 'postre': dict(t='Postre', v=['flan','tarta de queso','helado','galletas','fruta','bizcocho','arroz con leche'], ord=False),
 'hora': dict(t='Hora de llegada', v=['19:00','19:15','19:30','19:45','20:00','20:15','20:30'], ord=True),
 'silla': dict(t='Asiento', v=['silla 1','silla 2','silla 3','silla 4','silla 5','silla 6','silla 7'], ord=True),
}

def item_name(it):
    return it[1] if it[0] == 'p' else it[2]

class Case:
    def __init__(s, R, k, cats, people):
        s.k = k; s.cats = cats; s.people = people
        s.vals = {c: R.sample(CATS[c]['v'][:k] if CATS[c]['ord'] else CATS[c]['v'], k) for c in cats}
        for c in cats:
            if CATS[c]['ord']: s.vals[c] = CATS[c]['v'][:k]
        s.sol = tuple(tuple(R.sample(range(k), k)) for _ in cats)  # sol[ci][persona] = índice de valor

    def who(s, A, it):
        if it[0] == 'p': return it[1]
        ci = s.cats.index(it[1]); return A[ci].index(it[3])

    def pos(s, A, ci, it):
        p = s.who(A, it); return A[ci][p]

    def holds(s, A, cl):
        t = cl[0]
        if t == 'eq': return s.who(A, cl[1]) == s.who(A, cl[2])
        if t == 'neq': return s.who(A, cl[1]) != s.who(A, cl[2])
        if t == 'or': return s.who(A, cl[1]) in (s.who(A, cl[2]), s.who(A, cl[3]))
        if t == 'before': return s.pos(A, cl[3], cl[1]) < s.pos(A, cl[3], cl[2])
        if t == 'next': return s.pos(A, cl[3], cl[2]) == s.pos(A, cl[3], cl[1]) + 1
        if t == 'adj': return abs(s.pos(A, cl[3], cl[2]) - s.pos(A, cl[3], cl[1])) == 1
        if t == 'notedge': return 0 < s.pos(A, cl[2], cl[1]) < s.k - 1

    def items(s):
        its = [('p', i, s.people[i]) for i in range(s.k)]
        for c in s.cats:
            its += [('v', c, s.vals[c][j], j) for j in range(s.k)]
        return its

    def candidates(s, R):
        A = s.sol; its = s.items(); out = []
        for _ in range(400):
            a, b = R.sample(its, 2)
            if a[0] == 'p' and b[0] == 'p': continue
            if a[0] == 'v' and b[0] == 'v' and a[1] == b[1]: continue
            same = s.who(A, a) == s.who(A, b)
            out.append(('eq', a, b) if (same and R.random() < 0.6) else ('neq', a, b))
            if not same and R.random() < 0.35:
                # «a es b o c» con c el verdadero
                if b[0] == 'v':
                    ci = s.cats.index(b[1]); trueval = A[ci][s.who(A, a)]
                    c = ('v', b[1], s.vals[b[1]][trueval], trueval)
                    if c != b and a[0] != 'v' or (a[0] == 'v' and a[1] != b[1]):
                        out.append(('or', a, b, c) if R.random() < .5 else ('or', a, c, b))
            for ci, c in enumerate(s.cats):
                if CATS[c]['ord'] and not (a[0] == 'v' and a[1] == c) and not (b[0] == 'v' and b[1] == c):
                    pa, pb = s.pos(A, ci, a), s.pos(A, ci, b)
                    if pa != pb:
                        x, y = (a, b) if pa < pb else (b, a)
                        dd = abs(pa - pb)
                        out.append(('next', x, y, ci) if dd == 1 and R.random() < .5 else ('before', x, y, ci))
                        if dd == 1: out.append(('adj', x, y, ci))
                    if 0 < pa < s.k - 1: out.append(('notedge', a, ci))
        return [c for c in out if s.holds(A, c)]

def all_assign(k, m):
    perms = list(itertools.permutations(range(k)))
    return [tuple(p) for p in itertools.product(perms, repeat=m)]

ALLC = {}
def solve_count(case, clues, pool=None):
    pool = pool if pool is not None else ALLC[(case.k, len(case.cats))]
    return [A for A in pool if all(case.holds(A, c) for c in clues)]

def make(R, k, m, people):
    while True:
        cats = R.sample(list(CATS), m)
        if sum(CATS[c]['ord'] for c in cats) > 1: continue
        C = Case(R, k, cats, people)
        cand = C.candidates(R); R.shuffle(cand)
        pool = ALLC[(k, m)]; clues = []
        for cl in cand:
            new = [A for A in pool if C.holds(A, cl)]
            if len(new) < len(pool):
                clues.append(cl); pool = new
            if len(pool) == 1: break
        if len(pool) != 1 or pool[0] != C.sol: continue
        # quitar redundantes
        for cl in list(clues):
            rest = [c for c in clues if c is not cl]
            if len(solve_count(C, rest)) == 1: clues = rest
        if len(clues) > {3: 5, 4: 9, 5: 12, 6: 14}[k]: continue
        C.clues = clues
        return C

def frase(C, cl):
    def n(it, start=False):
        if it[0] == 'p': return it[1] and C.people[it[1]] if False else it[2]
        c, v = it[1], it[2]
        base = {'lugar': f'quien estuvo en {v}', 'bebida': f'quien tomó {v}', 'objeto': f'quien llevaba {v}',
                'abrigo': f'quien vestía el abrigo {v}', 'postre': f'quien comió {v}', 'hora': f'quien llegó a las {v}',
                'silla': f'quien ocupó la {v}'}[c]
        return base[0].upper() + base[1:] if start else base
    def pred(it):
        c, v = it[1], it[2]
        return {'lugar': f'estuvo en {v}', 'bebida': f'tomó {v}', 'objeto': f'llevaba {v}', 'abrigo': f'vestía el abrigo {v}',
                'postre': f'comió {v}', 'hora': f'llegó a las {v}', 'silla': f'ocupó la {v}'}[c]
    t = cl[0]
    if t in ('eq', 'neq'):
        a, b = cl[1], cl[2]
        if b[0] == 'p': a, b = b, a
        if a[0] == 'p':
            return f'{a[2]} {"" if t == "eq" else "no "}{pred(b)}.'
        return f'{n(a, True)} {"también" if t == "eq" else "no"} {pred(b)}.'
    if t == 'or':
        a, b, c = cl[1], cl[2], cl[3]
        x = a[2] if a[0] == 'p' else n(a, True)
        if b[0] == 'p': return f'{x} es {b[2]} o {c[2]}.'
        return f'{x} {pred(b)} o {pred(c).split(" ", 1)[1] if b[1] == c[1] else pred(c)}.'
    if t in ('before', 'next', 'adj'):
        ci = cl[3]; cat = C.cats[ci]
        a, b = cl[1], cl[2]
        xa = a[2] if a[0] == 'p' else n(a, True)
        xb = b[2] if b[0] == 'p' else n(b)
        if cat == 'hora':
            return {'before': f'{xa} llegó antes que {xb}.', 'next': f'{xa} llegó justo antes que {xb}.',
                    'adj': f'{xa} y {xb} llegaron uno justo después del otro.'}[t]
        return {'before': f'{xa} se sentó a la izquierda (número menor) que {xb}.', 'next': f'{xa} se sentó justo a la izquierda de {xb}, en sillas contiguas.',
                'adj': f'{xa} y {xb} se sentaron en sillas contiguas.'}[t]
    if t == 'notedge':
        a = cl[1]; xa = a[2] if a[0] == 'p' else n(a, True)
        cat = C.cats[cl[2]]
        return f'{xa} no llegó ni el primero ni el último.' if cat == 'hora' else f'{xa} no se sentó en ninguna de las sillas de los extremos.'

DATOS = {'lugar': 'Había barro de {v} en la escena.', 'bebida': 'En la escena quedó una taza con restos de {v}.',
         'objeto': 'Junto a la víctima apareció {v} que no era suyo.', 'abrigo': 'Una testigo vio huir a alguien con un abrigo {v}.',
         'postre': 'Encontraron migas de {v} junto a la caja fuerte.', 'hora': 'La cámara del portal registró al culpable entrando a las {v}.',
         'silla': 'El arma estaba escondida bajo la {v}.'}
TIT = ['La receta del abuelo','El collar de la cena','Robo en la pensión','La fiesta del pueblo','El cumpleaños','Una cena de gala',
 'La última función','El club de lectura','La boda','El velorio','Partida de bingo','El concierto','Noche de chocolate','La reunión de vecinos',
 'El viaje en tren','La subasta','El retiro de yoga','El campamento','La herencia','El examen robado','La tómbola','El torneo de ajedrez',
 'La fiesta sorpresa','El picnic','El crucero','El museo de cera','La feria del libro','La exposición canina','El estreno','La degustación',
 'El club de golf','El karaoke','La cata de vinos','El baile de primavera','La regata','La carrera de sacos','La procesión','El mercadillo',
 'El festival de cine','La final de fútbol','La gala benéfica','El sorteo','El funeral','El maratón','La reunión secreta','El último tren',
 'El hotel cerrado','El baile de máscaras','La noche de bodas','La última coartada']

def main():
    R = rng(404)
    for k, m in [(3, 2), (4, 2), (4, 3), (5, 2), (5, 3)]:
        if (k, m) != (5, 3): ALLC[(k, m)] = all_assign(k, m)
    levels = [(3, 2)]*8 + [(4, 2)]*12 + [(4, 3)]*12 + [(5, 2)]*10 + [(4, 3)]*8
    dif = [1]*8 + [2]*12 + [3]*12 + [4]*10 + [5]*8
    css = """
@page { size: A5; margin: 0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'Charter','Bitstream Charter',serif; color:#222; }
.pg { width:148mm; height:210mm; padding:12mm 12mm 14mm 16mm; position:relative; break-after:page; overflow:hidden;
  background: repeating-linear-gradient(#fdfcf7 0 6.9mm, #d9e3ee 6.9mm 7mm); }
.pg:before { content:''; position:absolute; left:11mm; top:0; bottom:0; border-left:1.5px solid #e4a3a3; }
.h { font-family:'Inter',sans-serif; font-size:8pt; letter-spacing:2px; color:#2d5f8b; font-weight:700; }
h1 { font-family:'Inter',sans-serif; font-size:17pt; margin:1mm 0 2mm; }
.d { color:#2d5f8b; }
p { margin:0 0 2mm; line-height:1.4; font-size:10pt; }
.dato { background:#fff3b0; padding:2mm 3mm; transform:rotate(-1deg); box-shadow:1px 1px 3px rgba(0,0,0,.2); margin:3mm 0; font-size:9.5pt; }
ol { margin:1mm 0 2mm; padding-left:5mm; font-size:9.8pt; line-height:1.4; }
.qq { font-family:'Inter',sans-serif; font-weight:800; color:#a33; margin:2mm 0; }
table.t { border-collapse:collapse; font-size:7.5pt; font-family:'Inter',sans-serif; background:#fff; }
table.t td, table.t th { border:1px solid #888; padding:0 1mm; height:5.2mm; }
table.t th { background:#eef3f8; font-weight:600; }
table.t th.r { writing-mode:vertical-rl; transform:rotate(180deg); height:22mm; padding:1mm 0; width:5.2mm; text-align:left; }
table.t td { width:5.2mm; } table.t .sep { border-left:2.5px solid #222; }
.ftr { position:absolute; bottom:5mm; left:0; right:0; text-align:center; font-size:7.5pt; color:#777; font-family:'Inter',sans-serif; }
.cover { background:#2d5f8b; color:#fff; display:flex; flex-direction:column; justify-content:center; padding:16mm; }
.cover:before { display:none; }
.cover h1 { font-size:36pt; line-height:1; margin:0 0 4mm; }
.sol { font-size:8.5pt; margin-bottom:3mm; } .sol table { border-collapse:collapse; } .sol td { border:1px solid #aaa; padding:.5mm 1.5mm; font-family:'Inter',sans-serif; font-size:7.5pt; background:#fff; }
"""
    body = ['<div class="pg cover"><div class="h" style="color:#cfe0ef">MODOLIBRO</div><h1>Coartadas<br>cruzadas</h1><p style="font-size:12pt">50 casos de lógica para resolver con lápiz y tabla.</p><p style="font-size:30pt;margin-top:20mm">✎ ☐ ☒</p></div>']
    body.append('''<div class="pg"><div class="h">ANTES DE EMPEZAR</div><h1>Cómo jugar</h1>
<p>Cada caso describe a unos sospechosos que, durante la noche del crimen, tuvieron cada uno un valor distinto en cada categoría (un lugar, una bebida, una hora de llegada...). <b>Ningún valor se repite y todos se usan.</b></p>
<p>Lee las pistas, marca en la tabla <b>✓</b> lo que es seguro y <b>✗</b> lo que es imposible. Cuando la tabla esté completa, el <b>dato clave</b> del caso te dirá quién es el culpable.</p>
<p><b>Vocabulario:</b> «justo antes» significa sin nadie en medio. «Sillas contiguas» son sillas una junto a la otra, con números seguidos. «A la izquierda» significa con un número de silla menor.</p>
<p>Cada caso tiene <b>una única solución</b>, que puede deducirse solo con lógica. La dificultad va de 1 a 5 lápices.</p>
<p><b>Para jugar en grupo:</b> una persona lee, los demás compiten. Gana quien explique su razonamiento, no quien adivine.</p>
<div class="ftr">Coartadas cruzadas · ModoLibro</div></div>''')
    sols = []
    for idx, (k, m) in enumerate(levels):
        people = R.sample(NOMBRES, k)
        C = make(R, k, m, people)
        keyc = R.choice(C.cats); kci = C.cats.index(keyc)
        culp = R.randrange(k); keyv = C.vals[keyc][C.sol[kci][culp]]
        catlist = ''.join(f'<p><b>{CATS[c]["t"]}:</b> {", ".join(C.vals[c])}.</p>' for c in C.cats)
        clues = ''.join(f'<li>{esc(frase(C, cl))}</li>' for cl in C.clues)
        vic = R.choice(VICTIMAS); esc_ = R.choice(ESCENARIOS)
        intro = f'Durante la noche en {esc_}, alguien atacó a {vic}. Había {k} invitados, y cada uno tuvo un valor distinto en cada categoría.'
        # tabla
        head = '<tr><th></th>' + ''.join(f'<th class="r{" sep" if j == 0 else ""}">{esc(v)}</th>' for c in C.cats for j, v in enumerate(C.vals[c])) + '</tr>'
        rows = ''.join(f'<tr><th style="text-align:left">{esc(p)}</th>' + ''.join(f'<td class="{"sep" if j == 0 else ""}"></td>' for c in C.cats for j in range(k)) + '</tr>' for p in people)
        body.append(f'''<div class="pg"><div class="h">CASO {idx+1:02d} · <span class="d">{"✎"*dif[idx]}{"·"*(5-dif[idx])}</span> · DIFICULTAD {dif[idx]} DE 5</div>
<h1>{esc(TIT[idx])}</h1><p>{esc(intro)}</p><p><b>Sospechosos:</b> {", ".join(people)}.</p>{catlist}
<div class="dato"><b>Dato clave.</b> {esc(DATOS[keyc].format(v=keyv))}</div>
<b style="font-family:Inter;font-size:9pt">Pistas</b><ol>{clues}</ol>
<div class="qq">¿Quién es el culpable?</div><table class="t">{head}{rows}</table>
<div class="ftr">Coartadas cruzadas · {idx+1}</div></div>''')
        st = '<table><tr><td></td>' + ''.join(f'<td><b>{CATS[c]["t"]}</b></td>' for c in C.cats) + '</tr>' + ''.join(
            f'<tr><td><b>{esc(people[p])}</b></td>' + ''.join(f'<td>{esc(C.vals[c][C.sol[ci][p]])}</td>' for ci, c in enumerate(C.cats)) + '</tr>' for p in range(k)) + '</table>'
        sols.append(f'<div class="sol"><b>Caso {idx+1} · {esc(TIT[idx])}.</b> Culpable: <b>{esc(people[culp])}</b> (dato clave: {esc(keyv)}).{st}</div>')
    for i in range(0, len(sols), 6):
        body.append(f'<div class="pg"><div class="h">SOLUCIONES</div>{"".join(sols[i:i+6])}<div class="ftr">Soluciones</div></div>')
    build('04-Coartadas-cruzadas', 'Coartadas cruzadas', css, ''.join(body))

if __name__ == '__main__':
    main()
