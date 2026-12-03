"""
Modelo económico mensual de la planta.

Resultado mensual = sum_{tipo de día} días_tipo x (ingreso neto - costo variable - horas extra)
                    - remuneraciones - costos fijos - costo de las mejoras

Los ingresos salen de la simulación (vehículos efectivamente atendidos), por lo
que un escenario con más abandonos o más horas extra gana menos.
"""
from __future__ import annotations

from . import parametros as P


def dotacion(esc: P.Escenario) -> dict[str, float]:
    """Personal (jornadas completas equivalentes) por cargo.
    Cada línea usa 2 inspectores (Est. A y Est. B) + 1 inspector de relevo para colaciones."""
    return {
        "inspector": 2 * esc.lineas + 1 + (1 if esc.area_visual else 0),
        "cajero": 2,
        "administrativo": 1,
        "administrativo_refuerzo": P.JORNADA_PARCIAL_REFUERZO if esc.refuerzo_certificados else 0,
        "jefe_planta": 1,
        "guardia": 1,
    }


def _sueldo(cargo: str) -> float:
    return P.SUELDO_BRUTO["administrativo" if cargo == "administrativo_refuerzo" else cargo]


def remuneraciones_mensuales(esc: P.Escenario) -> float:
    d = dotacion(esc)
    return sum(n * _sueldo(c) for c, n in d.items()) * P.FACTOR_COSTO_EMPLEADOR


def costo_hora_extra(esc: P.Escenario) -> float:
    """Costo de 1 hora extra del personal que se queda al cierre
    (no cobran el jefe de planta ni el refuerzo part-time, que sale a las 14:00)."""
    d = dotacion(esc)
    return sum(n * _sueldo(c) * P.FACTOR_HORA_EXTRA
               for c, n in d.items() if c not in ("jefe_planta", "administrativo_refuerzo")
               ) * P.FACTOR_COSTO_EMPLEADOR


def costos_fijos_mensuales(esc: P.Escenario) -> dict[str, float]:
    inversion = P.INVERSION_INICIAL_UF * P.VALOR_UF
    c = {
        "arriendo": P.ARRIENDO_MENSUAL,
        "capital_planta": P.cuota_anual(inversion, P.TASA_CAPITAL_ANUAL,
                                        P.PLAZO_CONCESION_ANIOS) / 12,
        "opex_fijo": P.OPEX_FIJO_MENSUAL,
        "mejora_M1_reserva": P.COSTO_RESERVA_ONLINE_MENSUAL if esc.reserva_online else 0.0,
        "mejora_M2_demarcacion": P.COSTO_DEMARCACION_AREA / 12 if esc.area_visual else 0.0,
        "mejora_M3_capital_linea": 0.0,
        "mejora_M4_equipo": P.COSTO_EQUIPO_MODULO_CERT / 24 if esc.refuerzo_certificados else 0.0,
    }
    if esc.lineas > 3:
        inv = P.INVERSION_LINEA_EXTRA_UF * P.VALOR_UF * (esc.lineas - 3)
        c["mejora_M3_capital_linea"] = P.cuota_anual(
            inv, P.TASA_CAPITAL_ANUAL, P.PLAZO_LINEA_EXTRA_ANIOS) / 12
    return c


def resultado_diario(k: dict, esc: P.Escenario, factor_dia: float) -> dict[str, float]:
    """Flujo operativo de un día a partir de los KPI simulados.

    Para que la comparación entre escenarios no dependa de cuántos autos llegaron
    por azar en cada réplica, los ingresos se calculan con la DEMANDA ESPERADA del
    día y la TASA de abandono simulada (estimador de razón). Solo se pierde la
    primera revisión de quien se va: el rechazado que no alcanza a entrar vuelve
    otro día dentro de sus 15 días.
    """
    demanda = P.demanda_diaria(esc, factor_dia)
    tasa_ab = (k["abandonos_primera"] / k["llegadas_primera_libre"]
               if k.get("llegadas_primera_libre", 0) > 0 else 0.0)
    primera = demanda[P.PRIMERA] * (1 - tasa_ab) + demanda.get(P.PRIMERA_RESERVA, 0.0)
    reinsp = demanda[P.REINSP_LINEA] + demanda[P.REINSP_VISUAL]
    perdidos = demanda[P.PRIMERA] * tasa_ab

    bruto = primera * P.PRECIO_PRIMERA + reinsp * P.PRECIO_REINSP_MEDIO
    neto = bruto / (1 + P.IVA)
    variable = (primera + reinsp) * P.COSTO_VARIABLE_VEHICULO + bruto * P.COMISION_MEDIOS_PAGO
    extra = k["horas_extra"] * costo_hora_extra(esc)
    return {
        "vehiculos_atendidos": primera + reinsp,
        "primeras_perdidas": perdidos,
        "ingreso_neto": neto,
        "costo_variable": variable,
        "costo_horas_extra": extra,
        "margen_operativo": neto - variable - extra,
        "ingreso_perdido_abandono": perdidos * P.PRECIO_PRIMERA / (1 + P.IVA),
    }


def resultado_mensual(promedios_por_tipo: dict[str, dict], esc: P.Escenario,
                      crecimiento: float = 1.0) -> dict[str, float]:
    """promedios_por_tipo: {"normal": kpis_promedio, "peak": kpis_promedio}."""
    claves = ("vehiculos_atendidos", "primeras_perdidas", "ingreso_neto", "costo_variable",
              "costo_horas_extra", "ingreso_perdido_abandono")
    r = dict.fromkeys(claves, 0.0)
    for tipo, dias in P.DIAS_POR_MES.items():
        d = resultado_diario(promedios_por_tipo[tipo], esc, P.TIPOS_DIA[tipo] * crecimiento)
        for c in claves:
            r[c] += dias * d[c]
    r["remuneraciones"] = remuneraciones_mensuales(esc)
    fijos = costos_fijos_mensuales(esc)
    r.update(fijos)
    r["costos_fijos_total"] = sum(fijos.values())
    r["utilidad_operacional"] = (r["ingreso_neto"] - r["costo_variable"] - r["costo_horas_extra"]
                                 - r["remuneraciones"] - r["costos_fijos_total"])
    r["margen_pct"] = r["utilidad_operacional"] / r["ingreso_neto"] if r["ingreso_neto"] else 0.0
    r["dotacion_total"] = sum(dotacion(esc).values())
    return r
