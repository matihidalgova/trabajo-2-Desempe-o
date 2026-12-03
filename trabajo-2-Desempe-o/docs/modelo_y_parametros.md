# Modelo y justificación de parámetros

Trabajo 2 · INFB8091 Desempeño de Sistemas · UTEM · Semestre 2-2026

Este documento explica **qué se modeló, por qué y de dónde sale cada número**. Todos los
valores están en `prt_sim/parametros.py`; si se cambia uno, se cambia ahí.

---

## 1. El problema real

Una **Planta de Revisión Técnica (PRT) Clase B** de Santiago revisa vehículos livianos.
La revisión es obligatoria y anual, y el mes depende del último dígito de la patente. En
la práctica la gente la deja para el final del mes, así que la última semana se llena. En
esos días hay filas largas, conductores que se van a otra planta y personal haciendo horas
extra.

Preguntas que responde el trabajo:

1. ¿Dónde está el cuello de botella y en qué horas?
2. ¿Cuánta demanda aguanta la planta antes de que el servicio se degrade?
3. ¿Qué mejoras convienen, operativa y económicamente?

## 2. El proceso y su red de colas

```
            ┌──────────────┐   ┌────────────────────┐   ┌──────────────────┐   ┌──────────────┐
llegadas ──►│ 1. Admisión  │──►│ 2. Est. A          │──►│ 3. Est. B (foso) │──►│ 4. Certifi-  │──► salida
(Poisson    │ y caja       │   │ instrumental       │   │ inspección visual│   │ cados        │
 por hora)  │ s = 2 (1 en  │   │ gases, luces,      │   │ inferior + cierre│   │ s = 1        │
            │ colación)    │   │ frenos, suspensión │   │ del informe      │   │              │
            └──────────────┘   │ s = 3 (1 por línea)│   │ s = 3, SIN COLA  │   └──────────────┘
                 ▲             └────────────────────┘   └──────────────────┘          ▲
                 │ abandono si el patio está lleno         (si el foso está ocupado,  │
                 └─ (baulking)                              el auto queda bloqueando  │
                                                            la Est. A)                │
 Mejora M2:  Admisión ──► 5. Área de reinspección visual (s = 1) ─────────────────────┘
```

* **4 colas en serie** (5 con la mejora M2) y **dos estaciones con s = 3**.
  Requisito: al menos 2 colas en serie y una con s ≥ 3.
* Cada **línea de revisión** tiene dos puestos en serie (Est. A y Est. B). El Decreto 156
  del MTT exige que la revisión se haga en líneas. Como entre los dos puestos no hay
  espacio, la Est. B tiene **capacidad de cola 0**. Si el foso está ocupado, el vehículo
  se queda en la Est. A, que tampoco puede recibir al siguiente: **bloqueo después del
  servicio**.

### Clases de vehículos (clientes de CIW)

| Clase | Qué es | Ruta |
|---|---|---|
| `Primera` | primera revisión, llega sin hora | 1 → 2 → 3 → 4 |
| `PrimeraReserva` | primera revisión con hora reservada y prepagada (mejora M1) | 1 → 2 → 3 → 4 |
| `ReinspLinea` | reinspección de un rechazo que necesita la línea | 1 → 2 → 3 → 4 |
| `ReinspVisual` | reinspección de un rechazo **solo visual** | hoy 1 → 2 → 3 → 4; con M2: 1 → 5 → 4 |

### Por qué no se resuelve con las fórmulas del ramo

| Característica del modelo | Por qué rompe M/M/s y Jackson |
|---|---|
| Llegadas Poisson **no homogéneas** (tasa distinta cada hora) | no hay estado estacionario. En la punta λ supera s·μ por unas horas y después baja |
| Tiempos de servicio **lognormales** (CV 0,3–0,4) | no son exponenciales |
| **Bloqueo** entre la Est. A y la Est. B (cola 0) | la red deja de tener forma producto |
| **Abandono** (baulking) que depende del largo de la fila | λ efectiva depende del estado del sistema |
| **4 clases** con tiempos y rutas distintas | multiclase |
| **Turnos** (colación en caja, refuerzo part-time) con `ciw.Schedule` | s(t) varía en el día |
| **Jornada finita** (portón cierra a las 17:00 y la planta se vacía) | horizonte finito: interesa el transitorio |

