"""
Cálculo de indicadores (W, Wq, L, Lq, rho, abandono, horas extra) a partir de
los registros que entrega CIW (Simulation.get_all_records()).

No depende de CIW: solo usa los campos de cada registro (arrival_date,
waiting_time, service_start_date, service_time, service_end_date,
time_blocked, exit_date, node, customer_class, id_number, record_type).

Como la planta trabaja una jornada finita (no hay estado estacionario), las
cantidades promedio en el tiempo se calculan sobre la ventana [0, T_fin], donde
T_fin es la hora en que sale el último vehículo (o el cierre, si es antes):

    Lq_i = (suma de esperas en i) / T_fin        L_i = (suma de tiempos en i) / T_fin
    rho_i = (minutos de servicio en i) / (minutos-servidor disponibles en [0, T_fin])

que es la ley de Little aplicada a la ventana observada.
"""
from __future__ import annotations

import math
from collections import defaultdict

import numpy as np

from . import parametros as P

HORAS_PERFIL = 12            # 08:00 a 20:00 para los gráficos por hora
BORDES_HORA = np.arange(HORAS_PERFIL + 1) * 60.0


def _solape_por_hora(inicio: np.ndarray, fin: np.ndarray) -> np.ndarray:
    """Minutos de cada intervalo [inicio, fin] que caen en cada hora del perfil (suma)."""
    if inicio.size == 0:
        return np.zeros(HORAS_PERFIL)
    a = np.maximum(inicio[:, None], BORDES_HORA[None, :-1])
    b = np.minimum(fin[:, None], BORDES_HORA[None, 1:])
    return np.clip(b - a, 0.0, None).sum(axis=0)


def _p90(x) -> float:
    return float(np.percentile(x, 90)) if len(x) else float("nan")


