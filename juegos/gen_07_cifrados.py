"""Libro 7: Mensajes cifrados. 48 casos con 12 tipos de cifrado."""
from common import *

AB = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
MORSE = dict(zip(AB, '.- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..'.split()))
KEYPAD = {'2':'ABC','3':'DEF','4':'GHI','5':'JKL','6':'MNO','7':'PQRS','8':'TUV','9':'WXYZ'}
POLY = 'ABCDEFGHIKLMNOPQRSTUVWXYZ'  # I/J juntas

def clean(t): return ''.join(ch for ch in norm(t) if ch in AB or ch == ' ').replace('Ñ', 'N')

def c_reves(t, R): return ' '.join(w[::-1] for w in t.split()[::-1]), 'El mensaje está escrito de atrás hacia adelante.', None
def c_num(t, R): return ' / '.join('-'.join(str(AB.index(ch)+1) for ch in w) for w in t.split()), 'Cada número es una letra: A=1, B=2, C=3...', None
def c_cesar(t, R):
    k = R.randint(2, 7)
    return ''.join(AB[(AB.index(ch)+k) % 26] if ch != ' ' else ' ' for ch in t), f'Cada letra se desplazó {k} posiciones hacia adelante en el alfabeto.', k
def c_cesar_x(t, R):
    k = R.randint(8, 20)
    return ''.join(AB[(AB.index(ch)+k) % 26] if ch != ' ' else ' ' for ch in t), 'Es un cifrado César, pero no sabemos el desplazamiento. Pista: la palabra «EL» aparece en el mensaje.', k
def c_atbash(t, R): return ''.join(AB[25-AB.index(ch)] if ch != ' ' else ' ' for ch in t), 'El alfabeto está dado vuelta: A↔Z, B↔Y, C↔X...', None
def c_morse(t, R): return ' / '.join(' '.join(MORSE[ch] for ch in w) for w in t.split()), 'Código Morse. La barra separa palabras.', None
def c_tecla(t, R):
    out = []
    for w in t.split():
        out.append(' '.join(next(k*(v.index(ch)+1) for k, v in KEYPAD.items() if ch in v) for ch in w))
    return ' / '.join(out), 'Un teclado de teléfono antiguo: pulsar 2 una vez es A, dos veces es B...', None
def c_poly(t, R):
    def co(ch):
        ch = 'I' if ch == 'J' else ch; i = POLY.index(ch); return f'{i//5+1}{i%5+1}'
    return ' / '.join(' '.join(co(ch) for ch in w) for w in t.split()), 'Cuadrado de Polibio: primero la fila y después la columna. I y J comparten casilla.', None
def c_zig(t, R):
    s = t.replace(' ', ''); a = s[0::2]; b = s[1::2]
    return f'{a}  {b}', f'Zigzag en dos líneas: el mensaje (sin espacios) se escribió alternando letras arriba y abajo, y luego se copió primero la fila de arriba y después la de abajo. Tiene {len(s)} letras.', None
def c_clave(t, R):
    key = R.choice(['CUERVO','NIEBLA','VENGANZA','TORMENTA','SECRETO','FANTASMA'])
    alf = ''.join(dict.fromkeys(key + AB))
    return ''.join(alf[AB.index(ch)] if ch != ' ' else ' ' for ch in t), f'Alfabeto con palabra clave «{key}»: se escribe la clave sin repetir letras y después el resto del alfabeto. Esa fila reemplaza a A, B, C...', key
def c_bin(t, R): return ' / '.join(' '.join(format(AB.index(ch)+1, '05b') for ch in w) for w in t.split()), 'Binario de cinco cifras: A=00001, B=00010, C=00011...', None
ACRO_W = {ch: ws.split() for ch, ws in {
 'A':'Anoche Algunos Aquí Ayer Apenas','B':'Bajé Buscando Bastante Bien','C':'Cuando Cerca Creo Cada','D':'Después Dentro Desde Dije',
 'E':'Era Entonces Estuve Ella','F':'Fui Fuera Finalmente','G':'Gracias Ganas Gente','H':'Había Hoy Hasta Hacía','I':'Intenté Incluso Iba',
 'J':'Juntos Jamás Justo','K':'Kilos','L':'Llegué Luego Lejos Las','M':'Mientras Más Mucho Me','N':'Nadie Nunca Noté Nos','O':'Oí Otra Otro Ojalá',
 'P':'Pero Pensé Poco Para','Q':'Quizás Quería Quedé','R':'Recuerdo Ruido Rápido','S':'Sin Solo Seguí Sentí','T':'Todo Tarde Tanto Tuve',
 'U':'Un Una Unos','V':'Vi Varios Volví Ve','W':'Whisky','X':'Xilófono','Y':'Ya Yo','Z':'Zapatos'}.items()}
