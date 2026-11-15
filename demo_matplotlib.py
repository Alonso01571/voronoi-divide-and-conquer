# -*- coding: utf-8 -*-
"""Demo sin Sage: dibuja el diagrama final y una fusion con matplotlib.
Uso: python demo_matplotlib.py [n] [semilla]  ->  genera demo_voronoi.png"""
import random
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

from voronoi_dyv import Voronoi, caja_de  # noqa: E402


def dibujar(ax, segs, color, lw):
    for (a, b) in segs:
        ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw)


def main(n=40, semilla=3):
    rnd = random.Random(semilla)
    V = Voronoi([(rnd.random(), rnd.random()) for _ in range(n)])
    caja = caja_de(V.puntos)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6.5))

    for p, q in V.delaunay:
        ax1.plot([p[0], q[0]], [p[1], q[1]], color='#bbbbbb', lw=0.7, ls='--')
    dibujar(ax1, V.segmentos(caja), '#1a9a4a', 1.6)
    ax1.scatter(*zip(*V.vertices), s=10, color='#1a9a4a')
    ax1.scatter(*zip(*V.puntos), s=18, color='black', zorder=5)
    ax1.set_title('Voronoi (verde) y Delaunay (gris) de %d puntos' % n)

    k = len(V.fusiones) - 1                      # la ultima fusion
    f = V.fusiones[k]
    dibujar(ax2, Voronoi(f['L']).segmentos(caja), '#1f6fd1', 0.9)
    dibujar(ax2, Voronoi(f['R']).segmentos(caja), '#d1361f', 0.9)
    dibujar(ax2, V.cadena_divisoria(k, caja), '#1a9a4a', 2.8)
    ax2.scatter(*zip(*f['L']), s=18, color='#1f6fd1', zorder=5)
    ax2.scatter(*zip(*f['R']), s=18, color='#d1361f', zorder=5)
    ax2.set_title('Ultima fusion: V(L), V(R) y cadena divisoria')

    for ax in (ax1, ax2):
        ax.set_xlim(caja[0], caja[1])
        ax.set_ylim(caja[2], caja[3])
        ax.set_aspect('equal')
        ax.set_xticks([])
        ax.set_yticks([])
    fig.tight_layout()
    fig.savefig('demo_voronoi.png', dpi=110, bbox_inches='tight')
    print('Guardado demo_voronoi.png')


if __name__ == '__main__':
    main(*(int(x) for x in sys.argv[1:3]))
