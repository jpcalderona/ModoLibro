"""Libro 11: Cajas fuertes. Descifra la combinación con las pistas de los intentos fallidos."""
from common import *
import itertools

def fb(code, g):
    bien = sum(a == b for a, b in zip(code, g)); comunes = len(set(code) & set(g))
    return bien, comunes - bien

def make(R, n):
    allc = [c for c in itertools.permutations('0123456789', n)]
    for _ in range(2000):
        secret = R.choice(allc); clues = []; pool = allc
        tries = 0
        while len(pool) > 1 and tries < 60:
            tries += 1
            g = R.choice(allc)
            f = fb(secret, g)
            if f == (n, 0): continue
            new = [c for c in pool if fb(c, g) == f]
            if len(new) < len(pool): clues.append((g, f)); pool = new
        if len(pool) == 1 and len(clues) <= n + 3:
            # quitar redundantes
            for cl in list(clues):
                rest = [c for c in clues if c is not cl]
                if sum(1 for c in allc if all(fb(c, g) == f for g, f in rest)) == 1: clues = rest
            return ''.join(secret), [(''.join(g), f) for g, f in clues]

def texto(f, n):
    b, m = f
    if b == 0 and m == 0: return 'Ninguna cifra es correcta.'
    parts = []
    num = {1: 'Una cifra', 2: 'Dos cifras', 3: 'Tres cifras', 4: 'Cuatro cifras'}
    if b: parts.append(f'{num[b]} {"es correcta y está" if b == 1 else "son correctas y están"} en su lugar')
    if m: parts.append(f'{num[m].lower() if parts else num[m]} {"es correcta pero está" if m == 1 else "son correctas pero están"} en el lugar equivocado')
    return ' y '.join(parts) + '.'

LOCK = '''<svg viewBox="0 0 60 70" width="20mm"><path d="M15 30 V20 a15 15 0 0 1 30 0 V30" fill="none" stroke="#c9a227" stroke-width="6"/><rect x="5" y="30" width="50" height="38" rx="6" fill="#c9a227"/><circle cx="30" cy="46" r="5" fill="#3a2a05"/><rect x="28" y="48" width="4" height="10" fill="#3a2a05"/></svg>'''

def main():
    R = rng(1111)
    css = """
@page { size: A5; margin:0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'Inter',sans-serif; color:#eee; }
.pg { width:148mm; height:210mm; padding:10mm 11mm; position:relative; break-after:page; overflow:hidden; background:#1f1f24; }
.cj { border:1.5px solid #c9a227; border-radius:3mm; padding:4mm; margin-bottom:5mm; height:89mm; position:relative; background:#26262c; }
.top { display:flex; gap:3mm; align-items:center; }
.top h2 { margin:0; font-size:13pt; color:#c9a227; } .top p { margin:0; font-size:8.5pt; color:#bbb; font-family:'Charter',serif; }
.row { display:flex; align-items:center; gap:3mm; margin-top:1.4mm; }
.d { display:flex; gap:1mm; } .d span { width:6.5mm; height:7.2mm; background:#111; border:1px solid #555; border-radius:1mm; display:flex; align-items:center; justify-content:center; font-family:'JetBrains Mono'; font-weight:700; font-size:12pt; color:#7CFC9A; }
.t { font-size:8.5pt; color:#ddd; }
.ans { position:absolute; bottom:3mm; left:4mm; right:4mm; display:flex; align-items:center; gap:2mm; font-size:8pt; color:#c9a227; letter-spacing:1px; }
.ans span { width:8mm; height:9mm; border:1.5px dashed #c9a227; border-radius:1mm; }
.ft { position:absolute; bottom:3.5mm; left:0; right:0; text-align:center; font-size:7pt; color:#777; }
.cover { display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.cover h1 { font-size:38pt; color:#c9a227; margin:4mm 0; line-height:1; }
.txt p, .txt li { font-family:'Charter',serif; font-size:10.5pt; line-height:1.5; color:#ddd; }
.txt h1 { color:#c9a227; }
.sols { columns:3; font-family:'JetBrains Mono'; font-size:9pt; color:#ddd; }
"""
    body = [f'<div class="pg cover">{LOCK.replace("20mm","40mm")}<h1>CAJAS<br>FUERTES</h1><p style="color:#bbb">80 combinaciones para abrir.<br>Dentro de cada caja hay una prueba.</p><p style="color:#c9a227;margin-top:14mm;letter-spacing:4px;font-size:8pt">MODOLIBRO</p></div>']
    body.append('''<div class="pg txt"><h1>Cómo se abren</h1>
<p>El ladrón intentó abrir cada caja varias veces y falló. La cerradura registró sus intentos y, para cada uno, cuántas cifras acertó.</p>
<ul><li><b>«En su lugar»</b>: la cifra está en la combinación y en esa misma posición.</li>
<li><b>«En el lugar equivocado»</b>: la cifra está en la combinación, pero en otra posición.</li>
<li><b>«Ninguna cifra es correcta»</b>: ninguna de esas cifras está en la combinación.</li></ul>
<p>En cada combinación <b>ninguna cifra se repite</b>. Cada caja tiene una sola combinación posible.</p>
<p><b>Ejemplo:</b> si «738» no tiene ninguna cifra correcta, ya puedes descartar el 7, el 3 y el 8 en todas las posiciones.</p>
<p><b>Niveles:</b> cajas 1-40 de tres cifras; 41-80 de cuatro cifras.</p></div>''')
    ITEMS = ['el diario de la víctima','una carta de chantaje','el collar robado','un frasco de veneno','el testamento original','una foto comprometedora',
             'la llave del sótano','un pasaporte falso','el dinero del rescate','una confesión firmada','el anillo de compromiso','las joyas de la condesa']
    cajas = []; sols = []
    for k in range(80):
        n = 3 if k < 40 else 4
        code, clues = make(R, n)
        item = R.choice(ITEMS); lugar = R.choice(ESCENARIOS)
        rows = ''.join(f'<div class="row"><div class="d">{"".join(f"<span>{ch}</span>" for ch in g)}</div><div class="t">{esc(texto(f, n))}</div></div>' for g, f in clues)
        cajas.append(f'''<div class="cj"><div class="top">{LOCK}<div><h2>Caja {k+1:02d}</h2><p>En {esc(lugar)}. Dentro: {esc(item)}.</p></div></div>{rows}
<div class="ans">COMBINACIÓN {"<span></span>" * n}</div></div>''')
        sols.append(f'<div>Caja {k+1:02d}: <b>{code}</b></div>')
    for i in range(0, 80, 2):
        body.append(f'<div class="pg">{"".join(cajas[i:i+2])}<div class="ft">— {i//2+1} —</div></div>')
    body.append(f'<div class="pg txt"><h1>Soluciones</h1><div class="sols">{"".join(sols)}</div></div>')
    build('11-Cajas-fuertes', 'Cajas fuertes', css, ''.join(body))

if __name__ == '__main__':
    main()
