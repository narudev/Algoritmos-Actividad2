# TSP Multiobjetivo con Restricciones *No-Fly* y Batería — Actividad 2

Implementación en Python de un marco experimental para resolver un **Problema del Viajante (TSP) multiobjetivo** con zonas de exclusión aérea (*no-fly*), autonomía limitada por batería con puntos de recarga y evaluación mediante criterios de Pareto.

## Objetivos y restricciones del modelo

* **Objetivos a minimizar:**
  * Distancia total recorrida.
  * Riesgo acumulado (asociado a destinos, recargas y cruces/proximidad).
  * Número de recargas realizadas.
* **Restricciones:**
  * Evitar o penalizar tramos que intersectan polígonos *no-fly*.
  * Respetar la capacidad máxima de batería (`bateria_max`) y el consumo por unidad de distancia entre el *hub* y las estaciones de recarga.

## Estructura del proyecto

* `common/` — Definición del modelo, carga de instancias JSON, geometría de segmentos/polígonos y evaluación de rutas/frontera de Pareto.
* `data/` — Instancias sintéticas en JSON (`instancia_n10.json`, `instancia_n15.json`, `instancia_n20.json`, `instancia_n25.json`).
* `geo_heuristic/` — Heurística constructiva/voraz basada en información geométrica del mapa.
* `metaheuristic/` — Búsqueda local multiobjetivo con múltiples reinicios y mantenimiento de soluciones no dominadas.
* `exact_bb/` — Búsqueda sistemática tipo *Branch & Bound* con poda por cota superior y límite de nodos.
* `experimentos.py` — Script de benchmarking (5 réplicas por instancia) que mide tiempo medio, memoria pico, tamaño del frente, hipervolumen (`HV`), factibilidad, diversidad (`Div`) y genera gráficas en `resultados/`.
* `resultados/` — Gráficas generadas (`tiempo_vs_n.png`, `hipervolumen.png`, `diversidad.png`).
* `Makefile` — Automatización de tareas de ejecución/limpieza.

## Ejecución

Para lanzar la batería de experimentos y regenerar las gráficas:

```bash
python experimentos.py
```

*(Si tienes objetivos configurados en el `Makefile`, también puedes ejecutarlos desde terminal según lo definido en el archivo).*

## Resumen de resultados experimentales

En la configuración probada (5 réplicas por instancia, con `bateria_max` calibrada a `95` en `N=10` y `N=25`, `110` en `N=15` y `120` en `N=20`):

* **`geo_heuristic`** es el método más rápido en todos los tamaños (desde ~`0.007 s` en `N=10` hasta ~`0.048 s` en `N=25`), útil como aproximación inmediata o cota inicial.
* **`metaheuristic`** y **`exact_bb`** logran soluciones factibles en `N=10` con hipervolúmenes altos (~`4.35M` y ~`4.28M`), y en `N=20` (`bateria_max=120`) `geo_heuristic` y `exact_bb` obtienen rutas factibles (`HV ~ 3.84M`, 3 recargas) con un tiempo medio de ~`0.55 s` en `exact_bb` al aprovechar la cota inicial.
* En **`N=15`** y **`N=25`**, la combinación de polígonos *no-fly*, mayor densidad de destinos o batería más ajustada dificulta encontrar rutas libres de penalización dentro del presupuesto de búsqueda actual, reflejando el impacto conjunto de la geometría y la autonomía en la factibilidad.