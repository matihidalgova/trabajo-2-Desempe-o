"""
Parámetros del modelo de colas de la Planta de Revisión Técnica (PRT) Clase B.

Todo lo que se puede discutir o defender en la presentación está en este archivo:
tiempos, demanda, dotación, precios y costos. Los demás módulos solo los leen.

Convenciones
------------
* Unidad de tiempo: MINUTOS.  t = 0 corresponde a las 08:00.
* Unidad monetaria: pesos chilenos (CLP) de diciembre de 2026.
* Las fuentes y el razonamiento de cada número están en docs/modelo_y_parametros.md.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

# ---------------------------------------------------------------------------
# 1. Horario de operación
# ---------------------------------------------------------------------------
HORA_APERTURA_RELOJ = 8          # la planta abre a las 08:00
CIERRE_INGRESO = 540.0           # 17:00 -> se cierra el portón (no entran más vehículos)
FIN_JORNADA = 540.0              # 17:00 -> fin de la jornada ordinaria (08:00-17:00 con 45 min
                                 #          de colación = 41,25 h/semana <= 42 h de la Ley 21.561)
HORIZONTE = 1440.0               # se simula el día completo para vaciar la planta
DURACION_BLOQUE = 60.0           # la tasa de llegada cambia cada hora

# Admisión: los dos cajeros almuerzan por turnos entre 13:00 y 14:00 (1 caja abierta)
INICIO_COLACION_CAJA = 300.0     # 13:00
FIN_COLACION_CAJA = 360.0        # 14:00
# Mejora M4: refuerzo part-time en certificados durante la punta (09:00 a 14:00)
INICIO_REFUERZO_CERT = 60.0      # 09:00
FIN_REFUERZO_CERT = 360.0        # 14:00

# ---------------------------------------------------------------------------
# 2. Demanda
# ---------------------------------------------------------------------------
# Perfil horario de llegadas (08-09, 09-10, ..., 16-17). Promedio = 1.
# Punta de media mañana, valle a la hora de almuerzo y repunte a la salida de oficinas.
PERFIL_HORARIO = (0.75, 1.30, 1.45, 1.35, 1.05, 0.70, 0.85, 0.95, 0.60)
# Con reserva online las horas se ofrecen en bloques parejos durante el día.
PERFIL_PLANO = (1.0,) * 9

DEMANDA_PRIMERA_NORMAL = 165.0   # primeras revisiones por día hábil "normal"
TASA_RECHAZO = 0.25              # ~25 % de rechazo en primera revisión (nivel nacional)
TASA_RETORNO = 0.85              # rechazados que vuelven a ESTA planta dentro de 15 días
PROP_RECHAZO_VISUAL = 0.60       # 60 % de los rechazos son por aspectos visuales (MTT)
PROP_RESERVA_ONLINE = 0.40       # mejora M1: 40 % de las primeras revisiones con hora
FACTOR_DIA_PEAK = 1.30           # última semana del mes / post feriado

TIPOS_DIA = {"normal": 1.0, "peak": FACTOR_DIA_PEAK}
DIAS_POR_MES = {"normal": 16, "peak": 6}   # 22 días hábiles (lunes a viernes)

# Clases de vehículo (nombres usados por CIW)
PRIMERA = "Primera"                 # primera revisión, llega sin hora
PRIMERA_RESERVA = "PrimeraReserva"  # primera revisión con hora reservada y prepagada
REINSP_LINEA = "ReinspLinea"        # reinspección que requiere pasar por la línea
REINSP_VISUAL = "ReinspVisual"      # reinspección de defectos solo visuales

CLASES_PRIMERA = (PRIMERA, PRIMERA_RESERVA)
CLASES_REINSP = (REINSP_LINEA, REINSP_VISUAL)

# ---------------------------------------------------------------------------
# 3. Estaciones (nodos de la red)
# ---------------------------------------------------------------------------
ADMISION = "Admision"            # recepción de documentos y pago
ESTACION_A = "EstacionA"         # línea - módulo instrumental (gases, luces, frenos, suspensión, alineación)
ESTACION_B = "EstacionB"         # línea - foso: inspección inferior y cierre del informe
CERTIFICADOS = "Certificados"    # impresión y entrega de certificado / informe de rechazo
AREA_VISUAL = "AreaVisual"       # mejora M2: área demarcada para reinspección visual

NOMBRE_LARGO = {
    ADMISION: "Admisión y caja",
    ESTACION_A: "Línea - Est. A (instrumental)",
    ESTACION_B: "Línea - Est. B (foso)",
    CERTIFICADOS: "Emisión de certificados",
    AREA_VISUAL: "Área de reinspección visual",
}

# Tiempos de servicio: (media en minutos, coeficiente de variación) -> Lognormal
TIEMPOS_SERVICIO = {
    ADMISION: {
        PRIMERA: (3.0, 0.40),
        PRIMERA_RESERVA: (1.5, 0.40),   # ya pagó online: solo valida documentos
        REINSP_LINEA: (2.0, 0.40),
        REINSP_VISUAL: (2.0, 0.40),
    },
    ESTACION_A: {
        PRIMERA: (6.5, 0.30),
        PRIMERA_RESERVA: (6.5, 0.30),
        REINSP_LINEA: (3.5, 0.40),      # solo se repiten las pruebas rechazadas
        REINSP_VISUAL: (1.5, 0.40),     # en la situación actual igual entra a la línea
    },
    ESTACION_B: {
        PRIMERA: (6.0, 0.35),
        PRIMERA_RESERVA: (6.0, 0.35),
        REINSP_LINEA: (3.0, 0.40),
        REINSP_VISUAL: (3.5, 0.40),
    },
    CERTIFICADOS: {
        PRIMERA: (2.2, 0.40),
        PRIMERA_RESERVA: (2.2, 0.40),
        REINSP_LINEA: (2.0, 0.40),
        REINSP_VISUAL: (2.0, 0.40),
    },
    AREA_VISUAL: {
        REINSP_VISUAL: (4.0, 0.35),
    },
}

# ---------------------------------------------------------------------------
# 4. Abandono (baulking) por patio lleno
# ---------------------------------------------------------------------------
# El conductor que llega ve los autos esperando en el patio (los que están en
# admisión + los que esperan línea). Hasta UMBRAL_TOLERANCIA autos (~30 min de
# espera) nadie se va; luego la probabilidad de irse a otra planta crece
# linealmente; con el patio lleno el guardia cierra el acceso.
UMBRAL_TOLERANCIA = 12
CAPACIDAD_PATIO = 30
PROB_ABANDONO_MAX = 0.75


def probabilidad_abandono(autos_visibles: float) -> float:
    """Probabilidad de que un vehículo que llega se vaya sin entrar."""
    if autos_visibles >= CAPACIDAD_PATIO:
        return 1.0
    if autos_visibles <= UMBRAL_TOLERANCIA:
        return 0.0
    return PROB_ABANDONO_MAX * (autos_visibles - UMBRAL_TOLERANCIA) / (
        CAPACIDAD_PATIO - UMBRAL_TOLERANCIA
    )


# ---------------------------------------------------------------------------
# 5. Economía (CLP, diciembre 2026)
# ---------------------------------------------------------------------------
VALOR_UF = 41_475.0              # promedio UF diciembre 2026
IVA = 0.19                       # supuesto conservador: el precio incluye IVA
PRECIO_PRIMERA = 17_500.0        # precio TB1 (auto particular), promedio Santiago 2026
PROP_REINSP_GRATIS = 0.40        # art. 10 DTO 156: gratuita en ciertos casos (<= 15 días)
DESCUENTO_REINSP = 0.50          # el resto paga tarifa rebajada (50 %)
PRECIO_REINSP_MEDIO = PRECIO_PRIMERA * (1 - PROP_REINSP_GRATIS) * DESCUENTO_REINSP

COMISION_MEDIOS_PAGO = 0.015     # sobre el monto cobrado
COSTO_VARIABLE_VEHICULO = 350.0  # formularios, certificado, adhesivo, insumos

SUELDO_BRUTO = {
    "inspector": 950_000.0,
    "cajero": 650_000.0,
    "administrativo": 700_000.0,
    "jefe_planta": 2_000_000.0,
    "guardia": 600_000.0,
}
FACTOR_COSTO_EMPLEADOR = 1.07    # cotizaciones de cargo del empleador (aprox.)
FACTOR_HORA_EXTRA = 0.0083333 * 1.5   # sueldo x 0,0083333 (42 h) x recargo 50 %

ARRIENDO_MENSUAL = 150 * VALOR_UF           # terreno + galpón
INVERSION_INICIAL_UF = 40_000.0             # obras y 3 líneas equipadas
TASA_CAPITAL_ANUAL = 0.08
PLAZO_CONCESION_ANIOS = 10
OPEX_FIJO_MENSUAL = 5_500_000.0             # energía, calibración, software MTT, seguros, aseo

# Costos de las mejoras
INVERSION_LINEA_EXTRA_UF = 6_000.0          # equipamiento + obras de una línea adicional
PLAZO_LINEA_EXTRA_ANIOS = 8                 # años que restan de concesión
COSTO_RESERVA_ONLINE_MENSUAL = 400_000.0    # plataforma de agenda y pago (SaaS)
COSTO_DEMARCACION_AREA = 1_200_000.0        # pintura, herramientas, señalética (12 meses)
COSTO_EQUIPO_MODULO_CERT = 1_000_000.0      # PC + impresora (24 meses)
JORNADA_PARCIAL_REFUERZO = 0.5              # el refuerzo trabaja media jornada


def cuota_anual(monto: float, tasa: float, anios: int) -> float:
    """Cuota de un crédito francés (anualidad)."""
    return monto * tasa / (1 - (1 + tasa) ** (-anios))


# ---------------------------------------------------------------------------
# 6. Escenarios
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Escenario:
    clave: str
    nombre: str
    descripcion: str
    lineas: int = 3
    refuerzo_certificados: bool = False
    reserva_online: bool = False
    area_visual: bool = False
    factor_tiempo_linea: float = 1.0   # para el análisis de sensibilidad
    mejoras: tuple = field(default_factory=tuple)

    def con(self, **cambios) -> "Escenario":
        return replace(self, **cambios)


BASE = Escenario(
    clave="base",
    nombre="Situación actual",
    descripcion="3 líneas, 2 cajas (1 en colación 13-14 h), 1 puesto de certificados, sin reservas.",
)

ESCENARIOS = {
    "base": BASE,
    "m1": BASE.con(
        clave="m1", nombre="M1 Reserva online",
        descripcion="40 % de las primeras revisiones con hora reservada y prepagada.",
        reserva_online=True, mejoras=("M1",),
    ),
    "m2": BASE.con(
        clave="m2", nombre="M2 Área visual",
        descripcion="Reinspecciones de defectos visuales fuera de la línea (art. 10 DTO 156).",
        area_visual=True, mejoras=("M2",),
    ),
    "m4": BASE.con(
        clave="m4", nombre="M4 Refuerzo certificados",
        descripcion="Segundo puesto de certificados part-time de 09:00 a 14:00.",
        refuerzo_certificados=True, mejoras=("M4",),
    ),
    "m1m4": BASE.con(
        clave="m1m4", nombre="M1+M4",
        descripcion="Reserva online + refuerzo de certificados en la punta.",
        reserva_online=True, refuerzo_certificados=True, mejoras=("M1", "M4"),
    ),
    "m1m2m4": BASE.con(
        clave="m1m2m4", nombre="M1+M2+M4",
        descripcion="Reserva online + área visual + refuerzo de certificados.",
        reserva_online=True, area_visual=True, refuerzo_certificados=True,
        mejoras=("M1", "M2", "M4"),
    ),
    "m3m4": BASE.con(
        clave="m3m4", nombre="M3+M4 4ª línea",
        descripcion="Cuarta línea de inspección + refuerzo de certificados.",
        lineas=4, refuerzo_certificados=True, mejoras=("M3", "M4"),
    ),
    "total": BASE.con(
        clave="total", nombre="Todas (M1+M2+M3+M4)",
        descripcion="Todas las mejoras simultáneamente.",
        lineas=4, refuerzo_certificados=True, reserva_online=True, area_visual=True,
        mejoras=("M1", "M2", "M3", "M4"),
    ),
}

FACTORES_CARGA = (0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 2.0, 2.2)  # x día normal
FACTORES_SENSIBILIDAD = (0.85, 1.0, 1.15)                  # x tiempos de la línea
FACTORES_CRECIMIENTO = (1.0, 1.15, 1.30)                   # x demanda de todo el mes

# Nivel de servicio exigido (se evalúa en los días peak, que son los críticos):
# se recomienda el escenario de MAYOR utilidad que lo cumple.
SLA_TIEMPO_EN_PLANTA = 60.0      # minutos promedio en la planta
SLA_ABANDONO = 0.05              # máximo 5 % de vehículos que se van


# ---------------------------------------------------------------------------
# 7. Funciones auxiliares (sin dependencia de CIW)
# ---------------------------------------------------------------------------
def lognormal_mu_sigma(media: float, cv: float) -> tuple[float, float]:
    """Parámetros (mu, sigma) de la normal subyacente para una lognormal con esa media y CV."""
    sigma2 = math.log(1.0 + cv ** 2)
    return math.log(media) - sigma2 / 2.0, math.sqrt(sigma2)


def nodos(esc: Escenario) -> list[str]:
    """Estaciones de la red, en el orden de los nodos de CIW (nodo 1 = Admisión)."""
    lista = [ADMISION, ESTACION_A, ESTACION_B, CERTIFICADOS]
    if esc.area_visual:
        lista.append(AREA_VISUAL)
    return lista


def ruta(esc: Escenario, clase: str) -> list[str]:
    """Secuencia de estaciones que recorre cada clase."""
    if clase == REINSP_VISUAL and esc.area_visual:
        return [ADMISION, AREA_VISUAL, CERTIFICADOS]
    return [ADMISION, ESTACION_A, ESTACION_B, CERTIFICADOS]


def demanda_diaria(esc: Escenario, factor: float) -> dict[str, float]:
    """Vehículos esperados por día y clase, para un factor de carga dado."""
    primera = DEMANDA_PRIMERA_NORMAL * factor
    reinsp = primera * TASA_RECHAZO * TASA_RETORNO
    d = {}
    if esc.reserva_online:
        d[PRIMERA] = primera * (1 - PROP_RESERVA_ONLINE)
        d[PRIMERA_RESERVA] = primera * PROP_RESERVA_ONLINE
    else:
        d[PRIMERA] = primera
    d[REINSP_LINEA] = reinsp * (1 - PROP_RECHAZO_VISUAL)
    d[REINSP_VISUAL] = reinsp * PROP_RECHAZO_VISUAL
    return d


def perfil(clase: str) -> tuple:
    return PERFIL_PLANO if clase == PRIMERA_RESERVA else PERFIL_HORARIO


def tasas_por_minuto(demanda_dia: float, perfil_horario: tuple) -> list[float]:
    """Tasa de llegada (veh/min) de cada bloque horario; integra a demanda_dia en 540 min."""
    n = len(perfil_horario)
    suma = sum(perfil_horario)
    return [demanda_dia * (m / suma) / DURACION_BLOQUE for m in perfil_horario][:n]


def tiempo_servicio(esc: Escenario, estacion: str, clase: str) -> tuple[float, float]:
    media, cv = TIEMPOS_SERVICIO[estacion][clase]
    if estacion in (ESTACION_A, ESTACION_B, AREA_VISUAL):
        media *= esc.factor_tiempo_linea
    return media, cv


def turnos(esc: Escenario, estacion: str) -> list[tuple[int, float]]:
    """Dotación por estación como lista de (servidores, hora_fin_del_turno)."""
    if estacion == ADMISION:
        return [(2, INICIO_COLACION_CAJA), (1, FIN_COLACION_CAJA), (2, HORIZONTE)]
    if estacion in (ESTACION_A, ESTACION_B):
        return [(esc.lineas, HORIZONTE)]
    if estacion == CERTIFICADOS:
        if esc.refuerzo_certificados:
            return [(1, INICIO_REFUERZO_CERT), (2, FIN_REFUERZO_CERT), (1, HORIZONTE)]
        return [(1, HORIZONTE)]
    if estacion == AREA_VISUAL:
        return [(1, HORIZONTE)]
    raise KeyError(estacion)


def servidores_en(esc: Escenario, estacion: str, t: float) -> int:
    for c, fin in turnos(esc, estacion):
        if t < fin:
            return c
    return turnos(esc, estacion)[-1][0]


def minutos_servidor(esc: Escenario, estacion: str, desde: float, hasta: float) -> float:
    """Integral del número de servidores entre `desde` y `hasta` (minutos-servidor disponibles)."""
    total, inicio = 0.0, 0.0
    for c, fin in turnos(esc, estacion):
        a, b = max(inicio, desde), min(fin, hasta)
        if b > a:
            total += c * (b - a)
        inicio = fin
    return total


# Capacidad de cola: la Estación B (foso) no tiene espacio de espera; si está
# ocupada, el vehículo se queda bloqueando la Estación A de su línea.
CAPACIDAD_COLA = {
    ADMISION: math.inf,
    ESTACION_A: math.inf,
    ESTACION_B: 0,
    CERTIFICADOS: math.inf,
    AREA_VISUAL: math.inf,
}
