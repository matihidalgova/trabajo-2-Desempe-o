"""
Verificación del simulador: un M/M/3 simulado en CIW debe coincidir con las
fórmulas de Erlang C. Si coincide, sabemos que CIW está bien usado y que las
diferencias que vemos en la planta se deben al modelo (demanda por hora,
tiempos lognormales, bloqueo, abandono) y no a errores de programación.
"""
from __future__ import annotations

import math

import ciw
import numpy as np
import pandas as pd

from .analitico import erlang_c
from .experimentos import t975


def validar_mm3(lam: float = 0.36, mu: float = 0.15, s: int = 3, horizonte: float = 30_000.0,
                calentamiento: float = 3_000.0, replicas: int = 10, semilla: int = 7) -> pd.DataFrame:
    teo = erlang_c(lam, mu, s)
    obs = {"Wq": [], "W": [], "Lq": [], "L": [], "rho": []}
    ventana = horizonte - calentamiento
    for r in range(replicas):
        ciw.seed(semilla + r)
        red = ciw.create_network(
            arrival_distributions=[ciw.dists.Exponential(rate=lam)],
            service_distributions=[ciw.dists.Exponential(rate=mu)],
            number_of_servers=[s],
        )
        Q = ciw.Simulation(red)
        Q.simulate_until_max_time(horizonte)
        regs = [x for x in Q.get_all_records()
                if x.record_type == "service" and x.arrival_date >= calentamiento]
        wq = np.array([x.waiting_time for x in regs])
        w = np.array([x.exit_date - x.arrival_date for x in regs])
        srv = np.array([x.service_time for x in regs])
        lam_obs = len(regs) / ventana
        obs["Wq"].append(wq.mean())
        obs["W"].append(w.mean())
        obs["Lq"].append(lam_obs * wq.mean())     # ley de Little
        obs["L"].append(lam_obs * w.mean())
        obs["rho"].append(srv.sum() / (s * ventana))
    filas = []
    for k, v in obs.items():
        v = np.array(v)
        ic = t975(len(v) - 1) * v.std(ddof=1) / math.sqrt(len(v))
        filas.append({
            "indicador": k, "erlang_c": teo[k], "ciw_media": v.mean(), "ciw_ic95": ic,
            "error_pct": 100 * (v.mean() - teo[k]) / teo[k],
            "formula_dentro_ic95": abs(v.mean() - teo[k]) <= ic,
        })
    return pd.DataFrame(filas)
