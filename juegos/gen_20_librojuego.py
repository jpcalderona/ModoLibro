"""Libro 20: Investigación por números. Librojuego: visita lugares, reúne pistas, acusa."""
from common import *
import gen_04_coartadas as C4

LUGS = [('🍸','el bar del hotel'),('🛏️','la habitación de la víctima'),('🍳','la cocina'),('🚪','la recepción'),('🌳','el jardín'),
        ('📚','la biblioteca'),('🚗','el garaje'),('🧺','la lavandería'),('🎹','el salón de música'),('🏊','la piscina')]
FLAVOR = ['El lugar está en silencio. Revisas cada rincón, pero no encuentras nada que te sirva. Has perdido tiempo.',
          'Un gato negro te observa desde una repisa. Aparte de eso, nada fuera de lo normal.',
          'Encuentras una colilla, pero el conserje te dice que es suya. Pista falsa.',
          'Alguien limpió a fondo este lugar hace poco. Demasiado a fondo... aunque no hay nada más.',
          'El reloj de pared marca la hora equivocada, pero el encargado jura que siempre ha estado así.']

def main():
    R = rng(2020)
    for k_, m_ in [(4, 2), (4, 3)]:
        C4.ALLC[(k_, m_)] = C4.all_assign(k_, m_)
    css = """
@page { size: 140mm 216mm; margin:0; }
* { box-sizing:border-box; }
body { margin:0; font-family:'Charter',serif; color:#2b2118; }
.pg { width:140mm; height:216mm; padding:12mm; position:relative; break-after:page; overflow:hidden; background:#f7f0e1; }
.n { font-family:'Inter',sans-serif; font-size:8pt; letter-spacing:3px; font-weight:800; color:#8b5e34; }
h1 { font-family:'Inter',sans-serif; font-size:17pt; margin:1mm 0 3mm; }
p { font-size:10.5pt; line-height:1.5; margin:0 0 2.5mm; }
.par { border-top:1px solid #c9b48f; padding-top:2mm; margin-top:2mm; }
.par .num { font-family:'Inter',sans-serif; font-weight:900; font-size:13pt; color:#8b5e34; float:left; margin-right:2.5mm; line-height:1; }
.par p { font-size:9.8pt; margin:0 0 1.5mm; }
.go { font-family:'Inter',sans-serif; font-size:8.5pt; font-weight:700; color:#8b5e34; }
.box { border:2px solid #2b2118; padding:3mm; margin:3mm 0; font-size:9.5pt; }
.box li { margin-bottom:1mm; }
.ft { position:absolute; bottom:5mm; left:0; right:0; text-align:center; font-family:'Inter'; font-size:7pt; color:#a89; }
.cover { background:#2b2118; color:#f7f0e1; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.cover h1 { font-size:34pt; color:#f7f0e1; }
"""
    body = ['<div class="pg cover"><div class="n" style="color:#d9b98a">MODOLIBRO · LIBROJUEGO</div><h1>INVESTIGACIÓN<br>POR NÚMEROS</h1><p style="font-size:12pt">Tú eliges dónde buscar.<br>El reloj corre. Una sola acusación.</p><p style="margin-top:12mm;font-size:30pt">🕵️ ➜ 47 ➜ 112 ➜ ?</p><p>12 casos · más de 250 párrafos</p></div>']
    body.append('''<div class="pg"><div class="n">CÓMO SE JUEGA</div><h1>Reglas del librojuego</h1>
<p>Este libro no se lee de corrido. Cada caso empieza en su página de presentación, con la lista de lugares que puedes investigar. Cada lugar te envía a un <b>párrafo numerado</b>, que encontrarás más adelante, mezclado con los de todos los casos.</p>
<p><b>Tienes un tiempo limitado:</b> cada caso indica cuántas visitas puedes hacer. Anota en tu libreta las pistas que encuentres. Algunos lugares no tienen nada útil.</p>
<p>Las pistas forman un problema de lógica: cada sospechoso tuvo un valor distinto en cada categoría. Cuando creas saber quién fue, <b>acusa</b>: cada sospechoso tiene un párrafo de acusación. Solo uno te llevará al final feliz.</p>
<p><b>Puntuación:</b> 3 estrellas si resuelves con el mínimo de visitas, 2 si usas las visitas disponibles, 1 si necesitas visitas extra. 0 si acusas mal.</p>
<p>Si te quedas sin visitas y no tienes claro al culpable, puedes visitar un lugar más, pero pierdes una estrella.</p>
<div class="ft">Investigación por números · ModoLibro</div></div>''')
    paragraphs = []  # (texto) se numeran al final, barajados
    intros = []
    for k in range(12):
        m = 2 if k < 5 else 3
        people = R.sample(NOMBRES, 4)
        case = C4.make(R, 4, m, people)
        keyc = R.choice(case.cats); kci = case.cats.index(keyc)
        culp = R.randrange(4); keyv = case.vals[keyc][case.sol[kci][culp]]
        clues = [C4.frase(case, cl) for cl in case.clues]
        nlug = min(len(LUGS), len(clues) + 3)
        lugs = R.sample(LUGS, nlug)
        # repartir pistas en lugares (1-2 por lugar), y dejar lugares vacíos
        slots = list(range(nlug)); R.shuffle(slots)
        useful = slots[:min(nlug - 2, len(clues))]; empty = slots[len(useful):]
        groups = {u: [] for u in useful}
        for i, cl in enumerate(clues): groups[useful[i % len(useful)]].append(cl)
        refs = {}
        for i, (ic, nm) in enumerate(lugs):
            if i in groups:
                txt = f'<p>En {nm} encuentras a un testigo que acepta hablar contigo.</p>' + ''.join(f'<p>«{esc(c)}»</p>' for c in groups[i])
            else:
                txt = f'<p>{R.choice(FLAVOR)}</p>'
            refs[i] = len(paragraphs); paragraphs.append(('lug', k, txt + f'<p class="go">Vuelve a la presentación del caso {k+1}.</p>'))
        acc = {}
        for p in range(4):
            if p == culp:
                txt = (f'<p><b>¡Caso resuelto!</b> {esc(people[p])} palidece cuando le enseñas las pruebas. «{esc(C4.DATOS[keyc].format(v=keyv))}», le recuerdas. '
                       f'No hay salida: confiesa allí mismo.</p><p class="go">Cuenta tus visitas para tu puntuación y pasa al caso {k+2 if k < 11 else "final"}.</p>')
            else:
                txt = (f'<p><b>Error.</b> {esc(people[p])} tiene una coartada sólida, y mientras discutes, el verdadero culpable aprovecha para huir. '
                       f'Revisa tus notas: el dato clave era «{esc(C4.DATOS[keyc].format(v=keyv))}».</p><p class="go">Puedes volver a la presentación del caso {k+1} y acusar de nuevo, con 0 estrellas.</p>')
            acc[p] = len(paragraphs); paragraphs.append(('acc', k, txt))
        intros.append((k, case, people, lugs, refs, acc, keyc, keyv, len(useful)))
    order = list(range(len(paragraphs))); R.shuffle(order)
    number = {idx: i + 1 for i, idx in enumerate(order)}
    for (k, case, people, lugs, refs, acc, keyc, keyv, nuse) in intros:
        vic = R.choice(VICTIMAS); esc_ = R.choice(ESCENARIOS)
        cats = ''.join(f'<li><b>{C4.CATS[c]["t"]}:</b> {", ".join(case.vals[c])}</li>' for c in case.cats)
        lugl = ''.join(f'<li>{ic} {nm[0].upper()+nm[1:]} → <b>{number[refs[i]]}</b></li>' for i, (ic, nm) in enumerate(lugs))
        accl = ''.join(f'<li>Acusar a {esc(p)} → <b>{number[acc[j]]}</b></li>' for j, p in enumerate(people))
        body.append(f'''<div class="pg"><div class="n">CASO {k+1} DE 12</div><h1>{esc(esc_[0].upper()+esc_[1:])}</h1>
<p>Atacaron a {esc(vic)}. Hay cuatro sospechosos: <b>{", ".join(people)}</b>. Cada uno tuvo un valor distinto en cada categoría:</p><ul class="box">{cats}</ul>
<p><b>Dato clave:</b> {esc(C4.DATOS[keyc].format(v=keyv))}</p>
<p><b>Visitas disponibles: {nuse + 2}.</b> (Con {nuse} visitas bien elegidas basta para resolverlo: eso vale 3 estrellas.) ¿Dónde quieres investigar?</p><ul class="box">{lugl}</ul><ul class="box">{accl}</ul><div class="ft">Caso {k+1}</div></div>''')
    # párrafos numerados, varios por página
    items = [(number[i], paragraphs[i][2]) for i in range(len(paragraphs))]; items.sort()
    page = ''; count = 0
    for num, txt in items:
        page += f'<div class="par"><span class="num">{num}</span>{txt}</div>'; count += 1
        if count == 4:
            body.append(f'<div class="pg">{page}<div class="ft">Párrafos</div></div>'); page = ''; count = 0
    if page: body.append(f'<div class="pg">{page}<div class="ft">Párrafos</div></div>')
    body.append('<div class="pg cover"><h1>Fin del archivo</h1><p>Si resolviste los 12 casos con 3 estrellas,<br>eres oficialmente detective de ModoLibro.</p></div>')
    build('20-Investigacion-por-numeros', 'Investigación por números', css, ''.join(body))

if __name__ == '__main__':
    main()