El archivo `resultados/formula_vs_simulacion.csv` compara la espera de cada estación según
M/M/s (con la λ promedio del día) y según la simulación. La fórmula **se equivoca en ambos
sentidos**:

* En la línea **subestima** la espera, porque no ve la punta de la mañana ni el bloqueo.
* En certificados la **sobrestima**, porque la línea entrega los autos más regularmente
  que un proceso de Poisson.

---

## 3. Parámetros de entrada y su justificación

Unidad de tiempo: **minutos**; t = 0 son las 08:00.

### 3.1 Horario

| Parámetro | Valor | Justificación |
|---|---|---|
| Atención | 08:00–17:00 (t = 0 a 540) | horario típico de plantas Clase B de lunes a viernes |
| Jornada del personal | 08:00–17:00 con 45 min de colación | da 41,25 h por semana, bajo el máximo de **42 h** vigente desde el 26-04-2026 (Ley 21.561) |
| Horas extra | desde las 17:00 hasta que sale el último auto | se paga sueldo × 0,0083333 × 1,5, el factor de la Dirección del Trabajo para 42 h con recargo del 50 % (art. 32 del Código del Trabajo) |
| Horizonte simulado | 1.440 min | el día completo, para que la planta se vacíe |

### 3.2 Demanda (λ)

| Parámetro | Valor | Justificación |
|---|---|---|
| Primeras revisiones, día normal | **165 veh/día** | una planta promedio atiende ~285 vehículos al día (El Mercurio/Emol, jun-2026); la nuestra es **mediana, de 3 líneas** |
| Tasa de rechazo en primera revisión | **25 %** | cifra nacional citada por la prensa (2026) |
| Rechazados que vuelven a la misma planta | **85 %** | supuesto: tienen 15 días para volver con tarifa rebajada (art. 10 DTO 156) |
| Rechazos solo visuales | **60 %** | según el MTT, luces, neumáticos y parabrisas explican el 60 % de los rechazos |
| Reinspecciones resultantes | 165 × 0,25 × 0,85 ≈ **35 veh/día** | 60 % visuales y 40 % de línea |
| Perfil horario (08 a 17 h) | 0,75 · 1,30 · 1,45 · 1,35 · 1,05 · 0,70 · 0,85 · 0,95 · 0,60 | punta de media mañana, valle a la hora de almuerzo y repunte en la tarde. Promedio = 1 (no cambia el total del día) |
| Día peak | **× 1,30** | última semana del mes, por la concentración de demanda que produce el calendario por dígito de patente |
| Mes tipo | 16 días normales + 6 peak | 22 días hábiles |
| Reserva online (M1) | 40 % de las primeras revisiones, repartidas en forma pareja | el portal oficial de PRT ya publica plantas con reserva de hora |

**Proceso de llegada:** `ciw.dists.PoissonIntervals`, con una tasa distinta por cada hora.
Las llegadas de cada hora siguen un Poisson y su ubicación dentro de la hora es uniforme.

### 3.3 Tiempos de servicio (μ = 1 / media) — Lognormal(media, CV)

| Estación | Primera | Reserva | Reinsp. línea | Reinsp. visual | Justificación |
|---|---|---|---|---|---|
| Admisión y caja | 3,0 (0,40) | 1,5 (0,40) | 2,0 (0,40) | 2,0 (0,40) | revisar permiso de circulación, certificado anterior y de gases, y cobrar. Con reserva ya está pagado |
| Est. A instrumental | 6,5 (0,30) | 6,5 | 3,5 (0,40) | 1,5 (0,40) | analizador de gases, luces, frenómetro, banco de suspensión, alineación. En la reinspección solo se repite lo rechazado |
| Est. B foso | 6,0 (0,35) | 6,0 | 3,0 (0,40) | 3,5 (0,40) | inspección visual inferior y cierre del informe en el sistema del MTT |
| Certificados | 2,2 (0,40) | 2,2 | 2,0 (0,40) | 2,0 (0,40) | imprimir el certificado y el sello, o entregar el informe de rechazo |
| Área visual (M2) | – | – | – | 4,0 (0,35) | se verifica solo el defecto visual, en un área demarcada (art. 10 DTO 156, inciso 3°) |

