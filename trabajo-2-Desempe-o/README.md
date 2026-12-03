# Trabajo 2 — Simulación de colas de una Planta de Revisión Técnica (PRT)

**INFB8091 Desempeño de Sistemas · UTEM · Semestre 2-2026 · Sección 411**
Profesor: Javier Aranda · Integrantes: Cristopher Gonzales, Matías Hidalgo, Diego Roman

Este trabajo modela una **Planta de Revisión Técnica Clase B** de Santiago como una red de
colas y la simula con la biblioteca de Python **[CIW](https://github.com/CiwPython/Ciw)**.
Con la simulación se identifican los cuellos de botella, se buscan los límites de carga y
se evalúan mejoras con criterio operativo y económico.

## El modelo en una imagen

```mermaid
flowchart LR
    L([Llegadas<br/>Poisson por hora]) -->|abandono si el patio está lleno| A
    A["1 · Admisión y caja<br/>s = 2 (1 en colación)"] --> B
    B["2 · Línea: Est. A instrumental<br/>s = 3"] --> C
    C["3 · Línea: Est. B foso<br/>s = 3 · sin cola → bloquea a A"] --> D
    D["4 · Certificados<br/>s = 1"] --> S([Salida])
    A -. "M2: reinspección visual" .-> V["5 · Área visual<br/>s = 1"] -.-> D
```

* **4 colas en serie** y **dos estaciones con s = 3**.
* La demanda varía por hora. Hay 4 clases de vehículo, tiempos lognormales, bloqueo entre
  los dos puestos de la línea, abandono que depende de la fila y turnos con `ciw.Schedule`.
  Con eso **no se puede resolver con las fórmulas M/M/s** (ver la comparación en los
  resultados).
* El modelo económico calcula ingresos, sueldos, inversión, horas extra y la utilidad
  mensual de cada escenario.

La justificación de cada parámetro y sus fuentes está en
**[docs/modelo_y_parametros.md](docs/modelo_y_parametros.md)**.

## Escenarios evaluados

| Clave | Escenario | Qué cambia |
|---|---|---|
| `base` | Situación actual | 3 líneas, 2 cajas, 1 puesto de certificados |
| `m1` | M1 Reserva online | 40 % de las primeras revisiones con hora y prepago |
| `m2` | M2 Área visual | las reinspecciones visuales se hacen fuera de la línea (art. 10 DTO 156) |
| `m4` | M4 Refuerzo certificados | 2º puesto de certificados de 09:00 a 14:00 (part-time) |
| `m1m4`, `m1m2m4` | combinaciones de bajo costo | – |
| `m3m4` | M3 4ª línea + M4 | inversión de UF 6.000 + 2 inspectores |
| `total` | todas las mejoras | – |

Cada escenario se simula en **días normales** y **días peak** (fin de mes, +30 %), con
40 réplicas cada uno. Además se ejecutan:

* **pruebas de carga** (demanda de ×0,8 a ×2,2) para encontrar el límite de cada configuración;
* **sensibilidad** de ±15 % en los tiempos de inspección;
* un análisis de **crecimiento de demanda** (+15 % y +30 %) para decidir cuándo conviene la 4ª línea.

## Cómo ejecutarlo

Requiere Python 3.10 o superior.

```bash
pip install -r requirements.txt
python tests/test_modelo.py         # pruebas, incluida la verificación M/M/3 vs Erlang C
python ejecutar_todo.py --rapido    # prueba de humo (~1 min) -> resultados_rapido/
python ejecutar_todo.py             # corrida completa -> resultados/
```

* Por defecto usa varios procesos (`--workers N` para fijarlos).
* `--replicas` y `--replicas-carga` cambian el número de días simulados.
* La semilla es fija, así que los resultados son reproducibles.

## Estructura

```
prt_sim/
  parametros.py     todos los parámetros (tiempos, demanda, dotación, costos) y escenarios
  modelo_ciw.py     construcción de la red en CIW y simulación de un día
  metricas.py       W, Wq, L, Lq, ρ, ocupación, abandono y horas extra desde los registros de CIW
  economia.py       modelo económico mensual
  experimentos.py   réplicas, escenarios, pruebas de carga, sensibilidad, crecimiento, IC 95 %
  analitico.py      fórmulas M/M/s (Erlang C)
  validacion.py     verificación de CIW con M/M/3
  graficos.py       figuras para la presentación
ejecutar_todo.py    corre todo y genera resultados/
tests/              pruebas automáticas
docs/               justificación del modelo y registro de prompts
resultados/         CSV, figuras, RESULTADOS.md y resumen.json (generados)
```

## Resultados

Al ejecutar `ejecutar_todo.py` se generan:

* **`resultados/RESULTADOS.md`**: todas las tablas, legibles en GitHub;
* **`resultados/figuras/`**: los gráficos;
* los CSV con cada réplica.

## Uso de IA y prompts

El trabajo se desarrolló con un agente de codificación. El detalle de los prompts y del
flujo de trabajo está en **[docs/prompts.md](docs/prompts.md)**.
