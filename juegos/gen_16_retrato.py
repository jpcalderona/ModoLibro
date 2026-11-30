"""Libro 16: Retrato robot. Descarta sospechosos con las declaraciones de los testigos."""
from common import *

ATTR = {
 'pelo': ['rubio', 'castaño', 'pelirrojo', 'canoso'],
 'gafas': ['con gafas', 'sin gafas'],
 'cabeza': ['sombrero', 'gorra', 'nada en la cabeza'],
 'abrigo': ['rojo', 'azul', 'verde', 'gris'],
 'altura': ['alto', 'bajo'],
 'lleva': ['paraguas', 'maletín', 'bastón', 'nada en las manos'],
}
ICON = {'sombrero': '🎩', 'gorra': '🧢', 'nada en la cabeza': '', 'con gafas': '👓', 'sin gafas': '',
        'paraguas': '☂️', 'maletín': '💼', 'bastón': '🦯', 'nada en las manos': ''}
COLOR = {'rojo': '#c0392b', 'azul': '#2e5fa8', 'verde': '#2e8b57', 'gris': '#7f8c8d'}
HAIR = {'rubio': '#e8c15a', 'castaño': '#7a4a24', 'pelirrojo': '#d0632a', 'canoso': '#cfcfcf'}

def stmt_true(s, p):
    t = s[0]
    if t == 'is': return p[s[1]] == s[2]
    if t == 'not': return p[s[1]] != s[2]
    if t == 'or': return p[s[1]] == s[2] or p[s[3]] == s[4]
    if t == 'if': return p[s[1]] != s[2] or p[s[3]] == s[4]
    if t == 'oneof': return p[s[1]] in s[2]

def frase(s):
    def d(a, v):
        return {'pelo': f'tenía el pelo {v}', 'gafas': f'iba {v}', 'cabeza': f'llevaba {v}' if v != 'nada en la cabeza' else 'no llevaba nada en la cabeza',
                'abrigo': f'vestía un abrigo {v}', 'altura': f'era {v}', 'lleva': f'llevaba {"un " if v != "nada en las manos" else ""}{v}' if v != 'nada en las manos' else 'no llevaba nada en las manos'}[a]
    def nd(a, v):
        return {'pelo': f'no tenía el pelo {v}', 'gafas': f'no iba {v}', 'cabeza': f'no llevaba {v}' if v != 'nada en la cabeza' else 'llevaba algo en la cabeza',
                'abrigo': f'no vestía un abrigo {v}', 'altura': f'no era {v}', 'lleva': f'no llevaba {"un " if v != "nada en las manos" else ""}{v}' if v != 'nada en las manos' else 'llevaba algo en las manos'}[a]
    t = s[0]
    if t == 'is': return f'El culpable {d(s[1], s[2])}.'
    if t == 'not': return f'El culpable {nd(s[1], s[2])}.'
    if t == 'or': return f'El culpable {d(s[1], s[2])} o {d(s[3], s[4])} (o las dos cosas).'
    if t == 'if': return f'Si el culpable {d(s[1], s[2])}, entonces {d(s[3], s[4])}.'
    if t == 'oneof': return f'El culpable {d(s[1], s[2][0])} o {d(s[1], s[2][1]).split(" ", 1)[1] if s[1] in ("pelo","abrigo") else d(s[1], s[2][1])}.'

def rand_true(R, p, people):
    for _ in range(100):
        a = R.choice(list(ATTR)); t = R.choice(['not', 'not', 'or', 'if', 'oneof', 'is'])
        if t == 'is': s = ('is', a, p[a])
        elif t == 'not': s = ('not', a, R.choice([v for v in ATTR[a] if v != p[a]]))
        elif t == 'oneof':
            if len(ATTR[a]) < 3: continue
            s = ('oneof', a, tuple(sorted([p[a], R.choice([v for v in ATTR[a] if v != p[a]])])))
        else:
            b = R.choice([x for x in ATTR if x != a])
            s = (t, a, R.choice(ATTR[a]), b, R.choice(ATTR[b]))
        if stmt_true(s, p): return s

