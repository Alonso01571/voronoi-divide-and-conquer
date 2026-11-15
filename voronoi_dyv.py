# -*- coding: utf-8 -*-
"""Diagrama de Voronoi por DIVIDE Y VENCERAS, de abajo arriba (idea de Shamos y Hoey, 1975).

  1. Ordenar los puntos por x.
  2. Dividir: agrupar los puntos de dos en dos (si sobra uno, queda solo).
     La region de cada punto de un par es el semiplano de su lado de la mediatriz.
  3. Fusionar, nivel a nivel, cada grupo con el de su derecha:
     a) tangente inferior comun de las dos envolventes convexas;
     b) cadena divisoria: se sube por mediatrices de pares (a de L, b de R);
        cuando la cadena sale de la region de a (o de b) se cambia al vecino;
     c) se recortan las regiones de L y de R con las mediatrices de la cadena.
Hay log2(n) niveles y cada uno cuesta O(n) (en la practica: cada region tiene
de media menos de 6 aristas), asi que en total O(n log n).

Cada region se guarda como un poligono convexo en sentido antihorario,
recortado por una caja muy grande (las regiones de la envolvente no estan acotadas):
    region = [[vertice, vecino], ...]
donde 'vecino' es el punto que esta al otro lado de la arista que va de ese
vertice al siguiente (None si la arista es de la caja).
"""
from types import SimpleNamespace
from fractions import Fraction
from BibliotecaGC import areaSignada, puntoMedio, dist

def exacto(x):
    """Pasa un numero a fraccion exacta: asi no hay errores de redondeo en los tests de lado
    ni en los cortes (importante con puntos alineados o cocirculares)."""
    try:
        return Fraction(x)
    except TypeError:
        return Fraction(float(x))

# ---------------- Herramientas ----------------
def ventaja(a, b, x):
    """> 0 si x esta mas cerca de a que de b, 0 sobre la mediatriz, < 0 si esta mas cerca de b.
    Es |xb|^2 - |xa|^2 desarrollado: 2(x - M).(a - b), con M el punto medio de ab
    (asi no se restan numeros enormes cuando x esta lejos, en la caja)."""
    M = puntoMedio(a, b)
    return 2 * ((x[0] - M[0]) * (a[0] - b[0]) + (x[1] - M[1]) * (a[1] - b[1]))

def direccion(a, b):
    """Direccion de la mediatriz de ab, dejando a a la izquierda (el vector ab girado 90 grados)."""
    return (a[1] - b[1], b[0] - a[0])

def caja(P, factor=10**4):
    """Cuadrado muy grande centrado en la nube, en sentido antihorario y sin vecinos."""
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    r = factor * max(max(xs) - min(xs), max(ys) - min(ys), 1)
    return [[(cx - r, cy - r), None], [(cx + r, cy - r), None],
            [(cx + r, cy + r), None], [(cx - r, cy + r), None]]

def recortar(region, a, b):
    """Parte de la region de a que esta mas cerca de a que de b (Sutherland-Hodgman con
    un solo semiplano). La arista nueva, sobre la mediatriz de ab, tiene a b como vecino."""
    res = []
    k = len(region)
    for i in range(k):
        (p, vec), (q, _) = region[i], region[(i + 1) % k]
        fp, fq = ventaja(a, b, p), ventaja(a, b, q)
        if fp >= 0 and fq >= 0:            # la arista pq se queda entera
            res.append([p, vec])
        elif fp >= 0:                      # sale del semiplano: se corta en I
            I = corte(p, q, fp, fq)
            if fp > 0: res.append([p, vec])
            res.append([I, b])             # de I sale la arista nueva (mediatriz de ab)
        elif fq > 0:                       # entra en el semiplano por I
            res.append([corte(p, q, fp, fq), vec])
    return res

def corte(p, q, fp, fq):
    """Punto del segmento pq donde 'ventaja' vale 0 (varia linealmente a lo largo de pq)."""
    t = fp / (fp - fq)
    return (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))

def salida(region, P, d, evitar=None):
    """Avanzando desde P (dentro de la region) en la direccion d, devuelve (t, vecino):
    se sale de la region por P + t*d, cruzando la arista cuyo vecino es 'vecino'.
    'evitar' es la region de la que se acaba de llegar: no se vuelve a ella con un paso
    de longitud cero (con puntos cocirculares muchas mediatrices se cortan en P)."""
    mejor = None
    k = len(region)
    for i in range(k):
        (p, vec), (q, _) = region[i], region[(i + 1) % k]
        n = (q[1] - p[1], p[0] - q[0])               # normal hacia fuera de la arista pq
        dn = d[0] * n[0] + d[1] * n[1]
        if dn > 0:                                   # d apunta hacia fuera de esta arista
            t = ((p[0] - P[0]) * n[0] + (p[1] - P[1]) * n[1]) / dn
            if vec is not None and vec == evitar and t <= 0:
                continue
            if mejor is None or t < mejor[0]:
                mejor = (t, vec)
    return mejor

def entrada(region, P, d):
    """Como 'salida', pero hacia atras: valor de t por el que la recta P + t*d entra en la region."""
    t, _ = salida(region, P, (-d[0], -d[1]))
    return -t

