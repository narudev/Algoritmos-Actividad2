from common.modelo import distancia_euclidea, evaluar_ruta, tramo_cruza_nofly


def _construir_ruta_ponderada(inst, peso_riesgo=0.5):
    """Construye una ruta codiciosa eligiendo el siguiente destino según distancia y riesgo."""
    hub = inst["hub"]
    nofly = inst["nofly"]
    pendientes = list(inst["destinos"])

    pos_actual = hub
    orden_ids = []

    while pendientes:
        mejor_idx = None
        mejor_coste = float("inf")

        for idx, dest in enumerate(pendientes):
            dist = distancia_euclidea(pos_actual, dest["pos"])
            riesgo = dest.get("riesgo_base", 1.0)
            cruza = tramo_cruza_nofly(pos_actual, dest["pos"], nofly)

            # Penalizamos fuerte si cruza un polígono no-fly
            penalizacion_nofly = 1e5 if cruza else 0.0
            coste = ((1.0 - peso_riesgo) * dist) + (peso_riesgo * dist * riesgo) + penalizacion_nofly

            if coste < mejor_coste:
                mejor_coste = coste
                mejor_idx = idx

        elegido = pendientes.pop(mejor_idx)
        orden_ids.append(elegido["id"])
        pos_actual = elegido["pos"]

    return orden_ids


def resolver_geo_heuristic(inst):
    """
    Devuelve una lista de soluciones candidatas (cada una con 'ruta' y 'evaluacion')
    probando distintos pesos entre distancia y riesgo.
    """
    pesos = [0.0, 0.25, 0.5, 0.75, 1.0]
    soluciones = []

    for w in pesos:
        ruta = _construir_ruta_ponderada(inst, peso_riesgo=w)
        ev = evaluar_ruta(ruta, inst)
        soluciones.append({
            "ruta": ruta,
            "factible": ev["factible"],
            "objetivos": ev["objetivos"],
        })

    return soluciones