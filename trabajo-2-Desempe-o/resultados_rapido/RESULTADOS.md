# Resultados de la simulación (CIW 3.2.7)

Generado el 2026-12-02T21:37:47 con 3 réplicas por escenario y tipo de día (3 en pruebas de carga, sensibilidad y crecimiento). Tiempo de ejecución: 18.9 s.

## 0. Verificación: M/M/3 en CIW vs Erlang C

| indicador | erlang_c | ciw_media | ciw_ic95 | error_pct | formula_dentro_ic95 |
| --- | --- | --- | --- | --- | --- |
| Wq | 7.1910 | 7.3542 | 1.6984 | 2.2695 | True |
| W | 13.8577 | 14.0049 | 1.7053 | 1.0623 | True |
| Lq | 2.5888 | 2.6636 | 0.6214 | 2.8912 | True |
| L | 4.9888 | 5.0724 | 0.6347 | 1.6769 | True |
| rho | 0.8000 | 0.8029 | 0.0225 | 0.3671 | True |

## 1. Escenarios (media de las réplicas; IC 95 % en escenarios_resumen.csv)

| nombre | tipo_dia | atendidos | abandonos | pct_abandono | W | W_p90 | Wq | pct_W_hasta_60 | L | Lq | horas_extra |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Situación actual | normal | 200.00 | 4.67 | 0.02 | 32.24 | 50.69 | 15.35 | 0.96 | 11.48 | 5.43 | 0.30 |
| Situación actual | peak | 231.00 | 19.33 | 0.08 | 40.49 | 64.55 | 23.12 | 0.84 | 16.67 | 9.52 | 0.35 |
| M1 Reserva online | normal | 190.33 | 0.00 | 0.00 | 22.30 | 32.01 | 6.28 | 1.00 | 7.68 | 2.17 | 0.23 |
| M1 Reserva online | peak | 248.33 | 17.00 | 0.06 | 45.31 | 65.21 | 28.86 | 0.81 | 19.70 | 12.56 | 0.52 |
| M2 Área visual | normal | 203.00 | 1.67 | 0.01 | 31.32 | 48.61 | 14.84 | 0.90 | 11.32 | 5.32 | 0.28 |
| M2 Área visual | peak | 235.33 | 15.00 | 0.06 | 43.14 | 68.65 | 26.12 | 0.82 | 18.21 | 11.04 | 0.31 |
| M4 Refuerzo certificados | normal | 200.67 | 4.00 | 0.02 | 30.34 | 46.05 | 13.44 | 1.00 | 10.90 | 4.81 | 0.28 |
| M4 Refuerzo certificados | peak | 231.33 | 19.00 | 0.07 | 35.42 | 55.13 | 18.35 | 0.96 | 14.64 | 7.59 | 0.33 |
| M1+M4 | normal | 190.33 | 0.00 | 0.00 | 20.84 | 30.48 | 4.80 | 1.00 | 7.09 | 1.63 | 0.32 |
| M1+M4 | peak | 246.00 | 19.33 | 0.07 | 42.32 | 62.62 | 25.57 | 0.86 | 17.94 | 10.84 | 0.67 |
| M1+M2+M4 | normal | 190.33 | 0.00 | 0.00 | 19.99 | 29.40 | 4.32 | 1.00 | 6.85 | 1.47 | 0.22 |
| M1+M2+M4 | peak | 258.00 | 7.33 | 0.03 | 37.00 | 58.92 | 20.80 | 0.91 | 16.63 | 9.35 | 0.57 |
| M3+M4 4ª línea | normal | 204.67 | 0.00 | 0.00 | 20.45 | 29.58 | 3.88 | 1.00 | 7.54 | 1.43 | 0.25 |
| M3+M4 4ª línea | peak | 248.67 | 1.67 | 0.01 | 25.19 | 35.10 | 8.37 | 1.00 | 11.32 | 3.78 | 0.25 |
| Todas (M1+M2+M3+M4) | normal | 190.33 | 0.00 | 0.00 | 17.45 | 24.09 | 1.86 | 1.00 | 6.00 | 0.64 | 0.24 |
| Todas (M1+M2+M3+M4) | peak | 265.33 | 0.00 | 0.00 | 20.84 | 28.90 | 4.86 | 1.00 | 9.91 | 2.32 | 0.31 |

## 2. Economía mensual (CLP)

