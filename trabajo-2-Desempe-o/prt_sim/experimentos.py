"""
Diseño experimental: réplicas, comparación de escenarios, pruebas de carga y
sensibilidad. Cada réplica es un día hábil independiente.

Se usan números aleatorios comunes: la réplica r de todos los escenarios usa la
misma semilla, de modo que las diferencias entre escenarios se deben a las
decisiones y no al azar.
"""
from __future__ import annotations

import math
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from . import economia
from . import parametros as P
from .metricas import HORAS_PERFIL, resumir_dia

SEMILLA_BASE = 2026
_OFFSET_TIPO = {"normal": 0, "peak": 100_000}

# cuantiles t de Student (0.975) para intervalos de confianza del 95 %
_T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365,
         8: 2.306, 9: 2.262, 10: 2.228, 15: 2.131, 20: 2.086, 25: 2.060,
         30: 2.042, 40: 2.021, 60: 2.000, 120: 1.980}


def t975(gl: int) -> float:
    if gl <= 0:
        return float("nan")
    claves = sorted(_T975)
    for c in claves:
        if gl <= c:
            return _T975[c]
    return 1.960


def _tarea(args):
    simular, esc, factor, semilla, meta = args
    registros = simular(esc, factor, semilla)
    k, perfiles = resumir_dia(registros, esc)
    return meta, k, perfiles


def correr(simular, tareas: list, workers: int = 1, etiqueta: str = "") -> list:
    t0 = time.time()
    resultados = None
    if workers > 1:
        try:
            with ProcessPoolExecutor(max_workers=workers) as ex:
                resultados = list(ex.map(_tarea, tareas, chunksize=4))
        except Exception as e:  # p. ej. entornos donde no se puede usar multiprocessing
            print(f"  (no se pudo paralelizar: {e!r}; se sigue en un solo proceso)", flush=True)
            resultados = None
    if resultados is None:
        resultados = []
        for i, t in enumerate(tareas, 1):
            resultados.append(_tarea(t))
            if i % 25 == 0 or i == len(tareas):
                print(f"  {etiqueta}: {i}/{len(tareas)} días simulados", flush=True)
    print(f"  {etiqueta}: listo en {time.time() - t0:.1f} s", flush=True)
    return resultados


def _a_tablas(resultados) -> tuple[pd.DataFrame, pd.DataFrame]:
    filas, perf = [], []
    for meta, k, perfiles in resultados:
        filas.append({**meta, **k})
        for var, valores in perfiles.items():
            for h, v in enumerate(valores):
                perf.append({**meta, "hora": P.HORA_APERTURA_RELOJ + h, "variable": var,
                             "valor": float(v)})
    return pd.DataFrame(filas), pd.DataFrame(perf)


def comparar_escenarios(simular, claves, n_rep: int, workers: int = 1):
    tareas = []
    for clave in claves:
        esc = P.ESCENARIOS[clave]
        for tipo, factor in P.TIPOS_DIA.items():
            for r in range(n_rep):
                semilla = SEMILLA_BASE + _OFFSET_TIPO[tipo] + r
                meta = {"escenario": clave, "nombre": esc.nombre, "tipo_dia": tipo,
                        "factor": factor, "replica": r}
                tareas.append((simular, esc, factor, semilla, meta))
    return _a_tablas(correr(simular, tareas, workers, "escenarios"))


def prueba_carga(simular, claves, factores, n_rep: int, workers: int = 1):
    tareas = []
    for clave in claves:
        esc = P.ESCENARIOS[clave]
        for f in factores:
            for r in range(n_rep):
                semilla = SEMILLA_BASE + 200_000 + r
                demanda = sum(P.demanda_diaria(esc, f).values())
                meta = {"escenario": clave, "nombre": esc.nombre, "factor": f,
                        "demanda_dia": demanda, "replica": r}
                tareas.append((simular, esc, f, semilla, meta))
    dias, _ = _a_tablas(correr(simular, tareas, workers, "pruebas de carga"))
    return dias


def sensibilidad(simular, claves, factores_tiempo, n_rep: int, workers: int = 1):
    tareas = []
    for clave in claves:
        for ft in factores_tiempo:
            esc = P.ESCENARIOS[clave].con(factor_tiempo_linea=ft)
            for tipo, factor in P.TIPOS_DIA.items():
                for r in range(n_rep):
                    semilla = SEMILLA_BASE + 300_000 + _OFFSET_TIPO[tipo] + r
                    meta = {"escenario": clave, "nombre": esc.nombre, "factor_tiempo": ft,
                            "tipo_dia": tipo, "replica": r}
                    tareas.append((simular, esc, factor, semilla, meta))
    dias, _ = _a_tablas(correr(simular, tareas, workers, "sensibilidad"))
    return dias


