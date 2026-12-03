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

El trabajo se baso en un prompt, este se uso como base solamente ya que el entregable de la IA se modifico para llegar al resultado final, dicho prompt es el siguiente:
Actúa como ingeniero de desempeño de sistemas y científico de datos. Quiero modelar y simular en Python, con la biblioteca CIW (versión 3.2.7), una red de colas de una Planta de Revisión Técnica (PRT) Clase B de vehículos livianos en Santiago de Chile. El objetivo es encontrar el cuello de botella, el límite de carga y las mejoras que convienen operativa y económicamente. Escribe todo en español.
1. PROCESO Y RED DE COLAS (unidad de tiempo: minutos; t = 0 son las 08:00)
- Nodo 1, Admisión y caja: 2 servidores, que bajan a 1 entre las 13:00 y las 14:00 (usa ciw.Schedule, con el último turno hasta el minuto 1440 porque los Schedule son cíclicos).
- Nodo 2, Línea, Estación A instrumental (gases, luces, frenos, suspensión): s = 3.
- Nodo 3, Línea, Estación B foso (inspección inferior e informe): s = 3, capacidad de cola 0, para que bloquee a la Estación A cuando está llena.
- Nodo 4, Certificados: s = 1.
- Nodo 5, opcional, Área de reinspección visual: s = 1 (solo en los escenarios con la mejora M2).
- Llegadas: Poisson no homogéneo con ciw.dists.PoissonIntervals, una tasa por hora entre 08:00 y 17:00. Perfil horario (promedio 1): 0,75 · 1,30 · 1,45 · 1,35 · 1,05 · 0,70 · 0,85 · 0,95 · 0,60. IMPORTANTE: PoissonIntervals sortea las llegadas al construirse, así que la red debe crearse después de ciw.seed() en cada réplica.
- Abandono (baulking) en el nodo 1, solo para quien llega sin hora reservada. Autos visibles = los que están en admisión + los que esperan en la Estación A (y en el área visual, si existe). Probabilidad de irse: 0 hasta 12 autos, crece en forma lineal hasta 0,75 con 30 autos, y es 1 con 30 o más (patio lleno). La función de baulking de CIW recibe (n, Q=simulación, next_ind, next_node).
- Se simula el día completo (1440 min); el portón cierra a las 17:00 y la planta trabaja hasta vaciarse.
2. CLASES Y TIEMPOS (lognormal parametrizada por media y CV; convierte a mu y sigma de la normal subyacente)
- Primera revisión, llega sin hora (demanda base 165/día). Admisión 3,0 (CV 0,4); Est. A 6,5 (0,3); Est. B 6,0 (0,35); Certificados 2,2 (0,4).
- Primera con reserva online y prepago (solo con la mejora M1: 40 % de las primeras revisiones, con perfil horario plano y sin abandono). Admisión 1,5; el resto igual a la primera revisión.
- Reinspección que vuelve a la línea: 40 % de las reinspecciones. Tiempos 2,0 / 3,5 / 3,0 / 2,0.
- Reinspección solo visual: 60 % de las reinspecciones. Tiempos 2,0 / 1,5 / 3,5 / 2,0. Con la mejora M2 su ruta pasa a ser Admisión → Área visual (4,0, CV 0,35) → Certificados.
- Reinspecciones por día = primeras revisiones × 0,25 (tasa de rechazo) × 0,85 (vuelven a la misma planta).
- Día peak (última semana del mes): demanda × 1,3. Mes tipo: 16 días normales + 6 peak.
3. MÉTRICAS (calculadas a partir de Q.get_all_records())
Por estación y para el sistema completo, en días normales y peak:
- W, Wq, L, Lq, ρ y ocupación (incluyendo el tiempo bloqueado), con el percentil 90 de W y Wq;
- abandono, atendidos por día, horas extra (después de las 17:00) y % de autos que salen en 60 min o menos;
- perfiles por hora de la cola y de la ocupación.
Como el horizonte es finito: L = suma de tiempos / T_fin (ley de Little en la ventana observada), y ρ = minutos de servicio / minutos-servidor disponibles según los turnos.
4. ECONOMÍA MENSUAL (CLP de 2026)
- Ingresos: precio $17.500 con IVA descontado. Reinspección: 40 % gratis y 60 % al 50 % del precio. El ingreso se calcula con la demanda esperada × (1 − tasa de abandono simulada), para eliminar el ruido de las llegadas.
- Costo variable: $350 por vehículo + 1,5 % de comisión de pago.
- Sueldos brutos: inspector $950.000 (2 por línea + 1 de relevo), cajero $650.000 (2), administrativo $700.000, jefe de planta $2.000.000, guardia $600.000. Cargo del empleador: +7 %.
- Horas extra: sueldo × 0,0083333 × 1,5.
- Fijos: inversión UF 40.000 pagada como anualidad a 10 años al 8 %; arriendo UF 150; opex $5,5 MM. Valor UF: 41.475.
- Resultado: utilidad operacional y margen.
5. ESCENARIOS
- base: situación actual.
- M1: reserva online, $400.000/mes.
- M2: área visual, +1 inspector y demarcación de $1,2 MM amortizada en 12 meses.
- M3: 4ª línea, UF 6.000 en anualidad a 8 años al 8 % + 2 inspectores.
- M4: segundo puesto part-time en certificados de 09:00 a 14:00, con media jornada de administrativo y equipo de $1 MM amortizado en 24 meses.
- Combinaciones: M1+M4, M1+M2+M4, M3+M4 y todas.
- Regla de recomendación: el escenario de mayor utilidad entre los que cumplen W ≤ 60 min y abandono ≤ 5 % en los días peak.
6. DISEÑO EXPERIMENTAL
- 40 réplicas (días) por escenario y tipo de día, con IC 95 % (t de Student) y números aleatorios comunes (misma semilla por réplica en todos los escenarios).
- Pruebas de carga: demanda × 0,8 a × 2,2 sobre el día normal, para base, el recomendado y todas las mejoras. Capacidad sostenible = la mayor demanda que cumple el nivel de servicio.
- Sensibilidad: tiempos de la línea ×0,85 / ×1,0 / ×1,15.
- Crecimiento de la demanda: +0 %, +15 % y +30 % en el mes completo, con la economía de cada caso.
- Verificación: un M/M/3 en CIW (λ = 0,36, μ = 0,15, horizonte 30.000 min, calentamiento 3.000) comparado con Erlang C. El error debe ser < 1 %.
- Comparación: aplica la fórmula M/M/s con la λ promedio de cada estación y contrástala con la simulación.
- Ejecución opcional en paralelo con ProcessPoolExecutor; si falla, sigue en un solo proceso (compatible con Windows).
7. ENTREGABLES
- Paquete prt_sim/ con estos módulos: parametros.py (todos los supuestos y escenarios), modelo_ciw.py, metricas.py, economia.py, experimentos.py, analitico.py (Erlang C), validacion.py y graficos.py.
- Un script ejecutar_todo.py, con la opcione --rapido, que genere en resultados/:
  - los CSV;
  - figuras PNG (demanda vs capacidad, ocupación y cola por hora, comparación de escenarios, pruebas de carga, sensibilidad, crecimiento, fórmula vs simulación);
  - RESULTADOS.md y resumen.json.
- tests/ con pruebas que corran sin pytest; requirements.txt; un README con el diagrama de la red en Mermaid; un docs/ con la justificación de cada parámetro y sus fuentes, y el registro de prompts.
- Una presentación de unas 20 láminas en 16:9, con estas partes: el problema, las decisiones de diseño, el cumplimiento de requisitos con evidencia, la justificación de parámetros y supuestos, el diagnóstico, las pruebas de carga, las mejoras, la recomendación, la sensibilidad, el crecimiento y las conclusiones. Paleta azul #004EAA, verde #78BF26 y azul marino #0B2341; tipografías Montserrat y Open Sans. Incluye notas del expositor con preguntas probables y sus respuestas, repartidas entre 3 expositores.
Antes de escribir código, investiga en la web los datos de 2026 que sostienen los parámetros (precios, tasa de rechazo, normativa de reinspección, jornada laboral, sueldos, valor UF) y cítalos. Si no puedes ejecutar CIW en tu entorno, escribe el código contra su API, valida el resto del pipeline por tu cuenta y dime exactamente qué comandos correr.
