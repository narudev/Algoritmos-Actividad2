import json
import math


def cargar_instancia(ruta_json):
    """Lee un archivo .json con nodos, recargas y polígonos no-fly."""
    with open(ruta_json, "r", encoding="utf-8") as f:
        return json.load(f)


def distancia_euclidea(p1, p2):
    """Distancia sencilla entre dos puntos (x, y)."""
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])


def _orientacion(a, b, c):
    """Producto cruzado (b - a) x (c - a) para saber el giro de tres puntos."""
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _en_segmento(a, b, p):
    """Comprueba si el punto p cae encima del segmento ab (asumiendo colinealidad)."""
    return (
        min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
        and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
    )


def segmentos_se_cruzan(p1, p2, q1, q2, eps=1e-9):
    """Test clásico de intersección entre segmento p1-p2 y segmento q1-q2."""
    o1 = _orientacion(p1, p2, q1)
    o2 = _orientacion(p1, p2, q2)
    o3 = _orientacion(q1, q2, p1)
    o4 = _orientacion(q1, q2, p2)

    # Cruce normal (en lados opuestos)
    if ((o1 > eps and o2 < -eps) or (o1 < -eps and o2 > eps)) and (
        (o3 > eps and o4 < -eps) or (o3 < -eps and o4 > eps)
    ):
        return True

    # Casos colineales (tocando justo un borde)
    if abs(o1) <= eps and _en_segmento(p1, p2, q1):
        return True
    if abs(o2) <= eps and _en_segmento(p1, p2, q2):
        return True
    if abs(o3) <= eps and _en_segmento(q1, q2, p1):
        return True
    if abs(o4) <= eps and _en_segmento(q1, q2, p2):
        return True

    return False


def tramo_cruza_nofly(p1, p2, poligonos):
    """Devuelve True si la línea recta de p1 a p2 corta algún lado de algún polígono."""
    for poly in poligonos:
        n = len(poly)
        for i in range(n):
            a = poly[i]
            b = poly[(i + 1) % n]
            if segmentos_se_cruzan(p1, p2, a, b):
                return True
    return False

def _estacion_mas_cercana(pos_actual, recargas):
    mejor = recargas[0]
    mejor_dist = distancia_euclidea(pos_actual, mejor["pos"])
    for r in recargas[1:]:
        d = distancia_euclidea(pos_actual, r["pos"])
        if d < mejor_dist:
            mejor = r
            mejor_dist = d
    return mejor


def evaluar_ruta(orden_ids, inst):
    """
    Evalúa una permutación de IDs de destinos empezando y acabando en el hub.
    Devuelve un dict con:
      - factible: bool
      - objetivos: (distancia, riesgo, recargas)
    """
    destinos_map = {d["id"]: d for d in inst["destinos"]}
    hub = inst["hub"]
    nofly = inst["nofly"]
    recargas = inst["recargas"]
    bat_max = inst["bateria_max"]
    consumo = inst.get("consumo_por_unidad", 1.0)

    bateria = bat_max
    pos_actual = hub
    distancia_total = 0.0
    riesgo_total = 0.0
    num_recargas = 0
    factible = True

    # Construimos la secuencia de nodos a visitar + vuelta al hub
    secuencia = [destinos_map[i] for i in orden_ids] + [{"id": 0, "pos": hub, "riesgo_base": 0.2}]

    for nodo in secuencia:
        pos_sig = nodo["pos"]
        dist_directa = distancia_euclidea(pos_actual, pos_sig)
        gasto_directo = dist_directa * consumo

        # Comprobamos si hace falta recargar antes de ir a pos_sig
        if gasto_directo > bateria and recargas:
            est = _estacion_mas_cercana(pos_actual, recargas)
            d1 = distancia_euclidea(pos_actual, est["pos"])
            if tramo_cruza_nofly(pos_actual, est["pos"], nofly):
                factible = False

            distancia_total += d1
            riesgo_total += d1 * est.get("riesgo_base", 0.5)
            num_recargas += 1
            bateria = bat_max
            pos_actual = est["pos"]

            # Recalculamos tramo desde la estación al destino
            dist_directa = distancia_euclidea(pos_actual, pos_sig)
            gasto_directo = dist_directa * consumo

        if tramo_cruza_nofly(pos_actual, pos_sig, nofly):
            factible = False

        distancia_total += dist_directa
        riesgo_total += dist_directa * nodo.get("riesgo_base", 1.0)
        bateria -= gasto_directo
        pos_actual = pos_sig

    if not factible:
        # Penalización alta para que no gane frente a rutas válidas
        distancia_total += 1e6
        riesgo_total += 1e6
        num_recargas += 100

    return {
        "factible": factible,
        "objetivos": (round(distancia_total, 3), round(riesgo_total, 3), num_recargas),
    }