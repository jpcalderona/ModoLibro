"""Libro 1: Sopa de Sospechosos. 48 casos de sopa de letras con misterio."""
from common import *

BANCO = """HUELLA COARTADA TESTIGO SECRETO SOSPECHA PISTA LUPA RASTRO MOTIVO ENIGMA CULPA MENTIRA
VERDAD INFORME POLICIA DETECTIVE SOMBRA NOCHE NIEBLA PUERTA CARTA NOTA MAPA FOTO DIARIO RELOJ CAJA
SOBRE TINTA SELLO CODIGO CLAVE GRITO RUIDO SILENCIO PASOS GUANTE BOTON CENIZA POLVO VELA TRAMPA
CASO JUEZ FISCAL PRUEBA ACUSADO CELDA ESPOSAS PLACA RUMOR HERENCIA CODICIA CELOS CHANTAJE DEUDA
TRAICION ANONIMO MASCARA DISFRAZ ARCHIVO INDICIO HALLAZGO FORENSE CRISTAL TAZA COPA SOMBRERO
PARAGUAS ABRIGO BAUL CANDADO ESCALERA VENTANA ESPEJO RETRATO TELON LINTERNA NAIPE DADO TRUENO
LLUVIA TORMENTA FANTASMA MOVIL RECIBO TICKET BILLETE MALETA ANILLO COLLAR PERLA DIAMANTE
ECO LUZ VOZ SED FIN PAZ GAS SAL ARO RED""".split()
ARMAS_S = """CANDELABRO CUERDA VENENO DAGA MARTILLO TIJERAS BASTON ATIZADOR PISAPAPELES BUFANDA TROFEO
HACHA JERINGA BALLESTA BOTELLA ESTATUILLA CUCHILLO PALA REVOLVER CADENA ANCLA ARPON""".split()
LUGARES_S = [norm(x) for x in LUGARES]

DIRS_ALL = [(0,1),(1,0),(1,1),(-1,1),(0,-1),(-1,0),(-1,-1),(1,-1)]
NIVELES = {1: (10, [(0,1),(1,0)]), 2: (11, [(0,1),(1,0),(1,1)]),
           3: (12, [(0,1),(1,0),(1,1),(0,-1),(-1,0)]), 4: (13, DIRS_ALL)}
NIVEL_TXT = {1: 'Palabras hacia la derecha y hacia abajo.',
             2: 'Derecha, abajo y en diagonal descendente.',
             3: 'Derecha, abajo, diagonal, y también al revés (izquierda y arriba).',
             4: 'En las ocho direcciones, incluidas las diagonales al revés.'}

def occurs(grid, w):
    return count_occ(grid, w) > 0

def count_occ(grid, w):
    n = len(grid); k = 0
    for r in range(n):
        for c in range(n):
            for dr, dc in DIRS_ALL:
                ok = True
                for i, ch in enumerate(w):
                    rr, cc = r+dr*i, c+dc*i
                    if not (0 <= rr < n and 0 <= cc < n) or grid[rr][cc] != ch:
                        ok = False; break
                if ok: k += 1
    return k

