"""Funciones de geometría computacional de la práctica 1.

Requiere SageMath. Guarda este archivo junto al notebook y ejecuta:
    load("BibliotecaGC.py")
O bien:
    from BibliotecaGC import *

Se conservan los algoritmos del notebook, sin ejecutar sus ejemplos.
Adaptaciones para .py: true/false -> True/False y potencias ^ -> **.
La demostración pedirVertices(Puntos=1000) se ejecuta solo al llamarla;
se ha retirado su decorador interactivo para evitar ejecutarla al importar.
"""

from sage.all import sqrt, matrix, pi, cos, sin, point, circle, show
from random import random

__all__ = ['dist', 'puntoMedio', 'areaSignada', 'enSegmento', 'enSegmentoII', 'enTriangulo', 'testInterseccionSegmentos', 'testInterseccionRectaSegmento', 'interseccionRectas', 'mediatriz', 'circuncentroI', 'circuncentroII', 'circuncentro', 'enCirculoI', 'enCirculo', 'areaPoligono', 'puntosEnCirculo', 'pedirVertices']


def dist(p,q):
    
    return sqrt((p[0]-q[0])**2 + (p[1]-q[1])**2)


def puntoMedio(p,q):
     return ([(p[0]+q[0])/2,(p[1]+q[1])/2])


def areaSignada(a,b,c):
    return((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/2


def enSegmento(p,s):
    if areaSignada(p,s[0],s[1])!=0:
        return False
    return float(dist(p,s[0]))+float(dist(p,s[1]))==float(dist(s[0],s[1]))


def enSegmentoII(p,s):
    if areaSignada(p,s[0],s[1])!=0:
        return False
    if s[0][0]<=p[0] and p[0]<=s[1][0] or s[0][0]>=p[0] and p[0]>=s[1][0]:
        if s[0][1]<=p[1] and p[1]<=s[1][1] or s[0][1]>=p[1] and p[1]>=s[1][1]:
            return True
    return False


def enTriangulo(p,t):
    a1=areaSignada(t[0],t[1],p)
    a2=areaSignada(t[1],t[2],p)
    a3=areaSignada(t[2],t[0],p)
    
    if a1>=0 and a2>=0 and a3>=0 or a1<=0 and a2<=0 and a3<=0:
        return True
    else:
        return False


def testInterseccionSegmentos(p,q):
    if (areaSignada(p[0],p[1],q[0])*areaSignada(p[0],p[1],q[1])<0 and areaSignada(q[0],q[1],p[0])*areaSignada(q[0],q[1],p[1])<0):
        return(True)
    else:
        if enSegmento(p[0],q) or enSegmento(p[1],q) or enSegmento(q[0],p) or enSegmento(q[1],p):
            return True
        else:
            return False


def testInterseccionRectaSegmento(r,s):
    if areaSignada(r[0],r[1],s[0])*areaSignada(r[0],r[1],s[1])>0:
        return False
    else:
        return True


def interseccionRectas(r,s):
    x1=r[1][1]-r[0][1]
    y1=r[0][0]-r[1][0]
    x2=s[1][1]-s[0][1]
    y2=s[0][0]-s[1][0]
    if x1*y2-x2*y1==0:
        print("\n* Rectas paralelas. ", end="")
    else:
        z1=r[0][0]*r[1][1]-r[0][1]*r[1][0]
        z2=s[0][0]*s[1][1]-s[0][1]*s[1][0]
        x=(z1*y2-z2*y1)/(x1*y2-x2*y1)
        y=(x1*z2-x2*z1)/(x1*y2-x2*y1)
        return [x,y]


def mediatriz(a,b): # Ejercicio de la Práctica 1B
    
    if a == b:
        return
    ab = [b[0]-a[0],b[1]-a[1]]
    abo = [-ab[1],ab[0]]
    m = puntoMedio(a,b)
    
    return [m, [m[0]+abo[0],m[1]+abo[1]]]


def circuncentroI(a,b,c):
    mx=2*(b[0]-a[0])
    my=-2*(a[1]-b[1])
    m=b[0]**2-a[0]**2+b[1]**2-a[1]**2
    nx=2*(c[0]-a[0])
    ny=-2*(a[1]-c[1])
    n=c[0]**2-a[0]**2+c[1]**2-a[1]**2
    if mx*ny-nx*my==0:
        print("puntos alineados")
        return 
    x=(m*ny-n*my)/(mx*ny-nx*my)
    y=(mx*n-nx*m)/(mx*ny-nx*my)
    return [x,y]


def circuncentroII(a,b,c):
    r=[[(a[0]+b[0])/2,(a[1]+b[1])/2],[(a[0]+b[0])/2+(a[1]-b[1]),((a[1]+b[1])/2)+b[0]-a[0]]]
    s=[[(a[0]+c[0])/2,(a[1]+c[1])/2],[(a[0]+c[0])/2+(a[1]-c[1]),((a[1]+c[1])/2)+c[0]-a[0]]]
    return(interseccionRectas(r,s))


def circuncentro(a,b,c): # Ejercicio de la Práctica 1B
    r=mediatriz(a,b)
    s=mediatriz(b,c)
    return(interseccionRectas(r,s))


def enCirculoI(a,b,c,d):
    cc=circuncentro(a,b,c)   # Ejercicio de la Práctica 1B
    if(dist(cc,d)<=dist(cc,a)):
        return True
    else:
        return False


def enCirculo(a,b,c,d):
    
    t=matrix([[1,1,1],[a[0],b[0],c[0]],[a[1],b[1],c[1]]])
    dt=t.det()
    if dt==0:
        print ("alineados")
        return 
    m=matrix([[1,1,1,1],\
              [a[0],b[0],c[0],d[0]],\
              [a[1],b[1],c[1],d[1]],\
              [a[0]**2+a[1]**2,b[0]**2+b[1]**2,c[0]**2+c[1]**2,d[0]**2+d[1]**2]])
    dm=m.det()

    return dt*dm<=0


def areaPoligono(p):
    
    area = 0
    for i in range(1,len(p)-1):
        area += areaSignada(p[0],p[i],p[i+1])
    return area


def puntosEnCirculo(c,P):
    
    cont = 0
    for i in P:
        if enCirculo(c[0],c[1],c[2],i):
            cont +=1
    return cont


def pedirVertices(Puntos=1000):
    n=Puntos
    print("n=",n)
    P = [[random(),random()] for i in range(n)]
    cc = [0.5+.001*random(),0.5+.001*random()]
    r = random()/2.
    a,b,c = float(2*pi)*random() , float(2*pi)*random() ,float(2*pi)*random()
    c = [[cc[0]+r*cos(a),cc[1]+r*sin(a)],[cc[0]+r*cos(b),cc[1]+r*sin(b)],[cc[0]+r*cos(c),cc[1]+r*sin(c)]]
    npuntos = puntosEnCirculo(c,P)       
    print("puntos en el circulo: " ,npuntos )
    print("Proporcion: {:.15f} ".format(npuntos/float(n)))
    print("Proporcion: %.15f " % (npuntos/float(n)))
    print("Area circulo: " , float(pi)*(dist(cc,c[0])**2))
    show(point(P,size=1)+circle(cc,dist(cc,c[0]),alpha=0.3,fill=2,facecolor="green",edgecolor="blue"))