* El tiempo neto en la línea queda en unos **12,5 min por auto liviano**, con
  **≈ 28 veh/h de capacidad nominal** en 3 líneas.
* Se usa la **lognormal** porque los tiempos de una tarea manual son positivos y asimétricos
  (algunos autos tardan mucho más). Con CV < 1 son más regulares que la exponencial.
* Estos tiempos son **supuestos razonados**, no cronometrados. Por eso hay un
  **análisis de sensibilidad** de ±15 % (`resultados/sensibilidad.csv`). Si se mide en
  terreno, basta con cambiar `TIEMPOS_SERVICIO`.

### 3.4 Servidores (s) y turnos

| Estación | Situación actual | Mejoras |
|---|---|---|
| Admisión | 2 cajas; 1 entre 13:00 y 14:00 (colación por turnos), con `ciw.Schedule` | igual |
| Est. A / Est. B | 3 líneas (s = 3 cada una) | M3: 4 líneas |
| Certificados | 1 puesto | M4: 2 puestos de 09:00 a 14:00 (refuerzo part-time), con `ciw.Schedule` |
| Área visual | – | M2: 1 inspector |

Un inspector de relevo cubre las colaciones de las líneas, por lo que la línea opera con
capacidad constante.

> Nota sobre `ciw.Schedule` sin preempción: en cada cambio de turno CIW deja terminar el
> servicio en curso a los servidores que salen y agrega de inmediato los del nuevo turno.
> Durante unos pocos minutos puede haber un servidor "de más". En Admisión y Certificados
> el efecto es despreciable, y en la línea no hay cambios de turno.

### 3.5 Abandono por patio lleno (baulking)

Quien llega sin hora ve los autos del patio: los que están en Admisión más los que esperan
línea.

* Con **12 o menos** (≈ 30 min de espera) nadie se va.
* Entre 12 y 30 la probabilidad de irse crece en forma lineal hasta 75 %.
* Con **30 autos** el patio está lleno y el guardia cierra el acceso (probabilidad 1).

Quien tiene hora reservada no se va. Se implementa con `baulking_functions`: CIW le pasa a
la función el estado completo de la simulación.

---

## 4. Modelo económico (factibilidad del negocio)

| Ítem | Valor | Fuente / supuesto |
|---|---|---|
| Precio primera revisión (TB1) | **$17.500** | promedio de las plantas de Santiago, listado oficial (ago-2026), rango $12.700 a $23.250 |
| IVA | 19 % descontado del precio | supuesto conservador |
| Reinspección | 40 % gratis y 60 % al 50 % → **$5.250 en promedio** | art. 10 DTO 156: gratuita en ciertos casos dentro de 15 días; tarifa rebajada en los demás |
| Inspector técnico | $950.000 bruto | sueldo promedio de "inspector" en Chile (Chiletrabajos, jul-2026: $958.958) |
| Cajero / administrativo / guardia / jefe de planta | $650.000 / $700.000 / $600.000 / $2.000.000 | supuestos de mercado |
| Costo empleador | + 7 % | cotizaciones de cargo del empleador (aprox.) |
| Dotación actual | 7 inspectores (2 por línea + relevo), 2 cajeros, 1 administrativo, 1 jefe, 1 guardia | – |
| Inversión de la planta | **UF 40.000**, anualidad 10 años al 8 % | El Mercurio: la inversión va de UF 40.000 a 235.000 por planta, y las concesiones duran 10 años |
| Arriendo terreno + galpón | UF 150/mes | supuesto |
| Opex fijo | $5,5 MM/mes | energía, calibración, software MTT, seguros, aseo |
| Costo variable | $350/vehículo + 1,5 % comisión de pago | formularios, certificado, adhesivo, insumos |
| UF | $41.475 | promedio de diciembre de 2026 |