def make(R, n, liar):
    while True:
        people = []
        seen = set()
        while len(people) < n:
            p = {a: R.choice(v) for a, v in ATTR.items()}
            k = tuple(p.values())
            if k not in seen: seen.add(k); people.append(p)
        c = R.randrange(n)
        S = []
        alive = set(range(n))
        for _ in range(200):
            s = rand_true(R, people[c], people)
            if s is None or s in S: continue
            if s[0] == 'not' and s[1] in ('gafas', 'altura'): s = ('is', s[1], people[c][s[1]])
            new = {i for i in alive if stmt_true(s, people[i])}
            if s[0] == 'not' and s[1] in ('gafas', 'altura'): s = ('is', s[1], people[c][s[1]])
            if len(new) < len(alive) and (len(alive) - len(new)) <= max(1, int(len(alive) * 0.4)) and (s[0] != 'is' or len(alive) <= 3):
                S.append(s); alive = new
            if alive == {c}: break
        if alive != {c}: continue
        for s in list(S):
            rest = [x for x in S if x is not s]
            if sum(all(stmt_true(x, people[i]) for x in rest) for i in range(n)) == 1: S = rest
        if len(S) < {8: 3, 12: 4, 16: 5}[n]: continue
        if liar:
            # añadir una declaración falsa sobre el culpable; la solución: el único con exactamente 1 falsa
            for _ in range(200):
                f = rand_true(R, people[(c + 1) % n], people)
                if f and not stmt_true(f, people[c]) and f not in S:
                    S2 = S + [f]; R.shuffle(S2)
                    ok = [i for i in range(n) if sum(not stmt_true(x, people[i]) for x in S2) == 1]
                    if ok == [c]: return people, c, S2
            continue
        R.shuffle(S)
        return people, c, S

def face(p, emo):
    hair = HAIR[p['pelo']]; coat = COLOR[p['abrigo']]
    h = 42 if p['altura'] == 'alto' else 34
    return f'''<svg viewBox="0 0 40 50" width="22mm" height="27mm">
<rect x="{20-10}" y="{50-h+18}" width="20" height="{h-18}" rx="5" fill="{coat}"/>
<circle cx="20" cy="{50-h+11}" r="8" fill="#f1c9a5"/>
<path d="M12 {50-h+10} a8 8 0 0 1 16 0 v-2 a8 7 0 0 0 -16 0z" fill="{hair}"/>
</svg>'''

