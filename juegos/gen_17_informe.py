"""Libro 17: Informe con huecos. Definiciones + sopa: lo que falta es el arma y el lugar; lo que sobra, el culpable."""
from common import *
from defs import DEFS
import gen_01_sopa as S1

ARMAS_D = [w for w in ['VENENO','DAGA','CUERDA','MARTILLO','TIJERAS','BASTON','HACHA','PALA','CADENA','ANCLA'] if w in DEFS]
LUG_D = [w for w in ['COCINA','BODEGA','SALON','TORRE','JARDIN','CAPILLA','ATICO','SOTANO','GARAJE','MUELLE','FARO','TEATRO','HOTEL','MUSEO'] if w in DEFS]
BANK = [w for w in DEFS if 4 <= len(w) <= 10 and w not in ARMAS_D and w not in LUG_D and w != w[::-1]]

def hint(R, w):
    n = len(w); show = set(R.sample(range(n), max(1, n // 3)))
    return ''.join(f'<i>{ch if i in show else ""}</i>' for i, ch in enumerate(w))

def main():
    R = rng(1717)
    S1.BANCO[:] = BANK
    css = """
@page { size: A4; margin:0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'JetBrains Mono',monospace; color:#222; }
.pg { width:210mm; height:297mm; padding:14mm 16mm; position:relative; break-after:page; overflow:hidden; background:#f4f0e6;
  background-image: radial-gradient(rgba(0,0,0,.03) 1px, transparent 1px); background-size:3mm 3mm; }
.hd { text-align:center; letter-spacing:5px; font-size:9pt; }
h1 { font-family:'Inter',sans-serif; font-weight:900; text-align:center; font-size:22pt; margin:1mm 0 4mm; text-transform:uppercase; }
.meta { display:grid; grid-template-columns:28mm 1fr; gap:1.5mm; font-size:10.5pt; margin-bottom:4mm; }
.meta b { background:#222; color:#f4f0e6; padding:.8mm 2mm; font-size:8pt; letter-spacing:1px; }
.story { border:2px solid #222; background:#fffdf7; padding:4mm; font-size:10.5pt; line-height:1.5; margin-bottom:4mm; }
.defs { columns:2; column-gap:8mm; font-size:9.5pt; line-height:1.4; }
.defs div { break-inside:avoid; margin-bottom:2.6mm; }
.defs code { display:flex; gap:.6mm; margin-top:.8mm; } .defs code i { width:5mm; height:5.5mm; border:1px solid #222; background:#fff; font-style:normal; font-family:'JetBrains Mono'; font-weight:700; font-size:9pt; display:flex; align-items:center; justify-content:center; }
.stamp { position:absolute; right:14mm; top:40mm; transform:rotate(12deg); border:3px solid #a3201b; color:#a3201b; font-family:'Inter'; font-weight:900; padding:1mm 3mm; letter-spacing:2px; opacity:.7; }
table.g { border-collapse:collapse; margin:4mm auto; }
table.g td { width:11mm; height:11mm; text-align:center; font-family:'JetBrains Mono'; font-weight:700; font-size:15pt; border:1px solid #b9b2a3; background:#fff; }
.dec { display:grid; grid-template-columns:22mm 1fr; gap:3mm; margin-top:6mm; font-family:'Inter'; font-size:10pt; align-items:end; }
.dec b { background:#222; color:#fff; padding:1.5mm 2mm; text-align:center; } .dec span { border-bottom:2px solid #222; height:8mm; }
.ft { position:absolute; bottom:6mm; left:0; right:0; text-align:center; font-size:8pt; }
.cover { background:#222; color:#f4f0e6; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.cover h1 { font-size:42pt; }
.txt p, .txt li { font-family:'Charter',serif; font-size:11.5pt; line-height:1.5; }
.sol { display:grid; grid-template-columns:1fr 1fr 1fr; gap:4mm; } .sol .c { font-size:7.5pt; font-family:'Inter'; border:1px solid #222; padding:2mm; }
.sol table.g td { width:4.3mm; height:4.3mm; font-size:6.5pt; } .sol td.f { background:#d9d3c4; } .sol td.x { background:#a3201b; color:#fff; }
"""
    body = ['<div class="pg cover"><div class="hd">MODOLIBRO · ARCHIVO POLICIAL</div><h1>INFORME<br>CON HUECOS</h1><p style="font-size:13pt">El inspector dejó su informe a medias.<br>Las palabras que faltan están en la sopa... casi todas.</p><p style="margin-top:20mm">36 expedientes · 3 niveles</p></div>']
    body.append('''<div class="pg txt"><div class="hd">INSTRUCCIONES DE INVESTIGACIÓN</div><h1>Cómo cerrar un expediente</h1>
<ol><li><b>Completa el informe.</b> Cada línea del informe tiene una definición y una palabra con huecos (con algunas letras de ayuda). Escribe la palabra completa.</li>
<li><b>Busca cada palabra en la sopa de letras</b> y táchala.</li>
<li><b>Dos palabras del informe no están en la sopa.</b> Una es un arma: es el <b>arma del crimen</b>. La otra es un lugar: es la <b>escena del crimen</b>.</li>
<li><b>Las letras que nadie tachó</b>, leídas de izquierda a derecha y de arriba abajo, forman el <b>nombre del culpable</b>.</li></ol>
<p>Nivel 1: palabras hacia la derecha y hacia abajo. Nivel 2: también en diagonal. Nivel 3: también al revés.</p>
<p>Las palabras no llevan tildes. Cada palabra aparece una sola vez en la sopa.</p><div class="ft">Informe con huecos · ModoLibro</div></div>''')
    sols = []
    for k in range(36):
        nivel = k // 12 + 1
        culp = R.choice(NOMBRES); name = norm(culp).replace(' ', '')
        n = S1.NIVELES[nivel][0]
        arma = R.choice([a for a in ARMAS_D if len(a) <= n]); lugar = R.choice([l for l in LUG_D if len(l) <= n])
        while True:
            try:
                grid, words, placed = S1.make_case(R, nivel, name, arma, [], lugar, []); break
            except RuntimeError:
                culp = R.choice(NOMBRES); name = norm(culp).replace(' ', '')
        items = words + [arma, lugar]; R.shuffle(items)
        defs = ''.join(f'<div>{i+1}. {esc(DEFS[w])}<code>{hint(R, w)}</code></div>' for i, w in enumerate(items))
        vic = R.choice(VICTIMAS); esc_ = R.choice(ESCENARIOS)
        story = (f'{vic[0].upper()+vic[1:]} fue {"encontrada" if vic.startswith("la ") else "encontrado"} sin vida en {esc_}. '
                 'El inspector empezó a escribir su informe, pero una mancha de café borró media página. Solo quedaron las definiciones. '
                 'Reconstruye cada palabra y búscala en la sopa: lo que no está, y lo que sobra, cerrará el caso.')
        body.append(f'''<div class="pg"><div class="hd">— EXPEDIENTE {k+1:03d} · NIVEL {nivel} —</div><h1>{esc(R.choice(S1.TITULOS))}</h1>
<div class="meta"><b>ESCENARIO</b><span>{esc(esc_[0].upper()+esc_[1:])}</span><b>VÍCTIMA</b><span>{esc(vic[0].upper()+vic[1:])}</span></div>
<div class="story">{esc(story)}</div><div class="stamp">TOP SECRET</div><div class="defs">{defs}</div><div class="ft">— {2*k+2} —</div></div>''')
        rows = ''.join('<tr>' + ''.join(f'<td>{ch}</td>' for ch in row) + '</tr>' for row in grid)
        body.append(f'''<div class="pg"><div class="hd">— EXPEDIENTE {k+1:03d} · SOPA DE LETRAS —</div><table class="g">{rows}</table>
<div class="dec"><b>ARMA</b><span></span><b>LUGAR</b><span></span><b>ASESINO</b><span></span></div><div class="ft">— {2*k+3} —</div></div>''')
        used = set()
        for w, (r, c, dr, dc) in placed:
            for i in range(len(w)): used.add((r+dr*i, c+dc*i))
        srows = ''.join('<tr>' + ''.join(f'<td class="{"f" if (r, c) in used else "x"}">{grid[r][c]}</td>' for c in range(len(grid))) + '</tr>' for r in range(len(grid)))
        sols.append(f'<div class="c"><b>{k+1}.</b> {esc(culp)} · {arma.lower()} · {lugar.lower()}<table class="g">{srows}</table></div>')
    for i in range(0, 36, 9):
        body.append(f'<div class="pg"><div class="hd">SOLUCIONES</div><div class="sol" style="margin-top:4mm">{"".join(sols[i:i+9])}</div></div>')
    build('17-Informe-con-huecos', 'Informe con huecos', css, ''.join(body))

if __name__ == '__main__':
    main()
