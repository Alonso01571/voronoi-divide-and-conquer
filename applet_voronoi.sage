# -*- coding: utf-8 -*-
# Applet interactivo SageMath: Diagrama de Voronoi por divide y venceras.
# Uso en un notebook de Sage:   load('applet_voronoi.sage')
# (voronoi_dyv.py tiene que estar en la misma carpeta).

load('voronoi_dyv.py')

AZUL, ROJO, VERDE, GRIS = '#1f6fd1', '#d1361f', '#1a9a4a', '#9a9a9a'


def nube(n, distribucion, semilla):
    set_random_seed(semilla)
    if distribucion == 'uniforme':
        return [(random(), random()) for _ in range(n)]
    if distribucion == 'normal':
        return [(normalvariate(0, 1), normalvariate(0, 1)) for _ in range(n)]
    if distribucion == 'circunferencia':
        return [(cos(t), sin(t)) for t in (2 * pi * random() for _ in range(n))]
    lado = max(2, ceil(sqrt(n)))          # rejilla
    return [(i, j) for i in range(lado) for j in range(lado)][:n]


def dibujar_aristas(segs, color, grosor):
    g = Graphics()
    for p, q in segs:
        g += line([p, q], color=color, thickness=grosor)
    return g


def dibujo_final(V, caja, ver_delaunay, ver_circulos):
    g = dibujar_aristas(V.segmentos(caja), VERDE, 1.6)
    if ver_delaunay:
        for p, q in V.delaunay:
            g += line([p, q], color=GRIS, thickness=0.7, linestyle='--')
    if ver_circulos:
        for (a, b, c), cc in zip(V.triangulos, V.vertices):
            r = sqrt((cc[0] - a[0]) ** 2 + (cc[1] - a[1]) ** 2)
            g += circle(cc, r, color=GRIS, thickness=0.4)
    if V.vertices:
        g += point(V.vertices, color=VERDE, size=12)
    g += point(V.puntos, color='black', size=22, zorder=5)
    return g


def dibujo_paso(V, k, caja):
    """Paso k de fusion: V(L) en azul, V(R) en rojo y cadena divisoria en verde."""
    f = V.fusiones[k]
    VL, VR = Voronoi(f['L']), Voronoi(f['R'])
    g = dibujar_aristas(VL.segmentos(caja), AZUL, 0.9)
    g += dibujar_aristas(VR.segmentos(caja), ROJO, 0.9)
    g += dibujar_aristas(V.cadena_divisoria(k, caja), VERDE, 2.6)
    for a, b in f['cruzadas']:
        g += line([a, b], color=GRIS, thickness=0.7, linestyle='--')
    usados = set(f['L']) | set(f['R'])
    resto = [p for p in V.puntos if p not in usados]
    if resto:
        g += point(resto, color='#cccccc', size=14)
    g += point(f['L'], color=AZUL, size=24, zorder=5)
    g += point(f['R'], color=ROJO, size=24, zorder=5)
    return g


@interact
def applet_voronoi(
        n=slider(2, 400, 1, default=30, label='Numero de puntos'),
        distribucion=selector(['uniforme', 'normal', 'circunferencia', 'rejilla'],
                              label='Distribucion'),
        semilla=slider(0, 100, 1, default=0, label='Semilla'),
        manual=input_box('', type=str, width=50,
                         label='Puntos a mano (ej: (0,0),(1,2),(3,1))'),
        ver_delaunay=checkbox(False, label='Ver triangulacion de Delaunay'),
        ver_circulos=checkbox(False, label='Ver circulos vacios'),
        paso=slider(0, 400, 1, default=0,
                    label='Paso de fusion (0 = diagrama final)')):
    P = sage_eval('[' + manual + ']') if manual.strip() else nube(n, distribucion, semilla)
    V = Voronoi(P)
    if len(V.puntos) < 2:
        print('Hacen falta al menos dos puntos distintos.')
        return
    caja = caja_de(V.puntos)
    total = len(V.fusiones)
    if paso == 0 or total == 0:
        g = dibujo_final(V, caja, ver_delaunay, ver_circulos)
        titulo = 'Voronoi de %d puntos: %d vertices, %d aristas' % (
            len(V.puntos), len(V.vertices), len(V.aristas))
    else:
        k = min(paso, total) - 1
        f = V.fusiones[k]
        g = dibujo_paso(V, k, caja)
        titulo = 'Fusion %d de %d: |L| = %d, |R| = %d, %d aristas cruzadas' % (
            k + 1, total, len(f['L']), len(f['R']), len(f['cruzadas']))
    g.show(xmin=caja[0], xmax=caja[1], ymin=caja[2], ymax=caja[3],
           aspect_ratio=1, axes=False, frame=True, figsize=7, title=titulo)
