"""Libro 5: El archivo de los inocentes. Lista gigante + 16 pistas = un solo culpable."""
from common import *

BASE_N = """Luz Ana Sara Lara Rosa Nora Ruth Cloe Inés Luis José Juan María Iván Pol Gael Saúl Adán Joel Iker Raúl Uriel
Kira Wendy Wanda Kelly Karen Kevin Karim Keila Katia Kenia Kiara Queralt Joaquín Quique Wilma William
Alba Yago Aurora Santiago Mateo Elsa Elda Ester Belén Irene Noemí Gemma Bella Celeste Vera Mara Zoe Emma Aina Iria Lola Sol Nil
Marina Lorena Dolores Verónica Andrea Carolina Patricia Victoria Teresa Aitana Gabriela Federica Sebastiana Mercedes
Arianna Annabel Marissa Susanna Gissela Vanessa Estefanía Daniela Ariadna Juliana Jacinta Javiera Juanita Blanca
Alicia Ángela Rubén David Isaac Ramón Ángel Félix Melchor Enrique Vicente Simón Dario Hugo Bruno Tomás Elías Abril Olivia
Marta Pilar Rocío Carmen Nuria Silvia Raquel Lucía Paula Julia Clara Diana Sonia Óscar Pedro Pablo Diego Lucas Marcos
Hernán Fermín Benito Ciro Teo Leo Gil Max Eloy Rui Tito Bea Pía Edu Fede Nacho Toño Ulises Ofelia Celia Delia""".split()
CAPS = ['El reloj roto','La llave oxidada','Pasillo norte','El paraguas negro','Noche sin luna','La lámpara del sótano',
 'Ecos del archivo','El candado azul','Polvo y silencio','La brújula perdida','Habitación sin número','El espejo empañado',
 'Cartas sin remitente','La linterna apagada','La cámara sellada','Turno de madrugada','El maletín gris','Firmas falsas',
 'El último silencio','El sobre lacrado']
OBJ_CAPS = {'El reloj roto','La llave oxidada','El paraguas negro','La lámpara del sótano','El candado azul','La brújula perdida',
 'El espejo empañado','La linterna apagada','El maletín gris','El sobre lacrado'}
ROWS, COLS = 40, 5
PER = ROWS * COLS
PAGES = 150
CONS = set('BCDFGHJKLMNÑPQRSTVWXYZ')

def L(nm): return len(norm(nm).replace(' ', ''))

