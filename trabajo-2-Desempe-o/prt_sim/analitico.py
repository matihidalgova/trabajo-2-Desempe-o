"""
Fórmulas del ramo para el modelo M/M/s (Erlang C).

Se usan para dos cosas:
1. Validar que CIW está bien usado (M/M/3 simulado vs fórmula).
2. Mostrar que las fórmulas NO describen la planta: aplicarlas con la tasa
   promedio del día subestima mucho las colas, porque la demanda varía por hora,
   los tiempos no son exponenciales y la Est. B bloquea a la Est. A.
"""
from __future__ import annotations

import math


def erlang_c(lam: float, mu: float, s: int) -> dict:
    """Indicadores de estado estacionario de una cola M/M/s (lam, mu en clientes/min)."""
    a = lam / mu
    rho = a / s
    if rho >= 1:
        return {"rho": rho, "P0": 0.0, "Pw": 1.0, "Lq": math.inf, "Wq": math.inf,
                "L": math.inf, "W": math.inf}
    suma = sum(a ** n / math.factorial(n) for n in range(s))
    ultimo = a ** s / (math.factorial(s) * (1 - rho))
    p0 = 1.0 / (suma + ultimo)
    pw = ultimo * p0
    lq = pw * rho / (1 - rho)
    wq = lq / lam
    return {"rho": rho, "P0": p0, "Pw": pw, "Lq": lq, "Wq": wq,
            "L": lq + a, "W": wq + 1 / mu}
