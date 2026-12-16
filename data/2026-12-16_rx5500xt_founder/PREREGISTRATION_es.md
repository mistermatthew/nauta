# F12 · Ronda 1 · Prerregistro (escrito el 16-dic-2026, 03:30, ANTES de medir nada)

Fuente de las hipótesis: `investigacion\HIPOTESIS_PROPUESTAS.md` (fase 1). Presupuesto vigente: `PRESUPUESTO.md` v0 con las correcciones R1-R9 de la fase 1 (resumen en `PRESUPUESTO.md` §6).
Instrumentos:
- escribir y leer: `mejor_agente\turbo_11dic\cola4.ps1` + `analizar_ronda4.py` (e0r, e16, l0, l16; mismo prompt; ruido ≤ 1,5 %; A/A ≤ 0,7 % [MED, 13-dic]);
- exactitud: `F2_expertos\e9_kld.py` frente a motor-0.
Base: `~/llama-cpp-motor-0` (b12973 oficial). Base de lectura vigente [MED cola4 13-dic]: l0 = 139-140, l16 = 121-122 t/s; e0r = 14,26-14,41 t/s.

## Decisión de método: parche sobre b12973 (no cabeza del PR contra su base)
- Cada PR se aplica como diff sobre b12973: `git apply --check` limpio para los dos el 16-dic. Así cambia **una sola variable** frente a motor-0, y el control es el mismo para toda la ronda.
- **Riesgo:** dependencias no textuales con commits posteriores a b12973. Se controla así:
  - la compilación de CI debe pasar;
  - la línea de activación debe aparecer en el registro;
  - la KL frente a motor-0 debe estar dentro del A/A, salvo cambios inexactos declarados.
- Si un parche falla por esto, se repite con la cabeza del PR contra su base de fusión.

## E-M1 · Radiografía (D1, pasos 1-3, + D2): solo variables de entorno, sin compilar
- **Pregunta:** ¿cómo se reparten los ~49 ms que no dependen de k entre la tarjeta (M-A) y las transiciones (M-B)?
- **Predicción:**
  - con `GGML_VK_PERF_LOGGER_CONCURRENT=1`, la GPU ocupa **22-30 ms** por token;
  - el hueco (pared − GPU − expertos ~20 ms) es de **13-24 ms**, en ~76 transiciones por token (`GGML_SCHED_DEBUG=2`).
- **Fracaso:**
  - GPU concurrente ≥ 31 ms ⇒ manda M-A (núcleos y fusiones);
  - hueco < 8 ms ⇒ M-B no es la parte grande (bajan H01, H02, H12 y H14).
- **D2:** `GGML_VK_DISABLE_FUSION=1` en cola4 (`B0, FUS0, B0_AA, FUS0, B0`).
  - ≥ 3 % peor ⇒ la GPU está limitada por lanzamientos;
  - |Δ| < 1,5 % ⇒ no;
  - entre los dos valores ⇒ no concluyente.

## E-M2 · H01 · PR #34011 (reutilizar los buffers de órdenes de Vulkan) · nivel G
- Motor: `llama-cpp-motor-1` = motor-0 + `ggml-vulkan.dll` de CI (ejecución 49753474245, parche `pr34011_b12973.patch`).
- **Predicción:** e0r **+4 a +8 %** (de 14,3 a 14,9-15,5 t/s); lectura sin cambio (|Δ| < 3 %).
- **Fracaso:** < +3 % al escribir, o KL fuera del A/A.
- **Aporte si se confirma:** informe de prueba en #34011 (RDNA1 + Windows + reparto híbrido), con el sí de Andrés.

## E-M3 · H07 · PR #33946 (prellenado por grupos de capas para expertos en el anfitrión) · nivel MoE
- Motor: `llama-cpp-motor-2` = motor-0 + `llama.dll` de CI (ejecución 49753491876, parche `pr33946_b12973.patch`).
- Banderas: `LLAMA_LAYERWISE_PREFILL=1` y `=4`; `-b 4096 -ub 512`; sin MTP.
- **Predicción:** con prompts ≥ 8K, **l16 de 122 a 200-300 t/s** (+60 a +150 %); escribir sin cambio (|Δ| < 3 %); VRAM +~0,5 GB con grupo 1.
- **Fracaso:**
  - no aparece la línea `layer-wise prefill:` en el registro;
  - memoria no local > 0,5 GiB (regla 22) o falta de memoria;
  - menos de +20 % en l16;
  - KL fuera del A/A (el autor declara salida idéntica).
- **Riesgo conocido:** la VRAM. Con `-ncmoe 37` la tarjeta va llena (7,17 GiB). Puede hacer falta `-ncmoe 38`; en ese caso se mide también la base con 38, porque la comparación es con la misma bandera.

## Anexo (16-dic 03:55, antes del dato) · E-M3 rehecho sobre b13042 y E-M4 (H06)
- **E-M3 cambia de base.**
  - Sobre b12973 no compila: falta la API de `llama_moe_cache`. Sobre b13361 no aplica.
  - Por orden de Andrés se mide **la cabeza del PR (904728e0) frente a su base de fusión b13042 oficial** (control «nv»). Las predicciones y los criterios de E-M3 no cambian.
  - La KL de m2 se compara con la del brazo nv_b13042: misma versión, sin el PR.
