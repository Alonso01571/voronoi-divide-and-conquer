# -*- coding: utf-8 -*-
"""
Diagrama de Voronoi de una nube de puntos mediante DIVIDE Y VENCERAS.

Algoritmo: Guibas y Stolfi (1985), "Primitives for the manipulation of general
subdivisions and the computation of Voronoi diagrams", ACM Trans. Graphics 4(2).
Es la version con estructura quad-edge del divide y venceras de Shamos y Hoey
(1975). La quad-edge guarda A LA VEZ la triangulacion de Delaunay y su dual, el
diagrama de Voronoi: cada arista de Delaunay pq tiene como dual el trozo de la
mediatriz de pq que es arista de Voronoi, y cada triangulo de Delaunay tiene
como dual su circuncentro, que es un vertice de Voronoi.

Esquema (coste O(n log n)):
  1. Ordenar los puntos por x (y por y en caso de empate).
  2. DIVIDIR: partir la lista en mitad izquierda L y mitad derecha R.
  3. Resolver recursivamente L y R (casos base: 2 o 3 puntos).
  4. FUSIONAR: empezando por la tangente inferior comun de las dos envolventes
     convexas, se van anadiendo aristas "cruzadas" L-R de abajo arriba y se
     borran las aristas L-L y R-R que dejan de ser de Delaunay (test del
     circulo). Las mediatrices de esas aristas cruzadas forman la CADENA
     DIVISORIA de Voronoi entre V(L) y V(R).

El fichero es Python puro: funciona igual en SageMath (load('voronoi_dyv.py'))
y en Python normal. Si se le pasan coordenadas racionales de Sage (QQ), los
predicados geometricos son exactos.
"""

# ---------------------------------------------------------------------------
# 1. Funciones basicas (Practica 1)
# ---------------------------------------------------------------------------

def orientacion(a, b, c):
    """Doble del area signada del triangulo abc (>0 si abc gira a la izquierda)."""
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def ccw(a, b, c):
    return orientacion(a, b, c) > 0


def enCirculo(a, b, c, d):
    """True si d esta estrictamente dentro del circulo que pasa por a, b, c
    (con a, b, c en sentido antihorario)."""
    filas = []
    for p in (a, b, c):
        dx, dy = p[0] - d[0], p[1] - d[1]
        filas.append((dx, dy, dx * dx + dy * dy))
    (a1, a2, a3), (b1, b2, b3), (c1, c2, c3) = filas
    det = (a1 * (b2 * c3 - b3 * c2)
           - a2 * (b1 * c3 - b3 * c1)
           + a3 * (b1 * c2 - b2 * c1))
    return det > 0


