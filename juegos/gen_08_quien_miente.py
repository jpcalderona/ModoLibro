"""Libro 8: ¿Quién miente? Acertijos de verdad y mentira con un solo culpable."""
from common import *
import itertools

RULES = {
 'solo_culpable': ('Solo el culpable miente. Todos los demás dicen la verdad.', lambda T, c, n: all(T[i] == (i != c) for i in range(n))),
 'una_verdad': ('Solo una persona dice la verdad. Todas las demás mienten.', lambda T, c, n: sum(T) == 1),
 'dos_mienten': ('Exactamente dos personas mienten.', lambda T, c, n: sum(1 for t in T if not t) == 2),
 'culpable_verdad': ('El culpable, curiosamente, dice la verdad. Exactamente otra persona más dice la verdad.', lambda T, c, n: T[c] and sum(T) == 2),
 'mitad': ('La mitad de las personas miente y la otra mitad dice la verdad.', lambda T, c, n: sum(T) * 2 == n),
}

def stmt_value(st, T, c):
    t = st[0]
    if t == 'culp': return c == st[1]
    if t == 'inoc': return c != st[1]
    if t == 'lies': return not T[st[1]]
    if t == 'truth': return T[st[1]]
    if t == 'oneof': return c in st[1]
    if t == 'neither': return c not in st[1]
    if t == 'same': return T[st[1]] == T[st[2]]
    if t == 'atleast_liar': return sum(1 for x in T if not x) >= st[1]

def frase(st, speaker, names):
    t = st[0]
    def nm(i): return 'yo' if i == speaker else names[i]
    if t == 'culp': return 'Yo soy el culpable.' if st[1] == speaker else f'{names[st[1]]} es el culpable.'
    if t == 'inoc': return 'Yo soy inocente.' if st[1] == speaker else f'{names[st[1]]} es inocente.'
    if t == 'lies': return f'{names[st[1]]} miente.'
    if t == 'truth': return f'{names[st[1]]} dice la verdad.'
    if t == 'oneof': a, b = st[1]; return f'El culpable es {nm(a)} o {nm(b)}.'.replace('es yo o', 'soy yo o').replace(' o yo.', ' o yo.')
    if t == 'neither': a, b = st[1]; return f'Ni {nm(a)} ni {nm(b)} somos culpables.' if speaker in (a, b) else f'Ni {names[a]} ni {names[b]} son culpables.'
    if t == 'same': return f'{names[st[1]]} y {names[st[2]]} son igual de sinceros: o los dos mienten o los dos dicen la verdad.'
    if t == 'atleast_liar': return f'Aquí mienten por lo menos {st[1]} personas.'

def solutions(n, rule, S):
    sols = []
    for c in range(n):
        for T in itertools.product([True, False], repeat=n):
            if not RULES[rule][1](T, c, n): continue
            if all(stmt_value(S[i], T, c) == T[i] for i in range(n)):
                sols.append((c, T))
    return sols

def rand_stmt(R, i, n):
    others = [j for j in range(n) if j != i]
    t = R.choice(['culp', 'inoc', 'inoc', 'lies', 'truth', 'oneof', 'neither', 'same', 'culp', 'lies'])
    if t in ('culp', 'inoc'): return (t, R.choice(range(n)))
    if t in ('lies', 'truth'): return (t, R.choice(others))
    if t in ('oneof', 'neither'): return (t, tuple(sorted(R.sample(range(n), 2))))
    if t == 'same':
        a, b = R.sample(others, 2) if len(others) >= 2 else (others[0], others[0]); return (t, a, b)

def make(R, n, rule):
    for _ in range(20000):
        S = [rand_stmt(R, i, n) for i in range(n)]
        if any(s[0] == 'same' and s[1] == s[2] for s in S): continue
        sol = solutions(n, rule, S)
        if len({c for c, T in sol}) == 1 and len(sol) == 1:
            return S, sol[0]
    raise RuntimeError

