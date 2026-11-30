"""Libro 3: Crimidoku · Crímenes en el tiempo. 5 épocas, 40 casos, de 5x5 a 8x8."""
from common import *
import gen_02_crimidoku as G

EPOCAS = [
 dict(nombre='Capítulo 1 · El castillo medieval', color='#7a3b2e', fondo='#f3e6cf',
      intro='Año 1247. En el castillo del barón de Monteseco, las intrigas por la corona se resuelven con veneno y puñal.',
      hab=['Gran salón','Armería','Capilla','Cocina','Mazmorra','Torre','Establo','Herrería','Patio'],
      bloq={'barril':'🛢️','armadura':'🛡️','yunque':'⚒️','hoguera':'🔥'}, art={'barril':'un barril','armadura':'una armadura','yunque':'un yunque','hoguera':'una hoguera'},
      avat=['🤴','👸','🧙','💂','🧑‍🌾','🥷','👳','🧝'], vic=['el barón','la dama de compañía','el bufón','el alquimista','el escudero','la cocinera real','el heraldo','el obispo']),
 dict(nombre='Capítulo 2 · El salvaje Oeste', color='#a0522d', fondo='#f7e7d0',
      intro='1879, pueblo de Polvo Rojo. Un sheriff cansado, una diligencia que no llega y demasiados forasteros en el salón.',
      hab=['Salón','Banco','Cárcel','Herrería','Hotel','Establo','Oficina del sheriff','Barbería','Iglesia'],
      bloq={'cactus':'🌵','barril':'🛢️','caballo':'🐎','carreta':'🛒'}, art={'cactus':'un cactus','barril':'un barril','caballo':'un caballo','carreta':'una carreta'},
      avat=['🤠','👩‍🦰','🧔','👴','👩‍🌾','💂','🧑‍🎤','👵'], vic=['el banquero','la pianista del salón','el sheriff','el buscador de oro','el telegrafista','la dueña del hotel','el predicador','el herrero']),
 dict(nombre='Capítulo 3 · Las arenas del faraón', color='#b8860b', fondo='#fbf1d6',
      intro='Tebas, año 1320 a. C. En el templo de la diosa gato, alguien no quiere que se abra la tumba del escriba.',
      hab=['Templo','Tumba','Mercado','Palacio','Río','Taller','Biblioteca','Cámara real','Jardín'],
      bloq={'estatua':'🗿','vasija':'🏺','palmera':'🌴','camello':'🐪'}, art={'estatua':'una estatua','vasija':'una vasija','palmera':'una palmera','camello':'un camello'},
      avat=['👳','🧕','🧔','👸','🤴','🧙','👲','👩‍🦳'], vic=['el sumo sacerdote','la escriba','el embalsamador','la reina madre','el arquitecto','el mercader','la sacerdotisa','el guardián de la tumba']),
 dict(nombre='Capítulo 4 · Piratas del Caribe Rojo', color='#1f4e79', fondo='#e3edf5',
      intro='1715. A bordo del galeón La Sirena Negra, el botín desaparece y el capitán aparece sin vida.',
      hab=['Cubierta','Bodega','Camarote','Cocina','Cofa','Calabozo','Armería','Puente','Enfermería'],
      bloq={'cañón':'💣','ancla':'⚓','cofre':'💰','timón':'☸️'}, art={'cañón':'un cañón','ancla':'un ancla','cofre':'un cofre','timón':'el timón'},
      avat=['🏴‍☠️','🦜','👩‍🦰','🧔','👨‍🦲','🧑‍🍳','👳','👵'], vic=['el capitán','la contramaestre','el cocinero','el cartógrafo','el grumete','la navegante','el médico de a bordo','el tesorero']),
 dict(nombre='Capítulo 5 · Estación Orbital 2187', color='#3d2c8d', fondo='#e9e6f7',
      intro='Año 2187. En la estación Kepler-9, a 400 km de la Tierra, no hay a dónde huir.',
      hab=['Puente','Laboratorio','Hangar','Comedor','Enfermería','Invernadero','Reactor','Cápsulas','Observatorio'],
      bloq={'robot':'🤖','cohete':'🚀','ordenador':'💻','reactor':'⚛️'}, art={'robot':'un robot','cohete':'un cohete','ordenador':'un ordenador','reactor':'un núcleo de reactor'},
      avat=['👩‍🚀','🧑‍🔬','👨‍🚀','🤖','👽','🧑‍✈️','👩‍💻','🧑‍🔧'], vic=['la comandante','el ingeniero jefe','la bióloga','el piloto','la doctora','el técnico del reactor','el embajador','la científica']),
]
TIT = ['Traición en la torre','El vino del banquete','La llave de la mazmorra','Un juglar sospechoso','El torneo','Noche de luna llena','El sello real','La última misa',
 'Duelo al amanecer','La diligencia de las seis','Oro en la mina','Partida de póquer','El forastero','La horca vacía','Billetes falsos','Tormenta de arena',
 'La maldición del escriba','El escarabajo de oro','Crecida del Nilo','El ojo de Horus','La momia equivocada','El banquete del faraón','Perfume de loto','El papiro robado',
 'El mapa del tesoro','Motín a bordo','Bandera negra','La isla sin nombre','Tormenta en el Caribe','El loro testigo','Pólvora mojada','La última botella de ron',
 'Fallo en el soporte vital','La cápsula vacía','Silencio en el puente','Código rojo','El androide','Lluvia de meteoritos','Gravedad cero','El último mensaje']

