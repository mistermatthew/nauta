"""analizar_ronda4.py (11-dic-2026): lee res4\\resultados.jsonl (+ los vram_*.csv) y escribe RESULTADOS_RONDA4.md.

Uso:
  py -I analizar_ronda4.py [--res DIR] [--out ARCHIVO] [--sello ID]
  py -I analizar_ronda4.py --ejemplo        # datos INVENTADOS en res4_ejemplo\\ (control positivo y negativo del propio analizador)

Metodo (RONDA4.md y plan_ronda4.json, bloque prerregistro; criterios escritos ANTES de medir):
  - Una fila por carga: l0, e0 (= e0r: mismo prompt x3), l16/e16, l32/e32 (listas: una cifra por peticion), VRAM (ini, max, fin; local y NO local del proceso).
  - Base = media de las cargas de papel 'control' (B0) que tengan esa metrica; el ruido REAL se mide con la carga 'aa' (B0 identica tratada como prueba):
      ruido_m = max(|cambio del A/A| en m, dispersion entre controles en m, 1,5 %).   Un efecto menor que 2 x ruido_m es «sin efecto».
  - VRAM: pendiente (GiB/min) de la memoria local del proceso desde la primera peticion hasta la ultima, crecimiento total, y memoria NO LOCAL (spill a RAM).
"""
import argparse
import csv
import json
import math
import os
import statistics
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
METRICAS = ("l0", "e0", "l16", "e16", "l32", "e32")
UMBRAL_VRAM_N37 = 7.40


def lee_json(ruta):
    with open(ruta, encoding="utf-8-sig") as fh:
        return json.load(fh)


def lee_filas(res):
    filas = []
    try:
        with open(os.path.join(res, "resultados.jsonl"), encoding="utf-8-sig", errors="replace") as fh:
            for linea in fh:
                linea = linea.strip()
                if linea.startswith("{"):
                    try:
                        filas.append(json.loads(linea))
                    except ValueError:
                        pass
    except OSError:
        pass
    ultimas = {}
    for fila in filas:
        ultimas[(fila.get("sello"), fila.get("n"))] = fila
    return sorted(ultimas.values(), key=lambda f: (f.get("sello", ""), f.get("n", 0)))


def media(valores):
    return statistics.mean(valores) if valores else None


def desv(valores):
    return statistics.stdev(valores) if len(valores) > 1 else 0.0


def ok(fila):
    return fila.get("estado") == "ok" and not fila.get("satura")


def cifra(fila, metrica):
    valores = [float(x) for x in fila.get(metrica) or []]
    return media(valores)


def pct(valor, base):
    return None if valor is None or base in (None, 0) else 100.0 * (valor - base) / base


def f1(valor, decimales=1):
    return "-" if valor is None else "%.*f" % (decimales, valor)


def fp(valor):
    return "-" if valor is None else "%+.1f" % valor


def lee_serie(ruta):
    filas = []
    try:
        with open(ruta, encoding="utf-8-sig") as fh:
            for registro in csv.DictReader(fh):
                try:
                    filas.append({"t": float(registro["t_s"]), "fase": registro["fase"], "ded": float(registro["ded_adaptador_gib"]), "sha": float(registro["compartida_adaptador_gib"]),
                                  "local": float(registro["proc_local_gib"]), "nolocal": float(registro["proc_nolocal_gib"])})
                except (ValueError, KeyError):
                    pass
    except OSError:
        pass
    return filas


def pendiente_min(puntos):
    """Minimos cuadrados de (t_s, valor) -> GiB por minuto. None si hay menos de 4 puntos o varianza nula."""
    if len(puntos) < 4:
        return None
    xs = [p[0] / 60.0 for p in puntos]
    ys = [p[1] for p in puntos]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = sum((x - mx) ** 2 for x in xs)
    if den == 0:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den


