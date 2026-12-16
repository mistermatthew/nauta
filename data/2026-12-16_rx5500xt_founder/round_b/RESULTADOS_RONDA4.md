# RESULTADOS_RONDA4

Sello 20261216_0425. Una fila por carga; cifras en t/s (l = leer/prefill, e = escribir). e0 = e0r (mismo prompt x3). Base = media de las cargas de papel control.

## 1. Cifras por carga

| n | Config | Papel | l0 | e0r | l16 | e16 | l32 | e32 | VRAM max GiB | NO local max | estado |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | B4K | control | 138 | 14.28 | 123 | 11.72 | - | - | 6.54 | 0.54 | ok |
| 2 | M2LW1 | prueba | 138 | 14.21 | 171 | 11.79 | - | - | 7.18 | 0.76 | ok |
| 3 | B4K_AA | aa | 138 | 14.29 | 123 | 11.23 | - | - | 6.54 | 0.54 | ok |
| 4 | M2LW4 | prueba | 139 | 14.28 | 133 | 11.75 | - | - | 7.59 | 1.78 | ok |
| 5 | M2LW1 | prueba | 138 | 14.16 | 169 | 11.84 | - | - | 7.18 | 0.76 | ok |
| 6 | B4K | control | 138 | 13.84 | 121 | 11.88 | - | - | 6.55 | 0.54 | ok |

## 2. Cambio frente a la base (media de controles) y ruido real

| Metrica | Base (n controles) | Dispersion entre controles % | A/A cambio % | Ruido usado % |
|---|---|---|---|---|
| l0 | 138.24 (2) | 0.1 | 0.1 | 1.5 |
| e0 | 14.06 (2) | 2.2 | 1.6 | 2.2 |
| l16 | 121.85 (2) | 1.2 | 1.3 | 1.5 |
| e16 | 11.80 (2) | 0.9 | 4.8 | 4.8 |

| n | Config | l0 % | e0 % | l16 % | e16 % | l32 % | e32 % | veredicto por metrica |
|---|---|---|---|---|---|---|---|---|
| 2 | M2LW1 | -0.3 | +1.1 | +40.1 | -0.1 | - | - | l0 sin efecto, e0 sin efecto, l16 real, e16 sin efecto |
| 4 | M2LW4 | +0.2 | +1.5 | +8.9 | -0.4 | - | - | l0 sin efecto, e0 sin efecto, l16 real, e16 sin efecto |
| 5 | M2LW1 | -0.3 | +0.7 | +38.7 | +0.3 | - | - | l0 sin efecto, e0 sin efecto, l16 real, e16 sin efecto |
| 3 | B4K_AA | +0.1 | +1.6 | +1.3 | -4.8 | - | - | l0 sin efecto, e0 sin efecto, l16 sin efecto, e16 sin efecto |

## 3. Veredictos del prerregistro (plan_ronda4.json)

- **R4-2**: FRACASO: el ruido real supera el declarado (e0r 1.6 %, e16 4.8 %, l16 1.3 %): los efectos de rondas 2-3 menores que 2 x este valor pasan a «sin efecto»
- **R4-1**: sin dato (HIB_N34 no midio e16)
- **R4-1-32K**: sin dato (falta e32 de HIB_N34 o de los B0)

## 4. VRAM a lo largo de la sesion (serie cada ~3 s en vram_NN_config.csv)

| n | Config | puntos | local proc. ini -> fin GiB | pendiente GiB/min | NO local ini -> fin (max) GiB | adaptador max GiB | compartida adapt. max GiB |
|---|---|---|---|---|---|---|---|
| 1 | B4K | 54 | 6.19 -> 4.42 | -0.4962 | 0.54 -> 0.54 (0.54) | 6.54 | 0.58 |
| 2 | M2LW1 | 50 | 6.19 -> 5.06 | -0.3209 | 0.54 -> 0.76 (0.76) | 7.18 | 0.80 |
| 3 | B4K_AA | 55 | 6.19 -> 4.42 | -0.4788 | 0.54 -> 0.54 (0.54) | 6.54 | 0.58 |
| 4 | M2LW4 | 53 | 6.19 -> 6.61 | +0.1338 | 0.54 -> 0.67 (1.78) | 7.59 | 1.81 |
| 5 | M2LW1 | 48 | 6.19 -> 5.06 | -0.3345 | 0.54 -> 0.76 (0.76) | 7.18 | 0.80 |
| 6 | B4K | 54 | 6.19 -> 4.42 | -0.4971 | 0.54 -> 0.54 (0.54) | 6.55 | 0.58 |

Veredicto de VRAM: LA MEMORIA CRECE EN SESION (pendiente >= 0,02 GiB/min o > 0,15 GiB en total): subir el margen de la guarda.

