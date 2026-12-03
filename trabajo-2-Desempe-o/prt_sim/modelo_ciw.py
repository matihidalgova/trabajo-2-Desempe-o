"""
Construcción y ejecución del modelo en CIW (https://github.com/CiwPython/Ciw).

Red (situación actual):

    llegadas -> [1] Admisión (s=2, 1 en colación) -> [2] Est. A instrumental (s=3)
             -> [3] Est. B foso (s=3, sin cola: bloquea a la Est. A)
             -> [4] Certificados (s=1) -> salida

Con la mejora M2 se agrega el nodo [5] Área de reinspección visual, al que van
las reinspecciones de defectos visuales sin pasar por la línea.

Escrito para CIW 3.2.x.
"""
from __future__ import annotations

from functools import partial

import ciw

from . import parametros as P


def _lognormal(media: float, cv: float) -> ciw.dists.Lognormal:
    mu, sigma = P.lognormal_mu_sigma(media, cv)
    return ciw.dists.Lognormal(mean=mu, sd=sigma)


def _llegadas(demanda_dia: float, perfil: tuple) -> ciw.dists.PoissonIntervals:
    """Proceso de Poisson no homogéneo: una tasa distinta por cada hora del día."""
    tasas = P.tasas_por_minuto(demanda_dia, perfil)
    fines = [P.DURACION_BLOQUE * (i + 1) for i in range(len(tasas))]
    return ciw.dists.PoissonIntervals(
        rates=tasas, endpoints=fines, max_sample_date=P.CIERRE_INGRESO
    )


def _servidores(esc: P.Escenario, estacion: str):
    turnos = P.turnos(esc, estacion)
    if len(turnos) == 1:
        return int(turnos[0][0])
    return ciw.Schedule(
        numbers_of_servers=[int(c) for c, _ in turnos],
        shift_end_dates=[float(fin) for _, fin in turnos],
    )


def autos_en_patio(Q: ciw.Simulation, ids_admision: int, ids_espera: tuple) -> int:
    """Vehículos que ve quien llega: los que están en admisión + los que esperan atención."""
    nodos = Q.transitive_nodes
    visibles = nodos[ids_admision - 1].number_of_individuals
    for nid in ids_espera:
        nodo = nodos[nid - 1]
        visibles += nodo.number_of_individuals - nodo.number_in_service
    return visibles


def _funcion_abandono(n, Q=None, next_ind=None, next_node=None, ids_espera=(2,)):
    """Función de baulking de CIW: recibe el estado de la simulación al llegar."""
    return P.probabilidad_abandono(autos_en_patio(Q, 1, ids_espera))


def construir_red(esc: P.Escenario, factor_carga: float) -> ciw.Network:
    """Crea la red de CIW. Debe llamarse DESPUÉS de ciw.seed(), porque
    PoissonIntervals sortea las llegadas al construirse."""
    nodos = P.nodos(esc)
    idx = {nombre: i for i, nombre in enumerate(nodos)}
    n = len(nodos)
    demanda = P.demanda_diaria(esc, factor_carga)

    ids_espera = tuple(idx[e] + 1 for e in (P.ESTACION_A, P.AREA_VISUAL) if e in idx)
    abandono = partial(_funcion_abandono, ids_espera=ids_espera)

    llegadas, servicios, rutas, baulking = {}, {}, {}, {}
    for clase, volumen in demanda.items():
        llegadas[clase] = [None] * n
        llegadas[clase][0] = _llegadas(volumen, P.perfil(clase))

        servicios[clase] = []
        for estacion in nodos:
            if clase in P.TIEMPOS_SERVICIO[estacion]:
                servicios[clase].append(_lognormal(*P.tiempo_servicio(esc, estacion, clase)))
            else:  # la clase nunca visita esta estación
                servicios[clase].append(ciw.dists.Deterministic(value=0.0))

        matriz = [[0.0] * n for _ in range(n)]
        recorrido = P.ruta(esc, clase)
        for origen, destino in zip(recorrido[:-1], recorrido[1:]):
            matriz[idx[origen]][idx[destino]] = 1.0
        rutas[clase] = matriz

        # quien tiene hora reservada no se va aunque vea fila
        baulking[clase] = [abandono if clase != P.PRIMERA_RESERVA else None] + [None] * (n - 1)

    return ciw.create_network(
        arrival_distributions=llegadas,
        service_distributions=servicios,
        routing=rutas,
        number_of_servers=[_servidores(esc, e) for e in nodos],
        queue_capacities=[P.CAPACIDAD_COLA[e] for e in nodos],
        baulking_functions=baulking,
    )


def simular_dia(esc: P.Escenario, factor_carga: float, semilla: int):
    """Simula un día hábil completo y devuelve los registros de CIW."""
    ciw.seed(semilla)
    red = construir_red(esc, factor_carga)
    Q = ciw.Simulation(red)
    Q.simulate_until_max_time(P.HORIZONTE)
    return Q.get_all_records()