def main():
    R = rng(505)
    names = []
    simples = [n for n in BASE_N]
    def rnd_name():
        if R.random() < 0.45:
            a, b = R.sample(simples, 2); return f'{a} {b}'
        return R.choice(simples)
    names = [rnd_name() for _ in range(PAGES * PER)]
    pages_per_cap = PAGES // len(CAPS)
    cap_of = lambda pg: CAPS[min(pg // pages_per_cap, len(CAPS)-1)]
    # culpable
    target_pg = R.randrange(60, 110)
    while cap_of(target_pg) not in OBJ_CAPS: target_pg += 1
    culprit = 'Mariela'
    tpos = R.randrange(PER)
    while tpos % ROWS == 0: tpos = R.randrange(PER)
    tidx = target_pg * PER + tpos
    names[tidx] = culprit
    # Alba / Yago marcadores: primeras apariciones
    for i, nm in enumerate(names):
        if nm in ('Alba', 'Yago', 'Aurora', 'Pantoja'): names[i] = R.choice(['Lola', 'Elsa', 'Nil'])
    alba_pg = target_pg - R.randint(4, 9); yago_pg = target_pg + R.randint(3, 8)
    names[alba_pg * PER + R.randrange(PER)] = 'Alba'
    names[yago_pg * PER + R.randrange(PER)] = 'Yago'
    for _ in range(40):  # apariciones posteriores, no cambian la «primera aparición»
        p = R.randrange(yago_pg + 1, PAGES); names[p * PER + R.randrange(PER)] = R.choice(['Alba', 'Yago'])
    aurora_pg = target_pg + R.choice([-2, -1, 1, 2])
    names[aurora_pg * PER + R.randrange(PER)] = 'Aurora'
    for _ in range(25):
        p = R.randrange(PAGES)
        if abs(p - target_pg) > 6: names[p * PER + R.randrange(PER)] = 'Aurora'
    letra = 'E'
    def page_of(i): return i // PER
    def pnames(pg): return names[pg * PER:(pg + 1) * PER]
    def checks(i):
        nm = names[i]; n = norm(nm); pg = page_of(i); pos = i % PER
        if not (L(nm) < 11): return False                                    # P1
        if n.startswith('J'): return False                                   # P2
        if 'A' not in n: return False                                        # P3
        if L(nm) % 2 == 0: return False                                      # P4
        if any(n[j] == n[j+1] and n[j] in CONS for j in range(len(n)-1)): return False  # P5
        if any(ch in n for ch in 'KWQ'): return False                         # P6
        if ' ' in nm: return False                                           # P7 simple
        if letra not in n: return False                                      # P8
        if not (alba_first <= pg <= yago_first): return False                 # P9
        if cap_of(pg) not in OBJ_CAPS: return False                          # P10
        pn = pnames(pg)
        if not any(pn.count(x) == 2 for x in set(pn)): return False          # P11
        if not any(L(names[j]) == 4 and ' ' not in names[j] for j in range(max(pg*PER, i-3), min((pg+1)*PER, i+4)) if j != i): return False  # P12
        if not (set(norm(pn[-1])) & set(n) - {' '}): return False            # P13
        if not any(abs(pg - a) <= 2 for a in aurora_pgs): return False       # P14
        col = pos // ROWS
        if col not in (1, 2, 3): return False                                # P15 ni primera ni última columna
        if pos % ROWS == 0 or ' ' not in names[i-1]: return False             # P16 justo encima: nombre compuesto
        return True
    # asegurar que el culpable cumple: encima compuesto, cerca un nombre de 4 letras, columna central
    col = R.choice([1, 2, 3]); row = R.randrange(1, ROWS - 4)
    tpos = col * ROWS + row; names[tidx] = R.choice(['Lola', 'Elsa']); tidx = target_pg * PER + tpos; names[tidx] = culprit
    names[tidx - 1] = 'Rosa Celeste'; names[tidx + 2] = 'Nora'
    for it in range(60):
        alba_first = next(i for i, x in enumerate(names) if x == 'Alba') // PER
        yago_first = next(i for i, x in enumerate(names) if x == 'Yago') // PER
        aurora_pgs = sorted({i // PER for i, x in enumerate(names) if x == 'Aurora'})
        pn = pnames(target_pg)
        if not any(pn.count(x) == 2 for x in set(pn)):
            names[target_pg*PER + (tpos + 50) % PER] = names[target_pg*PER + (tpos + 90) % PER]
        if not (set(norm(pn[-1])) & set(norm(culprit))):
            names[(target_pg+1)*PER - 1] = 'Martín'
        surv = [i for i in range(len(names)) if checks(i)]
        if surv == [tidx]: break
        for i in surv:
            if i != tidx: names[i] = R.choice(['Kevin', 'Wendy', 'Iker', 'Rosa Kelly', 'Joel'])
    else:
        raise RuntimeError('no converge')
    assert surv == [tidx] and checks(tidx)
    print('culpable', culprit, 'id', tidx + 1, 'pag', target_pg + 1, 'alba', alba_first + 1, 'yago', yago_first + 1)

    pistas = [
     ('P-01', 'El nombre del culpable tiene menos de 11 letras (sin contar espacios).'),
     ('P-02', 'El nombre del culpable no empieza por la letra J.'),
     ('P-03', 'El nombre del culpable contiene la letra A.'),
     ('P-04', 'El nombre del culpable tiene un número impar de letras.'),
     ('P-05', 'El nombre del culpable no tiene dos consonantes iguales seguidas (LL, RR, NN...).'),
     ('P-06', 'Las letras K, W y Q no aparecen en el nombre del culpable.'),
     ('P-07', 'El culpable tiene un solo nombre de pila: no es un nombre compuesto.'),
     ('P-08', f'El nombre del culpable contiene la letra {letra}.'),
     ('P-09', 'La página del culpable está entre la primera aparición de «Alba» y la primera aparición de «Yago» (ambas incluidas).'),
     ('P-10', 'El culpable aparece en un capítulo cuyo título nombra un objeto.'),
     ('P-11', 'En la página del culpable hay al menos un nombre que aparece exactamente dos veces.'),
     ('P-12', 'A no más de tres posiciones del culpable (en la misma página) hay un nombre simple de exactamente cuatro letras.'),
     ('P-13', 'El último nombre de la página comparte al menos una letra con el nombre del culpable.'),
     ('P-14', 'La página del culpable está a no más de dos páginas de distancia de alguna página donde aparece «Aurora».'),
     ('P-15', 'El culpable no está ni en la primera ni en la última columna de su página.'),
     ('P-16', 'Justo encima del culpable, en la misma columna, hay un nombre compuesto.'),
    ]
    css = """
@page { size: A4; margin: 0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'JetBrains Mono',monospace; color:#2b2620; }
.pg { width:210mm; height:297mm; padding:12mm 12mm 10mm; position:relative; break-after:page; overflow:hidden; background:#efe6d2; }
.hd { display:flex; justify-content:space-between; font-size:7pt; letter-spacing:1px; border-bottom:1px solid #8a7d66; padding-bottom:1.5mm; }
.cap { font-family:'Inter',sans-serif; font-weight:900; font-size:11pt; margin:2mm 0 1mm; text-transform:uppercase; }
.cols { display:grid; grid-template-columns:repeat(5, 1fr); gap:0 3mm; font-size:6.9pt; }
.e { display:flex; gap:1.5mm; height:6.05mm; align-items:center; border-bottom:.3px solid #c9bc9f; white-space:nowrap; overflow:hidden; }
.e i { color:#8a7d66; font-style:normal; width:9mm; }
.ft { position:absolute; bottom:5mm; left:12mm; right:12mm; display:flex; justify-content:space-between; font-size:7pt; }
.cover { background:#1d1a16; color:#efe6d2; padding:22mm; display:flex; flex-direction:column; justify-content:space-between; }
.cover h1 { font-family:'Inter',sans-serif; font-size:44pt; font-weight:900; line-height:1; margin:0; }
.stamp { border:3px solid #b33; color:#b33; font-family:'Inter',sans-serif; font-weight:900; padding:2mm 4mm; transform:rotate(-8deg); display:inline-block; letter-spacing:3px; }
.txt p { font-family:'Charter',serif; font-size:11.5pt; line-height:1.55; }
.pist { display:grid; grid-template-columns:1fr 1fr; gap:3mm; }
.pist div { background:#e2d6bb; padding:3mm; font-size:8.6pt; line-height:1.4; border-left:3px solid #2b2620; }
.pist b { display:block; font-family:'Inter',sans-serif; margin-bottom:1mm; }
"""
    body = [f'''<div class="pg cover"><div style="letter-spacing:4px;font-size:8pt">DIRECCIÓN GENERAL · ARCHIVO CENTRAL</div>
<div><h1>EL ARCHIVO<br>DE LOS<br>INOCENTES</h1><p style="margin-top:6mm">EXPEDIENTE {PAGES*PER:,} · ACCESO RESTRINGIDO</p><p>MISTERIO DE LÓGICA EXTREMA</p></div>
<div><span class="stamp">ARCHIVO SELLADO</span><p style="margin-top:12mm;font-size:9pt;border:1px solid #efe6d2;padding:4mm">NOTA DE CUSTODIA: entre {PAGES*PER:,} nombres hay uno solo que no es inocente.</p></div></div>'''.replace(',', '.')]
    body.append(f'''<div class="pg txt"><div class="hd"><span>ARCHIVO CENTRAL · COPIA DE TRABAJO</span><span>FOLIO I</span></div>
<div class="cap" style="font-size:18pt;margin-top:6mm">Reglas de investigación</div>
<p><b>01.</b> Este archivo contiene {PAGES*PER:,} registros con un número único (ID) y un nombre de pila. Cada página tiene cinco columnas de cuarenta nombres. Las posiciones se cuentan de arriba abajo dentro de cada columna, y las columnas de izquierda a derecha.</p>
<p><b>02.</b> «A no más de tres posiciones» significa que entre los dos nombres hay como máximo dos registros, contando por ID dentro de la misma página.</p>
<p><b>03.</b> Las tildes no cuentan como letras distintas: Á es A. Los espacios no son letras.</p>
<p><b>04.</b> Trabaja con orden: anota en una hoja los candidatos que sobreviven a cada pista. Empieza por las pistas que reducen las páginas (P-09, P-10, P-14) y después estudia nombre por nombre.</p>
<p><b>05.</b> Solo un nombre cumple las dieciséis pistas a la vez. La solución está al final del libro, en un sobre sellado. Ábrelo solo cuando estés seguro.</p>
<div class="ft"><span>EXP. {PAGES*PER:,} / DOCUMENTO INTERNO</span><span>I</span></div></div>'''.replace(f'{PAGES*PER:,}', f'{PAGES*PER:,}'.replace(',', '.')))
    body.append('<div class="pg txt"><div class="hd"><span>TRANSCRIPCIÓN DE LA AUDITORA</span><span>FOLIO II</span></div><div class="cap" style="font-size:18pt;margin:6mm 0 4mm">Las 16 pistas</div><div class="pist">'
                + ''.join(f'<div><b>{a}</b>{esc(b)}</div>' for a, b in pistas) + '</div><div class="ft"><span>NO REORDENAR</span><span>II</span></div></div>')
    caps_txt = ''.join(f'<p>Sección {i+1:02d} · {esc(c)} · páginas {i*pages_per_cap+1:03d}-{(i+1)*pages_per_cap:03d}</p>' for i, c in enumerate(CAPS))
    body.append(f'<div class="pg txt"><div class="hd"><span>ÍNDICE</span><span>FOLIO III</span></div><div class="cap" style="font-size:18pt;margin:6mm 0">Índice de secciones</div>{caps_txt}<div class="ft"><span></span><span>III</span></div></div>')
    for pg in range(PAGES):
        cols = []
        for c in range(COLS):
            ent = ''.join(f'<div class="e"><i>{pg*PER + c*ROWS + r + 1:05d}</i>{esc(names[pg*PER + c*ROWS + r])}</div>' for r in range(ROWS))
            cols.append(f'<div>{ent}</div>')
        body.append(f'<div class="pg"><div class="hd"><span>SECCIÓN {CAPS.index(cap_of(pg))+1:02d} / {esc(cap_of(pg).upper())}</span><span>FOLIO {pg+1:03d}</span></div>'
                    f'<div class="cols">{"".join(cols)}</div><div class="ft"><span>EXP. 30.000 / ARCHIVO CENTRAL</span><span>{pg+1}</span></div></div>')
    body.append('<div class="pg cover" style="justify-content:center;text-align:center"><span class="stamp" style="font-size:16pt">SOBRE SELLADO</span><p style="margin-top:10mm">Si todavía no tienes un nombre, no pases la página.</p></div>')
    body.append(f'''<div class="pg txt"><div class="hd"><span>RESOLUCIÓN DEL EXPEDIENTE</span><span>FOLIO FINAL</span></div>
<div class="cap" style="font-size:18pt;margin:6mm 0">El culpable</div>
<p style="font-size:16pt"><b>{culprit}</b> · ID {tidx+1:05d} · página {target_pg+1}, columna {tpos//ROWS + 1}, posición {tpos%ROWS + 1}.</p>
<p>Cómo se llega: la primera «Alba» está en la página {alba_first+1} y el primer «Yago» en la {yago_first+1} (P-09). Dentro de ese tramo, solo sirven las páginas de capítulos con objeto (P-10) cercanas a una «Aurora» (P-14). En esas páginas, las pistas de nombre (P-01 a P-08) dejan solo nombres simples, impares, con A y con {letra}, sin K, W ni Q. De esos, solo uno tiene un nombre compuesto justo encima, un nombre de cuatro letras a tres posiciones o menos, está en una columna central y su página cumple P-11 y P-13: {culprit}.</p>
<div class="ft"><span></span><span>FIN</span></div></div>''')
    build('05-El-archivo-de-los-inocentes', 'El archivo de los inocentes', css, ''.join(body))

if __name__ == '__main__':
    main()
