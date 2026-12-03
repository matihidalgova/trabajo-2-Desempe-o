# Resultados de la simulación (CIW 3.2.7)

Generado el 2026-12-02T21:38:28 con 40 réplicas por escenario y tipo de día (25 en pruebas de carga, sensibilidad y crecimiento). Tiempo de ejecución: 30.6 s.

## 0. Verificación: M/M/3 en CIW vs Erlang C

| indicador | erlang_c | ciw_media | ciw_ic95 | error_pct | formula_dentro_ic95 |
| --- | --- | --- | --- | --- | --- |
| Wq | 7.1910 | 7.1497 | 0.2725 | -0.5747 | True |
| W | 13.8577 | 13.8001 | 0.2708 | -0.4156 | True |
| Lq | 2.5888 | 2.5678 | 0.1022 | -0.8102 | True |
| L | 4.9888 | 4.9562 | 0.1081 | -0.6532 | True |
| rho | 0.8000 | 0.7961 | 0.0065 | -0.4838 | True |

## 1. Escenarios (media de las réplicas; IC 95 % en escenarios_resumen.csv)

| nombre | tipo_dia | atendidos | abandonos | pct_abandono | W | W_p90 | Wq | pct_W_hasta_60 | L | Lq | horas_extra |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Situación actual | normal | 198.53 | 3.90 | 0.02 | 31.22 | 48.90 | 14.36 | 0.95 | 11.18 | 5.16 | 0.27 |
| Situación actual | peak | 230.40 | 27.93 | 0.11 | 43.61 | 66.05 | 26.52 | 0.79 | 17.93 | 10.92 | 0.36 |
| M1 Reserva online | normal | 198.97 | 0.80 | 0.00 | 27.06 | 41.53 | 10.79 | 0.97 | 9.80 | 3.98 | 0.28 |
| M1 Reserva online | peak | 243.43 | 16.77 | 0.06 | 45.93 | 65.29 | 29.42 | 0.76 | 19.43 | 12.45 | 0.60 |
| M2 Área visual | normal | 200.25 | 2.17 | 0.01 | 29.95 | 49.27 | 13.40 | 0.95 | 10.85 | 4.88 | 0.25 |
| M2 Área visual | peak | 238.50 | 19.82 | 0.08 | 46.22 | 71.98 | 29.53 | 0.72 | 19.55 | 12.50 | 0.41 |
| M4 Refuerzo certificados | normal | 198.40 | 4.03 | 0.02 | 27.33 | 42.19 | 10.44 | 1.00 | 9.81 | 3.77 | 0.25 |
| M4 Refuerzo certificados | peak | 231.57 | 26.75 | 0.10 | 38.03 | 57.39 | 21.04 | 0.92 | 15.72 | 8.71 | 0.35 |
| M1+M4 | normal | 198.72 | 1.05 | 0.00 | 23.80 | 35.47 | 7.50 | 1.00 | 8.60 | 2.77 | 0.27 |
| M1+M4 | peak | 243.30 | 16.90 | 0.06 | 39.69 | 57.82 | 23.15 | 0.90 | 16.95 | 9.90 | 0.51 |
| M1+M2+M4 | normal | 199.40 | 0.38 | 0.00 | 21.36 | 31.77 | 5.33 | 1.00 | 7.74 | 1.98 | 0.26 |
| M1+M2+M4 | peak | 251.10 | 9.10 | 0.03 | 34.28 | 52.94 | 18.13 | 0.93 | 15.20 | 8.05 | 0.45 |
| M3+M4 4ª línea | normal | 202.18 | 0.25 | 0.00 | 19.78 | 27.38 | 3.25 | 1.00 | 7.23 | 1.21 | 0.25 |
| M3+M4 4ª línea | peak | 254.28 | 4.05 | 0.02 | 25.00 | 35.78 | 8.30 | 1.00 | 11.44 | 3.82 | 0.30 |
| Todas (M1+M2+M3+M4) | normal | 199.78 | 0.00 | 0.00 | 18.01 | 24.65 | 2.19 | 1.00 | 6.50 | 0.80 | 0.26 |
| Todas (M1+M2+M3+M4) | peak | 259.98 | 0.23 | 0.00 | 21.84 | 32.07 | 5.91 | 1.00 | 10.15 | 2.76 | 0.34 |

## 2. Economía mensual (CLP)