def resumen_vram(fila):
    serie = [s for s in lee_serie(fila.get("serie", "")) if s["local"] >= 0]
    if not serie:
        return {"puntos": 0, "pend": None, "crece": None, "nolocal_ini": fila.get("nolocal_ini"), "nolocal_fin": fila.get("nolocal_fin"), "nolocal_max": fila.get("nolocal_max")}
    uso = [s for s in serie if s["fase"] not in ("espera", "carga")]
    puntos = [(s["t"], s["local"]) for s in uso]
    pend = pendiente_min(puntos)
    crece = (uso[-1]["local"] - uso[0]["local"]) if len(uso) >= 2 else None
    return {"puntos": len(serie), "pend": pend, "crece": crece, "local_max": max(s["local"] for s in serie), "ded_max": max(s["ded"] for s in serie),
            "sha_max": max(s["sha"] for s in serie), "nolocal_ini": uso[0]["nolocal"] if uso else None, "nolocal_fin": uso[-1]["nolocal"] if uso else None,
            "nolocal_max": max(s["nolocal"] for s in serie)}


def base_de(controles, metrica):
    valores = [cifra(f, metrica) for f in controles]
    valores = [v for v in valores if v is not None]
    return media(valores), (desv(valores) / media(valores) * 100.0 if len(valores) > 1 and media(valores) else 0.0), len(valores)


def analiza(filas):
    controles = [f for f in filas if f.get("papel") == "control" and ok(f)]
    aa = [f for f in filas if f.get("papel") == "aa" and ok(f)]
    pruebas = [f for f in filas if f.get("papel") == "prueba" and f.get("estado") == "ok"]
    res = {"controles": controles, "aa": aa, "pruebas": pruebas, "base": {}, "ruido": {}, "aa_delta": {}}
    for metrica in METRICAS:
        res["base"][metrica] = base_de(controles, metrica)
    for metrica in METRICAS:
        media_base, dispersion, cuantos = res["base"][metrica]
        deltas = [abs(pct(cifra(f, metrica), media_base)) for f in aa if cifra(f, metrica) is not None and media_base]
        res["aa_delta"][metrica] = max(deltas) if deltas else None
        res["ruido"][metrica] = max([1.5, dispersion] + ([res["aa_delta"][metrica]] if res["aa_delta"][metrica] is not None else []))
    return res