def main():
    R = rng(1616)
    css = """
@page { size: A4; margin:0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'Inter',sans-serif; color:#222; }
.pg { width:210mm; height:297mm; padding:12mm; position:relative; break-after:page; overflow:hidden; background:#fff8f0; }
.n { font-size:9pt; letter-spacing:3px; font-weight:800; color:#8e44ad; }
h1 { font-size:18pt; margin:1mm 0 2mm; }
p { font-family:'Charter',serif; font-size:10.5pt; line-height:1.4; margin:0 0 2mm; }
.grid { display:grid; grid-template-columns:repeat(4, 1fr); gap:2.5mm; margin:3mm 0; }
.card { background:#fff; border:1.5px solid #ddd; border-radius:2mm; padding:1.5mm; text-align:center; position:relative; }
.card .ic { position:absolute; top:1mm; right:1.5mm; font-size:11pt; line-height:1.2; }
.card b { display:block; font-size:9pt; }
.card small { display:block; font-size:6.8pt; color:#555; line-height:1.25; }
.w { background:#f3e8fa; border-left:4px solid #8e44ad; padding:2mm 3mm; margin-bottom:1.5mm; font-family:'Charter',serif; font-size:10pt; }
.q { font-weight:800; margin-top:3mm; }
.ft { position:absolute; bottom:5mm; left:0; right:0; text-align:center; font-size:7.5pt; color:#999; }
.cover { background:#8e44ad; color:#fff; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.cover h1 { font-size:46pt; margin:0; }
.sol { font-size:9.5pt; font-family:'Charter',serif; margin-bottom:1.5mm; }
"""
    body = ['<div class="pg cover"><div class="n" style="color:#e8d3f5">MODOLIBRO · UNIDAD DE IDENTIFICACIÓN</div><h1>RETRATO<br>ROBOT</h1><p style="color:#fff;font-size:13pt;margin-top:5mm">Dieciséis caras. Unos cuantos testigos.<br>Un solo culpable.</p><div style="font-size:44pt;margin-top:10mm">🕵️ 🎩 👓 ☂️</div></div>']
    body.append('''<div class="pg"><div class="n">INSTRUCCIONES</div><h1>Cómo usar el retrato robot</h1>
<p>Cada caso muestra las fichas de los sospechosos detenidos esa noche: color de pelo, gafas, lo que llevaba en la cabeza, color del abrigo, altura y lo que llevaba en las manos (los iconos de la esquina y la descripción de la ficha).</p>
<p>Debajo están las declaraciones de los testigos. <b>Tacha a cada sospechoso que no cumpla alguna declaración.</b> Al final quedará uno solo.</p>
<p>Atención a las frases con «si... entonces»: «Si llevaba sombrero, entonces era alto» no dice nada sobre quienes no llevan sombrero.</p>
<p><b>Niveles:</b> casos 1-12 con 8 sospechosos, 13-24 con 12, 25-36 con 16. En los casos 37-45, <b>uno de los testigos miente</b>: el culpable es el único sospechoso que cumple todas las declaraciones menos una.</p>
<div class="ft">Retrato robot · ModoLibro</div></div>''')
    sols = []
    plan = [(8, False)]*12 + [(12, False)]*12 + [(16, False)]*12 + [(12, True)]*9
    for k, (n, liar) in enumerate(plan):
        people, c, S = make(R, n, liar)
        names = R.sample(NOMBRES, n)
        cards = ''
        for i, p in enumerate(people):
            ics = ''.join(ICON[p[a]] for a in ('cabeza', 'gafas', 'lleva') if ICON[p[a]])
            desc = f'pelo {p["pelo"]} · {p["gafas"]}<br>{p["cabeza"]} · abrigo {p["abrigo"]}<br>{p["altura"]} · {p["lleva"]}'
            cards += f'<div class="card"><span class="ic">{ics}</span>{face(p, "")}<b>{esc(names[i])}</b><small>{desc}</small></div>'
        ws = ''.join(f'<div class="w"><b>Testigo {j+1}:</b> {esc(frase(s))}</div>' for j, s in enumerate(S))
        lugar = R.choice(ESCENARIOS); vic = R.choice(VICTIMAS)
        body.append(f'''<div class="pg"><div class="n">CASO {k+1:02d}{" · UN TESTIGO MIENTE" if liar else ""}</div><h1>Rueda de reconocimiento en {esc(lugar)}</h1>
<p>Alguien atacó a {esc(vic)} y huyó. Estos son los detenidos:</p><div class="grid">{cards}</div>{ws}
<div class="q">Culpable: ______________________</div><div class="ft">— {k+1} —</div></div>''')
        extra = ''
        if liar:
            fl = [j+1 for j, s in enumerate(S) if not stmt_true(s, people[c])]
            extra = f' El testigo que miente es el {fl[0]}.'
        sols.append(f'<div class="sol"><b>Caso {k+1}:</b> {esc(names[c])}.{extra}</div>')
    body.append(f'<div class="pg"><div class="n">SOLUCIONES</div><h1>Soluciones</h1><div style="columns:2">{"".join(sols)}</div><div class="ft">Soluciones</div></div>')
    build('16-Retrato-robot', 'Retrato robot', css, ''.join(body))

if __name__ == '__main__':
    main()
