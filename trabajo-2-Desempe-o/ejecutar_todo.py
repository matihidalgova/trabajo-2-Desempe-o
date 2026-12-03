"""
Ejecuta TODO el trabajo y deja los resultados en ./resultados

    python ejecutar_todo.py              # corrida completa (~10 min con 1 núcleo)
    python ejecutar_todo.py --rapido     # prueba de humo (~1 min)
    python ejecutar_todo.py --workers 4  # usa 4 procesos

Pasos:
  0. Verificación: M/M/3 en CIW vs fórmulas de Erlang C.
  1. Comparación de escenarios (situación actual y mejoras) en días normales y peak.
  2. Elección del escenario recomendado (mayor utilidad que cumple el nivel de servicio).
  3. Pruebas de carga para encontrar la demanda máxima que soporta cada configuración.
  4. Sensibilidad a los tiempos de inspección.
  5. Crecimiento de la demanda: ¿cuándo conviene la 4ª línea?
  6. Tablas, gráficos, RESULTADOS.md y resumen.json.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import time
from datetime import datetime
from pathlib import Path

import pandas as pd

from prt_sim import experimentos as X
from prt_sim import graficos as G
from prt_sim import parametros as P
from prt_sim.analitico import erlang_c

RAIZ = Path(__file__).resolve().parent

COLUMNAS_KPI = [
    "llegadas", "atendidos", "abandonos", "pct_abandono", "W", "W_p90", "Wq", "Wq_p90",
    "pct_W_hasta_60", "L", "Lq", "horas_extra", "t_fin", "lambda_h", "throughput_h",
]


def columnas_estacion(estaciones):
    sufijos = ["n", "lambda_h", "Wq", "Wq_p90", "Ws", "bloqueo", "W", "Lq", "L", "rho",
               "ocupacion", "ocupacion_pico", "cola_max_h"]
    return [f"{e}_{s}" for e in estaciones for s in sufijos]


def tabla_md(df: pd.DataFrame, decimales: int = 2) -> str:
    cab = "| " + " | ".join(str(c) for c in df.columns) + " |"
    sep = "| " + " | ".join("---" for _ in df.columns) + " |"
    filas = []
    for _, fila in df.iterrows():
        celdas = []
        for v in fila.values:
            if isinstance(v, float):
                celdas.append(f"{v:,.{decimales}f}")
            else:
                celdas.append(str(v))
        filas.append("| " + " | ".join(celdas) + " |")
    return "\n".join([cab, sep] + filas)


def tabla_estaciones(res: pd.DataFrame, clave: str, tipo: str) -> pd.DataFrame:
    fila = res[(res.escenario == clave) & (res.tipo_dia == tipo)].iloc[0]
    filas = []
    for e in P.nodos(P.ESCENARIOS[clave]):
        filas.append({
            "estacion": P.NOMBRE_LARGO[e],
            "servidores": " / ".join(str(c) for c, _ in P.turnos(P.ESCENARIOS[clave], e)),
            "lambda (veh/h)": fila[f"{e}_lambda_h"],
            "Ws (min)": fila[f"{e}_Ws"],
            "rho": fila[f"{e}_rho"],
            "ocupacion (+bloqueo)": fila[f"{e}_ocupacion"],
            "ocupacion hora pico": fila[f"{e}_ocupacion_pico"],
            "Wq (min)": fila[f"{e}_Wq"],
            "Wq p90 (min)": fila[f"{e}_Wq_p90"],
            "bloqueo (min)": fila[f"{e}_bloqueo"],
            "W (min)": fila[f"{e}_W"],
            "Lq": fila[f"{e}_Lq"],
            "L": fila[f"{e}_L"],
        })
    return pd.DataFrame(filas)


def formula_vs_simulacion(res: pd.DataFrame, tipo: str) -> pd.DataFrame:
    """Aplica M/M/s con la tasa promedio del día a cada estación con cola y compara."""
    fila = res[(res.escenario == "base") & (res.tipo_dia == tipo)].iloc[0]
    filas = []
    for e in (P.ADMISION, P.ESTACION_A, P.CERTIFICADOS):
        s = max(c for c, _ in P.turnos(P.BASE, e))
        lam = fila[f"{e}_lambda_h"] / 60.0
        mu = 1.0 / fila[f"{e}_Ws"]
        teo = erlang_c(lam, mu, s)
        filas.append({"estacion": G.ETIQUETA_ESTACION[e], "s": s, "lambda_min": lam,
                      "mu_min": mu, "rho_formula": teo["rho"], "Wq_formula": teo["Wq"],
                      "Wq_simulado": fila[f"{e}_Wq"],
                      "Wq_p90_simulado": fila[f"{e}_Wq_p90"]})
    return pd.DataFrame(filas)


def main(simular=None, replicas=40, replicas_carga=25, workers=1, validar=True,
         salida: Path = RAIZ / "resultados", motor="CIW"):
    t0 = time.time()
    salida.mkdir(parents=True, exist_ok=True)
    figuras = salida / "figuras"
    figuras.mkdir(exist_ok=True)
    if simular is None:
        import ciw
        from prt_sim.modelo_ciw import simular_dia as simular
        motor = f"CIW {ciw.__version__}"
    print(f"Motor de simulación: {motor} | réplicas {replicas} | carga {replicas_carga} "
          f"| procesos {workers}", flush=True)

    # 0. verificación
    validacion = None
    if validar:
        from prt_sim.validacion import validar_mm3
        print("0/5 Verificando CIW con un M/M/3 vs Erlang C...", flush=True)
        validacion = validar_mm3(replicas=max(3, min(10, replicas)))
        validacion.to_csv(salida / "validacion_mm3.csv", index=False)
        print(validacion.round(4).to_string(index=False), flush=True)

    # 1. escenarios
    print("1/5 Comparando escenarios...", flush=True)
    dias, perf = X.comparar_escenarios(simular, list(P.ESCENARIOS), replicas, workers)
    estaciones = list(dict.fromkeys(e for c in P.ESCENARIOS for e in P.nodos(P.ESCENARIOS[c])))
    cols = COLUMNAS_KPI + [c for c in columnas_estacion(estaciones) if c in dias.columns]
    res = X.resumen_estadistico(dias, ["escenario", "nombre", "tipo_dia"], cols)
    perf_m = X.perfiles_promedio(perf)
    eco = X.economia_por_escenario(dias)
    dias.to_csv(salida / "escenarios_dias.csv", index=False)
    res.to_csv(salida / "escenarios_resumen.csv", index=False)
    perf_m.to_csv(salida / "perfiles_horarios.csv", index=False)
    eco.to_csv(salida / "economia_mensual.csv", index=False)

    # 2. recomendado
    recomendado = X.elegir_recomendado(res, eco)
    print(f"2/5 Escenario recomendado: {recomendado} ({P.ESCENARIOS[recomendado].nombre})",
          flush=True)

    # 3. pruebas de carga
    print("3/5 Pruebas de carga...", flush=True)
    claves_carga = list(dict.fromkeys(["base", recomendado, "total"]))
    carga = X.prueba_carga(simular, claves_carga, P.FACTORES_CARGA, replicas_carga, workers)
    carga_res = X.resumen_estadistico(carga, ["escenario", "nombre", "factor", "demanda_dia"],
                                      COLUMNAS_KPI + [c for c in columnas_estacion(estaciones)
                                                      if c in carga.columns])
    cap = X.capacidad_sostenible(carga)
    carga.to_csv(salida / "pruebas_carga_dias.csv", index=False)
    carga_res.to_csv(salida / "pruebas_carga_resumen.csv", index=False)
    cap.to_csv(salida / "capacidad_sostenible.csv", index=False)

    # 4. sensibilidad
    print("4/5 Sensibilidad...", flush=True)
    claves_sens = list(dict.fromkeys(["base", recomendado]))
    sens = X.sensibilidad(simular, claves_sens, P.FACTORES_SENSIBILIDAD, replicas_carga, workers)
    sens_res = X.resumen_estadistico(sens, ["escenario", "factor_tiempo", "tipo_dia"],
                                     ["W", "Wq", "pct_abandono", "atendidos", "horas_extra",
                                      "EstacionA_ocupacion", "Certificados_ocupacion"])
    sens_res.to_csv(salida / "sensibilidad.csv", index=False)

    # 5. crecimiento
    print("5/5 Crecimiento de la demanda...", flush=True)
    claves_crec = list(dict.fromkeys(["base", recomendado, "m3m4", "total"]))
    crec_dias, crec_eco = X.crecimiento(simular, claves_crec, P.FACTORES_CRECIMIENTO,
                                        replicas_carga, workers)
    crec_res = X.resumen_estadistico(crec_dias, ["escenario", "crecimiento", "tipo_dia"],
                                     ["W", "pct_abandono", "atendidos", "horas_extra"])
    crec_eco.to_csv(salida / "crecimiento_economia.csv", index=False)
    crec_res.to_csv(salida / "crecimiento_servicio.csv", index=False)

    # 6. tablas y gráficos
    fvs_normal = formula_vs_simulacion(res, "normal")
    fvs_peak = formula_vs_simulacion(res, "peak")
    fvs = pd.concat([fvs_normal.assign(tipo_dia="normal"), fvs_peak.assign(tipo_dia="peak")])
    fvs.to_csv(salida / "formula_vs_simulacion.csv", index=False)
    tablas_est = {}
    for clave in ("base", recomendado):
        for tipo in P.TIPOS_DIA:
            t = tabla_estaciones(res, clave, tipo)
            t.to_csv(salida / f"estaciones_{clave}_{tipo}.csv", index=False)
            tablas_est[(clave, tipo)] = t

    G.demanda_vs_capacidad(perf_m, figuras)
    G.perfil_por_estacion(perf_m, "ocup_h", figuras, "02_ocupacion_por_hora_base",
                          "Situación actual: ocupación de cada estación por hora",
                          "Ocupación (servicio + bloqueo)", referencia=1.0)
    G.perfil_por_estacion(perf_m, "lq_h", figuras, "03_cola_por_hora_base",
                          "Situación actual: vehículos esperando en cada estación (promedio por hora)",
                          "Vehículos en cola (Lq)")
    G.perfil_por_estacion(perf_m, "lq_h", figuras, "03b_cola_por_hora_recomendado",
                          f"{P.ESCENARIOS[recomendado].nombre}: vehículos esperando por hora",
                          "Vehículos en cola (Lq)", escenario=recomendado)
    G.comparacion_escenarios(res, eco, recomendado, figuras)
    G.pruebas_de_carga(carga, cap, recomendado, figuras)
    G.sensibilidad(sens, recomendado, figuras)
    G.crecimiento(crec_eco, recomendado, figuras)
    G.formula_vs_simulacion(fvs_normal, figuras)

    # resumen.json (lo usa la presentación) y RESULTADOS.md
    def r(clave, tipo, col):
        return float(res[(res.escenario == clave) & (res.tipo_dia == tipo)][col].iloc[0])

    resumen = {
        "generado": datetime.now().isoformat(timespec="seconds"),
        "motor": motor, "python": platform.python_version(),
        "replicas": replicas, "replicas_carga": replicas_carga,
        "segundos": round(time.time() - t0, 1),
        "recomendado": recomendado,
        "escenarios": {
            c: {tipo: {k: r(c, tipo, k) for k in ("W", "W_ic95", "Wq", "pct_abandono",
                                                   "pct_abandono_ic95", "atendidos",
                                                   "horas_extra", "pct_W_hasta_60", "L", "Lq")}
                for tipo in P.TIPOS_DIA}
            for c in P.ESCENARIOS
        },
        "economia": eco.set_index("escenario")[["utilidad_operacional", "delta_utilidad_vs_base",
                                                "ingreso_neto", "margen_pct",
                                                "primeras_perdidas"]].to_dict("index"),
        "capacidad_sostenible": cap.set_index("escenario").to_dict("index"),
        "crecimiento": crec_eco[["escenario", "crecimiento", "utilidad_operacional",
                                 "delta_utilidad_vs_base"]].to_dict("records"),
        "validacion_mm3": None if validacion is None else validacion.to_dict("records"),
    }
    (salida / "resumen.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False,
                                                    default=float), encoding="utf-8")

    md = [f"# Resultados de la simulación ({motor})", "",
          f"Generado el {resumen['generado']} con {replicas} réplicas por escenario y tipo de día "
          f"({replicas_carga} en pruebas de carga, sensibilidad y crecimiento). "
          f"Tiempo de ejecución: {resumen['segundos']} s.", ""]
    if validacion is not None:
        md += ["## 0. Verificación: M/M/3 en CIW vs Erlang C", "",
               tabla_md(validacion, 4), ""]
    md += ["## 1. Escenarios (media de las réplicas; IC 95 % en escenarios_resumen.csv)", ""]
    vista = res[["nombre", "tipo_dia", "atendidos", "abandonos", "pct_abandono", "W", "W_p90",
                 "Wq", "pct_W_hasta_60", "L", "Lq", "horas_extra"]]
    md += [tabla_md(vista), ""]
    md += ["## 2. Economía mensual (CLP)", "",
           tabla_md(eco[["nombre", "vehiculos_atendidos", "primeras_perdidas", "ingreso_neto",
                         "remuneraciones", "costos_fijos_total", "costo_horas_extra",
                         "utilidad_operacional", "margen_pct", "delta_utilidad_vs_base"]], 0), "",
           f"**Recomendado:** `{recomendado}` — {P.ESCENARIOS[recomendado].nombre}. "
           "Regla: mayor utilidad entre los escenarios que en días peak cumplen "
           f"W ≤ {P.SLA_TIEMPO_EN_PLANTA:.0f} min y abandono ≤ {P.SLA_ABANDONO:.0%}.", ""]
    for (clave, tipo), t in tablas_est.items():
        md += [f"## 3. Indicadores por estación — {P.ESCENARIOS[clave].nombre}, día {tipo}", "",
               tabla_md(t), ""]
    md += ["## 4. Fórmula M/M/s con λ promedio vs simulación (situación actual)", "",
           tabla_md(fvs), "",
           "## 5. Pruebas de carga — capacidad sostenible", "", tabla_md(cap), "",
           "## 6. Sensibilidad a los tiempos de la línea", "",
           tabla_md(sens_res[["escenario", "factor_tiempo", "tipo_dia", "W", "pct_abandono",
                              "EstacionA_ocupacion"]]), "",
           "## 7. Crecimiento de la demanda (utilidad mensual)", "",
           tabla_md(crec_eco[["nombre", "crecimiento", "utilidad_operacional",
                              "delta_utilidad_vs_base", "primeras_perdidas"]], 0), ""]
    (salida / "RESULTADOS.md").write_text("\n".join(md), encoding="utf-8")
    print(f"Listo en {time.time() - t0:.0f} s. Resultados en {salida}", flush=True)
    return resumen


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--replicas", type=int, default=40,
                    help="días simulados por escenario y tipo de día (defecto 40)")
    ap.add_argument("--replicas-carga", type=int, default=25,
                    help="réplicas en pruebas de carga, sensibilidad y crecimiento (defecto 25)")
    ap.add_argument("--workers", type=int, default=max(1, min(8, (os.cpu_count() or 2) - 1)),
                    help="procesos en paralelo (defecto: núcleos - 1)")
    ap.add_argument("--rapido", action="store_true", help="prueba de humo con 3 réplicas")
    ap.add_argument("--sin-validacion", action="store_true", help="omite el M/M/3 de verificación")
    ap.add_argument("--salida", type=Path, default=RAIZ / "resultados")
    a = ap.parse_args()
    if a.rapido:
        a.replicas, a.replicas_carga = 3, 3
        if a.salida == RAIZ / "resultados":
            a.salida = RAIZ / "resultados_rapido"
    main(replicas=a.replicas, replicas_carga=a.replicas_carga, workers=a.workers,
         validar=not a.sin_validacion, salida=a.salida)
