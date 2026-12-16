# RESULTADOS_RONDA4

Sello 20261216_0541. Una fila por carga; cifras en t/s (l = leer/prefill, e = escribir). e0 = e0r (mismo prompt x3). Base = media de las cargas de papel control.

## 1. Cifras por carga

| n | Config | Papel | l0 | e0r | l16 | e16 | l32 | e32 | VRAM max GiB | NO local max | estado |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | B4K | control | 139 | 14.23 | 122 | 11.82 | 108 | 9.96 | 6.53 | 0.55 | ok |
| 2 | M2LW1 | prueba | 135 | 14.08 | 165 | 11.75 | 129 | 10.48 | 7.17 | 0.84 | ok |
| 3 | B4K_AA | aa | 138 | 14.29 | 123 | 9.78 | 108 | 10.57 | 6.54 | 0.55 | ok |
| 4 | M2LW1 | prueba | 138 | 14.18 | 170 | 11.80 | 133 | 10.45 | 7.17 | 0.84 | ok |
| 5 | B4K | control | 138 | 14.31 | 123 | 11.77 | 109 | 10.23 | 6.54 | 0.55 | ok |

## 2. Cambio frente a la base (media de controles) y ruido real

| Metrica | Base (n controles) | Dispersion entre controles % | A/A cambio % | Ruido usado % |
|---|---|---|---|---|
| l0 | 138.37 (2) | 0.3 | 0.5 | 1.5 |
| e0 | 14.27 (2) | 0.4 | 0.2 | 1.5 |
| l16 | 122.35 (2) | 0.7 | 0.4 | 1.5 |
| e16 | 11.79 (2) | 0.3 | 17.1 | 17.1 |
| l32 | 108.29 (2) | 0.7 | 0.4 | 1.5 |
| e32 | 10.10 (2) | 1.9 | 4.7 | 4.7 |

| n | Config | l0 % | e0 % | l16 % | e16 % | l32 % | e32 % | veredicto por metrica |
|---|---|---|---|---|---|---|---|---|
| 2 | M2LW1 | -2.1 | -1.3 | +34.6 | -0.4 | +18.7 | +3.8 | l0 sin efecto, e0 sin efecto, l16 real, e16 sin efecto, l32 real, e32 sin efecto |
| 4 | M2LW1 | -0.1 | -0.6 | +39.0 | +0.1 | +22.7 | +3.5 | l0 sin efecto, e0 sin efecto, l16 real, e16 sin efecto, l32 real, e32 sin efecto |
| 3 | B4K_AA | -0.5 | +0.2 | +0.4 | -17.1 | -0.4 | +4.7 | l0 sin efecto, e0 sin efecto, l16 sin efecto, e16 sin efecto, l32 sin efecto, e32 sin efecto |

## 3. Veredictos del prerregistro (plan_ronda4.json)

- **R4-2**: FRACASO: el ruido real supera el declarado (e0r 0.2 %, e16 17.1 %, l16 0.4 %): los efectos de rondas 2-3 menores que 2 x este valor pasan a «sin efecto»
- **R4-1**: sin dato (HIB_N34 no midio e16)
- **R4-1-32K**: sin dato (falta e32 de HIB_N34 o de los B0)

## 4. VRAM a lo largo de la sesion (serie cada ~3 s en vram_NN_config.csv)

| n | Config | puntos | local proc. ini -> fin GiB | pendiente GiB/min | NO local ini -> fin (max) GiB | adaptador max GiB | compartida adapt. max GiB |
|---|---|---|---|---|---|---|---|
| 1 | B4K | 90 | 6.19 -> 5.03 | -0.2246 | 0.54 -> 0.55 (0.55) | 6.53 | 0.58 |
| 2 | M2LW1 | 81 | 6.19 -> 5.67 | -0.1591 | 0.54 -> 0.84 (0.84) | 7.17 | 0.87 |
| 3 | B4K_AA | 92 | 6.19 -> 5.03 | -0.2108 | 0.54 -> 0.55 (0.55) | 6.54 | 0.59 |
| 4 | M2LW1 | 79 | 6.19 -> 5.67 | -0.1694 | 0.54 -> 0.84 (0.84) | 7.17 | 0.87 |
| 5 | B4K | 89 | 6.19 -> 5.03 | -0.2177 | 0.54 -> 0.55 (0.55) | 6.54 | 0.58 |

Veredicto de VRAM: sin crecimiento detectado en estas sesiones (pendiente < 0,02 GiB/min y < 0,15 GiB en total); la prueba larga de COLOCACION.md sigue pendiente.