| nombre | vehiculos_atendidos | primeras_perdidas | ingreso_neto | remuneraciones | costos_fijos_total | costo_horas_extra | utilidad_operacional | margen_pct | delta_utilidad_vs_base |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Situación actual | 4,622 | 139 | 59,383,906 | 12,037,500 | 32,324,577 | 863,863 | 11,480,177 | 0 | 0 |
| M1 Reserva online | 4,685 | 76 | 60,307,803 | 12,037,500 | 32,724,577 | 844,174 | 11,985,283 | 0 | 505,106 |
| M2 Área visual | 4,669 | 93 | 60,065,560 | 13,054,000 | 32,424,577 | 873,966 | 11,006,838 | 0 | -473,339 |
| M4 Refuerzo certificados | 4,605 | 157 | 59,125,411 | 12,412,000 | 32,366,243 | 797,760 | 10,882,385 | 0 | -597,792 |
| M1+M4 | 4,685 | 76 | 60,307,803 | 12,412,000 | 32,766,243 | 1,139,752 | 11,273,539 | 0 | -206,638 |
| M1+M2+M4 | 4,725 | 36 | 60,899,256 | 13,428,500 | 32,866,243 | 952,901 | 10,910,707 | 0 | -569,470 |
| M3+M4 4ª línea | 4,757 | 4 | 61,370,803 | 14,445,000 | 35,974,875 | 819,164 | 7,371,222 | 0 | -4,108,955 |
| Todas (M1+M2+M3+M4) | 4,761 | 0 | 61,431,563 | 15,461,500 | 36,474,875 | 922,225 | 5,809,889 | 0 | -5,670,288 |

**Recomendado:** `m1m2m4` — M1+M2+M4. Regla: mayor utilidad entre los escenarios que en días peak cumplen W ≤ 60 min y abandono ≤ 5%.

## 3. Indicadores por estación — Situación actual, día normal

| estacion | servidores | lambda (veh/h) | Ws (min) | rho | ocupacion (+bloqueo) | ocupacion hora pico | Wq (min) | Wq p90 (min) | bloqueo (min) | W (min) | Lq | L |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Admisión y caja | 2 / 1 / 2 | 21.50 | 2.86 | 0.54 | 0.54 | 0.83 | 1.52 | 4.84 | 0.00 | 4.38 | 0.54 | 1.56 |
| Línea - Est. A (instrumental) | 3 | 21.50 | 5.70 | 0.68 | 0.75 | 1.00 | 9.40 | 21.68 | 0.59 | 15.69 | 3.30 | 5.56 |
| Línea - Est. B (foso) | 3 | 21.50 | 5.60 | 0.67 | 0.67 | 0.88 | 0.00 | 0.00 | 0.00 | 5.60 | 0.00 | 2.01 |
| Emisión de certificados | 1 | 21.50 | 2.14 | 0.77 | 0.77 | 1.00 | 4.43 | 11.32 | 0.00 | 6.57 | 1.59 | 2.35 |

## 3. Indicadores por estación — Situación actual, día peak

| estacion | servidores | lambda (veh/h) | Ws (min) | rho | ocupacion (+bloqueo) | ocupacion hora pico | Wq (min) | Wq p90 (min) | bloqueo (min) | W (min) | Lq | L |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Admisión y caja | 2 / 1 / 2 | 24.70 | 2.90 | 0.63 | 0.63 | 0.97 | 2.17 | 6.35 | 0.00 | 5.06 | 0.89 | 2.09 |
| Línea - Est. A (instrumental) | 3 | 24.70 | 5.92 | 0.81 | 0.91 | 1.00 | 16.21 | 38.97 | 0.71 | 22.84 | 6.68 | 9.41 |
| Línea - Est. B (foso) | 3 | 24.70 | 5.68 | 0.78 | 0.78 | 0.92 | 0.00 | 0.00 | 0.00 | 5.68 | 0.00 | 2.34 |
| Emisión de certificados | 1 | 24.70 | 2.16 | 0.89 | 0.89 | 1.00 | 4.74 | 9.68 | 0.00 | 6.90 | 1.95 | 2.84 |

## 3. Indicadores por estación — M1+M2+M4, día normal

| estacion | servidores | lambda (veh/h) | Ws (min) | rho | ocupacion (+bloqueo) | ocupacion hora pico | Wq (min) | Wq p90 (min) | bloqueo (min) | W (min) | Lq | L |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Admisión y caja | 2 / 1 / 2 | 20.62 | 2.28 | 0.41 | 0.41 | 0.67 | 0.53 | 2.01 | 0.00 | 2.81 | 0.18 | 0.96 |
| Línea - Est. A (instrumental) | 3 | 18.02 | 6.24 | 0.62 | 0.65 | 0.93 | 3.40 | 10.94 | 0.29 | 9.93 | 1.01 | 2.97 |
| Línea - Est. B (foso) | 3 | 18.02 | 5.68 | 0.57 | 0.57 | 0.84 | 0.00 | 0.00 | 0.00 | 5.68 | 0.00 | 1.71 |
| Emisión de certificados | 1 / 2 / 1 | 20.62 | 2.18 | 0.48 | 0.48 | 0.81 | 0.72 | 2.49 | 0.00 | 2.90 | 0.25 | 1.00 |
| Área de reinspección visual | 1 | 2.60 | 4.41 | 0.19 | 0.19 | 0.37 | 0.50 | 2.07 | 0.00 | 4.91 | 0.02 | 0.21 |

## 3. Indicadores por estación — M1+M2+M4, día peak

