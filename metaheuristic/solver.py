import random
from common.modelo import evaluar_ruta


def _vecino_2swap(ruta, rng):
    """Devuelve una copia de la ruta intercambiando dos destinos al azar."""
    n = len(ruta)
    if n < 2:
        return list(ruta)
    i, j = rng.sample(range(n), 2)
    vecino = list(ruta)
    vecino[i], vecino[j] = vecino[j], vecino[i]
    return vecino


def _domina(obj_a, obj_b):
    """
    Devuelve True si obj_a domina a obj_b (asumiendo minimización en los 3 objetivos:
    distancia, riesgo, recargas).
    """
    no_peor = all(a <= b for a, b in zip(obj_a, obj_b))
    estrictamente_mejor = any(a < b for a, b in zip(obj_a, obj_b))
    return no_peor and estrictamente_mejor


def filtrar_pareto(soluciones):
    """Filtra una lista de dicts {'ruta', 'factible', 'objetivos'} y deja los no dominados."""
    no_dominadas = []
    for cand in soluciones:
        if any(_domina(otro["objetivos"], cand["objetivos"]) for otro in soluciones if otro is not cand):
            continue
        # Evitamos duplicados exactos de objetivos
        if not any(d["objetivos"] == cand["objetivos"] for d in no_dominadas):
            no_dominadas.append(cand)
    return no_dominadas


def _escalada_desde_inicio(ruta_inicial, inst, rng, max_sin_mejora=40):
    """Búsqueda local sencilla tipo hill climbing desde una ruta dada."""
    actual = list(ruta_inicial)
    ev_actual = evaluar_ruta(actual, inst)
    coste_actual = ev_actual["objetivos"][0] + ev_actual["objetivos"][1]

    sin_mejora = 0
    visitadas = [{"ruta": list(actual), "factible": ev_actual["factible"], "objetivos": ev_actual["objetivos"]}]

    while sin_mejora < max_sin_mejora:
        candidata = _vecino_2swap(actual, rng)
        ev_cand = evaluar_ruta(candidata, inst)
        coste_cand = ev_cand["objetivos"][0] + ev_cand["objetivos"][1]

        visitadas.append({"ruta": list(candidata), "factible": ev_cand["factible"], "objetivos": ev_cand["objetivos"]})

        if coste_cand < coste_actual:
            actual = candidata
            ev_actual = ev_cand
            coste_actual = coste_cand
            sin_mejora = 0
        else:
            sin_mejora += 1

    return visitadas


def resolver_metaheuristic(inst, reinicios=8, semilla=42):
    """
    Ejecuta escalada con reinicios aleatorios (inspirado en los notebooks)
    y devuelve la aproximación a la frontera de Pareto.
    """
    rng = random.Random(semilla)
    ids_base = [d["id"] for d in inst["destinos"]]
    todas_soluciones = []

    for _ in range(reinicios):
        ruta_ini = list(ids_base)
        rng.shuffle(ruta_ini)
        exploradas = _escalada_desde_inicio(ruta_ini, inst, rng)
        todas_soluciones.extend(exploradas)

    return filtrar_pareto(todas_soluciones)