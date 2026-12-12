from common.modelo import distancia_euclidea, evaluar_ruta, tramo_cruza_nofly
from geo_heuristic.solver import resolver_geo_heuristic
from metaheuristic.solver import filtrar_pareto


def resolver_exact_bb(inst, max_nodos=80000):
    """
    Branch & Bound sencillo para explorar rutas evitando zonas no-fly
    y podando ramas que superan la mejor cota encontrada.
    """
    hub = inst["hub"]
    nofly = inst["nofly"]
    destinos = inst["destinos"]

    # Cota superior inicial con la heurística geométrica
    sol_ini = resolver_geo_heuristic(inst)
    mejor_coste = min(
        (s["objetivos"][0] + s["objetivos"][1]) for s in sol_ini
    )

    candidatas = []
    nodos_visitados = 0
    ids_restantes_ini = [d["id"] for d in destinos]
    destinos_map = {d["id"]: d for d in destinos}

    def backtrack(pos_actual, coste_parcial, ruta_actual, restantes):
        nonlocal mejor_coste, nodos_visitados

        nodos_visitados += 1
        if nodos_visitados > max_nodos:
            return

        # Poda por cota superior
        if coste_parcial >= mejor_coste:
            return

        # Si ya visitamos todos los destinos, cerramos circuito volviendo al hub
        if not restantes:
            if not tramo_cruza_nofly(pos_actual, hub, nofly):
                ev = evaluar_ruta(ruta_actual, inst)
                coste_total = ev["objetivos"][0] + ev["objetivos"][1]
                candidatas.append({
                    "ruta": list(ruta_actual),
                    "factible": ev["factible"],
                    "objetivos": ev["objetivos"],
                })
                if ev["factible"] and coste_total < mejor_coste:
                    mejor_coste = coste_total
            return

        # Ramificamos probando cada destino pendiente
        for idx, dest_id in enumerate(restantes):
            nodo = destinos_map[dest_id]
            if tramo_cruza_nofly(pos_actual, nodo["pos"], nofly):
                continue

            dist = distancia_euclidea(pos_actual, nodo["pos"])
            riesgo = nodo.get("riesgo_base", 1.0)
            nuevo_coste = coste_parcial + dist + (dist * riesgo)

            if nuevo_coste < mejor_coste:
                ruta_actual.append(dest_id)
                nuevos_restantes = restantes[:idx] + restantes[idx + 1:]
                backtrack(nodo["pos"], nuevo_coste, ruta_actual, nuevos_restantes)
                ruta_actual.pop()

    backtrack(hub, 0.0, [], ids_restantes_ini)

    # Si no encontró ninguna ruta completa dentro del límite de nodos, devolvemos la heurística
    if not candidatas:
        return filtrar_pareto(sol_ini)

    return filtrar_pareto(candidatas)