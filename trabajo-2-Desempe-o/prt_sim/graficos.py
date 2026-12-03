"""
Gráficos de resultados (PNG 16:9 listos para la presentación).

Paleta: azul institucional UTEM (#004EAA) como color principal y una paleta
categórica validada para daltonismo. El color sigue a la entidad: cada estación
y cada escenario tiene siempre el mismo color en todos los gráficos.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from . import parametros as P  # noqa: E402

AZUL_UTEM = "#004EAA"
TINTA = "#191919"
TINTA_2 = "#666666"
GRILLA = "#e7e7e7"
EJE = "#c2c2c2"
GRIS_BASE = "#8a8a8a"
CELESTE = "#9dc8f7"
NARANJO = "#f47230"
AQUA = "#00b894"
AMARILLO = "#f2a600"
MAGENTA = "#ee7fac"

COLOR_ESTACION = {
    P.ESTACION_A: AZUL_UTEM,
    P.ESTACION_B: NARANJO,
    P.CERTIFICADOS: AQUA,
    P.ADMISION: AMARILLO,
    P.AREA_VISUAL: MAGENTA,
}
ETIQUETA_ESTACION = {
    P.ADMISION: "Admisión",
    P.ESTACION_A: "Est. A (instrumental)",
    P.ESTACION_B: "Est. B (foso)",
    P.CERTIFICADOS: "Certificados",
    P.AREA_VISUAL: "Área visual",
}

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Aptos", "Calibri", "Carlito", "Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": 12,
    "axes.edgecolor": EJE,
    "axes.labelcolor": TINTA_2,
    "axes.titlecolor": TINTA,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.grid.axis": "y",
    "grid.color": GRILLA,
    "grid.linewidth": 0.8,
    "xtick.color": TINTA_2,
    "ytick.color": TINTA_2,
    "legend.frameon": False,
    "legend.fontsize": 11,
    "figure.dpi": 100,
    "savefig.dpi": 150,
    "savefig.bbox": "tight",
    "figure.facecolor": "white",
})


def _color_escenario(clave: str, recomendado: str) -> str:
    if clave == "base":
        return GRIS_BASE
    if clave == recomendado:
        return AZUL_UTEM
    return {"total": AQUA, "m3m4": NARANJO}.get(clave, CELESTE)


def _guardar(fig, carpeta: Path, nombre: str) -> Path:
    ruta = carpeta / f"{nombre}.png"
    fig.savefig(ruta)
    plt.close(fig)
    return ruta


def _horas(ax, desde=8, hasta=19):
    ax.set_xticks(range(desde, hasta + 1))
    ax.set_xticklabels([f"{h}:00" for h in range(desde, hasta + 1)], rotation=0, fontsize=10)
    ax.set_xlim(desde - 0.5, hasta + 0.5)


# ---------------------------------------------------------------------------
def demanda_vs_capacidad(perf: pd.DataFrame, carpeta: Path) -> Path:
    """Llegadas por hora (simuladas) vs. capacidad nominal de la línea."""
    fig, ax = plt.subplots(figsize=(12, 5.5))
    sub = perf[(perf.escenario == "base") & (perf.variable == "llegadas_h")]
    horas = np.arange(P.HORA_APERTURA_RELOJ, P.HORA_APERTURA_RELOJ + 9)
    ancho = 0.38
    for desplaz, tipo, color, nombre in ((-ancho / 2, "normal", CELESTE, "Día normal"),
                                         (ancho / 2, "peak", AZUL_UTEM, "Día peak (fin de mes)")):
        v = sub[sub.tipo_dia == tipo].set_index("hora").reindex(horas)["valor"].values
        ax.bar(horas + desplaz, v, width=ancho - 0.03, color=color, label=nombre)
    t_linea = P.TIEMPOS_SERVICIO[P.ESTACION_A][P.PRIMERA][0]
    cap = P.BASE.lineas * 60 / t_linea
    ax.axhline(cap, color=TINTA, lw=1.5, ls="--")
    ax.text(16.6, cap + 0.6, f"Capacidad nominal de la línea ≈ {cap:.0f} veh/h\n"
            f"(3 líneas × 60 / {t_linea} min)", ha="right", va="bottom", color=TINTA, fontsize=10)
    _horas(ax, 8, 16)
    ax.set_ylabel("Vehículos que llegan por hora")
    ax.set_title("La demanda supera la capacidad de la línea en la punta de la mañana")
    ax.legend(loc="upper right", bbox_to_anchor=(1, 0.88))
    return _guardar(fig, carpeta, "01_demanda_vs_capacidad")


def perfil_por_estacion(perf: pd.DataFrame, variable: str, carpeta: Path, nombre: str,
                        titulo: str, ylabel: str, escenario: str = "base",
                        referencia: float | None = None) -> Path:
    fig, ejes = plt.subplots(1, 2, figsize=(14, 5.2), sharey=True)
    esc = P.ESCENARIOS[escenario]
    for ax, tipo, sub_t in zip(ejes, ("normal", "peak"), ("Día normal", "Día peak (fin de mes)")):
        for est in P.nodos(esc):
            s = perf[(perf.escenario == escenario) & (perf.tipo_dia == tipo)
                     & (perf.variable == f"{est}_{variable}")].sort_values("hora")
            etiqueta = ETIQUETA_ESTACION[est]
            if est == P.ESTACION_B and variable == "lq_h":
                etiqueta += " – sin cola, bloquea a A"
            ax.plot(s.hora, s.valor, lw=2.2, color=COLOR_ESTACION[est],
                    label=etiqueta, marker="o", ms=5)
        if referencia is not None:
            ax.axhline(referencia, color=TINTA_2, lw=1, ls=":")
        _horas(ax, 8, 18)
        ax.set_title(sub_t, fontsize=12)
        ax.set_xlabel("Hora del día")
    ejes[0].set_ylabel(ylabel)
    manejadores, etiquetas = ejes[0].get_legend_handles_labels()
    fig.suptitle(titulo, x=0.01, ha="left", fontsize=15, fontweight="bold", color=TINTA)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.legend(manejadores, etiquetas, loc="lower center", ncol=len(etiquetas),
               bbox_to_anchor=(0.5, 0.0))
    return _guardar(fig, carpeta, nombre)


def comparacion_escenarios(res: pd.DataFrame, eco: pd.DataFrame, recomendado: str,
                           carpeta: Path) -> list[Path]:
    rutas = []
    orden = list(P.ESCENARIOS)
    nombres = [P.ESCENARIOS[c].nombre for c in orden]
    colores = [_color_escenario(c, recomendado) for c in orden]
    y = np.arange(len(orden))[::-1]

    # Tiempo en planta y abandono (días peak), con el nivel de servicio exigido
    for col, sla, fmt, nombre, titulo, xlabel in (
        ("W", P.SLA_TIEMPO_EN_PLANTA, "{:.0f} min", "04_escenarios_tiempo_en_planta",
         "Tiempo promedio en la planta por escenario", "Minutos (W)"),
        ("pct_abandono", P.SLA_ABANDONO, "{:.1%}", "05_escenarios_abandono",
         "Vehículos que se van sin atenderse (abandono)", "% de los que llegan"),
    ):
        fig, ejes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)
        for ax, tipo, sub_t in zip(ejes, ("normal", "peak"), ("Día normal", "Día peak (fin de mes)")):
            r = res[res.tipo_dia == tipo].set_index("escenario").reindex(orden)
            v = r[col].values
            err = r[f"{col}_ic95"].values
            ax.barh(y, v, xerr=err, color=colores, height=0.65,
                    error_kw={"ecolor": TINTA_2, "lw": 1, "capsize": 3})
            tope = max(np.nanmax(v + np.nan_to_num(err)), sla)
            for yi, vi, ei in zip(y, v, np.nan_to_num(err)):
                ax.text(vi + ei + tope * 0.02, yi, fmt.format(vi), va="center", fontsize=10,
                        color=TINTA)
            ax.axvline(sla, color=TINTA, lw=1.2, ls="--")
            ax.text(sla, y.max() + 0.45, " nivel exigido", fontsize=9, color=TINTA, va="bottom")
            ax.set_xlim(0, tope * 1.18)
            ax.set_title(sub_t, fontsize=12)
            ax.set_xlabel(xlabel)
            ax.grid(axis="x", color=GRILLA)
            ax.grid(axis="y", visible=False)
            if col == "pct_abandono":
                ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
        ejes[0].set_yticks(y)
        ejes[0].set_yticklabels(nombres)
        fig.suptitle(titulo + " (media e IC 95 %)", x=0.01, ha="left", fontsize=15,
                     fontweight="bold", color=TINTA)
        fig.tight_layout()
        rutas.append(_guardar(fig, carpeta, nombre))

    # Utilidad mensual vs situación actual
    fig, ax = plt.subplots(figsize=(12, 6))
    e = eco.set_index("escenario").reindex(orden)
    delta = e["delta_utilidad_vs_base"].values / 1e6
    col_delta = [AZUL_UTEM if d >= 0 else NARANJO for d in delta]
    ax.barh(y, delta, color=col_delta, height=0.65)
    for yi, d in zip(y, delta):
        ax.text(d + (0.08 if d >= 0 else -0.08), yi, f"{d:+.2f}", va="center",
                ha="left" if d >= 0 else "right", fontsize=10, color=TINTA)
    ax.axvline(0, color=TINTA, lw=1)
    ax.set_yticks(y)
    ax.set_yticklabels(nombres)
    ax.grid(axis="x", color=GRILLA)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Millones de CLP por mes (azul = gana más que hoy, naranjo = gana menos)")
    ax.set_title("Cambio en la utilidad operacional mensual respecto de la situación actual")
    lim = max(abs(delta.min()), abs(delta.max())) * 1.25
    ax.set_xlim(-lim, lim)
    rutas.append(_guardar(fig, carpeta, "06_escenarios_utilidad"))
    return rutas


def pruebas_de_carga(carga: pd.DataFrame, cap: pd.DataFrame, recomendado: str,
                     carpeta: Path) -> Path:
    r = carga.groupby(["escenario", "factor"], as_index=False).mean(numeric_only=True)
    fig, ejes = plt.subplots(1, 3, figsize=(16, 5.2))
    paneles = (
        ("atendidos", "Vehículos atendidos por día", "Throughput", None),
        ("W", "Minutos en la planta (W)", "Tiempo en planta", P.SLA_TIEMPO_EN_PLANTA),
        ("pct_abandono", "% que se va sin atenderse", "Abandono", P.SLA_ABANDONO),
    )
    for ax, (col, ylabel, titulo, sla) in zip(ejes, paneles):
        for clave in r.escenario.unique():
            s = r[r.escenario == clave].sort_values("demanda_dia")
            ax.plot(s.demanda_dia, s[col], lw=2.2, marker="o", ms=5,
                    color=_color_escenario(clave, recomendado),
                    ls="--" if clave == "base" else "-", label=P.ESCENARIOS[clave].nombre)
        if sla is not None:
            ax.axhline(sla, color=TINTA, lw=1, ls=":")
        if col == "atendidos":
            ax.plot([r.demanda_dia.min(), r.demanda_dia.max()],
                    [r.demanda_dia.min(), r.demanda_dia.max()], color=EJE, lw=1)
            ax.text(r.demanda_dia.max(), r.demanda_dia.max(), "demanda", fontsize=9,
                    color=TINTA_2, ha="right", va="bottom")
        if col == "pct_abandono":
            ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
        demanda_actual = sum(P.demanda_diaria(P.BASE, 1.0).values())
        ax.axvline(demanda_actual, color=EJE, lw=1)
        ax.text(demanda_actual, ax.get_ylim()[1], " día normal hoy", fontsize=9,
                color=TINTA_2, va="top")
        ax.set_title(titulo, fontsize=12)
        ax.set_xlabel("Demanda (vehículos/día)")
        ax.set_ylabel(ylabel)
    ejes[0].legend(loc="upper left")
    fig.suptitle("Pruebas de carga: ¿hasta cuánta demanda aguanta cada configuración?",
                 x=0.01, ha="left", fontsize=15, fontweight="bold", color=TINTA)
    fig.tight_layout()
    return _guardar(fig, carpeta, "07_pruebas_de_carga")


def sensibilidad(sens: pd.DataFrame, recomendado: str, carpeta: Path) -> Path:
    r = sens.groupby(["escenario", "factor_tiempo", "tipo_dia"], as_index=False).mean(numeric_only=True)
    fig, ejes = plt.subplots(1, 2, figsize=(14, 5), sharey=True)
    for ax, tipo, sub_t in zip(ejes, ("normal", "peak"), ("Día normal", "Día peak")):
        for clave in r.escenario.unique():
            s = r[(r.escenario == clave) & (r.tipo_dia == tipo)].sort_values("factor_tiempo")
            ax.plot(s.factor_tiempo * 100 - 100, s.W, lw=2.2, marker="o", ms=6,
                    color=_color_escenario(clave, recomendado), ls="--" if clave == "base" else "-",
                    label=P.ESCENARIOS[clave].nombre)
        ax.axhline(P.SLA_TIEMPO_EN_PLANTA, color=TINTA, lw=1, ls=":")
        ax.set_xticks([-15, 0, 15])
        ax.set_xticklabels(["-15 %", "supuesto", "+15 %"])
        ax.set_title(sub_t, fontsize=12)
        ax.set_xlabel("Error en los tiempos de la línea")
    ejes[0].set_ylabel("Minutos en la planta (W)")
    ejes[1].legend(loc="upper left")
    fig.suptitle("Sensibilidad: ¿qué pasa si los tiempos de inspección están mal estimados?",
                 x=0.01, ha="left", fontsize=15, fontweight="bold", color=TINTA)
    fig.tight_layout()
    return _guardar(fig, carpeta, "08_sensibilidad_tiempos")


def crecimiento(eco_g: pd.DataFrame, recomendado: str, carpeta: Path) -> Path:
    fig, ax = plt.subplots(figsize=(12, 5.5))
    for clave in eco_g.escenario.unique():
        s = eco_g[eco_g.escenario == clave].sort_values("crecimiento")
        ax.plot((s.crecimiento - 1) * 100, s.utilidad_operacional / 1e6, lw=2.2, marker="o", ms=6,
                color=_color_escenario(clave, recomendado), ls="--" if clave == "base" else "-",
                label=P.ESCENARIOS[clave].nombre)
    ax.set_xticks([round((g - 1) * 100) for g in P.FACTORES_CRECIMIENTO])
    ax.set_xticklabels([f"+{round((g - 1) * 100)} %" if g > 1 else "Demanda actual"
                        for g in P.FACTORES_CRECIMIENTO])
    ax.set_xlabel("Crecimiento de la demanda mensual")
    ax.set_ylabel("Utilidad operacional (MM CLP/mes)")
    ax.set_title("¿Cuándo conviene invertir en una 4ª línea?")
    ax.legend(loc="upper left")
    return _guardar(fig, carpeta, "09_crecimiento_utilidad")


def formula_vs_simulacion(tabla: pd.DataFrame, carpeta: Path) -> Path:
    fig, ax = plt.subplots(figsize=(12, 5.2))
    x = np.arange(len(tabla))
    ancho = 0.38
    ax.bar(x - ancho / 2, tabla.Wq_formula, width=ancho - 0.03, color=CELESTE,
           label="Fórmula M/M/s con λ promedio")
    ax.bar(x + ancho / 2, tabla.Wq_simulado, width=ancho - 0.03, color=AZUL_UTEM,
           label="Simulación (día normal)")
    for xi, (a, b) in enumerate(zip(tabla.Wq_formula, tabla.Wq_simulado)):
        ax.text(xi - ancho / 2, a, f"{a:.1f}", ha="center", va="bottom", fontsize=10)
        ax.text(xi + ancho / 2, b, f"{b:.1f}", ha="center", va="bottom", fontsize=10)
    ax.set_xticks(x)
    ax.set_xticklabels(tabla.estacion)
    ax.set_ylabel("Espera promedio en cola, Wq (min)")
    ax.set_title("Las fórmulas M/M/s con λ promedio no describen la planta (día normal)")
    ax.legend(loc="upper left")
    return _guardar(fig, carpeta, "10_formula_vs_simulacion")
