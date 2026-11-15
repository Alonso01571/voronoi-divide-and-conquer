# Diagrama de Voronoi por divide y vencerás

Proyecto Final 2 de Geometría Computacional (iMAT, curso 2026-2027).

![demo](demo_voronoi.png)

## Algoritmo

Divide y vencerás de Guibas y Stolfi (1985), sobre la estructura *quad-edge*. Es la versión práctica del algoritmo de Shamos y Hoey (1975) y tiene coste **O(n log n)**. La quad-edge guarda a la vez la triangulación de Delaunay y su dual, el diagrama de Voronoi:

1. Se ordenan los puntos por *x*.
2. **Dividir**: se parte la nube en una mitad izquierda L y una mitad derecha R.
3. Se resuelve cada mitad recursivamente. Los casos base tienen 2 o 3 puntos.
4. **Fusionar** (también recursivo: tangente inferior, costura y poda): se empieza por la tangente inferior común de las dos envolventes convexas y se sube añadiendo aristas cruzadas L–R. Por el camino se borran las aristas L–L y R–R que fallan el test del círculo vacío. Las mediatrices de las aristas cruzadas forman la **cadena divisoria** entre V(L) y V(R).

Los vértices de Voronoi son los circuncentros de los triángulos de Delaunay. Las aristas de Voronoi son trozos de mediatriz: segmentos, semirrectas en la envolvente convexa, o rectas si todos los puntos están alineados.

## Archivos

| Archivo | Qué es |
|---|---|
| `BibliotecaGC.py` | Funciones de la Práctica 1 (`areaSignada`, `enCirculo`, `mediatriz`, `circuncentro`, `dist`…). |
| `voronoi_dyv.py` | El algoritmo, todo recursivo, usando las funciones de `BibliotecaGC.py`. |
| `applet_voronoi.sage` | Applet `@interact`: nube aleatoria o puntos a mano, Delaunay, círculos vacíos y paso a paso de las fusiones. |
| `tests/test_voronoi.py` | Pruebas: comparación con `scipy.spatial.Delaunay`, círculo vacío y casos degenerados. |

## Web interactiva

`index.html` es la web del proyecto (Introducción, Instrucciones, «Lanzar applet interactiva ahora» y Discusión y aplicaciones reales). El applet se ejecuta en SageMathCell, así que basta con abrir el archivo en el navegador con conexión a internet. Se genera a partir de `web/plantilla.html` y de los archivos de código:

```bash
python construir_web.py
```

## Uso (SageMath, con los archivos en la misma carpeta)

```python
load('applet_voronoi.sage')
```

```bash
sage -python tests/test_voronoi.py
```

## Bibliografía

- L. Guibas, J. Stolfi. *Primitives for the manipulation of general subdivisions and the computation of Voronoi diagrams*. ACM Transactions on Graphics 4(2), 1985.
- M. I. Shamos, D. Hoey. *Closest-point problems*. 16th IEEE Symposium on Foundations of Computer Science, 1975.
- M. de Berg, O. Cheong, M. van Kreveld, M. Overmars. *Computational Geometry: Algorithms and Applications*, 3ª ed., Springer, 2008 (cap. 7).
- F. Preparata, M. I. Shamos. *Computational Geometry: An Introduction*, Springer, 1985 (cap. 5).