| nombre | vehiculos_atendidos | primeras_perdidas | ingreso_neto | remuneraciones | costos_fijos_total | costo_horas_extra | utilidad_operacional | margen_pct | delta_utilidad_vs_base |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Situación actual | 4,579 | 183 | 58,744,440 | 12,037,500 | 32,324,577 | 802,557 | 10,928,651 | 0 | 0 |
| M1 Reserva online | 4,676 | 86 | 60,170,121 | 12,037,500 | 32,724,577 | 993,914 | 11,703,595 | 0 | 774,944 |
| M2 Área visual | 4,633 | 128 | 59,545,522 | 13,054,000 | 32,424,577 | 888,356 | 10,494,069 | 0 | -434,583 |
| M4 Refuerzo certificados | 4,579 | 183 | 58,746,654 | 12,412,000 | 32,366,243 | 748,120 | 10,569,043 | 0 | -359,608 |
| M1+M4 | 4,671 | 90 | 60,105,337 | 12,412,000 | 32,766,243 | 903,594 | 11,315,663 | 0 | 387,012 |
| M1+M2+M4 | 4,714 | 47 | 60,733,517 | 13,428,500 | 32,866,243 | 944,657 | 10,760,117 | 0 | -168,535 |
| M3+M4 4ª línea | 4,740 | 22 | 61,111,671 | 14,445,000 | 35,974,875 | 872,546 | 7,069,500 | 0 | -3,859,152 |
| Todas (M1+M2+M3+M4) | 4,760 | 1 | 61,415,787 | 15,461,500 | 36,474,875 | 999,355 | 5,717,641 | 0 | -5,211,011 |

**Recomendado:** `m1m2m4` — M1+M2+M4. Regla: mayor utilidad entre los escenarios que en días peak cumplen W ≤ 60 min y abandono ≤ 5%.

## 3. Indicadores por estación — Situación actual, día normal

| estacion | servidores | lambda (veh/h) | Ws (min) | rho | ocupacion (+bloqueo) | ocupacion hora pico | Wq (min) | Wq p90 (min) | bloqueo (min) | W (min) | Lq | L |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Admisión y caja | 2 / 1 / 2 | 21.41 | 2.85 | 0.54 | 0.54 | 0.86 | 1.28 | 4.30 | 0.00 | 4.13 | 0.46 | 1.48 |
| Línea - Est. A (instrumental) | 3 | 21.41 | 5.78 | 0.69 | 0.75 | 1.00 | 8.28 | 21.53 | 0.53 | 14.58 | 2.97 | 5.22 |
| Línea - Est. B (foso) | 3 | 21.41 | 5.52 | 0.66 | 0.66 | 0.87 | 0.00 | 0.00 | 0.00 | 5.52 | 0.00 | 1.97 |
| Emisión de certificados | 1 | 21.41 | 2.19 | 0.78 | 0.78 | 0.99 | 4.80 | 11.09 | 0.00 | 6.98 | 1.73 | 2.51 |

## 3. Indicadores por estación — Situación actual, día peak

| estacion | servidores | lambda (veh/h) | Ws (min) | rho | ocupacion (+bloqueo) | ocupacion hora pico | Wq (min) | Wq p90 (min) | bloqueo (min) | W (min) | Lq | L |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Admisión y caja | 2 / 1 / 2 | 24.62 | 2.85 | 0.62 | 0.62 | 0.92 | 1.80 | 5.69 | 0.00 | 4.64 | 0.74 | 1.91 |
| Línea - Est. A (instrumental) | 3 | 24.62 | 5.78 | 0.79 | 0.89 | 1.00 | 17.68 | 38.22 | 0.70 | 24.16 | 7.27 | 9.93 |
| Línea - Est. B (foso) | 3 | 24.62 | 5.57 | 0.76 | 0.76 | 0.90 | 0.00 | 0.00 | 0.00 | 5.57 | 0.00 | 2.29 |
| Emisión de certificados | 1 | 24.62 | 2.19 | 0.90 | 0.90 | 1.00 | 7.04 | 13.76 | 0.00 | 9.23 | 2.91 | 3.81 |

## 3. Indicadores por estación — M1+M2+M4, día normal

| estacion | servidores | lambda (veh/h) | Ws (min) | rho | ocupacion (+bloqueo) | ocupacion hora pico | Wq (min) | Wq p90 (min) | bloqueo (min) | W (min) | Lq | L |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Admisión y caja | 2 / 1 / 2 | 21.53 | 2.33 | 0.44 | 0.44 | 0.71 | 0.61 | 2.19 | 0.00 | 2.94 | 0.22 | 1.06 |
| Línea - Est. A (instrumental) | 3 | 19.33 | 6.24 | 0.67 | 0.71 | 0.96 | 4.25 | 12.35 | 0.37 | 10.86 | 1.44 | 3.57 |
| Línea - Est. B (foso) | 3 | 19.33 | 5.77 | 0.62 | 0.62 | 0.84 | 0.00 | 0.00 | 0.00 | 5.77 | 0.00 | 1.86 |
| Emisión de certificados | 1 / 2 / 1 | 21.53 | 2.17 | 0.51 | 0.51 | 0.84 | 0.84 | 3.16 | 0.00 | 3.01 | 0.30 | 1.08 |
| Área de reinspección visual | 1 | 2.20 | 4.00 | 0.15 | 0.15 | 0.37 | 0.40 | 1.42 | 0.00 | 4.40 | 0.02 | 0.16 |

## 3. Indicadores por estación — M1+M2+M4, día peak

