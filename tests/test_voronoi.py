# -*- coding: utf-8 -*-
"""Pruebas del algoritmo divide y venceras (Python normal: python tests/test_voronoi.py).
Compara la triangulacion de Delaunay con la de scipy y comprueba la propiedad
del circulo vacio de cada vertice de Voronoi."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from voronoi_dyv import Voronoi, caja_de  # noqa: E402


def d2(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def comprobar_circulo_vacio(V, tol=1e-9):
    for (a, b, c), cc in zip(V.triangulos, V.vertices):
        r = d2(cc, a)
        assert abs(d2(cc, b) - r) <= tol * max(1, r) and abs(d2(cc, c) - r) <= tol * max(1, r)
        for p in V.puntos:
            assert d2(cc, p) >= r * (1 - tol), "vertice de Voronoi con un punto mas cercano"


def comprobar_euler(V):
    # aristas = 3n - 3 - h y triangulos = 2n - 2 - h (h = puntos de la envolvente)
    n, a, t = len(V.puntos), len(V.delaunay), len(V.triangulos)
    if t:
        assert n - a + t == 1, (n, a, t)


def test_frente_a_scipy(repeticiones=200):
    from scipy.spatial import Delaunay
    rnd = random.Random(1)
    for _ in range(repeticiones):
        n = rnd.randint(4, 300)
        P = [(rnd.random(), rnd.random()) for _ in range(n)]
        V = Voronoi(P)
        nuestras = set(frozenset(e) for e in V.delaunay)
        tri = Delaunay(V.puntos)
        suyas = set()
        for s in tri.simplices:
            for i in range(3):
                a, b = V.puntos[s[i]], V.puntos[s[(i + 1) % 3]]
                suyas.add(frozenset((a, b)))
        assert nuestras == suyas, "difiere de scipy con n=%d" % n
        comprobar_circulo_vacio(V)
        comprobar_euler(V)
        assert len(V.aristas) == len(V.delaunay)
        assert V.segmentos(caja_de(V.puntos))


def test_casos_especiales():
    # dos puntos: una sola recta (la mediatriz)
    V = Voronoi([(0, 0), (2, 0)])
    assert [a['tipo'] for a in V.aristas] == ['recta']
    # tres puntos
    V = Voronoi([(0, 0), (2, 0), (1, 2)])
    assert len(V.vertices) == 1 and sorted(a['tipo'] for a in V.aristas) == ['semirrecta'] * 3
    # puntos alineados: n-1 rectas paralelas
    V = Voronoi([(i, 2 * i) for i in range(10)])
    assert len(V.triangulos) == 0 and len(V.aristas) == 9
    # puntos repetidos y un solo punto
    assert len(Voronoi([(1, 1), (1, 1), (3, 1)]).aristas) == 1
    assert Voronoi([(1, 1)]).aristas == []
    # rejilla (muchos puntos cocirculares) con coordenadas enteras
    V = Voronoi([(i, j) for i in range(8) for j in range(8)])
    comprobar_circulo_vacio(V)
    comprobar_euler(V)
    # mismas x (columna vertical)
    V = Voronoi([(0, j) for j in range(6)] + [(1, 3)])
    comprobar_circulo_vacio(V)


def test_registro_de_fusiones():
    rnd = random.Random(7)
    P = [(rnd.random(), rnd.random()) for _ in range(64)]
    V = Voronoi(P)
    assert V.fusiones and len(V.fusiones[-1]['L']) + len(V.fusiones[-1]['R']) == 64
    caja = caja_de(V.puntos)
    for k in range(len(V.fusiones)):
        assert V.cadena_divisoria(k, caja)


if __name__ == '__main__':
    test_casos_especiales()
    test_registro_de_fusiones()
    test_frente_a_scipy()
    print('Todas las pruebas pasan.')
