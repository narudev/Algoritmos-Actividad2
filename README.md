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

## Últimos resultados (5 réplicas por instancia)

* **`bateria_max` calibrada:** `95` en `N=10` y `N=25`, `110` en `N=15`, y `120` en `N=20`.
* **`geo_heuristic`:** el más rápido en todos los tamaños (`0.0063 s` a `0.0401 s`), logrando solución factible en `N=20` (`HV = 3841757.3`, 3 recargas) y sirviendo de cota inicial útil.
* **`metaheuristic`:** obtiene el mayor hipervolumen en `N=10` (`4346787.2` en `1.0343 s`), aunque en `N=15`, `N=20` y `N=25` no alcanza rutas factibles dentro del presupuesto actual.
* **`exact_bb`:** logra soluciones factibles en `N=10` (`HV = 4284298.4` en `1.3873 s`) y en `N=20` (`HV = 3841757.3` en solo `0.4217 s` gracias a la poda), mientras que en `N=15` y `N=25` las restricciones y el tamaño elevan el coste sin soluciones libres de penalización (`1e6`).