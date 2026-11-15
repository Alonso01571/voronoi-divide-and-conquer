# -*- coding: utf-8 -*-
"""Pruebas (en Sage: sage -python tests/test_voronoi.py). Compara con scipy y
comprueba la propiedad del circulo vacio de cada vertice de Voronoi."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from voronoi_dyv import voronoi, cadena_divisoria

def d2(a, b): return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2

def circulos_vacios(V, tol=1e-9):
    for t, c in V.triangulos.items():
        r = d2(c, t[0])
        assert all(abs(d2(c, p) - r) <= tol * max(1, r) for p in t)
        assert all(d2(c, p) >= r * (1 - tol) for p in V.puntos)
    if V.triangulos:   # Euler: vertices - aristas + triangulos = 1
        assert len(V.puntos) - len(V.aristas) + len(V.triangulos) == 1

def test_scipy(veces=150):
    from scipy.spatial import Delaunay
    rnd = random.Random(1)
    for _ in range(veces):
        V = voronoi([(rnd.random(), rnd.random()) for _ in range(rnd.randint(4, 250))])
        suyas = set(frozenset((V.puntos[s[i]], V.puntos[s[i - 1]]))
                    for s in Delaunay(V.puntos).simplices for i in range(3))
        assert suyas == set(frozenset(a[3]) for a in V.aristas)
        circulos_vacios(V)

def test_especiales():
    assert [a[0] for a in voronoi([(0, 0), (2, 0)]).aristas] == ['recta']
    assert sorted(a[0] for a in voronoi([(0, 0), (2, 0), (1, 2)]).aristas) == ['semirrecta'] * 3
    V = voronoi([(i, 2 * i) for i in range(10)])
    assert not V.triangulos and len(V.aristas) == 9
    assert len(voronoi([(1, 1), (1, 1), (3, 1)]).aristas) == 1 and not voronoi([(1, 1)]).aristas
    for P in ([(i, j) for i in range(8) for j in range(8)], [(0, j) for j in range(6)] + [(1, 3)]):
        circulos_vacios(voronoi(P))

def test_fusiones():
    rnd = random.Random(7)
    V = voronoi([(rnd.random(), rnd.random()) for _ in range(64)])
    assert len(V.fusiones[-1][0]) + len(V.fusiones[-1][1]) == 64
    assert all(cadena_divisoria(V, k) for k in range(len(V.fusiones)))

if __name__ == '__main__':
    test_especiales(); test_fusiones(); test_scipy()
    print('Todas las pruebas pasan.')