**Mejoras:**

| Mejora | Costo |
|---|---|
| M1 reserva online | plataforma de $400.000/mes |
| M2 área visual | +1 inspector y demarcación de $1,2 MM (12 meses) |
| M3 4ª línea | UF 6.000, anualidad 8 años al 8 %, + 2 inspectores |
| M4 refuerzo certificados | ½ jornada de administrativo y equipo de $1 MM (24 meses) |

**Ingresos:** se calculan con la **demanda esperada** del día y la **tasa de abandono
simulada** (estimador de razón). Así la comparación entre escenarios no depende de cuántos
autos llegaron por azar en una réplica. Solo se pierde la primera revisión de quien se va:
el rechazado vuelve otro día dentro de sus 15 días.

---

## 5. Indicadores (salidas)

Por estación y para el sistema completo:

* **λ**: llegadas por hora.
* **ρ**: minutos de servicio sobre minutos-servidor disponibles en [0, T_fin].
* **Ocupación**: lo mismo que ρ, pero sumando el tiempo bloqueado.
* **Wq, W**: espera en cola y tiempo total. Se reporta la media y el percentil 90.
* **Lq, L**: promedio en el tiempo; equivale a la suma de tiempos dividida por T_fin (ley de Little).
* **Abandono**, **atendidos/día**, **horas extra** y **% de autos que salen en ≤ 60 min**.

Además, perfiles por hora de ocupación y de cola.

**Nivel de servicio exigido** (se evalúa en los días peak): **W ≤ 60 min** y
**abandono ≤ 5 %**. Se recomienda el escenario de **mayor utilidad que cumple** ese nivel.

## 6. Diseño experimental

* **Simulación de horizonte finito**: cada réplica es un día que parte vacío, así que no
  hay período de calentamiento.
* **40 réplicas** por escenario y tipo de día, y 25 en las pruebas de carga, la
  sensibilidad y el crecimiento. Se reporta la media con **IC 95 %** (t de Student).
* **Números aleatorios comunes**: la réplica r usa la misma semilla en todos los
  escenarios, para que las diferencias se deban a las decisiones y no al azar.
* **Verificación**: un M/M/3 simulado en CIW se compara con Erlang C
  (`resultados/validacion_mm3.csv`).
* **Pruebas de carga**: la demanda se multiplica por 0,8 a 2,2. La **capacidad sostenible**
  es la mayor demanda que cumple el nivel de servicio.

## 7. Fuentes

* Precios de la revisión técnica 2026 en Santiago (listado oficial PRT, vía PracticaTest):
  https://practicatest.cl/blog/tramites-y-renovaciones/valores-revision-tecnica-santiago
* El negocio de las plantas de revisión técnica, El Mercurio/Emol (04-06-2026):
  https://www.emol.com/noticias/Economia/2026/06/04/1201829/planta-de-revision-tecnica.html
* Tasa de rechazo ~25 %: https://portalinnova.cl/?p=205448
* 60 % de los rechazos por aspectos visuales (MTT):
  https://www.unidadcreditos.cl/post/como-evitar-rechazos-en-revision-tecnica-segundo-semestre
* Art. 10 del DTO 156 (MTT), reinspección: https://iura.cl/dto-156-mtt/10
* Calendario por dígito de patente: https://www.24horas.cl/te-sirve/revision-tecnica-conoce-cuando-debes-llevar-tu-vehiculo-segun-tu-patente
* Jornada de 42 h y horas extra: https://www.buk.cl/novedades/finanzas/horas-extraordinarias-y-recargos-en-chile-2026
* Sueldo de inspector: https://www.chiletrabajos.cl/sueldos/inspector
* Valor UF diciembre 2026: https://www.uf-hoy.com/valor-uf-diciembre-2026.html
* CIW: https://github.com/CiwPython/Ciw
