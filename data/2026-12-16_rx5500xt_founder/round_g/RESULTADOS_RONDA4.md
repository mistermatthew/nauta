# RESULTADOS_RONDA4

Sello 20261216_0718. Una fila por carga; cifras en t/s (l = leer/prefill, e = escribir). e0 = e0r (mismo prompt x3). Base = media de las cargas de papel control.

## 1. Cifras por carga

| n | Config | Papel | l0 | e0r | l16 | e16 | l32 | e32 | VRAM max GiB | NO local max | estado |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | B0 | control | 138 | 13.71 | 122 | 11.51 | - | - | 6.53 | 0.54 | ok |
| 2 | NP | prueba | 135 | 12.91 | 120 | 10.61 | - | - | 6.53 | 0.44 | ok |
| 3 | B0_AA | aa | 136 | 13.58 | 121 | 11.83 | - | - | 6.53 | 0.54 | ok |
| 4 | NP | prueba | 137 | 13.71 | 122 | 11.40 | - | - | 6.53 | 0.44 | ok |

## 2. Cambio frente a la base (media de controles) y ruido real

| Metrica | Base (n controles) | Dispersion entre controles % | A/A cambio % | Ruido usado % |
|---|---|---|---|---|
| l0 | 138.30 (1) | 0.0 | 2.0 | 2.0 |
| e0 | 13.71 (1) | 0.0 | 0.9 | 1.5 |
| l16 | 121.58 (1) | 0.0 | 0.2 | 1.5 |
| e16 | 11.51 (1) | 0.0 | 2.7 | 2.7 |

| n | Config | l0 % | e0 % | l16 % | e16 % | l32 % | e32 % | veredicto por metrica |
|---|---|---|---|---|---|---|---|---|
| 2 | NP | -2.2 | -5.9 | -1.7 | -7.8 | - | - | l0 sin efecto, e0 real, l16 sin efecto, e16 real |
| 4 | NP | -0.7 | -0.0 | +0.6 | -1.0 | - | - | l0 sin efecto, e0 sin efecto, l16 sin efecto, e16 sin efecto |
| 3 | B0_AA | -2.0 | -0.9 | -0.2 | +2.7 | - | - | l0 sin efecto, e0 sin efecto, l16 sin efecto, e16 sin efecto |

## 3. Veredictos del prerregistro (plan_ronda4.json)

- **R4-2**: CUMPLE: ruido real carga a carga <= 3 % (e0r 0.9 %, e16 2.7 %, l16 0.2 %)
- **R4-1**: sin dato (HIB_N34 no midio e16)
- **R4-1-32K**: sin dato (falta e32 de HIB_N34 o de los B0)

## 4. VRAM a lo largo de la sesion (serie cada ~3 s en vram_NN_config.csv)

| n | Config | puntos | local proc. ini -> fin GiB | pendiente GiB/min | NO local ini -> fin (max) GiB | adaptador max GiB | compartida adapt. max GiB |
|---|---|---|---|---|---|---|---|
| 1 | B0 | 55 | 6.19 -> 4.42 | -0.4944 | 0.54 -> 0.54 (0.54) | 6.53 | 0.58 |
| 2 | NP | 60 | 6.19 -> 4.42 | -0.4650 | 0.44 -> 0.44 (0.44) | 6.53 | 0.48 |
| 3 | B0_AA | 53 | 6.19 -> 4.42 | -0.4868 | 0.54 -> 0.54 (0.54) | 6.53 | 0.58 |
| 4 | NP | 54 | 6.19 -> 4.42 | -0.4975 | 0.44 -> 0.44 (0.44) | 6.53 | 0.48 |

Veredicto de VRAM: sin crecimiento detectado en estas sesiones (pendiente < 0,02 GiB/min y < 0,15 GiB en total); la prueba larga de COLOCACION.md sigue pendiente.