| estacion | servidores | lambda (veh/h) | Ws (min) | rho | ocupacion (+bloqueo) | ocupacion hora pico | Wq (min) | Wq p90 (min) | bloqueo (min) | W (min) | Lq | L |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Admisión y caja | 2 / 1 / 2 | 26.96 | 2.31 | 0.55 | 0.55 | 0.94 | 1.10 | 4.17 | 0.00 | 3.41 | 0.49 | 1.53 |
| Línea - Est. A (instrumental) | 3 | 23.58 | 6.23 | 0.82 | 0.90 | 1.00 | 16.64 | 33.84 | 0.66 | 23.54 | 6.57 | 9.28 |
| Línea - Est. B (foso) | 3 | 23.58 | 5.92 | 0.78 | 0.78 | 0.90 | 0.00 | 0.00 | 0.00 | 5.92 | 0.00 | 2.33 |
| Emisión de certificados | 1 / 2 / 1 | 26.96 | 2.17 | 0.64 | 0.64 | 1.00 | 4.96 | 18.20 | 0.00 | 7.14 | 2.23 | 3.21 |
| Área de reinspección visual | 1 | 3.38 | 3.99 | 0.23 | 0.23 | 0.51 | 0.98 | 3.83 | 0.00 | 4.97 | 0.06 | 0.28 |

## 4. Fórmula M/M/s con λ promedio vs simulación (situación actual)

| estacion | s | lambda_min | mu_min | rho_formula | Wq_formula | Wq_simulado | Wq_p90_simulado | tipo_dia |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Admisión | 2 | 0.36 | 0.35 | 0.51 | 1.01 | 1.52 | 4.84 | normal |
| Est. A (instrumental) | 3 | 0.36 | 0.18 | 0.68 | 2.77 | 9.40 | 21.68 | normal |
| Certificados | 1 | 0.36 | 0.47 | 0.77 | 7.05 | 4.43 | 11.32 | normal |
| Admisión | 2 | 0.41 | 0.35 | 0.60 | 1.60 | 2.17 | 6.35 | peak |
| Est. A (instrumental) | 3 | 0.41 | 0.17 | 0.81 | 7.04 | 16.21 | 38.97 | peak |
| Certificados | 1 | 0.41 | 0.46 | 0.89 | 17.27 | 4.74 | 9.68 | peak |

## 5. Pruebas de carga — capacidad sostenible

| escenario | nombre | factor_max_sla | demanda_max_sla | W_en_limite | abandono_en_limite | atendidos_max_dia |
| --- | --- | --- | --- | --- | --- | --- |
| base | Situación actual | 1.00 | 200.06 | 28.24 | 0.01 | 260.33 |
| m1m2m4 | M1+M2+M4 | 1.40 | 280.09 | 37.29 | 0.04 | 274.00 |
| total | Todas (M1+M2+M3+M4) | 1.60 | 320.10 | 40.04 | 0.03 | 354.00 |

## 6. Sensibilidad a los tiempos de la línea

| escenario | factor_tiempo | tipo_dia | W | pct_abandono | EstacionA_ocupacion |
| --- | --- | --- | --- | --- | --- |
| base | 0.85 | normal | 26.08 | 0.01 | 0.56 |
| base | 0.85 | peak | 48.04 | 0.05 | 0.77 |
| base | 1.00 | normal | 27.17 | 0.01 | 0.69 |
| base | 1.00 | peak | 44.96 | 0.10 | 0.88 |
| base | 1.15 | normal | 34.48 | 0.03 | 0.79 |
| base | 1.15 | peak | 48.27 | 0.16 | 0.94 |
| m1m2m4 | 0.85 | normal | 16.46 | 0.00 | 0.58 |
| m1m2m4 | 0.85 | peak | 21.65 | 0.00 | 0.77 |
| m1m2m4 | 1.00 | normal | 19.43 | 0.00 | 0.68 |
| m1m2m4 | 1.00 | peak | 33.42 | 0.02 | 0.89 |
| m1m2m4 | 1.15 | normal | 25.48 | 0.00 | 0.80 |
| m1m2m4 | 1.15 | peak | 45.15 | 0.08 | 0.95 |

## 7. Crecimiento de la demanda (utilidad mensual)

| nombre | crecimiento | utilidad_operacional | delta_utilidad_vs_base | primeras_perdidas |
| --- | --- | --- | --- | --- |
| Situación actual | 1 | 12,183,089 | 0 | 80 |
| M1+M2+M4 | 1 | 11,252,963 | -930,125 | 23 |
| M3+M4 4ª línea | 1 | 7,095,732 | -5,087,356 | 0 |
| Todas (M1+M2+M3+M4) | 1 | 5,833,293 | -6,349,796 | 0 |
| Situación actual | 1 | 17,745,189 | 0 | 327 |
| M1+M2+M4 | 1 | 17,776,675 | 31,486 | 145 |
| M3+M4 4ª línea | 1 | 15,991,827 | -1,753,362 | 15 |
| Todas (M1+M2+M3+M4) | 1 | 13,965,208 | -3,779,981 | 0 |
| Situación actual | 1 | 20,606,062 | 0 | 714 |
| M1+M2+M4 | 1 | 23,046,291 | 2,440,230 | 379 |
| M3+M4 4ª línea | 1 | 22,488,812 | 1,882,750 | 142 |
| Todas (M1+M2+M3+M4) | 1 | 21,818,767 | 1,212,705 | 43 |
