# RESULTADOS_RONDA4

Sello 20261216_0346. Una fila por carga; cifras en t/s (l = leer/prefill, e = escribir). e0 = e0r (mismo prompt x3). Base = media de las cargas de papel control.

## 1. Cifras por carga

| n | Config | Papel | l0 | e0r | l16 | e16 | l32 | e32 | VRAM max GiB | NO local max | estado |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | B0 | control | 125 | 12.79 | 118 | 10.97 | - | - | 6.54 | 0.54 | ok |
| 2 | FUS0 | prueba | 137 | 14.10 | 122 | 11.87 | - | - | 6.54 | 0.54 | ok |
| 3 | M1 | prueba | 127 | 14.48 | 120 | 12.20 | - | - | 6.58 | 0.99 | ok |
| 4 | B0_AA | aa | 137 | 14.24 | 123 | 11.77 | - | - | 6.54 | 0.54 | ok |
| 5 | M1 | prueba | 125 | 14.27 | 122 | 12.29 | - | - | 6.58 | 0.99 | ok |
| 6 | FUS0 | prueba | 136 | 14.09 | 122 | 11.26 | - | - | 6.54 | 0.54 | ok |
| 7 | B0 | control | 138 | 14.09 | 122 | 11.85 | - | - | 6.54 | 0.54 | ok |

## 2. Cambio frente a la base (media de controles) y ruido real

| Metrica | Base (n controles) | Dispersion entre controles % | A/A cambio % | Ruido usado % |
|---|---|---|---|---|
| l0 | 131.60 (2) | 6.7 | 4.2 | 6.7 |
| e0 | 13.44 (2) | 6.8 | 6.0 | 6.8 |
| l16 | 119.91 (2) | 2.1 | 2.3 | 2.3 |
| e16 | 11.41 (2) | 5.5 | 3.1 | 5.5 |

| n | Config | l0 % | e0 % | l16 % | e16 % | l32 % | e32 % | veredicto por metrica |
|---|---|---|---|---|---|---|---|---|
| 2 | FUS0 | +3.8 | +4.9 | +1.8 | +4.1 | - | - | l0 sin efecto, e0 sin efecto, l16 sin efecto, e16 sin efecto |
| 3 | M1 | -3.4 | +7.7 | +0.2 | +6.9 | - | - | l0 sin efecto, e0 sin efecto, l16 sin efecto, e16 sin efecto |
| 5 | M1 | -5.2 | +6.2 | +2.0 | +7.7 | - | - | l0 sin efecto, e0 sin efecto, l16 sin efecto, e16 sin efecto |
| 6 | FUS0 | +3.2 | +4.8 | +2.0 | -1.3 | - | - | l0 sin efecto, e0 sin efecto, l16 sin efecto, e16 sin efecto |
| 4 | B0_AA | +4.2 | +6.0 | +2.3 | +3.1 | - | - | l0 sin efecto, e0 sin efecto, l16 sin efecto, e16 sin efecto |

## 3. Veredictos del prerregistro (plan_ronda4.json)

- **R4-2**: FRACASO: el ruido real supera el declarado (e0r 6.0 %, e16 3.1 %, l16 2.3 %): los efectos de rondas 2-3 menores que 2 x este valor pasan a «sin efecto»
- **R4-1**: sin dato (HIB_N34 no midio e16)
- **R4-1-32K**: sin dato (falta e32 de HIB_N34 o de los B0)

## 4. VRAM a lo largo de la sesion (serie cada ~3 s en vram_NN_config.csv)

| n | Config | puntos | local proc. ini -> fin GiB | pendiente GiB/min | NO local ini -> fin (max) GiB | adaptador max GiB | compartida adapt. max GiB |
|---|---|---|---|---|---|---|---|
| 1 | B0 | 58 | 6.19 -> 4.42 | -0.4557 | 0.54 -> 0.54 (0.54) | 6.54 | 0.59 |
| 2 | FUS0 | 54 | 6.19 -> 4.42 | -0.4971 | 0.54 -> 0.54 (0.54) | 6.54 | 0.59 |
| 3 | M1 | 58 | 6.19 -> 4.44 | -0.4701 | 0.62 -> 0.64 (0.99) | 6.58 | 1.03 |
| 4 | B0_AA | 53 | 6.19 -> 4.42 | -0.4967 | 0.54 -> 0.54 (0.54) | 6.54 | 0.58 |
| 5 | M1 | 55 | 6.19 -> 4.44 | -0.4832 | 0.62 -> 0.64 (0.99) | 6.58 | 1.02 |
| 6 | FUS0 | 56 | 6.19 -> 4.42 | -0.4969 | 0.54 -> 0.54 (0.54) | 6.54 | 0.59 |
| 7 | B0 | 53 | 6.19 -> 4.42 | -0.4982 | 0.54 -> 0.54 (0.54) | 6.54 | 0.58 |

Veredicto de VRAM: sin crecimiento detectado en estas sesiones (pendiente < 0,02 GiB/min y < 0,15 GiB en total); la prueba larga de COLOCACION.md sigue pendiente.

