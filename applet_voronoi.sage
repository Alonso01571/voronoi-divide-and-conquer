# -*- coding: utf-8 -*-
# Applet SageMath: Diagrama de Voronoi por divide y venceras.
# Uso:  load('applet_voronoi.sage')   (con voronoi_dyv.py y BibliotecaGC.py en la misma carpeta)
load('voronoi_dyv.py')
from random import Random

AZUL, ROJO, VERDE, GRIS = '#1f6fd1', '#d1361f', '#1a9a4a', '#9a9a9a'

def nube(n, tipo, azar):
    if tipo == 'uniforme':       return [(azar.random(), azar.random()) for _ in range(n)]
    if tipo == 'normal':         return [(azar.gauss(0, 1), azar.gauss(0, 1)) for _ in range(n)]
    if tipo == 'circunferencia': return [(cos(t), sin(t)) for t in (float(2 * pi) * azar.random() for _ in range(n))]
    l = ceil(sqrt(n))
    return [(i, j) for i in range(l) for j in range(l)][:n]

def lineas(aristas, largo, color, grosor, estilo='-'):
    return sum((line(s, color=color, thickness=grosor, linestyle=estilo) for s in trazos(aristas, largo)), Graphics())

@interact
def applet_voronoi(n=slider(2, 400, 1, 30, label='Numero de puntos'),
                   tipo=selector(['uniforme', 'normal', 'circunferencia', 'rejilla'], label='Distribucion'),
                   semilla=slider(0, 100, 1, 0, label='Semilla'),
                   manual=input_box('', type=str, width=50, label='Puntos a mano: (0,0),(1,2),(3,1)'),
                   ver_delaunay=checkbox(False, label='Triangulacion de Delaunay'),
                   ver_circulos=checkbox(False, label='Circulos vacios'),
                   paso=slider(0, 400, 1, 0, label='Paso de fusion (0 = diagrama final)')):
    V = voronoi(sage_eval('[' + manual + ']') if manual.strip() else nube(n, tipo, Random(int(semilla))))
    if len(V.puntos) < 2:
        return print('Hacen falta al menos dos puntos distintos.')
    xs, ys = [p[0] for p in V.puntos], [p[1] for p in V.puntos]
    w = float(max(max(xs) - min(xs), max(ys) - min(ys), 1))
    if paso == 0 or not V.fusiones:
        g = lineas(V.aristas, 10 * w, VERDE, 1.6) + point(V.puntos, color='black', size=22, zorder=5)
        if V.triangulos: g += point(list(V.triangulos.values()), color=VERDE, size=12)
        if ver_delaunay: g += sum((line(a[3], color=GRIS, linestyle='--') for a in V.aristas), Graphics())
        if ver_circulos: g += sum((circle(c, dist(c, t[0]), color=GRIS, thickness=0.4) for t, c in V.triangulos.items()), Graphics())
        titulo = '%d puntos: %d vertices y %d aristas de Voronoi' % (len(V.puntos), len(set(map(tuple, V.triangulos.values()))), len(V.aristas))
    else:
        k = min(paso, len(V.fusiones)) - 1
        L, R, cruzadas = V.fusiones[k]
        g = lineas(voronoi(L).aristas, 10 * w, AZUL, 0.9) + lineas(voronoi(R).aristas, 10 * w, ROJO, 0.9)
        g += lineas(cadena_divisoria(V, k), 10 * w, VERDE, 2.6)
        g += sum((line(c, color=GRIS, linestyle='--') for c in cruzadas), Graphics())
        g += point(V.puntos, color='#cccccc', size=14) + point(L, color=AZUL, size=24, zorder=5) + point(R, color=ROJO, size=24, zorder=5)
        titulo = 'Fusion %d de %d: |L| = %d, |R| = %d, %d aristas cruzadas' % (k + 1, len(V.fusiones), len(L), len(R), len(cruzadas))
    g.show(xmin=min(xs) - w / 6, xmax=max(xs) + w / 6, ymin=min(ys) - w / 6, ymax=max(ys) + w / 6,
           aspect_ratio=1, axes=False, frame=True, figsize=7, title=titulo)
