# Registro de prompts y flujo de trabajo con el agente

**Herramienta:** Claude (Anthropic), modelo Claude Opus 5.5, usado como agente de
codificación con acceso a terminal, web y al repositorio.

**Responsable de las interacciones:** Matías Hidalgo.

> Este archivo registra los prompts en orden. Cada iteración indica el prompt, qué hizo el
> agente y qué decidió el equipo. Las iteraciones nuevas se agregan al final.

---

## Iteración 1 — Planteamiento y construcción del modelo (02-12-2026)

### Prompt 1 (Matías)

Se adjuntaron dos archivos y la URL del repositorio, sin texto adicional:

- `Trabajo_2_Semestre_2_-_2026.docx.pdf` (enunciado)
- `Rubrica_Trabajo_2_INFB8091_2026.docx.pdf` (rúbrica)
- `repo: https://github.com/matihidalgova/trabajo-2-Desempe-o.git`

### Preguntas de aclaración del agente y respuestas del equipo

| Pregunta del agente | Opciones ofrecidas | Respuesta |
|---|---|---|
| ¿Qué proceso real se modela? (≥ 2 colas en serie, una con s ≥ 3, viable económicamente) | Planta de revisión técnica · Bodega de PixelNova · Servicio técnico de celulares · Comida rápida | **Planta de revisión técnica** |
| CIW no está instalado en el entorno del agente y ese entorno no puede descargar paquetes. ¿Cómo se ejecuta? | El equipo lo corre en su PC · habilitar red y abrir chat nuevo · números preliminares | **Lo corremos en nuestro PC** |
| ¿Se sube el trabajo directo al repositorio? | push a main · lo subimos nosotros | **push a main** |

### Lo que hizo el agente

1. **Leyó el enunciado y la rúbrica** y armó la lista de requisitos: modelo real, ≥ 2 colas
   en serie, s ≥ 3, que no se resuelva con fórmulas, parámetros justificados, pruebas de
   carga, mejoras y re-simulación, economía, repositorio reproducible y prompts.
2. **Investigó datos reales** (fuentes en `docs/modelo_y_parametros.md`):
   - precios TB1 2026 en Santiago;
   - volumen e inversión de una planta (El Mercurio, jun-2026);
   - tasa de rechazo (~25 %) y rechazos visuales (60 %, MTT);
   - reinspección según el art. 10 del DTO 156;
   - calendario por dígito de patente;
   - jornada de 42 h y factor de horas extra;
   - sueldos de referencia y valor de la UF;
   - manual de identidad visual UTEM, para la presentación.
3. **Revisó el código fuente de CIW 3.2.7** para usar bien su API. Verificó la firma de
   `create_network`, `PoissonIntervals`, `Lognormal`, `Schedule`, las funciones de
   baulking (reciben `Q=simulation`), la capacidad de cola 0 con bloqueo y los campos de
   `get_all_records()`. Así detectó dos detalles importantes:
   - `PoissonIntervals` sortea las llegadas **al construirse**, por lo que la red debe
     crearse **después** de `ciw.seed()` en cada réplica. Si no, todas las réplicas tendrían
     las mismas llegadas.
   - Los `Schedule` son **cíclicos**: el último turno debe durar hasta el fin del horizonte.
4. **Diseñó el modelo:**
   - 4 estaciones en serie (admisión, línea A, línea B sin cola, certificados);
   - 4 clases de vehículo;
   - llegadas por hora, tiempos lognormales, abandono por patio lleno y turnos;
   - cuatro mejoras (reserva online, área de reinspección visual, 4ª línea, refuerzo en
     certificados);
   - un modelo económico mensual.
5. **Calibró los parámetros.** Como no podía ejecutar CIW, el agente escribió un simulador
   auxiliar *fuera del repositorio* con la misma lógica de eventos que CIW. Lo usó para
   probar el código de métricas, economía y gráficos, y para revisar que la situación
   actual fuera realista:
   - congestión en la punta de la mañana;
   - abandono en días peak;
   - negocio rentable.
   Con esa calibración se fijó la demanda en 165 primeras revisiones/día y se cambió la
   mejora M4 de jornada completa a part-time en la punta. Los **resultados oficiales del
   trabajo son los que genera CIW** al ejecutar `ejecutar_todo.py`.
6. **Escribió el código del repositorio:**
   - `prt_sim/`, con parámetros, modelo CIW, métricas, economía, experimentos, gráficos y
     validación;
   - `ejecutar_todo.py`;
   - las pruebas automáticas, que incluyen la verificación M/M/3 contra Erlang C;
   - la documentación.

### Decisiones de diseño tomadas en esta iteración (y por qué)

| Decisión | Alternativa descartada | Razón |
|---|---|---|
| Línea = 2 puestos en serie con cola 0 entre ellos | una sola estación por línea | es como funciona una línea real; agrega bloqueo, que las fórmulas no capturan |
| Tasa de llegada distinta por hora (`PoissonIntervals`) | λ constante | la punta de la mañana es el problema real de las plantas |
| Ingresos con demanda esperada × tasa de abandono simulada | contar los atendidos de cada réplica | elimina el ruido de "cuántos autos llegaron" y deja ver el efecto de las decisiones |
| Recomendar el escenario de mayor utilidad que cumple el nivel de servicio en días peak | elegir el de menor tiempo de espera | equilibra la operación y la economía, como pide la rúbrica |
| Números aleatorios comunes entre escenarios | semillas independientes | reduce la varianza de las comparaciones |

---

## Iteración 2 — Ejecución con CIW y resultados

*(se completa al ejecutar `python ejecutar_todo.py` en el PC del equipo)*

- Prompt:
- Qué hizo el agente:
- Decisiones:

## Iteración 3 — Presentación

*(se completa al construir la presentación con los resultados de CIW)*

- Prompt:
- Qué hizo el agente:
- Decisiones:
