import math
import os
import time
import tracemalloc
import matplotlib.pyplot as plt

from common.modelo import cargar_instancia
from exact_bb.solver import resolver_exact_bb
from geo_heuristic.solver import resolver_geo_heuristic
from metaheuristic.solver import filtrar_pareto, resolver_metaheuristic


def calcular_hipervolumen_2d(frente, ref=(2000.0, 2000.0)):
    """
    Calcula el hipervolumen dominado en 2D (distancia, riesgo)
    respecto a un punto de referencia peor 'ref' (asumiendo minimización).
    """
    puntos = [
        (s["objetivos"][0], s["objetivos"][1])
        for s in frente
        if s["objetivos"][0] < ref[0] and s["objetivos"][1] < ref[1]
    ]
    if not puntos:
        return 0.0

    # Ordenamos por primer objetivo (distancia) ascendente
    puntos.sort(key=lambda p: p[0])

    hv = 0.0
    y_actual = ref[1]
    for x, y in puntos:
        if y < y_actual:
            hv += (ref[0] - x) * (y_actual - y)
            y_actual = y
    return hv


def calcular_diversidad(frente):
    """Distancia euclídea media entre todos los pares de soluciones de la frontera."""
    k = len(frente)
    if k < 2:
        return 0.0

    suma = 0.0
    pares = 0
    for i in range(k):
        for j in range(i + 1, k):
            o1 = frente[i]["objetivos"]
            o2 = frente[j]["objetivos"]
            d = math.sqrt(sum((a - b) ** 2 for a, b in zip(o1, o2)))
            suma += d
            pares += 1
    return suma / pares


def ejecutar_replica(nombre_alg, inst, semilla):
    tracemalloc.start()
    t0 = time.perf_counter()

    if nombre_alg == "exact_bb":
        sols = resolver_exact_bb(inst, max_nodos=5000)
    elif nombre_alg == "geo_heuristic":
        sols = filtrar_pareto(resolver_geo_heuristic(inst))
    elif nombre_alg == "metaheuristic":
        sols = resolver_metaheuristic(inst, reinicios=8, semilla=semilla)
    else:
        raise ValueError(f"Algoritmo desconocido: {nombre_alg}")

    dt = time.perf_counter() - t0
    _, pico_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return sols, dt, pico_bytes / 1024.0


def main():
    tamanos = [10, 15, 20, 25]
    algoritmos = ["exact_bb", "geo_heuristic", "metaheuristic"]
    replicas = 5

    resultados = {alg: {"tiempo": [], "memoria": [], "hv": [], "div": []} for alg in algoritmos}

    print("=== INICIANDO EXPERIMENTOS (5 réplicas por instancia) ===\n")

    for n in tamanos:
        ruta = os.path.join("data", f"instancia_n{n}.json")
        inst = cargar_instancia(ruta)
        print(f"--- Instancia N = {n} ---", flush=True)

        for alg in algoritmos:
            tiempos = []
            memorias = []
            todas_sols_replicas = []

            for r in range(replicas):
                sols, dt, mem_kb = ejecutar_replica(alg, inst, semilla=100 + r)
                tiempos.append(dt)
                memorias.append(mem_kb)
                todas_sols_replicas.extend(sols)

            # Frontera combinada de las réplicas (priorizando factibles si existen)
            factibles = [s for s in todas_sols_replicas if s["factible"]]
            pool = factibles if factibles else todas_sols_replicas
            frente = filtrar_pareto(pool)

            t_medio = sum(tiempos) / replicas
            m_pico = max(memorias)
            hv = calcular_hipervolumen_2d(frente, ref=(2500.0, 2500.0))
            div = calcular_diversidad(frente)

            resultados[alg]["tiempo"].append(t_medio)
            resultados[alg]["memoria"].append(m_pico)
            resultados[alg]["hv"].append(hv)
            resultados[alg]["div"].append(div)

            mejor_obj = frente[0]["objetivos"] if frente else None
            print(
                f"  {alg:14s} | Tiempo medio: {t_medio:.4f}s | Mem pico: {m_pico:7.1f} KB | "
                f"Frente: {len(frente)} sols | HV: {hv:10.1f} | Factible: {bool(frente and frente[0]['factible'])} | Div: {div:6.2f} | Ej: {mejor_obj},",
                flush=True,
            )
        print()

    # Guardar gráficas
    os.makedirs("resultados", exist_ok=True)

    # 1. Tiempo vs N (escala log)
    plt.figure(figsize=(7, 4.5))
    for alg in algoritmos:
        plt.plot(tamanos, resultados[alg]["tiempo"], marker="o", label=alg)
    plt.yscale("log")
    plt.xlabel("Número de destinos (N)")
    plt.ylabel("Tiempo medio (s) [escala log]")
    plt.title("Tiempo de ejecución vs. N")
    plt.xticks(tamanos)
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig("resultados/tiempo_vs_n.png", dpi=150)
    plt.close()

    # 2. Hipervolumen dominado
    plt.figure(figsize=(7, 4.5))
    for alg in algoritmos:
        plt.plot(tamanos, resultados[alg]["hv"], marker="s", label=alg)
    plt.xlabel("Número de destinos (N)")
    plt.ylabel("Hipervolumen dominado")
    plt.title("Hipervolumen dominado por técnica")
    plt.xticks(tamanos)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig("resultados/hipervolumen.png", dpi=150)
    plt.close()

    # 3. Diversidad de la frontera
    plt.figure(figsize=(7, 4.5))
    for alg in algoritmos:
        plt.plot(tamanos, resultados[alg]["div"], marker="^", label=alg)
    plt.xlabel("Número de destinos (N)")
    plt.ylabel("Distancia media entre soluciones")
    plt.title("Diversidad de la frontera de Pareto")
    plt.xticks(tamanos)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig("resultados/diversidad.png", dpi=150)
    plt.close()

    print("Gráficas guardadas en la carpeta 'resultados/':")
    print("  - resultados/tiempo_vs_n.png")
    print("  - resultados/hipervolumen.png")
    print("  - resultados/diversidad.png")


if __name__ == "__main__":
    main()