# ---------------- Envolvente convexa y tangente inferior ----------------
def envolvente(S):
    """Envolvente convexa de S (ya ordenada) en sentido antihorario, empezando por el punto
    de mas a la izquierda (cadena monotona de Andrew)."""
    if len(S) < 3:
        return list(S)
    inf, sup = [], []
    for p in S:
        while len(inf) >= 2 and areaSignada(inf[-2], inf[-1], p) <= 0: inf.pop()
        inf.append(p)
    for p in reversed(S):
        while len(sup) >= 2 and areaSignada(sup[-2], sup[-1], p) <= 0: sup.pop()
        sup.append(p)
    return inf[:-1] + sup[:-1]

def tangente_inferior(L, R):
    """Par (a, b), a de L y b de R, tal que todos los puntos quedan por encima de la recta ab."""
    HL, HR = envolvente(L), envolvente(R)
    i, j = HL.index(max(HL)), 0          # punto de L mas a la derecha y de R mas a la izquierda
    cambio = True
    while cambio:
        cambio = False
        while len(HL) > 1 and areaSignada(HL[i], HR[j], HL[i - 1]) < 0:    # bajar por L
            i, cambio = (i - 1) % len(HL), True
        while len(HR) > 1 and areaSignada(HL[i], HR[j], HR[(j + 1) % len(HR)]) < 0:  # bajar por R
            j, cambio = (j + 1) % len(HR), True
    return HL[i], HR[j]

# ---------------- Divide y venceras ----------------
def par(S, C):
    """Caso base: 1 punto (su region es toda la caja) o 2 puntos (cada uno con su semiplano)."""
    if len(S) == 1:
        return S, {S[0]: C}
    a, b = S
    return S, {a: recortar(C, a, b), b: recortar(C, b, a)}

def cadena_divisoria(L, R, RL, RR):
    """Sube por la cadena divisoria desde la tangente inferior hasta salir de la caja.
    Devuelve los tramos [((P, Q), (a, b)), ...]: el tramo PQ esta en la mediatriz de ab."""
    a, b = tangente_inferior(L, R)
    d = direccion(a, b)
    M = puntoMedio(a, b)
    t = max(entrada(RL[a], M, d), entrada(RR[b], M, d))      # punto mas bajo de la cadena
    P = (M[0] + t * d[0], M[1] + t * d[1])
    tramos, antes_a, antes_b = [], None, None
    for _ in range(10 * (len(L) + len(R)) + 10):
        d = direccion(a, b)
        tL, va = salida(RL[a], P, d, antes_a)   # donde sale de la region de a en V(L)
        tR, vb = salida(RR[b], P, d, antes_b)   # donde sale de la region de b en V(R)
        t = min(tL, tR)
        Q = (P[0] + t * d[0], P[1] + t * d[1])
        tramos.append(((P, Q), (a, b)))
        fin = False
        if tL == t:                       # entra en la region de otro punto de L
            if va is None: fin = True
            else: antes_a, a = a, va
        if tR == t:                       # entra en la region de otro punto de R
            if vb is None: fin = True
            else: antes_b, b = b, vb
        if fin:
            return tramos
        P = Q
    raise RuntimeError('la cadena divisoria no termina')

def fusionar(GL, GR, fusiones):
    """Une dos grupos vecinos: cadena divisoria y recorte de las regiones afectadas."""
    (L, RL), (R, RR) = GL, GR
    tramos = cadena_divisoria(L, R, RL, RR)
    regiones = dict(RL)
    regiones.update(RR)
    for a, b in set(ab for _, ab in tramos):
        regiones[a] = recortar(regiones[a], a, b)
        regiones[b] = recortar(regiones[b], b, a)
    fusiones.append((L, R, tramos))
    return L + R, regiones

def voronoi(puntos):
    """Devuelve puntos, regiones, aristas [((A, B), (p, q))], vertices {vertice: sitios}
    y la lista de fusiones (L, R, tramos de la cadena divisoria)."""
    P = sorted(set((exacto(p[0]), exacto(p[1])) for p in puntos))   # 1. ORDENAR por x (y luego por y)
    V = SimpleNamespace(puntos=P, regiones={}, aristas=[], vertices={}, fusiones=[])
    if len(P) < 2:
        return V
    C = caja(P)
    grupos = [par(P[i:i + 2], C) for i in range(0, len(P), 2)]      # 2. DIVIDIR en pares
    while len(grupos) > 1:                                          # 3. FUSIONAR vecinos
        grupos = [fusionar(grupos[i], grupos[i + 1], V.fusiones) if i + 1 < len(grupos)
                  else grupos[i] for i in range(0, len(grupos), 2)]
    V.regiones = grupos[0][1]
    for p, reg in V.regiones.items():
        k = len(reg)
        for i in range(k):
            (u, q), (w, _) = reg[i], reg[(i + 1) % k]
            if q is not None and p < q and u != w:
                V.aristas.append(((u, w), (p, q)))
            antes = reg[i - 1][1]
            if q is not None and antes is not None and antes != q:   # u es vertice de Voronoi
                V.vertices.setdefault(u, set()).update((p, q, antes))
    return V

def trazos(aristas):
    """Segmentos [(A, B), ...] en coma flotante, para dibujarlos (aristas o tramos de cadena)."""
    return [((float(A[0]), float(A[1])), (float(B[0]), float(B[1]))) for (A, B), _ in aristas]