def c_acro(t, R):
    s = t.replace(' ', '')
    words = [R.choice(ACRO_W[ch]) for ch in s]
    lines = []; cur = []
    for i, w in enumerate(words):
        cur.append(w if i == 0 or not cur else w.lower() if R.random() < 0 else w)
        if len(cur) == 6: lines.append(' '.join(cur)); cur = []
    if cur: lines.append(' '.join(cur))
    return ' '.join(words), 'Una nota sin sentido... ¿o sí? Fíjate en la primera letra de cada palabra.', None

PIG = {}
def pig_svg(ch):
    # Pigpen: A-I rejilla, J-R rejilla con punto, S-V aspa, W-Z aspa con punto
    i = AB.index(ch); s = 22; p = 3; d = ''
    def ln(x1, y1, x2, y2): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#222" stroke-width="2"/>'
    dot = ''
    if i < 18:
        dotted = i >= 9; k = i % 9; r, c = k // 3, k % 3
        top = r > 0; bot = r < 2; left = c > 0; right = c < 2
        if top: d += ln(p, p, s-p, p)
        if bot: d += ln(p, s-p, s-p, s-p)
        if left: d += ln(p, p, p, s-p)
        if right: d += ln(s-p, p, s-p, s-p)
        if dotted: dot = f'<circle cx="{s/2}" cy="{s/2}" r="2.2" fill="#222"/>'
    else:
        dotted = i >= 22; k = (i - 18) % 4  # 0 arriba(V abierta arriba) 1 izq 2 der 3 abajo
        if k == 0: d = ln(p, p, s/2, s-p) + ln(s/2, s-p, s-p, p)
        if k == 1: d = ln(p, p, s-p, s/2) + ln(s-p, s/2, p, s-p)
        if k == 2: d = ln(s-p, p, p, s/2) + ln(p, s/2, s-p, s-p)
        if k == 3: d = ln(p, s-p, s/2, p) + ln(s/2, p, s-p, s-p)
        if dotted: dot = f'<circle cx="{s/2}" cy="{s/2 if k in (1,2) else (s*0.62 if k==0 else s*0.4)}" r="2.2" fill="#222"/>'
    return f'<svg width="{s}" height="{s}" viewBox="0 0 {s} {s}">{d}{dot}</svg>'
def c_pig(t, R):
    return ' '.join(''.join(pig_svg(ch) for ch in w) + '<span style="display:inline-block;width:14px"></span>' for w in t.split()), 'Cifrado del masón (Pigpen). Usa la clave de símbolos del principio del libro.', 'svg'

TIPOS = [('Al revés', c_reves), ('Números', c_num), ('César', c_cesar), ('Espejo (Atbash)', c_atbash), ('Morse', c_morse),
         ('Teclado de teléfono', c_tecla), ('Cuadrado de Polibio', c_poly), ('Zigzag', c_zig), ('Palabra clave', c_clave),
         ('Masón (Pigpen)', c_pig), ('Binario', c_bin), ('Acróstico', c_acro), ('César oculto', c_cesar_x)]

MSGS = ['EL CULPABLE ES {N}', '{N} TENIA LA LLAVE', 'NO CONFIES EN {N}', '{N} MINTIO SOBRE LA HORA', 'VI A {N} EN EL {L}',
        'EL ARMA LA ESCONDIO {N}', '{N} CAMBIO LAS COPAS', 'BUSCA EL {A} DE {N}', '{N} ESTUVO EN EL {L}', 'FUE {N} CON EL {A}']
LUGS = ['JARDIN','SOTANO','ATICO','MUELLE','GARAJE','SALON','FARO','TEATRO']
ARMS = ['VENENO','MARTILLO','CUCHILLO','BASTON','HACHA','REVOLVER']