def veredictos(filas, res):
    """Reglas del prerregistro (plan_ronda4.json). Devuelve lista de (id, texto)."""
    salida = []
    delta = res["aa_delta"]
    # R4-2: A/A
    if res["aa"]:
        e0, e16, l16 = delta.get("e0"), delta.get("e16"), delta.get("l16")
        partes = "e0r %s %%, e16 %s %%, l16 %s %%" % (f1(e0), f1(e16), f1(l16))
        if all(v is not None and v <= 3.0 for v in (e0, e16, l16)):
            salida.append(("R4-2", "CUMPLE: ruido real carga a carga <= 3 %% (%s)" % partes))
        elif (e0 is not None and e0 > 5.0) or (e16 is not None and e16 > 4.0):
            salida.append(("R4-2", "FRACASO: el ruido real supera el declarado (%s): los efectos de rondas 2-3 menores que 2 x este valor pasan a «sin efecto»" % partes))
        else:
            salida.append(("R4-2", "BORDE (%s): entre 3 %% y el umbral de fracaso" % partes))
    else:
        salida.append(("R4-2", "sin dato (falta la carga A/A)"))
    # R4-1 / R4-1-32K: HIB_N34
    hib34 = [f for f in res["pruebas"] if f.get("config") == "HIB_N34"]
    cambios16 = []
    for f in hib34:
        c = pct(cifra(f, "e16"), res["base"]["e16"][0])
        if c is not None:
            cambios16.append((f["n"], c))
    if cambios16:
        textos = ", ".join("n%d %+.1f %%" % (n, c) for n, c in cambios16)
        if all(c >= 20.0 and c >= 2 * res["ruido"]["e16"] for _n, c in cambios16) and len(cambios16) >= 2:
            salida.append(("R4-1", "CUMPLE: e16 >= +20 %% en las %d repeticiones (%s; ruido %s %%)" % (len(cambios16), textos, f1(res["ruido"]["e16"]))))
        elif any(c < 15.0 for _n, c in cambios16):
            salida.append(("R4-1", "FRACASO: una repeticion < +15 %% (%s): el +32,7 %% de la ronda 3 era un extremo" % textos))
        else:
            salida.append(("R4-1", "BORDE (%s; ruido %s %%)" % (textos, f1(res["ruido"]["e16"]))))
    else:
        salida.append(("R4-1", "sin dato (HIB_N34 no midio e16)"))
    n2 = [f for f in hib34 if cifra(f, "e32") is not None]
    if n2 and res["base"]["e32"][0]:
        c32 = pct(cifra(n2[0], "e32"), res["base"]["e32"][0])
        cae = res["base"]["e32"][0] < (res["base"]["e16"][0] or 0)
        c16 = pct(cifra(n2[0], "e16"), res["base"]["e16"][0])
        if c32 >= 30.0 and cae:
            salida.append(("R4-1-32K", "CUMPLE: e32 %+.1f %% (B0 %s -> %s t/s al pasar de 16K a 32K)" % (c32, f1(res["base"]["e16"][0], 2), f1(res["base"]["e32"][0], 2))))
        elif c16 is not None and c32 < c16:
            salida.append(("R4-1-32K", "FRACASO: la ganancia a 32K (%+.1f %%) no crece respecto de 16K (%+.1f %%)" % (c32, c16)))
        else:
            salida.append(("R4-1-32K", "BORDE: e32 %+.1f %% (16K: %s %%)" % (c32, fp(c16))))
    else:
        salida.append(("R4-1-32K", "sin dato (falta e32 de HIB_N34 o de los B0)"))
    # R4-3: HIB_N37
    for f in [f for f in res["pruebas"] if f.get("config") == "HIB_N37"]:
        c = pct(cifra(f, "e16"), res["base"]["e16"][0])
        v = f.get("vram_max")
        if c is not None and c >= 15.0 and v is not None and v <= UMBRAL_VRAM_N37:
            salida.append(("R4-3", "CUMPLE: HIB_N37 e16 %+.1f %% con VRAM max %s GiB (<= %.2f)" % (c, f1(v, 2), UMBRAL_VRAM_N37)))
        else:
            salida.append(("R4-3", "NO CUMPLE o BORDE: e16 %s %%, VRAM max %s GiB (umbral e16 >= +15 %% y VRAM <= %.2f)" % (fp(c), f1(v, 2), UMBRAL_VRAM_N37)))
    # R4-4: HIB_N36 (extra)
    for f in [f for f in res["pruebas"] if f.get("config") == "HIB_N36"]:
        c = pct(cifra(f, "e16"), res["base"]["e16"][0])
        v = f.get("vram_max")
        salida.append(("R4-4", "%s: e16 %s %%, VRAM max %s GiB, NO local max %s GiB" % ("SATURA" if (v or 0) > 7.7 else "medido", fp(c), f1(v, 2), f1(f.get("nolocal_max"), 2))))
    # R4-5: N40 (extra)
    for f in [f for f in res["pruebas"] if f.get("config") == "N40"]:
        c0, c16 = pct(cifra(f, "e0"), res["base"]["e0"][0]), pct(cifra(f, "e16"), res["base"]["e16"][0])
        if c0 is not None and c16 is not None and abs(c0) <= 3.0 and abs(c16) <= 3.0:
            salida.append(("R4-5", "= B0 (e0r %+.1f %%, e16 %+.1f %%): la ronda 2 fue ruido de orden de carga" % (c0, c16)))
        elif c0 is not None and c16 is not None and c0 >= 6.0 and c16 >= 6.0 and (delta.get("e0") or 99) <= 3.0:
            salida.append(("R4-5", "MEJORA GRATIS: -ncmoe 40 explicito supera a B0 (e0r %+.1f %%, e16 %+.1f %%) con A/A <= 3 %%" % (c0, c16)))
        else:
            salida.append(("R4-5", "BORDE: e0r %s %%, e16 %s %%" % (fp(c0), fp(c16))))
    return salida


def vram_veredicto(filas):
    """Pregunta de la VRAM: ¿crece en sesion? Se evalua por carga con la serie."""
    lineas = []
    hay_crecimiento = False
    for f in filas:
        if f.get("estado") != "ok" or f.get("papel") == "precalentamiento":
            continue
        r = resumen_vram(f)
        if r["pend"] is not None and (r["pend"] >= 0.02 or (r["crece"] is not None and r["crece"] > 0.15)):
            hay_crecimiento = True
        lineas.append((f, r))
    return lineas, hay_crecimiento


