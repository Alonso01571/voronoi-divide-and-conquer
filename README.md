# Diagrama de Voronoi por divide y vencerás

Proyecto final de Geometría Computacional (iMAT, Universidad Pontificia Comillas, curso 2026-2027).

Autores: Miguel Pajuelo, Alonso Bernabé y Miguel Sobral.

![demo](demo_voronoi.png)

## Algoritmo

Divide y vencerás de Shamos y Hoey (1975), organizado de abajo arriba, con coste **O(n log n)**. Cada región de Voronoi se guarda como un polígono convexo, recortado por un cuadrado muy grande para las regiones no acotadas.

1. Se ordenan los puntos por *x*.
2. **Dividir**: se agrupan de dos en dos. La región de cada punto de un par es su semiplano de la mediatriz; si sobra un punto, queda solo.
3. **Fusionar**, nivel a nivel, cada grupo L con el grupo R de su derecha:
   - tangente inferior común de las dos envolventes convexas (par *a* de L, *b* de R);
   - **cadena divisoria**: se sube por la mediatriz de *ab* hasta salir de la región de *a* o de *b*; entonces se cambia al vecino y se sigue por la nueva mediatriz, hasta salir por arriba;
   - se recortan las regiones de L y de R que toca la cadena.

Los cálculos se hacen con fracciones exactas (`fractions.Fraction`), así que los puntos alineados o cocirculares no dan problemas de redondeo.

## Archivos

| Archivo | Qué es |
|---|---|
| `BibliotecaGC.py` | Funciones de las prácticas (`areaSignada`, `puntoMedio`, `dist`, `mediatriz`…). |
| `voronoi_dyv.py` | El algoritmo, usando las funciones de `BibliotecaGC.py`. |
| `applet_voronoi.sage` | Applet `@interact`: nube aleatoria o puntos a mano, círculos vacíos y paso a paso de las fusiones. |
| `construir_web.py` | Genera `index.html` a partir de `web/plantilla.html` y del código. |

## Web interactiva

`index.html` es la web del proyecto (Introducción, Instrucciones, Applet interactiva, Discusión y aplicaciones reales, y Referencias). El applet se ejecuta en SageMathCell, así que basta con abrir el archivo en el navegador con conexión a internet. Se genera a partir de `web/plantilla.html` y de los archivos de código:

```bash
python construir_web.py
```

## Uso (SageMath, con los archivos en la misma carpeta)

```python
load('applet_voronoi.sage')
```

## Bibliografía

- M. I. Shamos, D. Hoey. *Closest-point problems*. 16th IEEE Symposium on Foundations of Computer Science, 1975.
- L. Guibas, J. Stolfi. *Primitives for the manipulation of general subdivisions and the computation of Voronoi diagrams*. ACM Transactions on Graphics 4(2), 1985.
- M. de Berg, O. Cheong, M. van Kreveld, M. Overmars. *Computational Geometry: Algorithms and Applications*, 3ª ed., Springer, 2008 (cap. 7).
- F. Preparata, M. I. Shamos. *Computational Geometry: An Introduction*, Springer, 1985 (cap. 5).