def setup(ep):
    G.ITEMS_BLOQ.clear(); G.ITEMS_BLOQ.update(ep['bloq'])
    G.ART.update(ep['art'])
    G.HAB[:] = ep['hab']
    G.ITEMS_OK.update({'silla': '🪑', 'cama': '🛏️', 'alfombra': '🟫'})

def main():
    R = rng(303)
    css = G_css = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin:0; font-family:'Caladea',serif; color:#2a2118; }
.pg { width:210mm; height:297mm; padding:16mm 16mm; position:relative; break-after:page; overflow:hidden; }
.cap { display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; color:#fff; }
.cap h1 { font-family:'Inter',sans-serif; font-size:30pt; font-weight:900; margin:0 0 6mm; }
.cap p { font-size:14pt; max-width:140mm; font-style:italic; }
.cap .big { font-size:80pt; }
.top { display:flex; justify-content:space-between; align-items:flex-end; border-bottom:3px double currentColor; padding-bottom:2mm; }
.top .n { font-family:'Inter',sans-serif; font-size:24pt; font-weight:900; } .top .e { font-size:10pt; font-style:italic; }
h2 { font-family:'Inter',sans-serif; font-size:16pt; margin:4mm 0 1mm; }
.intro { font-size:11pt; font-style:italic; margin-bottom:4mm; }
.wrap { display:flex; gap:6mm; align-items:flex-start; }
table.g { border-collapse:collapse; }
table.g th { font-size:8pt; color:#777; font-family:'Inter',sans-serif; padding:0 1mm; }
table.g td { position:relative; text-align:center; vertical-align:middle; }
.s5 td { width:21mm; height:21mm; } .s6 td { width:18mm; height:18mm; } .s7 td { width:15.5mm; height:15.5mm; } .s8 td { width:13.6mm; height:13.6mm; }
.ic { font-size:15pt; }
.rl { position:absolute; top:.6mm; left:1mm; font-size:5.8pt; font-weight:700; text-transform:uppercase; font-family:'Inter',sans-serif; text-align:left; line-height:1; }
.who { position:absolute; inset:0; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:11pt; font-family:'Inter',sans-serif; }
.who.v { color:#b00; } .who.k { background:rgba(176,0,0,.25); }
.side { flex:1; } .notas { font-size:7pt; margin-top:3mm; font-family:'Inter',sans-serif; }
.nt td { width:6mm !important; height:6mm !important; background:#fff !important; } .nt .ic, .nt .rl { display:none; } .nt th { font-size:5pt !important; }
.sus2 { display:grid; grid-template-columns:1fr 1fr; gap:2mm 6mm; margin-top:5mm; }
.p { display:flex; gap:2mm; margin-bottom:2mm; break-inside:avoid; border:1.5px solid currentColor; border-radius:3mm; padding:2mm; background:rgba(255,255,255,.6); }
.av { width:12mm; height:12mm; border-radius:2mm; display:flex; align-items:center; justify-content:center; font-size:20pt; flex:none; background:rgba(0,0,0,.06); }
.av.v { background:rgba(176,0,0,.15); }
.p ul { margin:0; padding-left:4mm; font-size:9.5pt; } .p b { font-family:'Inter',sans-serif; font-size:9.5pt; }
.leg { position:absolute; bottom:30mm; left:16mm; right:16mm; font-size:8pt; font-family:'Inter',sans-serif; border-top:1px solid currentColor; padding-top:2mm; }
.q { position:absolute; bottom:16mm; left:16mm; right:16mm; border:2px solid currentColor; padding:3mm; font-weight:700; font-family:'Inter',sans-serif; display:flex; justify-content:space-between; }
.ftr { position:absolute; bottom:7mm; left:0; right:0; text-align:center; font-size:8pt; }
.sols { display:grid; grid-template-columns:1fr 1fr; gap:6mm; margin-top:4mm; }
.sols .c { font-size:8.5pt; } .sols td { width:9.5mm !important; height:9.5mm !important; } .sols .ic { font-size:8pt; } .sols .rl { display:none; } .sols .who { font-size:8pt; }
.cover { background:#2a2118; color:#f3e6cf; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.cover h1 { font-family:'Inter',sans-serif; font-size:50pt; font-weight:900; margin:0; letter-spacing:-2px; }
.txt p, .txt li { font-size:12pt; line-height:1.5; }
"""
    body = ['''<div class="pg cover"><div style="letter-spacing:6px">MODOLIBRO</div><h1>CRIMIDOKU</h1>
<div style="font-family:Inter;font-size:20pt;font-weight:700;margin-top:2mm">CRÍMENES EN EL TIEMPO</div>
<div style="font-size:60pt;margin:14mm 0">🏰 🤠 🏺 🏴‍☠️ 🚀</div>
<div style="font-size:13pt">40 casos en 5 épocas · tableros de 5×5 a 8×8</div></div>''']
    body.append('''<div class="pg txt"><div class="top"><span class="n">Cómo se juega</span><span class="e">Reglas del viajero</span></div>
<p>Una máquina del tiempo averiada te deja caer en cinco épocas distintas. En cada una, alguien acaba de morir. Tu trabajo: ubicar a cada persona en el plano y descubrir al culpable.</p>
<ol><li><b>Una persona por fila y una por columna</b>, como en un sudoku.</li>
<li>Nadie puede estar en una casilla con un objeto que ocupa el espacio (cada época tiene los suyos: barriles, cactus, estatuas, cañones, robots...). La leyenda de cada caso te dice cuáles son.</li>
<li>Sí se puede estar sobre 🪑 una silla, 🛏️ una cama o 🟫 una alfombra.</li>
<li>«Al lado» significa arriba, abajo, a la izquierda o a la derecha.</li>
<li>Todas las declaraciones son verdaderas.</li></ol>
<p><b>La regla del crimen:</b> el asesino es la única persona que estaba en la misma habitación que la víctima.</p>
<p><b>Dificultad:</b> cada capítulo empieza en 5×5 y termina en 8×8. Si te atascas, usa el borrador de cada página.</p>
<div class="ftr">Crimidoku · Crímenes en el tiempo</div></div>''')
    sols = []; k = 0
    sizes = [5, 6, 6, 7, 7, 7, 8, 8]
    for ei, ep in enumerate(EPOCAS):
        setup(ep)
        body.append(f'<div class="pg cap" style="background:{ep["color"]}"><div class="big">{"".join(list(ep["bloq"].values())[:2])}</div><h1>{esc(ep["nombre"])}</h1><p>{esc(ep["intro"])}</p></div>')
        for j, n in enumerate(sizes):
            P = G.make(R, n)
            while True:
                ppl = R.sample(NOMBRES, n - 1)
                if len(set(p[0] for p in ppl)) == n - 1: break
            labels = ppl + ['Víctima']
            sus = []
            for i in range(n):
                nm = labels[i] if i < n-1 else 'La víctima'
                lis = ''.join(f'<li>{esc(G.frase(P, nm, f, R, labels))}</li>' for f in P.clues[i])
                av = '💀' if i == n-1 else ep['avat'][i % len(ep['avat'])]
                sus.append(f'<div class="p"><div class="av {"v" if i == n-1 else ""}">{av}</div><div><b>{esc(nm)}</b><ul>{lis}</ul></div></div>')
            vic = R.choice(ep['vic'])
            leg = ' · '.join(f'{ic} {nm}' for nm, ic in ep['bloq'].items())
            body.append(f'''<div class="pg" style="background:{ep['fondo']};color:#2a2118"><div class="top" style="color:{ep['color']}"><span class="n">Caso {k+1}</span><span class="e">{esc(ep['nombre'])} · {n}×{n}</span></div>
<h2>{esc(TIT[k])}</h2><div class="intro">{esc(vic[0].upper()+vic[1:])} apareció sin vida. Había {n-1} personas más en el lugar.</div>
<div class="wrap">{G.grid_html(P, "g s"+str(n))}<div class="side">{''.join(sus) if n == 5 else ''}<div class="notas"><b>BORRADOR</b>{G.grid_html(P, "g nt")}</div></div></div>
{('<div class="sus2">' + ''.join(sus) + '</div>') if n > 5 else ''}
<div class="leg">Se puede estar en: 🪑 silla · 🛏️ cama · 🟫 alfombra &nbsp;|&nbsp; No se puede estar en: {leg}</div>
<div class="q"><span>¿Quién es el asesino?</span><span>______________________</span></div>
<div class="ftr">— {k+1} —</div></div>''')
            sols.append(f'<div class="c"><b>Caso {k+1}.</b> Asesino: <b>{esc(labels[P.culprit])}</b>{G.grid_html(P, "g", labels)}</div>')
            k += 1
    for i in range(0, len(sols), 4):
        body.append(f'<div class="pg" style="background:#fff"><div class="top"><span class="n">Soluciones</span><span class="e">Casos {i+1}–{i+4}</span></div><div class="sols">{"".join(sols[i:i+4])}</div><div class="ftr">Soluciones</div></div>')
    build('03-Crimidoku-Crimenes-en-el-tiempo', 'Crimidoku · Crímenes en el tiempo', css, ''.join(body))

if __name__ == '__main__':
    main()