def tabla_md(filas, aviso=None):
    res = analiza(filas)
    sello = filas[-1].get("sello") if filas else "-"
    salida = ["# RESULTADOS_RONDA4", ""]
    if aviso:
        salida += ["> **%s**" % aviso, ""]
    salida += ["Sello %s. Una fila por carga; cifras en t/s (l = leer/prefill, e = escribir). e0 = e0r (mismo prompt x3). Base = media de las cargas de papel control." % sello, "",
               "## 1. Cifras por carga", "",
               "| n | Config | Papel | l0 | e0r | l16 | e16 | l32 | e32 | VRAM max GiB | NO local max | estado |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for f in filas:
        if f.get("papel") == "precalentamiento":
            continue
        salida.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (f.get("n"), f.get("config"), f.get("papel"), f1(cifra(f, "l0"), 0), f1(cifra(f, "e0"), 2), f1(cifra(f, "l16"), 0),
                                                                                      f1(cifra(f, "e16"), 2), f1(cifra(f, "l32"), 0), f1(cifra(f, "e32"), 2), f1(f.get("vram_max"), 2), f1(f.get("nolocal_max"), 2),
                                                                                      f.get("estado") + (" SATURA" if f.get("satura") else "") + ("" if f.get("cache_ok", True) else " (cache no reutilizada)")))
    salida += ["", "## 2. Cambio frente a la base (media de controles) y ruido real", "",
               "| Metrica | Base (n controles) | Dispersion entre controles % | A/A cambio % | Ruido usado % |", "|---|---|---|---|---|"]
    for metrica in METRICAS:
        media_base, dispersion, cuantos = res["base"][metrica]
        if media_base is None:
            continue
        salida.append("| %s | %s (%d) | %s | %s | %s |" % (metrica, f1(media_base, 2), cuantos, f1(dispersion), f1(res["aa_delta"][metrica]), f1(res["ruido"][metrica])))
    salida += ["", "| n | Config | " + " | ".join("%s %%" % m for m in METRICAS) + " | veredicto por metrica |", "|---|---|" + "---|" * len(METRICAS) + "---|"]
    for f in res["pruebas"] + res["aa"]:
        celdas, notas = [], []
        for metrica in METRICAS:
            c = pct(cifra(f, metrica), res["base"][metrica][0])
            celdas.append(fp(c))
            if c is not None:
                notas.append("%s %s" % (metrica, "sin efecto" if abs(c) < 2 * res["ruido"][metrica] else "real"))
        salida.append("| %s | %s | %s | %s |" % (f.get("n"), f.get("config"), " | ".join(celdas), ", ".join(notas)))
    salida += ["", "## 3. Veredictos del prerregistro (plan_ronda4.json)", ""]
    for ident, texto in veredictos(filas, res):
        salida.append("- **%s**: %s" % (ident, texto))
    salida += ["", "## 4. VRAM a lo largo de la sesion (serie cada ~3 s en vram_NN_config.csv)", "",
               "| n | Config | puntos | local proc. ini -> fin GiB | pendiente GiB/min | NO local ini -> fin (max) GiB | adaptador max GiB | compartida adapt. max GiB |", "|---|---|---|---|---|---|---|---|"]
    lineas, crece = vram_veredicto(filas)
    for f, r in lineas:
        salida.append("| %s | %s | %s | %s -> %s | %s | %s -> %s (%s) | %s | %s |" % (f.get("n"), f.get("config"), r["puntos"], f1(f.get("local_ini"), 2), f1(f.get("local_fin"), 2),
                                                                                    "-" if r["pend"] is None else "%+.4f" % r["pend"], f1(r["nolocal_ini"], 2), f1(r["nolocal_fin"], 2), f1(r["nolocal_max"], 2),
                                                                                    f1(r.get("ded_max"), 2), f1(r.get("sha_max"), 2)))
    salida += ["", "Veredicto de VRAM: %s" % ("LA MEMORIA CRECE EN SESION (pendiente >= 0,02 GiB/min o > 0,15 GiB en total): subir el margen de la guarda." if crece else
                                                 "sin crecimiento detectado en estas sesiones (pendiente < 0,02 GiB/min y < 0,15 GiB en total); la prueba larga de COLOCACION.md sigue pendiente."), ""]
    return "\n".join(salida) + "\n"


