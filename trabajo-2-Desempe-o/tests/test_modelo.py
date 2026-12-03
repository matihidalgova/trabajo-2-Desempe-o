"""
Pruebas del modelo. Se pueden correr de dos formas:

    python -m pytest -q            (si tienen pytest)
    python tests/test_modelo.py    (sin pytest)
"""
from __future__ import annotations

import math
import sys
from collections import namedtuple
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from prt_sim import economia  # noqa: E402
from prt_sim import parametros as P  # noqa: E402
from prt_sim.analitico import erlang_c  # noqa: E402
from prt_sim.metricas import resumir_dia  # noqa: E402

Registro = namedtuple("Registro", ["id_number", "customer_class", "node", "arrival_date",
                                   "waiting_time", "service_start_date", "service_time",
                                   "service_end_date", "time_blocked", "exit_date",
                                   "record_type"])


# ---------------------------------------------------------------- parámetros
def test_lognormal_reproduce_media_y_cv():
    for media, cv in [(6.5, 0.3), (2.2, 0.4)]:
        mu, s = P.lognormal_mu_sigma(media, cv)
        assert math.isclose(math.exp(mu + s ** 2 / 2), media, rel_tol=1e-12)
        assert math.isclose(math.sqrt(math.exp(s ** 2) - 1), cv, rel_tol=1e-12)


def test_tasas_integran_la_demanda_diaria():
    tasas = P.tasas_por_minuto(165.0, P.PERFIL_HORARIO)
    assert math.isclose(sum(t * P.DURACION_BLOQUE for t in tasas), 165.0)


def test_demanda_conserva_volumen_con_reserva():
    sin = P.demanda_diaria(P.ESCENARIOS["base"], 1.0)
    con = P.demanda_diaria(P.ESCENARIOS["m1"], 1.0)
    assert math.isclose(sum(sin.values()), sum(con.values()))
    assert P.PRIMERA_RESERVA in con and P.PRIMERA_RESERVA not in sin


def test_probabilidad_abandono_monotona_y_acotada():
    valores = [P.probabilidad_abandono(n) for n in range(0, 40)]
    assert all(0 <= v <= 1 for v in valores)
    assert all(b >= a for a, b in zip(valores, valores[1:]))
    assert P.probabilidad_abandono(P.UMBRAL_TOLERANCIA) == 0
    assert P.probabilidad_abandono(P.CAPACIDAD_PATIO) == 1


def test_minutos_servidor_con_colacion():
    # 2 cajas de 0 a 300, 1 de 300 a 360, 2 de 360 a 540
    esperado = 2 * 300 + 1 * 60 + 2 * 180
    assert P.minutos_servidor(P.BASE, P.ADMISION, 0, 540) == esperado


def test_rutas():
    m2 = P.ESCENARIOS["m2"]
    assert P.ruta(m2, P.REINSP_VISUAL) == [P.ADMISION, P.AREA_VISUAL, P.CERTIFICADOS]
    assert P.ruta(P.BASE, P.REINSP_VISUAL)[1] == P.ESTACION_A


# ---------------------------------------------------------------- fórmulas
def test_erlang_c_mm1_coincide_con_formula_simple():
    lam, mu = 0.5, 1.0
    r = erlang_c(lam, mu, 1)
    rho = lam / mu
    assert math.isclose(r["Lq"], rho ** 2 / (1 - rho))
    assert math.isclose(r["W"], 1 / (mu - lam))


# ---------------------------------------------------------------- métricas
def test_metricas_con_un_dia_artificial():
    """Dos vehículos con tiempos conocidos -> W, Wq y Little exactos."""
    regs = []
    for vid, t0 in ((1, 0.0), (2, 1.0)):
        t = t0
        for nodo, espera, servicio in ((1, 0.0, 2.0), (2, 1.0, 5.0), (3, 0.0, 4.0), (4, 0.5, 2.0)):
            inicio = t + espera
            fin = inicio + servicio
            regs.append(Registro(vid, P.PRIMERA, nodo, t, espera, inicio, servicio, fin, 0.0,
                                 fin, "service"))
            t = fin
    k, perfiles = resumir_dia(regs, P.BASE)
    assert k["atendidos"] == 2 and k["abandonos"] == 0
    assert math.isclose(k["W"], 14.5)
    assert math.isclose(k["Wq"], 1.5)
    assert math.isclose(k["L"], 2 * 14.5 / P.CIERRE_INGRESO)   # ley de Little en la ventana
    assert len(perfiles["llegadas_h"]) == 12


def test_economia_mas_abandono_menos_ingreso():
    base = {"abandonos_primera": 0, "llegadas_primera_libre": 165, "horas_extra": 0.0}
    malo = {"abandonos_primera": 33, "llegadas_primera_libre": 165, "horas_extra": 0.0}
    a = economia.resultado_diario(base, P.BASE, 1.0)
    b = economia.resultado_diario(malo, P.BASE, 1.0)
    assert b["ingreso_neto"] < a["ingreso_neto"]
    assert math.isclose(b["primeras_perdidas"], 33.0)


# ---------------------------------------------------------------- CIW
def test_ciw_todos_los_escenarios_simulan_un_dia():
    from prt_sim.modelo_ciw import simular_dia
    for clave, esc in P.ESCENARIOS.items():
        regs = simular_dia(esc, P.FACTOR_DIA_PEAK, semilla=1)
        k, _ = resumir_dia(regs, esc)
        assert k["atendidos"] > 100, clave
        assert k["en_proceso_al_final"] == 0, clave       # la planta se vacía
        assert k["Wq"] >= 0 and k["W"] > k["Wq"], clave
        if esc.area_visual:
            assert k[f"{P.AREA_VISUAL}_n"] > 0, clave


def test_ciw_misma_semilla_mismo_resultado():
    from prt_sim.modelo_ciw import simular_dia
    a, _ = resumir_dia(simular_dia(P.BASE, 1.0, 5), P.BASE)
    b, _ = resumir_dia(simular_dia(P.BASE, 1.0, 5), P.BASE)
    assert a["W"] == b["W"] and a["atendidos"] == b["atendidos"]


def test_ciw_estacion_b_sin_cola():
    from prt_sim.modelo_ciw import simular_dia
    k, _ = resumir_dia(simular_dia(P.BASE, P.FACTOR_DIA_PEAK, 3), P.BASE)
    assert k[f"{P.ESTACION_B}_Wq"] < 1e-9         # el foso no tiene cola...
    assert k[f"{P.ESTACION_A}_bloqueo"] > 0        # ...así que bloquea a la Est. A


def test_ciw_mm3_coincide_con_erlang_c():
    from prt_sim.validacion import validar_mm3
    v = validar_mm3(horizonte=20_000.0, calentamiento=2_000.0, replicas=5)
    wq = v[v.indicador == "Wq"].iloc[0]
    assert abs(wq.error_pct) < 15, v
    rho = v[v.indicador == "rho"].iloc[0]
    assert abs(rho.error_pct) < 3, v


if __name__ == "__main__":
    pruebas = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    fallas = 0
    for nombre, f in pruebas:
        try:
            f()
            print(f"OK    {nombre}")
        except Exception as e:  # noqa: BLE001
            fallas += 1
            print(f"FALLA {nombre}: {e!r}")
    print(f"\n{len(pruebas) - fallas}/{len(pruebas)} pruebas OK")
    sys.exit(1 if fallas else 0)
