# -*- coding: utf-8 -*-
"""Genera index.html metiendo en web/plantilla.html el codigo de BibliotecaGC.py,
voronoi_dyv.py y applet_voronoi.sage (SageMathCell no puede leer el repo privado).
Uso: python construir_web.py"""
import html, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def leer(nombre, quitar):
    with open(nombre, encoding='utf-8') as f:
        return ''.join(l for l in f if not l.startswith(quitar))

codigo = '\n'.join(['# ===== BibliotecaGC.py =====', leer('BibliotecaGC.py', '#!'),
                    '# ===== voronoi_dyv.py =====', leer('voronoi_dyv.py', 'from BibliotecaGC'),
                    '# ===== applet_voronoi.sage =====', leer('applet_voronoi.sage', "load('voronoi_dyv.py')")])
assert '</script' not in codigo
with open('web/plantilla.html', encoding='utf-8') as f:
    web = f.read().replace('{{CODIGO}}', codigo).replace('{{CODIGO_HTML}}', html.escape(codigo))
with open('index.html', 'w', encoding='utf-8', newline='\n') as f:
    f.write(web)
print('index.html generado (%d lineas de codigo Sage)' % codigo.count('\n'))