def puntoMedio(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def mediatriz(a, b):
    """Dos puntos que determinan la mediatriz del segmento ab."""
    m = puntoMedio(a, b)
    return (m, (m[0] - (b[1] - a[1]), m[1] + (b[0] - a[0])))


def circuncentro(a, b, c):
    """Circuncentro del triangulo abc (None si los puntos estan alineados)."""
    d = 2 * orientacion(a, b, c)
    if d == 0:
        return None
    a2 = a[0] ** 2 + a[1] ** 2
    b2 = b[0] ** 2 + b[1] ** 2
    c2 = c[0] ** 2 + c[1] ** 2
    x = (a2 * (b[1] - c[1]) + b2 * (c[1] - a[1]) + c2 * (a[1] - b[1])) / d
    y = (a2 * (c[0] - b[0]) + b2 * (a[0] - c[0]) + c2 * (b[0] - a[0])) / d
    return (x, y)


# ---------------------------------------------------------------------------
# 2. Estructura quad-edge
# ---------------------------------------------------------------------------

class Arista(object):
    """Una de las cuatro aristas dirigidas de una quad-edge.

    rot   : la misma arista girada 90 grados (pasa a la arista dual).
    onext : siguiente arista con el mismo origen, en sentido antihorario.
    org   : punto origen (solo en las aristas primales de Delaunay).
    """
    __slots__ = ('rot', 'onext', 'org')

    def __init__(self):
        self.rot = None
        self.onext = None
        self.org = None

    @property
    def sym(self):          # misma arista, sentido contrario
        return self.rot.rot

    @property
    def invrot(self):
        return self.rot.rot.rot

    @property
    def dest(self):
        return self.sym.org

    @property
    def oprev(self):        # anterior con el mismo origen (horario)
        return self.rot.onext.rot

    @property
    def lnext(self):        # siguiente arista de la cara izquierda
        return self.invrot.onext.rot

    @property
    def rprev(self):
        return self.sym.onext


def crearArista(a, b):
    q = [Arista() for _ in range(4)]
    for i in range(4):
        q[i].rot = q[(i + 1) % 4]
    q[0].onext, q[2].onext = q[0], q[2]
    q[1].onext, q[3].onext = q[3], q[1]
    q[0].org, q[2].org = a, b
    return q[0]


def empalmar(a, b):
    """Operador splice de Guibas-Stolfi."""
    alfa, beta = a.onext.rot, b.onext.rot
    a.onext, b.onext = b.onext, a.onext
    alfa.onext, beta.onext = beta.onext, alfa.onext


def conectar(a, b):
    """Nueva arista del destino de a al origen de b."""
    e = crearArista(a.dest, b.org)
    empalmar(e, a.lnext)
    empalmar(e.sym, b)
    return e


def borrar(e):
    empalmar(e, e.oprev)
    empalmar(e.sym, e.sym.oprev)


def _derecha(p, e):
    return ccw(p, e.dest, e.org)


def _izquierda(p, e):
    return ccw(p, e.org, e.dest)


# ---------------------------------------------------------------------------
# 3. Divide y venceras
# ---------------------------------------------------------------------------

def _dyv(S, registro=None):
    """Delaunay de S (ordenado por x, sin repetidos). Devuelve (ldo, rdo):
    arista de la envolvente que sale del punto mas a la izquierda (sentido
    antihorario) y la que sale del mas a la derecha (sentido horario)."""
    n = len(S)

    if n == 2:
        a = crearArista(S[0], S[1])
        return a, a.sym

    if n == 3:
        a = crearArista(S[0], S[1])
        b = crearArista(S[1], S[2])
        empalmar(a.sym, b)
        if ccw(S[0], S[1], S[2]):
            conectar(b, a)
            return a, b.sym
        if ccw(S[0], S[2], S[1]):
            c = conectar(b, a)
            return c.sym, c
        return a, b.sym                     # tres puntos alineados

    # --- DIVIDIR ---
    L, R = S[:n // 2], S[n // 2:]
    ldo, ldi = _dyv(L, registro)
    rdi, rdo = _dyv(R, registro)

    # --- FUSIONAR ---
    # a) tangente inferior comun de las dos envolventes convexas
    while True:
        if _izquierda(rdi.org, ldi):
            ldi = ldi.lnext
        elif _derecha(ldi.org, rdi):
            rdi = rdi.rprev
        else:
            break

    base = conectar(rdi.sym, ldi)
    cruzadas = [(base.dest, base.org)]      # (punto de L, punto de R)
    if ldi.org == ldo.org:
        ldo = base.sym
    if rdi.org == rdo.org:
        rdo = base

    def valida(e):
        return _derecha(e.dest, base)

    # b) subir por la "costura" entre L y R
    while True:
        # candidato izquierdo: borrar aristas L-L que fallan el test del circulo
        lcand = base.sym.onext
        if valida(lcand):
            while enCirculo(base.dest, base.org, lcand.dest, lcand.onext.dest):
                t = lcand.onext
                borrar(lcand)
                lcand = t
        # candidato derecho: igual con las aristas R-R
        rcand = base.oprev
        if valida(rcand):
            while enCirculo(base.dest, base.org, rcand.dest, rcand.oprev.dest):
                t = rcand.oprev
                borrar(rcand)
                rcand = t

        if not valida(lcand) and not valida(rcand):
            break                           # hemos llegado a la tangente superior

        if (not valida(lcand)) or (valida(rcand) and
                enCirculo(lcand.dest, lcand.org, rcand.org, rcand.dest)):
            base = conectar(rcand, base.sym)
        else:
            base = conectar(base.sym, lcand.sym)
        cruzadas.append((base.dest, base.org))

    if registro is not None:
        registro.append({'L': list(L), 'R': list(R), 'cruzadas': cruzadas})
    return ldo, rdo


def _preparar(puntos):
    P = sorted(set((p[0], p[1]) for p in puntos))
    return P


def _todas_las_aristas(e0):
    """Todas las aristas dirigidas primales alcanzables desde e0."""
    vistas, pila, res = set(), [e0], []
    while pila:
        e = pila.pop()
        if id(e) in vistas:
            continue
        vistas.add(id(e))
        res.append(e)
        pila.append(e.onext)
        pila.append(e.sym)
    return res


# ---------------------------------------------------------------------------
# 4. Del grafo de Delaunay al diagrama de Voronoi (dual)
# ---------------------------------------------------------------------------

class Voronoi(object):
    """Resultado del algoritmo.

    puntos    : lista ordenada de puntos (sin repetidos).
    delaunay  : lista de aristas (p, q) de la triangulacion de Delaunay.
    triangulos: lista de triangulos (p, q, r) antihorarios.
    vertices  : circuncentros (vertices de Voronoi), uno por triangulo.
    aristas   : aristas de Voronoi. Cada una es un diccionario con
                'tipo' en {'segmento', 'semirrecta', 'recta'}, 'p' (punto de
                inicio), 'dir' (vector director, para semirrecta y recta),
                'q' (fin, para segmento) y 'sitios' (los dos puntos de la
                nube a los que separa: la arista esta en su mediatriz).
    fusiones  : registro de cada paso de fusion (L, R, aristas cruzadas).
    """

    def __init__(self, puntos):
        self.puntos = _preparar(puntos)
        self.delaunay, self.triangulos = [], []
        self.vertices, self.aristas, self.fusiones = [], [], []
        if len(self.puntos) < 2:
            return
        ldo, _ = _dyv(self.puntos, self.fusiones)
        self._extraer(ldo)

    def _extraer(self, e0):
        dirigidas = _todas_las_aristas(e0)
        # caras: recorrer cada ciclo lnext una sola vez
        cara_de = {}
        for e in dirigidas:
            if id(e) in cara_de:
                continue
            ciclo, f = [], e
            while True:
                ciclo.append(f)
                f = f.lnext
                if f is e or len(ciclo) > len(dirigidas):
                    break
            info = None
            if len(ciclo) == 3:
                a, b, c = (x.org for x in ciclo)
                if ccw(a, b, c):
                    cc = circuncentro(a, b, c)
                    self.triangulos.append((a, b, c))
                    self.vertices.append(cc)
                    info = cc
            for f in ciclo:
                cara_de[id(f)] = info          # None = cara exterior

        hechas = set()
        for e in dirigidas:
            if id(e) in hechas:
                continue
            hechas.add(id(e))
            hechas.add(id(e.sym))
            p, q = e.org, e.dest
            self.delaunay.append((p, q))
            izq, der = cara_de[id(e)], cara_de[id(e.sym)]
            d = (q[0] - p[0], q[1] - p[1])
            if izq is not None and der is not None:
                arista = {'tipo': 'segmento', 'p': izq, 'q': der}
            elif izq is not None:
                # arista de la envolvente; el exterior esta a la derecha de pq
                arista = {'tipo': 'semirrecta', 'p': izq, 'dir': (d[1], -d[0])}
            elif der is not None:
                arista = {'tipo': 'semirrecta', 'p': der, 'dir': (-d[1], d[0])}
            else:
                # sin triangulos (puntos alineados): mediatriz completa
                arista = {'tipo': 'recta', 'p': puntoMedio(p, q),
                          'dir': (-d[1], d[0])}
            arista['sitios'] = (p, q)
            self.aristas.append(arista)

    # --- utilidades para dibujar ---
    def segmentos(self, caja):
        """Aristas de Voronoi recortadas a la caja (xmin, xmax, ymin, ymax),
        como pares de puntos en coma flotante."""
        return [s for s in (recortar(a, caja) for a in self.aristas) if s]

    def cadena_divisoria(self, paso, caja):
        """Segmentos de la cadena divisoria creada en el paso de fusion dado:
        los trozos de mediatriz duales de las aristas cruzadas L-R."""
        f = self.fusiones[paso]
        sub = Voronoi(f['L'] + f['R'])
        cruz = set(frozenset(par) for par in f['cruzadas'])
        return [s for s in (recortar(a, caja) for a in sub.aristas
                            if frozenset(a['sitios']) in cruz) if s]


def voronoi(puntos):
    """Atajo: devuelve el objeto Voronoi de la nube de puntos."""
    return Voronoi(puntos)


# ---------------------------------------------------------------------------
# 5. Recorte de aristas a una caja (Liang-Barsky)
# ---------------------------------------------------------------------------

def recortar(arista, caja):
    xmin, xmax, ymin, ymax = (float(v) for v in caja)
    px, py = float(arista['p'][0]), float(arista['p'][1])
    if arista['tipo'] == 'segmento':
        dx = float(arista['q'][0]) - px
        dy = float(arista['q'][1]) - py
        t0, t1 = 0.0, 1.0
    else:
        dx, dy = float(arista['dir'][0]), float(arista['dir'][1])
        t0 = 0.0 if arista['tipo'] == 'semirrecta' else -float('inf')
        t1 = float('inf')
    for pk, qk in ((-dx, px - xmin), (dx, xmax - px),
                   (-dy, py - ymin), (dy, ymax - py)):
        if pk == 0:
            if qk < 0:
                return None
        else:
            t = qk / pk
            if pk < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
    if t0 > t1 or t0 == float('inf') or t1 == -float('inf'):
        return None
    return ((px + t0 * dx, py + t0 * dy), (px + t1 * dx, py + t1 * dy))


def caja_de(puntos, margen=0.15):
    xs = [float(p[0]) for p in puntos]
    ys = [float(p[1]) for p in puntos]
    w = max(max(xs) - min(xs), max(ys) - min(ys), 1e-9)
    return (min(xs) - margen * w, max(xs) + margen * w,
            min(ys) - margen * w, max(ys) + margen * w)
