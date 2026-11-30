"""Utilidades comunes para generar los libros de juegos de ModoLibro."""
import os, random, subprocess, html as _html, unicodedata

BASE = os.path.dirname(os.path.abspath(__file__))
esc = _html.escape

def norm(s):
    """Mayúsculas sin tildes (la Ñ se conserva)."""
    s = s.upper().replace('Ñ', '\x00')
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
    return s.replace('\x00', 'Ñ')

def build(slug, title, css, body):
    h = os.path.join(BASE, 'html', slug + '.html')
    p = os.path.join(BASE, 'pdf', slug + '.pdf')
    with open(h, 'w', encoding='utf8') as f:
        f.write(f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{esc(title)}</title>'
                f'<style>{css}</style></head><body>{body}</body></html>')
    subprocess.run(['node', os.path.join(BASE, 'render.js'), h, p], check=True)
    n = subprocess.run(['pdfinfo', p], capture_output=True, text=True).stdout
    pages = [l for l in n.splitlines() if l.startswith('Pages')][0].split()[-1]
    print(f'{slug}: {pages} páginas -> {p}')
    return p

# ---------- Bancos de nombres y temas (todo ficticio) ----------
NOMBRES = ['Adela','Bruno','Camila','Darío','Elena','Fausto','Gloria','Héctor','Irene','Julián',
           'Karina','Leandro','Mónica','Nicolás','Olga','Pablo','Quintín','Rebeca','Sergio','Tamara',
           'Ulises','Valeria','Walter','Ximena','Yago','Zoe','Aurelio','Berta','Ciro','Dalia',
           'Emilio','Fabiola','Gonzalo','Hilda','Ismael','Jimena','Lorenzo','Marta','Néstor','Octavia',
           'Patricio','Rosario','Silvio','Teresa','Vicente','Amparo','Benito','Clara','Esteban','Flora',
           'Gregorio','Inés','Joaquín','Lidia','Mateo','Noelia','Óscar','Paula','Ramiro','Sonia']

LUGARES = ['Biblioteca','Cocina','Bodega','Invernadero','Capilla','Ático','Sótano','Salón','Despacho',
           'Comedor','Jardín','Galería','Establo','Torre','Taller','Muelle','Garaje','Terraza',
           'Vestíbulo','Lavandería','Observatorio','Gimnasio','Faro','Andén','Camarote','Palco']

ARMAS = ['Candelabro','Cuerda','Veneno','Llave inglesa','Daga','Martillo','Tijeras','Bastón',
         'Atizador','Pisapapeles','Bufanda','Trofeo','Hacha','Jeringa','Ballesta','Botella',
         'Estatuilla','Reloj','Cuchillo','Pala','Revólver','Cadena','Ancla','Arpón']

ESCENARIOS = ['la mansión Ferré','el Hotel Faro Viejo','el Teatro Ópalo','la bodega Saldaña',
              'el tren nocturno a Valdeniebla','el museo de Villa Cardo','el crucero Estrella del Sur',
              'el colegio San Telmo','el circo Bambalinas','la estación de esquí Cumbre Blanca',
              'el castillo de Monteseco','la radio de Ciudad Ondina','el faro de Punta Lumbre',
              'la feria de Puerto Salitre','el observatorio del Cerro Alto','el hospital Santa Brisa']

VICTIMAS = ['el mayordomo','la condesa','el chef','la directora','el relojero','la cantante',
            'el coleccionista','la jueza','el profesor','la heredera','el capitán','la bibliotecaria',
            'el banquero','la actriz','el jardinero','la periodista','el anticuario','la doctora']

def rng(seed):
    return random.Random(seed)

FEM = set('Adela Camila Elena Gloria Irene Karina Mónica Olga Rebeca Tamara Valeria Ximena Zoe Berta Dalia Fabiola Hilda Jimena Marta Octavia Rosario Teresa Amparo Clara Flora Inés Lidia Noelia Paula Sonia'.split())
def fem(nombre): return nombre in FEM
def g(nombre, masc, femen): return femen if nombre in FEM else masc
