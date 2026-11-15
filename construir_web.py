# -*- coding: utf-8 -*-
"""Genera index.html metiendo en web/plantilla.html el codigo de BibliotecaGC.py,
voronoi_dyv.py y applet_voronoi.sage (SageMathCell no puede leer el repo privado).
Los .py se ejecutan con exec, como hace load() con un .py: sin el preparser de Sage.
Uso: python construir_web.py"""
import html, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def leer(nombre, quitar):
    with open(nombre, encoding='utf-8') as f:
        return ''.join(l for l in f if not l.startswith(quitar))

python = leer('BibliotecaGC.py', '#!') + '\n' + leer('voronoi_dyv.py', 'from BibliotecaGC')
applet = leer('applet_voronoi.sage', "load('voronoi_dyv.py')")
codigo = '# ===== BibliotecaGC.py y voronoi_dyv.py =====\nexec(%r)\n# ===== applet_voronoi.sage =====\n%s' % (python, applet)
legible = '\n'.join(['# ===== BibliotecaGC.py =====', leer('BibliotecaGC.py', '#!'),
                     '# ===== voronoi_dyv.py =====', leer('voronoi_dyv.py', 'from BibliotecaGC'),
                     '# ===== applet_voronoi.sage =====', applet])
assert '</script' not in codigo
with open('web/plantilla.html', encoding='utf-8') as f:
    web = f.read().replace('{{CODIGO}}', codigo).replace('{{CODIGO_HTML}}', html.escape(legible))
with open('index.html', 'w', encoding='utf-8', newline='\n') as f:
    f.write(web)
print('index.html generado (%d lineas de codigo)' % legible.count('\n'))
