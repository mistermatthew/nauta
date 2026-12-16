# RESULTADOS_RONDA4

Sello 20261216_0741. Una fila por carga; cifras en t/s (l = leer/prefill, e = escribir). e0 = e0r (mismo prompt x3). Base = media de las cargas de papel control.

## 1. Cifras por carga

| n | Config | Papel | l0 | e0r | l16 | e16 | l32 | e32 | VRAM max GiB | NO local max | estado |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | UB1K | prueba | 152 | 16.01 | 185 | 12.94 | - | - | 7.02 | 0.86 | FALTA DE MEMORIA |
| 2 | B0 | control | 136 | 14.17 | 122 | 11.68 | - | - | 6.53 | 0.54 | ok |

## 2. Cambio frente a la base (media de controles) y ruido real

| Metrica | Base (n controles) | Dispersion entre controles % | A/A cambio % | Ruido usado % |
|---|---|---|---|---|
| l0 | 136.37 (1) | 0.0 | - | 1.5 |
| e0 | 14.17 (1) | 0.0 | - | 1.5 |
| l16 | 121.79 (1) | 0.0 | - | 1.5 |
| e16 | 11.68 (1) | 0.0 | - | 1.5 |

| n | Config | l0 % | e0 % | l16 % | e16 % | l32 % | e32 % | veredicto por metrica |
|---|---|---|---|---|---|---|---|---|

## 3. Veredictos del prerregistro (plan_ronda4.json)

- **R4-2**: sin dato (falta la carga A/A)
- **R4-1**: sin dato (HIB_N34 no midio e16)
- **R4-1-32K**: sin dato (falta e32 de HIB_N34 o de los B0)

## 4. VRAM a lo largo de la sesion (serie cada ~3 s en vram_NN_config.csv)

| n | Config | puntos | local proc. ini -> fin GiB | pendiente GiB/min | NO local ini -> fin (max) GiB | adaptador max GiB | compartida adapt. max GiB |
|---|---|---|---|---|---|---|---|
| 2 | B0 | 52 | 6.19 -> 4.42 | -0.5026 | 0.54 -> 0.54 (0.54) | 6.53 | 0.58 |

Veredicto de VRAM: sin crecimiento detectado en estas sesiones (pendiente < 0,02 GiB/min y < 0,15 GiB en total); la prueba larga de COLOCACION.md sigue pendiente.

