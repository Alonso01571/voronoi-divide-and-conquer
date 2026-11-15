"""Biblioteca de Geometría Computacional.

Agrupa las funciones de ``funciones_1.py`` y de la Práctica 2
("Ordenación geométrica"). No incluye pruebas ni gráficos de SageMath.

Ajustes al material de origen:
* Se corrigen ``true``/``false`` y una condición en la intersección de segmentos.
* Las poligonizaciones monótonas incluyen los dos puntos extremos,
  tal como especifican sus enunciados.
* ``poligonizacionPropia`` sigue pendiente, ya que el notebook
  solo contiene su cabecera sin implementación.
"""

from math import sqrt, atan2, pi

def dist(p,q):
    return sqrt((p[0]-q[0])**2 + (p[1] - q[1])**2)


def puntoMedio(p,q):
    return [(p[0] + q[0])/2, (p[1] + q[1])/2]


def areaSignada(a,b,c):
    return ((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))/2


def enSegmento(p,s):
    if areaSignada(s[0], s[1], p) != 0:
        return False
    return float(dist(p, s[0])) + float(dist(p, s[1])) == float(dist(s[0], s[1]))


def enTriangulo(p,t):
    a1 = areaSignada(t[0], t[1], p)
    a2 = areaSignada(t[1], t[2], p)
    a3 = areaSignada(t[2], t[0], p)
    if (a1>=0 and a2>=0 and a3>= 0) or (a1< 0 and a2<0 and a3<0):
        return True
    else:
        return False
    


def testInterseccionSegmentos(p,q):
    if areaSignada(p[0],p[1],q[0])*areaSignada(p[0],p[1],q[1]) < 0 and areaSignada(q[0],q[1],p[0])*areaSignada(q[0],q[1],p[1]) < 0:
        return True
    else:
        if enSegmento(p[0], q) or enSegmento(p[1], q) or enSegmento(q[0], p) or enSegmento(q[1], p):
            return True
        else:
            return False
        


def testInterseccionRectaSegmento(r,s):
    if areaSignada(r[0],r[1],s[0])*areaSignada(r[0],r[1],s[1])>0:
        return False
    else:
        return True


def interseccionRectas(r,s):

    def aux(x,p,q):
        return ((q[1]-p[1])/(q[0]-p[0]))*(x-p[0])+p[1]

    p = r[0]
    q = r[1]
    a = s[0]
    b = s[1]

    # Caso 1: ambas rectas verticales
    if p[0] == q[0] and a[0] == b[0]:
        return None

    # Caso 2: primera recta vertical
    if p[0] == q[0]:
        x = p[0]
        y = aux(x,a,b)
        return [x,y]

    # Caso 3: segunda recta vertical
    if a[0] == b[0]:
        x = a[0]
        y = aux(x,p,q)
        return [x,y]

    # Caso 4: ninguna recta vertical
    cociente1 = (q[1]-p[1])/(q[0]-p[0])
    cociente2 = (b[1]-a[1])/(b[0]-a[0])

    if cociente1 != cociente2:

        x = (cociente1*p[0] - cociente2*a[0] + a[1] - p[1])/(cociente1-cociente2)

        y = aux(x,p,q)

        return [x,y]

    return None


def mediatriz(a,b):

    if a == b:
        return None

    # Calculamos el punto medio
    M = puntoMedio(a,b)

    # Si AB es horizontal, su mediatriz es vertical
    if b[1] == a[1]:
        return [M, [M[0],M[1]+1]]

    # Calculamos la pendiente perpendicular
    pendiente = -(b[0]-a[0])/(b[1]-a[1])

    # Elegimos una coordenada x cualquiera
    x = M[0]+1

    # Calculamos y utilizando la ecuación punto-pendiente
    y = pendiente*(x-M[0])+M[1]

    return [M, [x,y]]


def circuncentro(a,b,c):
    r=mediatriz(a,b)
    s=mediatriz(b,c)
    return(interseccionRectas(r,s))


def enCirculo(a,b,c,d):
    c = circuncentro(a, b, c)
    if dist(d, c) > dist(a, c):
        return False
    return True


def areaPoligono(p):
    return sum([areaSignada(p[0], p[i], p[i+1]) for i in range(1, len(p)-1)])


def puntosEnCirculo(c,P):
    return sum([enCirculo(c[0], c[1], c[2], P[i]) for i in range(len(P))])


def puntosEnTriangulo(t, P):
    return sum([enTriangulo(P[i], t) for i in range(len(P))])


def puntosEnSegmento(s, P):
    return sum(enSegmento(P[i], s) for i in range(len(P)))


# -----------------------------------------------------------------------------
# Práctica 2: ordenación geométrica
# -----------------------------------------------------------------------------


def Xmax(p):
    return max(p, key=lambda x: x[0])
    
def Xmin(p):   
    return min(p, key=lambda x: x[0])

    
def Ymax(p):
    return max(p, key=lambda x: x[1])

    
def Ymin(p):
    return min(p, key=lambda x: x[1])


def Vmax(p,v):
    return max(p, key=lambda x: [x[0]*v[0]+x[1]*v[1], -x[0]*v[1]+x[1]*v[0]])
    
def Vmin(p,v):
    return min(p, key=lambda x: [x[0]*v[0]+x[1]*v[1], -x[0]*v[1]+x[1]*v[0]])


def pendienteMinima(p):
    return min(p, key=lambda x: [x[1]/x[0], dist(x, [0,0])])
    
def pendienteMaxima(p):
    return max(p, key=lambda x: [x[1]/x[0], dist(x, [0,0])])


def ordenX(p):
    return sorted(p, key=lambda x: x[0])


def ordenY(p):
    return sorted(p, key=lambda x: x[1])


def ordenV(p,v):
    return sorted(p, key=lambda x: [x[0]*v[0] + x[1]*v[1],-x[0]*v[1]+x[1]*v[0]])


def ordenAngular(p, C):
    return sorted(p, key=lambda x: [atan2(x[1]-C[1], x[0]-C[0]) % (2*float(pi)), dist(C, x)])


def poligonizacionXmonotona(P):
    L = ordenX(P)
    pmin, pmax = L.pop(0), L.pop(-1)
    Linf, Lsup = [], []

    for x in L:
        if areaSignada(pmin, pmax,x)>=0:
            Lsup.append(x)
        else:
            Linf.append(x)
    return [pmin] + Linf + [pmax] + Lsup[::-1]


def poligonizacionYmonotona(P):
    L = ordenY(P)
    pmin, pmax = L.pop(0), L.pop(-1)
    Linf, Lsup = [], []
    
    for x in L:
        if areaSignada(pmin, pmax, x) >= 0:
            Lsup.append(x)
        else:
            Linf.append(x)
        
    return [pmin] + Linf + [pmax] + Lsup[::-1]


def poligonizacionVmonotona(P,v):
    L = ordenV(P, v)
    pmin, pmax = L.pop(0), L.pop(-1)
    Lsup, Linf = [], []
    
    for x in L:
        if areaSignada(pmin, pmax, x)>=0:
            Lsup.append(x)
        else:
            Linf.append(x)
    return [pmin] + Linf + [pmax] + Lsup[::-1]


def poligonizacionEstrellada(P):
    a, b, c = P[0], P[1], P[2]
    cc = [(a[0] + b[0] + c[0])/3,(a[1] + b[1] + c[1])/3]
    return (ordenAngular(P, cc), cc)


def poligonizacionPropia(P):
    """Ejercicio 4B: algoritmo propio pendiente de completar en el notebook."""
    raise NotImplementedError("poligonizacionPropia no está desarrollada en el notebook original.")