def explain(n, rule, S, names, culp):
    out = []
    for c in range(n):
        if c == culp: continue
        best = None
        for T in itertools.product([True, False], repeat=n):
            if not RULES[rule][1](T, c, n): continue
            bad = [i for i in range(n) if stmt_value(S[i], T, c) != T[i]]
            if best is None or len(bad) < len(best[1]): best = (T, bad)
        if best is None:
            out.append(f'{names[c]} queda descartado porque la regla no lo permite.'); continue
        T, bad = best; i = bad[0]
        need = 'decir la verdad' if T[i] else 'mentir'
        real = 'falsa' if T[i] else 'verdadera'
        out.append(f'Si fuera {names[c]}: aun en el mejor reparto de mentiras, {names[i]} tendría que {need}, pero su frase sería {real}.')
    return out

def main():
    R = rng(808)
    plan = [(3, 'solo_culpable')]*8 + [(4, 'solo_culpable')]*6 + [(3, 'una_verdad')]*6 + [(4, 'una_verdad')]*6 + \
           [(4, 'dos_mienten')]*6 + [(4, 'mitad')]*6 + [(5, 'dos_mienten')]*6 + [(5, 'culpable_verdad')]*6 + [(6, 'mitad')]*5 + [(6, 'dos_mienten')]*5
    css = """
@page { size: 160mm 220mm; margin:0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'Charter',serif; color:#2a1b3d; }
.pg { width:160mm; height:220mm; padding:13mm; position:relative; break-after:page; overflow:hidden; background:#fbf8ff; }
.n { font-family:'Inter',sans-serif; font-size:8pt; letter-spacing:3px; color:#7b4fb5; font-weight:700; }
h1 { font-family:'Inter',sans-serif; font-size:18pt; margin:1mm 0 3mm; }
.rule { background:#2a1b3d; color:#fff; padding:3mm 4mm; border-radius:2mm; font-family:'Inter',sans-serif; font-size:10pt; margin:3mm 0 4mm; }
.rule b { color:#ffcf5c; }
.b { display:flex; gap:3mm; margin-bottom:3mm; align-items:flex-start; }
.av { width:13mm; height:13mm; border-radius:50%; background:#eadcf8; display:flex; align-items:center; justify-content:center; font-size:20pt; flex:none; }
.bub { background:#fff; border:1.5px solid #2a1b3d; border-radius:3mm; padding:2mm 3mm; position:relative; font-size:11pt; flex:1; }
.bub b { font-family:'Inter',sans-serif; font-size:8.5pt; display:block; color:#7b4fb5; }
.tf { font-family:'Inter',sans-serif; font-size:8pt; color:#999; white-space:nowrap; align-self:center; }
p { font-size:10.5pt; line-height:1.45; margin:0 0 2mm; }
.q { margin-top:4mm; border-top:2px solid #2a1b3d; padding-top:3mm; font-family:'Inter',sans-serif; font-weight:800; }
.ft { position:absolute; bottom:5mm; left:0; right:0; text-align:center; font-size:7.5pt; color:#999; font-family:'Inter',sans-serif; }
.cover { background:#2a1b3d; color:#fff; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.cover h1 { font-size:42pt; margin:0; } .hy { border-collapse:collapse; width:100%; font-family:'Inter',sans-serif; font-size:7.5pt; margin-top:4mm; } .hy th, .hy td { border:1px solid #b9a6d6; height:6mm; padding:0 1.5mm; } .hy th { background:#efe6fa; }
.sol { font-size:9pt; margin-bottom:3mm; }
"""
    AV = ['🧔','👩‍🦰','👨‍🦳','👩','🧑‍🎨','👵','🧑‍🍳','👨‍💼']
    body = ['<div class="pg cover"><div class="n" style="color:#ffcf5c">MODOLIBRO</div><h1>¿QUIÉN<br>MIENTE?</h1><p style="margin-top:6mm;font-size:13pt">60 interrogatorios. Verdades, mentiras<br>y un solo culpable.</p><div style="font-size:50pt;margin-top:15mm">🤥 😇</div></div>']
    body.append('''<div class="pg"><div class="n">ANTES DE EMPEZAR</div><h1>Cómo se juega</h1>
<p>En cada caso, varias personas declaran ante la inspectora. Cada declaración es <b>totalmente verdadera</b> o <b>totalmente falsa</b>. Cada caso tiene una <b>regla</b> que dice cuántas personas mienten.</p>
<p>Hay un único culpable. Tu trabajo es descubrirlo probando hipótesis: «Si el culpable fuera A, ¿quién estaría mintiendo? ¿Encaja con la regla?».</p>
<p><b>Consejo:</b> marca con V o F al lado de cada globo mientras pruebas. Si llegas a una contradicción, descarta esa hipótesis.</p>
<p><b>Ejemplo.</b> Regla: solo el culpable miente. Ana: «Yo soy inocente». Beto: «Ana es la culpable». Si Ana fuera la culpable, ella mentiría (bien) y Beto diría la verdad (bien). Si Beto fuera el culpable, Ana diría la verdad y Beto mentiría... ¡pero Beto acusa a Ana, y eso sería falso, lo que también encaja! Por eso los casos reales tienen más declaraciones: siempre queda una sola posibilidad.</p>
<p><b>Niveles:</b> los casos crecen de 3 a 6 personas y las reglas se vuelven más retorcidas.</p>
<div class="ft">¿Quién miente? · ModoLibro</div></div>''')
    sols = []
    for k, (n, rule) in enumerate(plan):
        S, (culp, T) = make(R, n, rule)
        names = R.sample(NOMBRES, n)
        vic = R.choice(VICTIMAS); lugar = R.choice(ESCENARIOS)
        bubs = ''.join(f'<div class="b"><div class="av">{AV[i % len(AV)]}</div><div class="bub"><b>{esc(names[i])}</b>«{esc(frase(S[i], i, names))}»</div><div class="tf">V / F</div></div>' for i in range(n))
        hyp = '<table class="hy"><tr><th>Si el culpable es...</th>' + ''.join(f'<th>{esc(x[:7])}</th>' for x in names) + '<th>¿Encaja?</th></tr>' + ''.join(f'<tr><td>{esc(x)}</td>' + '<td></td>' * (n + 1) + '</tr>' for x in names) + '</table>'
        body.append(f'''<div class="pg"><div class="n">INTERROGATORIO {k+1:02d} · {n} PERSONAS</div><h1>{esc(lugar[0].upper()+lugar[1:])}</h1>
<p>Alguien atacó a {esc(vic)}. La inspectora reunió a {n} personas y escuchó sus declaraciones.</p>
<div class="rule"><b>REGLA:</b> {esc(RULES[rule][0])}</div>{bubs}
{hyp}<div class="q">¿Quién es el culpable? ______________________</div><div class="ft">— {k+1} —</div></div>''')
        liars = [names[i] for i in range(n) if not T[i]]
        why = ' '.join(explain(n, rule, S, names, culp))
        sols.append(f'<div class="sol"><b>Caso {k+1}.</b> Culpable: <b>{esc(names[culp])}</b>. Mienten: {", ".join(liars) if liars else "nadie"}; el resto dice la verdad, y eso cumple la regla. {esc(why)}</div>')
    for i in range(0, len(sols), 7):
        body.append(f'<div class="pg"><div class="n">SOLUCIONES</div><h1>Casos {i+1}–{min(i+7, len(sols))}</h1>{"".join(sols[i:i+7])}<div class="ft">Soluciones</div></div>')
    build('08-Quien-miente', '¿Quién miente?', css, ''.join(body))

if __name__ == '__main__':
    main()