| estacion | servidores | lambda (veh/h) | Ws (min) | rho | ocupacion (+bloqueo) | ocupacion hora pico | Wq (min) | Wq p90 (min) | bloqueo (min) | W (min) | Lq | L |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Admisión y caja | 2 / 1 / 2 | 26.56 | 2.32 | 0.54 | 0.54 | 0.84 | 0.96 | 3.34 | 0.00 | 3.28 | 0.43 | 1.45 |
| Línea - Est. A (instrumental) | 3 | 23.75 | 6.21 | 0.82 | 0.90 | 1.00 | 16.17 | 32.59 | 0.58 | 22.95 | 6.43 | 9.12 |
| Línea - Est. B (foso) | 3 | 23.75 | 5.78 | 0.76 | 0.76 | 0.90 | 0.00 | 0.00 | 0.00 | 5.78 | 0.00 | 2.29 |
| Emisión de certificados | 1 / 2 / 1 | 26.56 | 2.17 | 0.63 | 0.63 | 0.97 | 2.63 | 9.37 | 0.00 | 4.80 | 1.17 | 2.13 |
| Área de reinspección visual | 1 | 2.80 | 3.96 | 0.19 | 0.19 | 0.42 | 0.42 | 1.40 | 0.00 | 4.38 | 0.02 | 0.21 |

## 4. Fórmula M/M/s con λ promedio vs simulación (situación actual)

| estacion | s | lambda_min | mu_min | rho_formula | Wq_formula | Wq_simulado | Wq_p90_simulado | tipo_dia |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Admisión | 2 | 0.36 | 0.35 | 0.51 | 0.99 | 1.28 | 4.30 | normal |
| Est. A (instrumental) | 3 | 0.36 | 0.17 | 0.69 | 2.92 | 8.28 | 21.53 | normal |
| Certificados | 1 | 0.36 | 0.46 | 0.78 | 7.75 | 4.80 | 11.09 | normal |
| Admisión | 2 | 0.41 | 0.35 | 0.58 | 1.47 | 1.80 | 5.69 | peak |
| Est. A (instrumental) | 3 | 0.41 | 0.17 | 0.79 | 5.83 | 17.68 | 38.22 | peak |
| Certificados | 1 | 0.41 | 0.46 | 0.90 | 19.25 | 7.04 | 13.76 | peak |

## 5. Pruebas de carga — capacidad sostenible

| escenario | nombre | factor_max_sla | demanda_max_sla | W_en_limite | abandono_en_limite | atendidos_max_dia |
| --- | --- | --- | --- | --- | --- | --- |
| base | Situación actual | 1.10 | 220.07 | 34.52 | 0.03 | 259.84 |
| m1m2m4 | M1+M2+M4 | 1.30 | 260.08 | 32.31 | 0.03 | 274.80 |
| total | Todas (M1+M2+M3+M4) | 1.60 | 320.10 | 31.14 | 0.02 | 354.96 |

## 6. Sensibilidad a los tiempos de la línea

| escenario | factor_tiempo | tipo_dia | W | pct_abandono | EstacionA_ocupacion |
| --- | --- | --- | --- | --- | --- |
| base | 0.85 | normal | 28.03 | 0.00 | 0.62 |
| base | 0.85 | peak | 51.70 | 0.05 | 0.77 |
| base | 1.00 | normal | 29.86 | 0.02 | 0.74 |
| base | 1.00 | peak | 43.89 | 0.10 | 0.88 |
| base | 1.15 | normal | 37.20 | 0.04 | 0.83 |
| base | 1.15 | peak | 50.20 | 0.17 | 0.93 |
| m1m2m4 | 0.85 | normal | 17.23 | 0.00 | 0.60 |
| m1m2m4 | 0.85 | peak | 23.11 | 0.01 | 0.78 |
| m1m2m4 | 1.00 | normal | 21.54 | 0.00 | 0.72 |
| m1m2m4 | 1.00 | peak | 34.07 | 0.03 | 0.90 |
| m1m2m4 | 1.15 | normal | 28.95 | 0.01 | 0.83 |
| m1m2m4 | 1.15 | peak | 46.80 | 0.09 | 0.94 |

## 7. Crecimiento de la demanda (utilidad mensual)

| nombre | crecimiento | utilidad_operacional | delta_utilidad_vs_base | primeras_perdidas |
| --- | --- | --- | --- | --- |
| Situación actual | 1 | 11,093,638 | 0 | 174 |
| M1+M2+M4 | 1 | 11,022,060 | -71,578 | 33 |
| M3+M4 4ª línea | 1 | 7,082,874 | -4,010,764 | 19 |
| Todas (M1+M2+M3+M4) | 1 | 5,719,658 | -5,373,980 | 0 |
| Situación actual | 1 | 16,241,801 | 0 | 418 |
| M1+M2+M4 | 1 | 17,706,266 | 1,464,465 | 155 |
| M3+M4 4ª línea | 1 | 14,867,427 | -1,374,374 | 81 |
| Todas (M1+M2+M3+M4) | 1 | 13,975,805 | -2,265,996 | 12 |
| Situación actual | 1 | 19,606,237 | 0 | 773 |
| M1+M2+M4 | 1 | 22,788,409 | 3,182,171 | 384 |
| M3+M4 4ª línea | 1 | 21,251,993 | 1,645,755 | 224 |
| Todas (M1+M2+M3+M4) | 1 | 21,497,742 | 1,891,504 | 57 |
