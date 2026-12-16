# RESULTADOS_RONDA4

Sello 20261216_0624. Una fila por carga; cifras en t/s (l = leer/prefill, e = escribir). e0 = e0r (mismo prompt x3). Base = media de las cargas de papel control.

## 1. Cifras por carga

| n | Config | Papel | l0 | e0r | l16 | e16 | l32 | e32 | VRAM max GiB | NO local max | estado |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | B4K1K | control | 156 | 16.04 | 186 | 13.31 | - | - | 7.02 | 0.86 | FALTA DE MEMORIA |
| 2 | M2LW1_1K | prueba | 155 | 16.15 | 200 | 13.30 | - | - | 7.54 | 1.11 | FALTA DE MEMORIA |
| 3 | B4K1K_AA | aa | 155 | 16.30 | 186 | 13.23 | - | - | 7.02 | 0.86 | FALTA DE MEMORIA |
| 4 | M2LW1_1K | prueba | 151 | 16.19 | 200 | 13.18 | - | - | 7.54 | 1.11 | FALTA DE MEMORIA |
| 5 | B4K1K | control | 155 | 15.94 | 186 | 13.26 | - | - | 7.02 | 0.86 | FALTA DE MEMORIA |

## 2. Cambio frente a la base (media de controles) y ruido real

| Metrica | Base (n controles) | Dispersion entre controles % | A/A cambio % | Ruido usado % |
|---|---|---|---|---|

| n | Config | l0 % | e0 % | l16 % | e16 % | l32 % | e32 % | veredicto por metrica |
|---|---|---|---|---|---|---|---|---|

## 3. Veredictos del prerregistro (plan_ronda4.json)

- **R4-2**: sin dato (falta la carga A/A)
- **R4-1**: sin dato (HIB_N34 no midio e16)
- **R4-1-32K**: sin dato (falta e32 de HIB_N34 o de los B0)

## 4. VRAM a lo largo de la sesion (serie cada ~3 s en vram_NN_config.csv)

| n | Config | puntos | local proc. ini -> fin GiB | pendiente GiB/min | NO local ini -> fin (max) GiB | adaptador max GiB | compartida adapt. max GiB |
|---|---|---|---|---|---|---|---|

Veredicto de VRAM: sin crecimiento detectado en estas sesiones (pendiente < 0,02 GiB/min y < 0,15 GiB en total); la prueba larga de COLOCACION.md sigue pendiente.