def crecimiento(simular, claves, factores, n_rep: int, workers: int = 1):
    """Todo el mes con la demanda multiplicada por g (días normales y peak)."""
    tareas = []
    for clave in claves:
        esc = P.ESCENARIOS[clave]
        for g in factores:
            for tipo, factor in P.TIPOS_DIA.items():
                for r in range(n_rep):
                    semilla = SEMILLA_BASE + 400_000 + _OFFSET_TIPO[tipo] + r
                    meta = {"escenario": clave, "nombre": esc.nombre, "crecimiento": g,
                            "tipo_dia": tipo, "factor": factor * g, "replica": r}
                    tareas.append((simular, esc, factor * g, semilla, meta))
    dias, _ = _a_tablas(correr(simular, tareas, workers, "crecimiento de demanda"))
    filas = []
    for g, sub in dias.groupby("crecimiento"):
        eco = economia_por_escenario(sub, g)
        eco.insert(1, "crecimiento", g)
        filas.append(eco)
    return dias, pd.concat(filas, ignore_index=True)


def elegir_recomendado(resumen: pd.DataFrame, eco: pd.DataFrame) -> str:
    """Escenario de mayor utilidad que cumple el nivel de servicio en días peak.
    Si ninguno lo cumple, el de menor abandono en días peak."""
    peak = resumen[resumen.tipo_dia == "peak"].set_index("escenario")
    cumple = peak[(peak.W <= P.SLA_TIEMPO_EN_PLANTA) & (peak.pct_abandono <= P.SLA_ABANDONO)]
    if len(cumple):
        candidatos = eco[eco.escenario.isin(cumple.index)]
        return str(candidatos.sort_values("utilidad_operacional", ascending=False).iloc[0].escenario)
    return str(peak.pct_abandono.idxmin())


def resumen_estadistico(df: pd.DataFrame, por: list, columnas: list) -> pd.DataFrame:
    """Media e intervalo de confianza 95 % (semiancho) de cada columna."""
    filas = []
    for clave, g in df.groupby(por, sort=False):
        clave = clave if isinstance(clave, tuple) else (clave,)
        fila = dict(zip(por, clave))
        n = len(g)
        fila["n_replicas"] = n
        for c in columnas:
            x = g[c].astype(float)
            fila[c] = x.mean()
            fila[f"{c}_ic95"] = t975(n - 1) * x.std(ddof=1) / math.sqrt(n) if n > 1 else float("nan")
        filas.append(fila)
    return pd.DataFrame(filas)


def economia_por_escenario(df_dias: pd.DataFrame, crecimiento: float = 1.0) -> pd.DataFrame:
    filas = []
    numericas = df_dias.select_dtypes(include=[np.number]).columns
    for clave in df_dias["escenario"].unique():
        esc = P.ESCENARIOS[clave]
        promedios = {
            tipo: df_dias[(df_dias.escenario == clave) & (df_dias.tipo_dia == tipo)][numericas]
            .mean().to_dict()
            for tipo in P.DIAS_POR_MES
        }
        r = economia.resultado_mensual(promedios, esc, crecimiento)
        filas.append({"escenario": clave, "nombre": esc.nombre, **r})
    out = pd.DataFrame(filas)
    base = out.loc[out.escenario == "base", "utilidad_operacional"]
    if len(base):
        out["delta_utilidad_vs_base"] = out["utilidad_operacional"] - float(base.iloc[0])
    return out


def capacidad_sostenible(df_carga: pd.DataFrame) -> pd.DataFrame:
    """Mayor demanda que cumple el SLA (W <= 60 min y abandono <= 5 %) por escenario."""
    filas = []
    resumen = df_carga.groupby(["escenario", "factor"], as_index=False).mean(numeric_only=True)
    for clave, g in resumen.groupby("escenario", sort=False):
        g = g.sort_values("factor")
        ok = g[(g.W <= P.SLA_TIEMPO_EN_PLANTA) & (g.pct_abandono <= P.SLA_ABANDONO)]
        # la capacidad sostenible es el último factor antes del primer incumplimiento
        incumple = g[~g.index.isin(ok.index)]
        limite = ok[ok.factor < incumple.factor.min()] if len(incumple) else ok
        fila = {"escenario": clave, "nombre": P.ESCENARIOS[clave].nombre}
        if len(limite):
            u = limite.iloc[-1]
            fila.update({"factor_max_sla": u.factor, "demanda_max_sla": u.demanda_dia,
                         "W_en_limite": u.W, "abandono_en_limite": u.pct_abandono})
        else:
            fila.update({"factor_max_sla": float("nan"), "demanda_max_sla": float("nan"),
                         "W_en_limite": float("nan"), "abandono_en_limite": float("nan")})
        fila["atendidos_max_dia"] = g.atendidos.max()
        filas.append(fila)
    return pd.DataFrame(filas)


def perfiles_promedio(df_perf: pd.DataFrame) -> pd.DataFrame:
    return (df_perf.groupby(["escenario", "tipo_dia", "variable", "hora"], as_index=False)
            ["valor"].mean())


__all__ = ["comparar_escenarios", "prueba_carga", "sensibilidad", "crecimiento",
           "resumen_estadistico", "economia_por_escenario", "capacidad_sostenible",
           "elegir_recomendado", "perfiles_promedio", "HORAS_PERFIL"]