def try_place(grid, w, dirs, R, max_new=999):
    n = len(grid); opts = []
    for r in range(n):
        for c in range(n):
            for dr, dc in dirs:
                cells = []; over = 0; ok = True
                for i, ch in enumerate(w):
                    rr, cc = r+dr*i, c+dc*i
                    if not (0 <= rr < n and 0 <= cc < n): ok = False; break
                    g = grid[rr][cc]
                    if g is None: cells.append((rr, cc))
                    elif g == ch: over += 1
                    else: ok = False; break
                if ok and cells and len(cells) <= max_new:
                    opts.append((over, R.random(), (r, c, dr, dc), cells))
    if not opts: return None
    opts.sort(reverse=True)
    pick = opts[0] if R.random() < 0.5 else R.choice(opts[:max(1, len(opts)//3)])
    return pick

def make_case(R, nivel, name, arma_ok, armas_found, lugar_ok, lugares_found):
    n, dirs = NIVELES[nivel]
    L = len(name)
    for intento in range(500):
        grid = [[None]*n for _ in range(n)]; placed = []
        musts = armas_found + lugares_found
        ok = True
        for w in musts:
            p = try_place(grid, w, dirs, R)
            if not p: ok = False; break
            r, c, dr, dc = p[2]
            for i, ch in enumerate(w): grid[r+dr*i][c+dc*i] = ch
            placed.append((w, p[2]))
        if not ok: continue
        bank = [w for w in BANCO if w not in musts and len(w) <= n and w != w[::-1] and len(w) >= 4]
        R.shuffle(bank)
        empty = n*n - sum(len([1 for i in range(len(w))]) for w in [])  # placeholder
        def empties(): return sum(1 for row in grid for x in row if x is None)
        words = []
        stuck = 0
        while empties() > L and stuck < 60:
            e = empties()
            cand = [w for w in bank if w not in words]
            if not cand: break
            w = R.choice(cand)
            p = try_place(grid, w, dirs, R, e - L)
            if not p: stuck += 1; continue
            r, c, dr, dc = p[2]
            for i, ch in enumerate(w): grid[r+dr*i][c+dc*i] = ch
            words.append(w); placed.append((w, p[2]))
        if empties() != L or len(words) > 30: continue
        k = 0
        for r in range(n):
            for c in range(n):
                if grid[r][c] is None:
                    grid[r][c] = name[k]; k += 1
        # comprobaciones de jugador
        if occurs(grid, arma_ok) or occurs(grid, lugar_ok): continue
        if not all(count_occ(grid, w) == 1 for w in musts + words): continue
        return grid, words, placed
    raise RuntimeError('no se pudo generar')

APERTURAS = [
 'La noche del {fecha}, {victima} fue {hallado} sin vida en {escenario}.',
 'Nadie esperaba que la velada en {escenario} terminara así: {victima} apareció {muerto} al amanecer.',
 'A las {hora}, un grito rompió el silencio de {escenario}. {Victima} ya no respiraba.',
 'La tormenta dejó incomunicado {escenario}. Por la mañana faltaba alguien en el desayuno: {victima}.',
 'Quien vio por última vez a {victima} dijo que parecía {nervioso}. Horas después, en {escenario}, todo había terminado.',
]
NUDOS = [
 'Cuatro personas tenían motivos y ninguna puede probar dónde estaba.',
 'Los cuatro sospechosos juran que no se movieron de su sitio, pero alguien miente.',
 'La policía local encontró el expediente lleno de palabras sueltas, como si la víctima hubiera querido dejar un mensaje.',
 'Cada sospechoso tenía una cuenta pendiente con la víctima: una deuda, un secreto o una herencia.',
 'El inspector reunió a todos en el salón. Nadie dijo una palabra.',
]
CIERRES = [
 'La respuesta está escondida en la sopa. Las letras que nadie usa tienen nombre y apellido.',
 'Encuentra todas las palabras: lo que sobra, habla.',
 'Lo que no aparece es tan importante como lo que sí.',
 'Revisa con cuidado: el culpable dejó su firma entre las letras sobrantes.',
]
TITULOS = ['La última copa','El reloj parado','Una carta sin firma','La puerta del fondo','El invitado número trece',
 'Lluvia en la ventana','La llave equivocada','El retrato torcido','Silencio en el andén','La vela apagada',
 'El baile de máscaras','Una herencia envenenada','El diario perdido','Pasos en la escalera','El paraguas negro',
 'La caja de música','El brindis final','Niebla en el muelle','La foto borrosa','El billete de ida',
 'El collar de perlas','Un eco en el sótano','El naipe marcado','La partida de ajedrez','El tren de las once',
 'La sombra del faro','El candado roto','La taza de té','El telón rojo','El ticket arrugado',
 'La maleta vacía','El espejo empañado','La linterna rota','El sombrero olvidado','La nota en el bolsillo',
 'Tres golpes en la puerta','El abrigo mojado','La trampa del ático','El anillo perdido','El último baile',
 'Una noche sin luna','El rumor del pueblo','La celda vacía','El código del fiscal','La tormenta perfecta',
 'El guante izquierdo','El dado cargado','Ceniza en la alfombra']

def titlecase(w): return w.capitalize()

def main():
    R = rng(101)
    css = """
@page { size: 152mm 228mm; margin: 12mm; }
* { box-sizing: border-box; }
body { margin:0; font-family:'JetBrains Mono',monospace; color:#1b1b1b; background:#f4f1ea; font-size:10pt; }
.pg { height: 204mm; position: relative; break-after: page; overflow: hidden; }
.hdr { text-align:center; font-weight:bold; letter-spacing:4px; font-size:9pt; border-bottom:2px solid #1b1b1b; padding-bottom:2mm; }
.caso { font-family:'Inter',sans-serif; font-weight:900; font-size:22pt; text-align:center; margin:4mm 0 0; }
.tit { font-family:'Inter',sans-serif; font-weight:800; font-size:15pt; text-align:center; text-transform:uppercase; margin:1mm 0 1mm; }
.nivel { text-align:center; font-size:8pt; letter-spacing:2px; background:#1b1b1b; color:#f4f1ea; padding:1mm; margin:2mm 18mm 4mm; }
.row { display:flex; gap:3mm; margin-bottom:1.5mm; }
.lab { background:#1b1b1b; color:#f4f1ea; padding:1mm 2mm; font-size:8pt; letter-spacing:1px; width:24mm; }
.inf { border:1.5px solid #1b1b1b; padding:3mm; margin-top:3mm; line-height:1.45; background:#fbfaf6; }
.stamp { position:absolute; right:8mm; bottom:22mm; transform:rotate(-14deg); border:3px solid #a3201b; color:#a3201b;
  font-family:'Inter',sans-serif; font-weight:900; padding:1mm 3mm; letter-spacing:2px; opacity:.75; }
.box3 { display:grid; grid-template-columns:1fr 1fr 1fr; gap:2mm; margin-top:4mm; }
.opt { border:1.5px dashed #1b1b1b; padding:2mm; font-size:8.5pt; }
.opt b { display:block; font-family:'Inter',sans-serif; font-size:8pt; letter-spacing:1px; margin-bottom:1mm; }
.ftr { position:absolute; bottom:0; left:0; right:0; text-align:center; font-size:8pt; }
table.g { border-collapse:collapse; margin:4mm auto 3mm; }
table.g td { width:8.6mm; height:8.6mm; text-align:center; font-family:'JetBrains Mono',monospace; font-weight:700; font-size:12pt; border:1px solid #b9b2a3; background:#fff; }
.lv3 table.g td { width:8mm; height:8mm; font-size:11pt; } .lv4 table.g td { width:7.4mm; height:7.4mm; font-size:10.5pt; }
.words { columns:4; font-size:8.5pt; column-gap:3mm; margin:0 2mm; }
.ans { margin-top:3mm; display:grid; grid-template-columns: 9mm 1fr; gap:1.5mm; font-family:'Inter',sans-serif; font-size:8pt; }
.ans span.k { background:#1b1b1b; color:#fff; text-align:center; font-weight:800; padding:1.5mm 0; }
.ans span.l { border-bottom:1.5px solid #1b1b1b; }
.cover { background:#1b1b1b; color:#f4f1ea; height:204mm; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; break-after:page; }
.cover h1 { font-family:'Inter',sans-serif; font-weight:900; font-size:34pt; margin:4mm 0; line-height:1; letter-spacing:-1px; }
.cover .s { border:2px solid #f4f1ea; padding:1mm 4mm; letter-spacing:4px; font-size:9pt; }
.txt h2 { font-family:'Inter',sans-serif; font-size:14pt; border-bottom:2px solid #1b1b1b; padding-bottom:1mm; }
.txt p, .txt li { line-height:1.5; }
.sol { display:grid; grid-template-columns:1fr 1fr; gap:4mm; }
.sol .c { border:1px solid #1b1b1b; padding:2mm; font-size:7.5pt; }
.sol table.g td { width:4.6mm; height:4.6mm; font-size:7pt; border:1px solid #d6d0c2; }
.sol td.f { background:#d9d3c4; } .sol td.x { background:#a3201b; color:#fff; }
"""
    body = []
    body.append('<div class="cover"><div class="s">EXPEDIENTES SIN CERRAR</div><h1>SOPA DE<br>SOSPECHOSOS</h1>'
                '<div style="margin-top:4mm;font-size:11pt">48 casos · 4 niveles</div>'
                '<div style="margin-top:30mm;font-family:Inter;letter-spacing:5px;font-weight:700">MODOLIBRO</div></div>')
    body.append('''<div class="pg txt"><h2>Cómo resolver un caso</h2>
<p>Cada expediente tiene dos páginas: el <b>informe</b> y la <b>sopa de letras</b>. Tienes que descubrir tres cosas:</p>
<ol><li><b>El arma.</b> En el informe hay cuatro armas posibles. Tres están escondidas en la sopa. <b>El arma del crimen es la que NO aparece.</b></li>
<li><b>La escena.</b> Igual: de los cuatro lugares, el del crimen es el único que <b>no</b> está en la sopa.</li>
<li><b>El asesino.</b> Busca y tacha todas las palabras de la lista, y también las armas y los lugares que sí aparecen. Al terminar, quedarán algunas letras sin tachar. <b>Léelas de izquierda a derecha y de arriba abajo: forman el nombre del culpable</b>, que es uno de los cuatro sospechosos.</li></ol>
<p>Las palabras pueden compartir letras. Las tildes no se escriben en la sopa.</p>
<h2>Los cuatro niveles</h2>
<ul><li><b>Nivel 1 (casos 1-12).</b> ''' + NIVEL_TXT[1] + '''</li><li><b>Nivel 2 (casos 13-24).</b> ''' + NIVEL_TXT[2] + '''</li>
<li><b>Nivel 3 (casos 25-36).</b> ''' + NIVEL_TXT[3] + '''</li><li><b>Nivel 4 (casos 37-48).</b> ''' + NIVEL_TXT[4] + '''</li></ul>
<p>Las soluciones están al final, con la sopa resuelta. Marca cada caso como resuelto y lleva tu propio récord.</p>
<div class="ftr">— 1 —</div></div>''')
    sols = []
    used_titles = list(TITULOS); R.shuffle(used_titles)
    for k in range(48):
        nivel = k // 12 + 1
        sos = R.sample(NOMBRES, 4)
        culp = R.choice(sos)
        name = norm(culp)
        nmax = NIVELES[nivel][0] - 1
        armas = R.sample([a for a in ARMAS_S if len(a) <= nmax], 4); arma_ok = R.choice(armas)
        lugs = R.sample([l for l in LUGARES_S if len(l) <= nmax], 4); lugar_ok = R.choice(lugs)
        while True:
            try:
                grid, words, placed = make_case(R, nivel, name, arma_ok, [a for a in armas if a != arma_ok],
                                                lugar_ok, [l for l in lugs if l != lugar_ok]); break
            except RuntimeError:
                armas = R.sample([a for a in ARMAS_S if len(a) <= nmax], 4); arma_ok = R.choice(armas)
                lugs = R.sample([l for l in LUGARES_S if len(l) <= nmax], 4); lugar_ok = R.choice(lugs)
        esc_ = R.choice(ESCENARIOS); vic = R.choice(VICTIMAS)
        d = dict(fecha=f'{R.randint(1,28)} de {R.choice(["enero","marzo","mayo","julio","septiembre","noviembre"])}',
                 hallado='hallada' if vic.startswith('la ') else 'hallado', muerto='muerta' if vic.startswith('la ') else 'muerto', nervioso='nerviosa' if vic.startswith('la ') else 'nervioso', victima=vic, Victima=vic[0].upper()+vic[1:], escenario=esc_, hora=f'{R.randint(0,5):02d}:{R.choice(["05","17","33","48"])}')
        story = ' '.join([R.choice(APERTURAS).format(**d), R.choice(NUDOS), R.choice(CIERRES)])
        num = f'{k+1:03d}'
        disp = lambda s: {'BASTON':'Bastón','ARPON':'Arpón','REVOLVER':'Revólver'}.get(s, s.capitalize())
        lugar_disp = {norm(x): x for x in LUGARES}
        body.append(f'''<div class="pg lv{nivel}"><div class="hdr">— SOPA DE SOSPECHOSOS —</div>
<div class="caso">CASO:{num}</div><div class="tit">{esc(used_titles[k])}</div>
<div class="nivel">NIVEL {nivel} · EXPEDIENTE SIN CERRAR</div>
<div class="row"><span class="lab">ESCENARIO</span><span>{esc(esc_[0].upper()+esc_[1:])}</span></div>
<div class="row"><span class="lab">VÍCTIMA</span><span>{esc(vic[0].upper()+vic[1:])}</span></div>
<div class="inf"><b>INFORME DEL CASO</b><br>{esc(story)}</div>
<div class="stamp">CONFIDENCIAL</div>
<div class="box3"><div class="opt"><b>SOSPECHOSOS</b>{'<br>'.join(esc(s) for s in sos)}</div>
<div class="opt"><b>ARMAS</b>{'<br>'.join(esc(disp(a)) for a in armas)}</div>
<div class="opt"><b>LUGARES</b>{'<br>'.join(esc(lugar_disp[l]) for l in lugs)}</div></div>
<p style="margin-top:4mm;font-size:8.5pt"><b>Dirección de búsqueda:</b> {NIVEL_TXT[nivel]}</p>
<div class="ftr">— {2*k+2} —</div></div>''')
        rows = ''.join('<tr>' + ''.join(f'<td>{ch}</td>' for ch in row) + '</tr>' for row in grid)
        wl = ''.join(f'<div>□ {w}</div>' for w in sorted(words))
        body.append(f'''<div class="pg lv{nivel}"><div class="hdr">— SOPA DE SOSPECHOSOS · CASO:{num} —</div>
<table class="g">{rows}</table>
<div style="font-family:Inter;font-weight:800;font-size:8pt;letter-spacing:1px;margin:0 2mm 1mm">PALABRAS A ENCONTRAR (más las armas y lugares del informe)</div>
<div class="words">{wl}</div>
<div class="ans"><span class="k">A</span><span class="l">Asesino:</span><span class="k">W</span><span class="l">Arma:</span><span class="k">L</span><span class="l">Escena:</span></div>
<div class="ftr">— {2*k+3} —</div></div>''')
        # celdas usadas
        used = set()
        for w, (r, c, dr, dc) in placed:
            for i in range(len(w)): used.add((r+dr*i, c+dc*i))
        srows = ''.join('<tr>' + ''.join(
            f'<td class="{"f" if (r,c) in used else "x"}">{grid[r][c]}</td>' for c in range(len(grid))) + '</tr>'
            for r in range(len(grid)))
        sols.append(f'<div class="c"><b>CASO {num}</b> · {esc(culp)} · {esc(disp(arma_ok))} · {esc(lugar_disp[lugar_ok])}<table class="g">{srows}</table></div>')
    pg = 2*48 + 2
    for i in range(0, len(sols), 4):
        pg += 1
        body.append(f'<div class="pg"><div class="hdr">— SOLUCIONES —</div><p style="font-size:8pt;text-align:center">En rojo, las letras sobrantes que forman el nombre del asesino.</p><div class="sol">{"".join(sols[i:i+4])}</div><div class="ftr">— {pg} —</div></div>')
    build('01-Sopa-de-sospechosos', 'Sopa de sospechosos', css, ''.join(body))

if __name__ == '__main__':
    main()