- **E-M4 · H06, sonda de velocidad de formato** (nivel MoE; los núcleos de CPU son G).
  - Montaje: el mismo GGUF con los 120 tensores de expertos de las capas 0-39 (IQ2_XS ×48, IQ2_S ×56, IQ3_XXS ×16) recuantizados a **Q2_0**. Todo lo demás se copia byte a byte (`llama-quant.cpp` l. 3630; lista en `ronda1\c\tipos_kq.txt`).
  - **La calidad de este archivo NO vale**, porque está recuantizado desde 2 bits: solo mide velocidad.
  - **Predicción:** e0r **+5 a +20 %** frente a B0. Mecanismo: la CPU calcula Q2_0 más barato que las rejillas IQ, y además mueve ~10 % menos de bytes.
  - **Fracaso:** < +3 % ⇒ el formato no es el freno de la CPU, y la vía H06 (bajar el GGUF Q3_K_XXS de ISTA) pierde prioridad.
  - **Confusión declarada:** Q2_0 pesa menos que la mezcla de origen. Si gana, se reporta también la ganancia por byte. Si gana ≥ 10 %, el siguiente paso es un archivo de calidad real (GSQ-RCO K) con el sí de Andrés.

## Anexo 2 (16-dic 07:10, antes del dato) · E-M5 · ¿La memoria «fijada» de Vulkan frena la escritura?
- **Observación inesperada** (ronda e, 06:25-06:47; 5 cargas de 5):
  - Con `-ub 1024` en b13042 el registro avisa «ggml_vulkan: Failed to allocate pinned memory». Según el código, cuando eso pasa el búfer del lado del anfitrión cae a memoria normal de la CPU (`ggml-vulkan.cpp` l. 15272-15276).
  - En esas cargas **escribir sube a 16,0-16,3 t/s en vacío** (B4K con ub 512: 14,2-14,3) y a 13,2-13,3 a 16K (11,8). Son +12 % y +12,7 %.
  - M06 (11-dic) había medido ub 1024 con **−5 %** al escribir.
- **Confusión:** en la ronda e cambian dos cosas a la vez, ub 1024 y la caída de la memoria fijada. No prueba la causa.
- **Experimento:** motor-3 = motor-0 (b12973) + interruptor `GGML_VK_NO_PINNED` (parche `np_b12973.patch`, 9 líneas; CI 49793005246). Con la variable puesta, los búferes de anfitrión van a memoria normal; sin ella, el motor es idéntico al oficial. Ronda g: B0 / NP / B0_AA / NP, con ub 512 en todas.
- **Predicción si la memoria fijada es la causa:** NP frente a B0, e0r **+8 a +14 %** y e16 **+8 a +14 %**. La lectura puede bajar, porque las copias al dispositivo pierden el camino fijado: se anota.
- **Fracaso de la hipótesis:** |Δ e0r| < 3 % ⇒ la ganancia de la ronda e viene de ub 1024 o de su interacción, y el siguiente paso es B0 con `-ub 1024` en b12973.
- **Exactitud:** si NP gana, medir la KL frente a motor-0 antes de cualquier uso (no cabe esta noche).

## Anexo 3 (16-dic 07:36, antes del dato de UB1K) · E-M6 · ¿Es `-ub 1024` lo que acelera la escritura?
- **Estado de E-M5 al escribir esto** (2 de 4 cargas): NP escribe 12,5/12,9/13,3 frente a B0 13,6/14,2/13,4. La memoria fijada apagada NO acelera; parece frenar. Si las cargas 3 y 4 lo confirman, la hipótesis de E-M5 queda refutada.
- **Hipótesis que queda:** el +12 % de la ronda e viene de `-ub 1024` en sí. Mecanismo desconocido.
- **Experimento:** UB1K = oficial b12973 (el motor del agente) con `-ub 1024`, frente a B0. Solo caben 2 cargas antes de las 08:00 (UB1K y B0): es un indicio, y la ronda completa con A/A queda para otra noche.
- **Predicción si ub 1024 es la causa:** UB1K e0r **+8 a +14 %** y e16 **+8 a +14 %** frente a B0 (y frente a los B0 de la ronda g); l16 +40 a +55 %. Se espera el aviso «Failed to allocate pinned memory» y más memoria no local: se anota.
- **Fracaso:** |Δ e0r| < 3 % ⇒ el efecto era propio de b13042 o de `-b 4096` con ub 1024.
- **Antes de adoptar nada:** ronda completa, KL, memoria no local (regla 22) y el sí de Andrés.

## Orden y turno
- Nada de esto corre mientras la máquina esté ocupada por otras sesiones con prioridad.
- Orden: E-M1 → E-M2 → E-M3. Cada una con A/A de motor-0. Regla 28 si se deja sola.