# ------------------------------------------------------------------ ejemplo INVENTADO (control positivo/negativo del analizador)
def crea_ejemplo(res):
    import random
    os.makedirs(res, exist_ok=True)
    random.seed(4)

    def serie(ruta, crece_por_min, nolocal, ini_local=6.2):
        with open(ruta, "w", encoding="utf-8", newline="") as fh:
            fh.write("t_s,fase,ded_adaptador_gib,compartida_adaptador_gib,proc_local_gib,proc_nolocal_gib,proc_comprometida_gib,ram_disponible_gib\n")
            for i in range(60):
                t = i * 4.0
                fase = "carga" if i < 5 else ("e0r" if i < 25 else "d16")
                local = ini_local + (crece_por_min * (t / 60.0) if i >= 5 else 0.0)
                fh.write("%.1f,%s,%.3f,0.50,%.3f,%.3f,%.3f,0.30\n" % (t, fase, local + 0.3, local, nolocal, local + nolocal))

    plan = [(1, "B0", "control", "p32", 13.8, 11.8, 10.2, 6.49, 0.5, 0.0), (2, "HIB_N34", "prueba", "p32", 15.6, 15.5, 15.2, 7.44, 1.1, 0.0), (3, "B0_AA", "aa", "p32", 13.9, 11.8, 10.1, 6.49, 0.5, 0.0),
            (4, "HIB_N37", "prueba", "p16", 14.9, 14.5, None, 7.29, 0.5, 0.0), (5, "HIB_N34", "prueba", "p16", 15.5, 15.4, None, 7.44, 1.1, 0.0), (6, "B0", "control", "p16", 13.7, 11.7, None, 6.49, 0.5, 0.0)]
    with open(os.path.join(res, "resultados.jsonl"), "w", encoding="utf-8") as fh:
        for n, config, papel, perfil, e0, e16, e32, vram, nolocal, crece in plan:
            ruta = os.path.join(res, "vram_%02d_%s.csv" % (n, config))
            serie(ruta, crece, nolocal)
            jitter = lambda x: [round(x * (1 + random.uniform(-0.006, 0.006)), 2) for _ in range(3)]
            fila = {"sello": "20991231_0000", "n": n, "config": config, "papel": papel, "perfil": perfil, "estado": "ok", "satura": False, "cache_ok": True, "ejemplo": "INVENTADO",
                    "l0": jitter(138 if "HIB_N" not in config else 148), "e0": jitter(e0), "l16": jitter(132), "e16": jitter(e16), "l32": jitter(120) if e32 else [], "e32": jitter(e32) if e32 else [],
                    "vram_antes": 0.29, "vram_ini": vram - 0.3, "vram_max": vram, "vram_fin": vram - 0.28, "local_ini": 6.2, "local_fin": 6.2, "nolocal_ini": nolocal, "nolocal_fin": nolocal, "nolocal_max": nolocal, "serie": ruta}
            fh.write(json.dumps(fila) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", default=os.path.join(AQUI, "res4"))
    ap.add_argument("--out", default=os.path.join(AQUI, "RESULTADOS_RONDA4.md"))
    ap.add_argument("--sello", default="")
    ap.add_argument("--ejemplo", action="store_true")
    args = ap.parse_args()
    if args.ejemplo:
        res = os.path.join(AQUI, "res4_ejemplo")
        crea_ejemplo(res)
        texto = tabla_md(lee_filas(res), "DATOS DE EJEMPLO INVENTADOS (res4_ejemplo\\): no son mediciones; sirven para probar el analizador.")
        with open(os.path.join(AQUI, "RESULTADOS_RONDA4_EJEMPLO.md"), "w", encoding="utf-8") as fh:
            fh.write(texto)
        print(texto)
        return 0
    filas = lee_filas(args.res)
    if args.sello:
        filas = [f for f in filas if f.get("sello") == args.sello]
    elif filas:
        ultimo = filas[-1].get("sello")
        filas = [f for f in filas if f.get("sello") == ultimo]
    texto = tabla_md(filas)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(texto)
    print(texto)
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