def main():
    R = rng(707)
    css = """
@page { size: 170mm 240mm; margin:0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'Inter',sans-serif; color:#13213a; }
.pg { width:170mm; height:240mm; padding:14mm; position:relative; break-after:page; overflow:hidden; background:#f5f7fb; }
.band { background:#13213a; color:#fff; margin:-14mm -14mm 6mm; padding:8mm 14mm 6mm; }
.band .n { font-size:9pt; letter-spacing:3px; opacity:.8; } .band h1 { margin:1mm 0 0; font-size:20pt; }
.tag { display:inline-block; border:1.5px solid #e0a100; color:#e0a100; font-size:8pt; letter-spacing:2px; padding:.5mm 2mm; margin-top:2mm; }
p { font-family:'Charter',serif; font-size:11pt; line-height:1.5; margin:0 0 3mm; }
.msg { background:#fffef4; border:1px solid #c9c2a5; padding:6mm; font-family:'JetBrains Mono',monospace; font-size:12pt; line-height:1.9; word-break:break-word;
  box-shadow:2px 3px 0 #13213a; margin:4mm 0; transform:rotate(-.4deg); }
.hint { font-size:9.5pt; color:#445; border-left:3px solid #e0a100; padding-left:3mm; margin:3mm 0; }
.ans { margin-top:6mm; } .ans div { border-bottom:1.5px solid #13213a; height:9mm; }
.q { font-weight:800; margin-top:5mm; }
.ft { position:absolute; bottom:6mm; left:0; right:0; text-align:center; font-size:8pt; color:#889; }
.cover { background:#13213a; color:#fff; display:flex; flex-direction:column; justify-content:center; padding:20mm; }
.cover h1 { font-size:44pt; margin:0; line-height:1; }
table.k { border-collapse:collapse; font-family:'JetBrains Mono',monospace; font-size:8.5pt; margin:2mm 0 4mm; }
table.k td { border:1px solid #bbc; padding:1mm 1.5mm; text-align:center; background:#fff; }
.work { position:absolute; left:14mm; right:14mm; bottom:16mm; height:60mm; border:1.5px dashed #9aa; font-size:7pt; letter-spacing:2px; color:#9aa; padding:2mm; background-image:radial-gradient(#c5cad6 .8px, transparent .8px); background-size:5mm 5mm; }
.sol { font-size:9pt; margin-bottom:2.5mm; font-family:'Charter',serif; }
"""
    body = ['<div class="pg cover"><div style="letter-spacing:5px;font-size:9pt;color:#e0a100">MODOLIBRO · UNIDAD DE CRIPTOGRAFÍA</div><h1>MENSAJES<br>CIFRADOS</h1><p style="color:#fff;margin-top:6mm">48 casos. 13 códigos secretos. Un solo culpable en cada uno.</p><p style="font-family:JetBrains Mono;color:#e0a100;margin-top:20mm;font-size:14pt">.-.. .- ...- . .-. -.. .- -..</p></div>']
    body.append('''<div class="pg"><div class="band"><div class="n">ANTES DE EMPEZAR</div><h1>Cómo se juega</h1></div>
<p>En cada caso, la policía interceptó un mensaje en clave: una nota de un testigo, un papel en el bolsillo de la víctima, un telegrama sin firmar. Tu trabajo es <b>descifrarlo</b> y responder la pregunta del caso.</p>
<p>Los primeros casos te dicen qué código se usó. A medida que avanzas, las pistas se vuelven más vagas: en el nivel 4 tendrás que reconocer el código tú mismo.</p>
<p>Las tablas de las páginas siguientes son tus herramientas: alfabeto numerado, Morse, teclado, cuadrado de Polibio y la clave del cifrado masón.</p>
<p><b>Niveles:</b> casos 1-12 (aprendiz), 13-24 (agente), 25-36 (criptógrafo), 37-48 (maestro: el código no se indica).</p>
<div class="ft">Mensajes cifrados · ModoLibro</div></div>''')
    num = ''.join(f'<td>{ch}<br>{i+1}</td>' for i, ch in enumerate(AB))
    mor = ''.join(f'<td>{ch}<br>{MORSE[ch]}</td>' for ch in AB)
    key = ''.join(f'<td>{k}<br>{v}</td>' for k, v in KEYPAD.items())
    pol = '<tr><td></td>' + ''.join(f'<td><b>{c+1}</b></td>' for c in range(5)) + '</tr>' + ''.join('<tr><td><b>' + str(r+1) + '</b></td>' + ''.join(f'<td>{POLY[r*5+c] if POLY[r*5+c] != "I" else "I/J"}</td>' for c in range(5)) + '</tr>' for r in range(5))
    pig = ''.join(f'<td>{pig_svg(ch)}<br>{ch}</td>' for ch in AB)
    body.append(f'''<div class="pg"><div class="band"><div class="n">KIT DEL DESCIFRADOR</div><h1>Herramientas</h1></div>
<b>Alfabeto numerado</b><table class="k"><tr>{''.join(f'<td>{ch}<br>{i+1}</td>' for i, ch in enumerate(AB) if i < 13)}</tr><tr>{''.join(f'<td>{ch}<br>{i+1}</td>' for i, ch in enumerate(AB) if i >= 13)}</tr></table>
<b>Código Morse</b><table class="k"><tr>{''.join(f'<td>{ch}<br>{MORSE[ch]}</td>' for ch in AB[:13])}</tr><tr>{''.join(f'<td>{ch}<br>{MORSE[ch]}</td>' for ch in AB[13:])}</tr></table>
<b>Teclado de teléfono</b><table class="k"><tr>{key}</tr></table>
<b>Cuadrado de Polibio</b><table class="k">{pol}</table>
<div class="ft">Herramientas</div></div>''')
    body.append(f'''<div class="pg"><div class="band"><div class="n">KIT DEL DESCIFRADOR</div><h1>Clave del cifrado masón</h1></div>
<p>Cada letra se reemplaza por la forma de la casilla donde está. Las letras J a R y W a Z llevan un punto.</p>
<table class="k"><tr>{''.join(f'<td>{pig_svg(ch)}<br>{ch}</td>' for ch in AB[:13])}</tr><tr>{''.join(f'<td>{pig_svg(ch)}<br>{ch}</td>' for ch in AB[13:])}</tr></table>
<p><b>Binario de cinco cifras:</b> cada letra es su número en el alfabeto escrito en binario (A=00001, B=00010, C=00011, D=00100, E=00101...). Las cifras valen 16, 8, 4, 2 y 1.</p>
<p><b>Atbash:</b> A↔Z, B↔Y, C↔X, D↔W, E↔V, F↔U, G↔T, H↔S, I↔R, J↔Q, K↔P, L↔O, M↔N.</p>
<div class="ft">Herramientas</div></div>''')
    sols = []
    order = [0, 1, 2, 3, 4, 5, 6, 7, 11, 10, 9, 8]
    for k in range(48):
        lvl = k // 12 + 1
        ti = order[k % 12] if lvl < 4 else R.choice([2, 3, 6, 7, 8, 9, 10, 12])
        tname, fn = TIPOS[ti]
        sus = R.sample(['BRUNO','CAMILA','DARIO','ELENA','FAUSTO','GLORIA','HECTOR','IRENE','JULIAN','KARINA','LEANDRO','MONICA','NICOLAS','OLGA','PABLO','REBECA','SERGIO','TAMARA','ULISES','VALERIA'], 4)
        culp = R.choice(sus)
        msg = R.choice(MSGS).format(N=culp, L=R.choice(LUGS), A=R.choice(ARMS))
        enc, hint, extra = fn(clean(msg), R)
        if lvl == 4: hint = 'Sin pistas: identifica tú mismo el código. Las herramientas del principio te ayudarán.' + (' La palabra clave es una de estas: CUERVO, NIEBLA, VENGANZA, TORMENTA, SECRETO, FANTASMA.' if ti == 8 else '')
        if lvl == 3 and ti in (2,):
            hint = 'Cifrado César. Pista: el desplazamiento es igual al número de sospechosos más uno.'
            enc = ''.join(AB[(AB.index(ch)+5) % 26] if ch != ' ' else ' ' for ch in clean(msg)); extra = 5
        vic = R.choice(VICTIMAS); lugar = R.choice(ESCENARIOS)
        origen = R.choice(['en el bolsillo de la víctima', 'escrito con lápiz de labios en el espejo', 'en un telegrama sin remitente', 'grabado en la mesa',
                           'en una servilleta del bar', 'dentro de un libro de la biblioteca', 'en la libreta del testigo', 'en el reverso de una foto'])
        disp = lambda s: {'DARIO':'Darío','HECTOR':'Héctor','JULIAN':'Julián','MONICA':'Mónica','NICOLAS':'Nicolás'}.get(s, s.capitalize())
        body.append(f'''<div class="pg"><div class="band"><div class="n">CASO {k+1:02d} · NIVEL {lvl}</div><h1>{esc(vic[0].upper()+vic[1:])} en {esc(lugar)}</h1>{f'<span class="tag">{esc(tname.upper())}</span>' if lvl < 4 else '<span class="tag">CÓDIGO DESCONOCIDO</span>'}</div>
<p>La policía encontró este mensaje {origen}. Los sospechosos son <b>{", ".join(disp(s) for s in sus)}</b>.</p>
<div class="msg">{enc if extra == 'svg' else esc(enc)}</div>
<div class="hint">{esc(hint)}</div>
<div class="q">Mensaje descifrado:</div><div class="ans"><div></div><div></div></div>
<div class="q">¿Quién es el culpable? ____________________</div>
<div class="work">ESPACIO DE TRABAJO</div>
<div class="ft">— {k+1} —</div></div>''')
        sols.append(f'<div class="sol"><b>Caso {k+1} ({esc(tname)}{", clave " + str(extra) if extra not in (None, "svg") else ""}).</b> «{msg}» → culpable: <b>{disp(culp)}</b>.</div>')
    for i in range(0, 48, 16):
        body.append(f'<div class="pg"><div class="band"><div class="n">SOLUCIONES</div><h1>Casos {i+1}–{i+16}</h1></div>{"".join(sols[i:i+16])}<div class="ft">Soluciones</div></div>')
    build('07-Mensajes-cifrados', 'Mensajes cifrados', css, ''.join(body))

if __name__ == '__main__':
    main()
