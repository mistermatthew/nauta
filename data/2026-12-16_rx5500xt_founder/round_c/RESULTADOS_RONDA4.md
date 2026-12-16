# RESULTADOS_RONDA4

Sello 20261216_0513. Una fila por carga; cifras en t/s (l = leer/prefill, e = escribir). e0 = e0r (mismo prompt x3). Base = media de las cargas de papel control.

## 1. Cifras por carga

| n | Config | Papel | l0 | e0r | l16 | e16 | l32 | e32 | VRAM max GiB | NO local max | estado |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | B0 | control | 138 | 14.20 | 123 | 11.89 | - | - | 6.54 | 0.54 | ok |
| 2 | KQ | prueba | 147 | 14.86 | 134 | 12.58 | - | - | 6.52 | 0.55 | ok |
| 3 | B0_AA | aa | 138 | 14.32 | 123 | 11.87 | - | - | 6.54 | 0.54 | ok |
| 4 | KQ | prueba | 147 | 15.42 | 134 | 12.40 | - | - | 6.52 | 0.55 | ok |
| 5 | B0 | control | 139 | 14.27 | 119 | 10.35 | - | - | 6.54 | 0.54 | ok |

## 2. Cambio frente a la base (media de controles) y ruido real

| Metrica | Base (n controles) | Dispersion entre controles % | A/A cambio % | Ruido usado % |
|---|---|---|---|---|
| l0 | 138.36 (2) | 0.2 | 0.1 | 1.5 |
| e0 | 14.24 (2) | 0.3 | 0.6 | 1.5 |
| l16 | 121.16 (2) | 2.0 | 1.2 | 2.0 |
| e16 | 11.12 (2) | 9.8 | 6.7 | 9.8 |

| n | Config | l0 % | e0 % | l16 % | e16 % | l32 % | e32 % | veredicto por metrica |
|---|---|---|---|---|---|---|---|---|
| 2 | KQ | +6.0 | +4.4 | +10.7 | +13.1 | - | - | l0 real, e0 real, l16 real, e16 sin efecto |
| 4 | KQ | +6.3 | +8.3 | +10.8 | +11.5 | - | - | l0 real, e0 real, l16 real, e16 sin efecto |
| 3 | B0_AA | +0.1 | +0.6 | +1.2 | +6.7 | - | - | l0 sin efecto, e0 sin efecto, l16 sin efecto, e16 sin efecto |

## 3. Veredictos del prerregistro (plan_ronda4.json)

- **R4-2**: FRACASO: el ruido real supera el declarado (e0r 0.6 %, e16 6.7 %, l16 1.2 %): los efectos de rondas 2-3 menores que 2 x este valor pasan a «sin efecto»
- **R4-1**: sin dato (HIB_N34 no midio e16)
- **R4-1-32K**: sin dato (falta e32 de HIB_N34 o de los B0)

## 4. VRAM a lo largo de la sesion (serie cada ~3 s en vram_NN_config.csv)

| n | Config | puntos | local proc. ini -> fin GiB | pendiente GiB/min | NO local ini -> fin (max) GiB | adaptador max GiB | compartida adapt. max GiB |
|---|---|---|---|---|---|---|---|
| 1 | B0 | 54 | 6.19 -> 4.42 | -0.4963 | 0.54 -> 0.54 (0.54) | 6.54 | 0.58 |
| 2 | KQ | 50 | 6.17 -> 4.41 | -0.5602 | 0.54 -> 0.55 (0.55) | 6.52 | 0.58 |
| 3 | B0_AA | 53 | 6.19 -> 4.42 | -0.5110 | 0.54 -> 0.54 (0.54) | 6.54 | 0.58 |
| 4 | KQ | 49 | 6.17 -> 4.41 | -0.5611 | 0.54 -> 0.55 (0.55) | 6.52 | 0.58 |
| 5 | B0 | 57 | 6.19 -> 4.42 | -0.5034 | 0.54 -> 0.54 (0.54) | 6.54 | 0.58 |

Veredicto de VRAM: sin crecimiento detectado en estas sesiones (pendiente < 0,02 GiB/min y < 0,15 GiB en total); la prueba larga de COLOCACION.md sigue pendiente.