def resumir_dia(registros, esc: P.Escenario) -> tuple[dict, dict]:
    """Devuelve (kpis, perfiles) de un día simulado."""
    nodos = P.nodos(esc)
    nodo_final = nodos.index(P.CERTIFICADOS) + 1

    servicio = [r for r in registros if r.record_type == "service"]
    abandonos = [r for r in registros if r.record_type == "baulk"]

    por_nodo = defaultdict(list)
    for r in servicio:
        por_nodo[r.node].append(r)

    # ---------------- nivel vehículo (sistema completo) ----------------
    llegada, salida, clase = {}, {}, {}
    espera_total, bloqueo_total = defaultdict(float), defaultdict(float)
    for r in servicio:
        espera_total[r.id_number] += r.waiting_time
        bloqueo_total[r.id_number] += r.time_blocked
        if r.node == 1:
            llegada[r.id_number] = r.arrival_date
            clase[r.id_number] = r.customer_class
        if r.node == nodo_final:
            salida[r.id_number] = r.exit_date
    completos = [i for i in salida if i in llegada]
    W = np.array([salida[i] - llegada[i] for i in completos])
    Wq = np.array([espera_total[i] for i in completos])

    t_fin = max([P.CIERRE_INGRESO] + [salida[i] for i in completos])
    llegadas = len(llegada) + len(abandonos)

    atendidos_primera = sum(1 for i in completos if clase[i] in P.CLASES_PRIMERA)
    atendidos_reinsp = sum(1 for i in completos if clase[i] in P.CLASES_REINSP)
    abandonos_primera = sum(1 for r in abandonos if r.customer_class in P.CLASES_PRIMERA)
    llegadas_primera_libre = (sum(1 for i in llegada if clase[i] == P.PRIMERA)
                              + sum(1 for r in abandonos if r.customer_class == P.PRIMERA))

    k = {
        "llegadas": llegadas,
        "atendidos": len(completos),
        "atendidos_primera": atendidos_primera,
        "atendidos_reinsp": atendidos_reinsp,
        "en_proceso_al_final": len(llegada) - len(completos),
        "abandonos": len(abandonos),
        "abandonos_primera": abandonos_primera,
        "llegadas_primera_libre": llegadas_primera_libre,
        "pct_abandono": len(abandonos) / llegadas if llegadas else 0.0,
        "t_fin": t_fin,
        "horas_extra": max(0.0, t_fin - P.FIN_JORNADA) / 60.0,
        "W": float(W.mean()) if W.size else float("nan"),
        "W_p90": _p90(W),
        "Wq": float(Wq.mean()) if Wq.size else float("nan"),
        "Wq_p90": _p90(Wq),
        "pct_W_hasta_60": float((W <= 60).mean()) if W.size else float("nan"),
        "L": float(W.sum() / t_fin),
        "Lq": float(Wq.sum() / t_fin),
        "lambda_h": 60.0 * llegadas / P.CIERRE_INGRESO,
        "throughput_h": 60.0 * len(completos) / t_fin,
    }

    # ---------------- nivel estación ----------------
    perfiles = {"llegadas_h": np.histogram(
        [llegada[i] for i in llegada] + [r.arrival_date for r in abandonos],
        bins=BORDES_HORA)[0].astype(float)}

    for nid, estacion in enumerate(nodos, start=1):
        regs = por_nodo.get(nid, [])
        arr = np.array([r.arrival_date for r in regs])
        ini = np.array([r.service_start_date for r in regs])
        fin_srv = np.array([r.service_end_date for r in regs])
        sal = np.array([r.exit_date for r in regs])
        esp = ini - arr if regs else np.array([])
        srv = fin_srv - ini if regs else np.array([])
        blq = sal - fin_srv if regs else np.array([])
        disponible = P.minutos_servidor(esc, estacion, 0.0, t_fin)

        ocup_h = _solape_por_hora(ini, sal) if regs else np.zeros(HORAS_PERFIL)
        cap_h = np.array([P.minutos_servidor(esc, estacion, a, b)
                          for a, b in zip(BORDES_HORA[:-1], BORDES_HORA[1:])])
        ocup_rel_h = np.divide(ocup_h, cap_h, out=np.zeros_like(ocup_h), where=cap_h > 0)
        horas_abiertas = BORDES_HORA[1:] <= math.ceil(P.CIERRE_INGRESO / 60) * 60

        k.update({
            f"{estacion}_n": len(regs),
            f"{estacion}_lambda_h": 60.0 * len(regs) / t_fin,
            f"{estacion}_Wq": float(esp.mean()) if regs else 0.0,
            f"{estacion}_Wq_p90": _p90(esp) if regs else 0.0,
            f"{estacion}_Ws": float(srv.mean()) if regs else 0.0,
            f"{estacion}_bloqueo": float(blq.mean()) if regs else 0.0,
            f"{estacion}_W": float((sal - arr).mean()) if regs else 0.0,
            f"{estacion}_Lq": float(esp.sum() / t_fin) if regs else 0.0,
            f"{estacion}_L": float((sal - arr).sum() / t_fin) if regs else 0.0,
            f"{estacion}_rho": float(srv.sum() / disponible) if regs else 0.0,
            f"{estacion}_ocupacion": float((sal - ini).sum() / disponible) if regs else 0.0,
            f"{estacion}_ocupacion_pico": float(ocup_rel_h[horas_abiertas].max()),
            f"{estacion}_cola_max_h": float((_solape_por_hora(arr, ini) / 60.0).max())
            if regs else 0.0,
        })
        perfiles[f"{estacion}_lq_h"] = (_solape_por_hora(arr, ini) / 60.0) if regs \
            else np.zeros(HORAS_PERFIL)
        perfiles[f"{estacion}_ocup_h"] = ocup_rel_h

    return k, perfiles


def estaciones_cuello(k: dict, esc: P.Escenario) -> str:
    """Estación con mayor ocupación (servicio + bloqueo)."""
    return max(P.nodos(esc), key=lambda e: k.get(f"{e}_ocupacion", 0.0))
