# -*- coding: utf-8 -*-
"""Diagrama de Voronoi por DIVIDE Y VENCERAS (Guibas y Stolfi, 1985), O(n log n).

La estructura quad-edge guarda la triangulacion de Delaunay y, a la vez, su dual:
el diagrama de Voronoi (circuncentros = vertices, trozos de mediatriz = aristas).
  1. Ordenar los puntos por x.  2. Dividir en mitades L y R.
  3. Resolver cada mitad recursivamente (casos base de 2 y 3 puntos).
  4. Fusionar: desde la tangente inferior comun se "cose" L con R hacia arriba;
     las mediatrices de las aristas cruzadas L-R forman la cadena divisoria.
Todo el algoritmo es recursivo: tambien la tangente, la costura y la poda.
"""
import sys
from types import SimpleNamespace
from BibliotecaGC import *

sys.setrecursionlimit(max(sys.getrecursionlimit(), 20000))

# ---------------- Estructura quad-edge ----------------
class Arista:
    def __init__(self, org=None):
        self.org, self.onext, self.rot = org, self, None

CREADAS = []   # todas las aristas creadas (las borradas quedan con org = None)

def nueva(a, b):
    q = [Arista(a), Arista(), Arista(b), Arista()]
    for i in range(4):
        q[i].rot = q[(i + 1) % 4]
    q[1].onext, q[3].onext = q[3], q[1]
    CREADAS.append(q[0])
    return q[0]

def sym(e):   return e.rot.rot
def dest(e):  return e.rot.rot.org
def oprev(e): return e.rot.onext.rot
def lnext(e): return e.rot.rot.rot.onext.rot

def empalmar(a, b):
    al, be = a.onext.rot, b.onext.rot
    a.onext, b.onext, al.onext, be.onext = b.onext, a.onext, be.onext, al.onext

def conectar(a, b):
    e = nueva(dest(a), b.org)
    empalmar(e, lnext(a))
    empalmar(sym(e), b)
    return e

def borrar(e):
    empalmar(e, oprev(e))
    empalmar(sym(e), oprev(sym(e)))
    e.org = sym(e).org = None

def derecha(p, e):   return areaSignada(p, dest(e), e.org) > 0
def izquierda(p, e): return areaSignada(p, e.org, dest(e)) > 0

# ---------------- Divide y venceras ----------------
def dyv(S, fusiones):
    n = len(S)
    if n == 2:
        a = nueva(S[0], S[1])
        return a, sym(a)
    if n == 3:
        a, b = nueva(S[0], S[1]), nueva(S[1], S[2])
        empalmar(sym(a), b)
        o = areaSignada(*S)
        if o < 0:
            c = conectar(b, a)
            return sym(c), c
        if o > 0:
            conectar(b, a)
        return a, sym(b)
    L, R = S[:n // 2], S[n // 2:]                       # DIVIDIR
    (ldo, ldi), (rdi, rdo) = dyv(L, fusiones), dyv(R, fusiones)
    ldi, rdi = tangente(ldi, rdi)                       # FUSIONAR
    base = conectar(sym(rdi), ldi)
    if ldi.org == ldo.org: ldo = sym(base)
    if rdi.org == rdo.org: rdo = base
    cruzadas = [(dest(base), base.org)]
    coser(base, cruzadas)
    fusiones.append((L, R, cruzadas))
    return ldo, rdo

def tangente(ldi, rdi):
    """Tangente inferior comun de las envolventes de L y R."""
    if izquierda(rdi.org, ldi): return tangente(lnext(ldi), rdi)
    if derecha(ldi.org, rdi):   return tangente(ldi, sym(rdi).onext)
    return ldi, rdi

def podar(base, cand, sig):
    """Borra las aristas candidatas cuyo circulo contiene al siguiente punto.
    (enCirculo incluye el borde: por eso se exige que ambos puntos queden
    estrictamente a la derecha de la base.)"""
    t = sig(cand)
    if derecha(dest(cand), base) and derecha(dest(t), base) and \
            enCirculo(dest(base), base.org, dest(cand), dest(t)):
        borrar(cand)
        return podar(base, t, sig)
    return cand

def coser(base, cruzadas):
    """Sube por la costura L-R anadiendo una arista cruzada por llamada."""
    l = podar(base, sym(base).onext, lambda e: e.onext)
    r = podar(base, oprev(base), oprev)
    vl, vr = derecha(dest(l), base), derecha(dest(r), base)
    if not (vl or vr):
        return                                          # tangente superior
    if not vl or (vr and enCirculo(dest(l), l.org, r.org, dest(r))):
        base = conectar(r, sym(base))
    else:
        base = conectar(sym(base), sym(l))
    cruzadas.append((dest(base), base.org))
    coser(base, cruzadas)

# ---------------- Dual: del Delaunay al Voronoi ----------------
def triangulo(e):
    f, g = lnext(e), lnext(lnext(e))
    if lnext(g) is e and areaSignada(e.org, f.org, g.org) > 0:
        return tuple(sorted((e.org, f.org, g.org)))

def voronoi(puntos):
    """Devuelve puntos, triangulos {triangulo: circuncentro}, aristas y fusiones.
    Cada arista de Voronoi es (tipo, A, B, sitios) con tipo 'segmento' (A-B),
    'semirrecta' (origen A, direccion B) o 'recta' (punto A, direccion B)."""
    P = sorted(set(tuple(p) for p in puntos))
    V = SimpleNamespace(puntos=P, triangulos={}, aristas=[], fusiones=[])
    if len(P) < 2:
        return V
    del CREADAS[:]
    dyv(P, V.fusiones)
    def vertice(e):
        t = triangulo(e)
        if t and t not in V.triangulos:
            V.triangulos[t] = circuncentro(*t)
        return V.triangulos.get(t)
    for e in CREADAS:
        p, q = e.org, dest(e)
        if p is not None:                               # no borrada
            m, m2 = mediatriz(p, q)
            d = (m2[0] - m[0], m2[1] - m[1])            # hacia la izquierda de pq
            i, j = vertice(e), vertice(sym(e))
            if i and j:  a = ('segmento', i, j)
            elif i:      a = ('semirrecta', i, (-d[0], -d[1]))
            elif j:      a = ('semirrecta', j, d)
            else:        a = ('recta', m, d)
            V.aristas.append(a + ((p, q),))
    return V

def trazos(aristas, largo):
    """Segmentos dibujables: semirrectas y rectas alargadas hasta 'largo'."""
    res = []
    for tipo, a, b, _ in aristas:
        if tipo == 'segmento':
            res.append((a, b))
        else:
            k = largo / float(dist(b, (0, 0)))
            fin = (a[0] + k * b[0], a[1] + k * b[1])
            ini = a if tipo == 'semirrecta' else (a[0] - k * b[0], a[1] - k * b[1])
            res.append((ini, fin))
    return [((float(p[0]), float(p[1])), (float(q[0]), float(q[1]))) for p, q in res]

def cadena_divisoria(V, k):
    """Aristas de Voronoi creadas en la fusion k (duales de las aristas cruzadas)."""
    L, R, cruzadas = V.fusiones[k]
    cruz = set(frozenset(c) for c in cruzadas)
    return [a for a in voronoi(L + R).aristas if frozenset(a[3]) in cruz]
