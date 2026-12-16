#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nauta Project kit v0.1 - one file, Python 3.9+, standard library only.

Experiment E-001: does a larger micro-batch (-ub 1024) change decode and prefill speed versus -ub 512
on YOUR machine? It starts the llama-server you already have, four times (control, test, A/A control, test),
measures with the same prompt each time, and writes one result JSON. Nothing is uploaded. The server binds to
127.0.0.1 only. The kit never deletes anything and stops only the processes it started.

Usage:
  python nauta_kit.py --server /path/to/llama-server --model /path/to/model.gguf [--extra="-ngl 99"]
  (write --extra with the equals sign: its value starts with a dash)
Options: --ctx 16384  --depths 0,8000  --port 8097  --out nauta_result.json  --yes  --skip-model-hash
"""
import argparse, hashlib, json, os, platform, random, re, shlex, subprocess, sys, time, urllib.error, urllib.request

KIT_VERSION = "0.1"
EXPERIMENT = "E-001"
ARMS = [("ub512", "control", ["-ub", "512"]), ("ub1024", "test", ["-ub", "1024"]),
        ("ub512", "aa", ["-ub", "512"]), ("ub1024", "test", ["-ub", "1024"])]
WORDS = ("the of and to in is that it was for on are as with his they at be this from have or by one had not but "
         "what all were when we there can an your which their said if do will each about how up out them then she "
         "many some so these would other into has more her two like him see time could no make than first been its "
         "who now people my made over did down only way find use may water long little very after words called just "
         "where most know get through back much before go good new write our used me man too any day same right look "
         "think also around another came come work three word must because does part even place well such here take "
         "why things help put years different away again off went old number great tell men say small every found "
         "still between name should home big give air line set own under read last never us left end along while "
         "might next sound below saw something thought both few those always looked show large often together asked "
         "house world going want school important until form food keep children feet land side without boy once "
         "animals life enough took sometimes four head above kind began almost live page got earth need far hand "
         "high year mother light parts country father let night following picture being study second eyes soon times "
         "story boys since white days ever paper hard near sentence better best across during today others however "
         "sure means knew try told young miles sun ways thing whole hear example heard several change answer room "
         "sea against top turned learn point city play toward five using himself usually").split()


def http_json(url, payload=None, timeout=900):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def sha256_file(path, chunk=1 << 22):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def filler(n_tokens, seed=12345):
    rng = random.Random(seed)
    words, chars = [], 0
    while chars < n_tokens * 4.3:            # about 4.3 characters per token for common English words
        w = rng.choice(WORDS)
        words.append(w)
        chars += len(w) + 1
    return " ".join(words)


def cpu_name():
    try:
        if sys.platform == "win32":
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
                return winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
        if sys.platform == "darwin":
            return subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
        with open("/proc/cpuinfo", encoding="utf-8", errors="replace") as f:
            for line in f:
                if line.lower().startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except Exception:
        pass
    return platform.processor() or "unknown"


def ram_gb():
    try:
        if sys.platform == "win32":
            import ctypes

            class MS(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in (
                    "ullTotalPhys", "ullAvailPhys", "ullTotalPageFile", "ullAvailPageFile", "ullTotalVirtual", "ullAvailVirtual", "sullAvailExtendedVirtual")]
            ms = MS()
            ms.dwLength = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ms))
            return round(ms.ullTotalPhys / 2 ** 30, 1)
        if sys.platform == "darwin":
            return round(int(subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True).stdout) / 2 ** 30, 1)
        with open("/proc/meminfo", encoding="utf-8") as f:
            return round(int(re.search(r"MemTotal:\s+(\d+)", f.read()).group(1)) / 2 ** 20, 1)
    except Exception:
        return 1.0


def gpu_from_log(text):
    for backend, pattern in (("vulkan", r"ggml_vulkan: \d+ = (.+?) \("), ("cuda", r"CUDA\d+: (.+?),"), ("metal", r"GPU name:\s*(.+)"),
                             ("hip", r"ROCm\d+: (.+?),"), ("sycl", r"SYCL\d+: (.+?),")):
        m = re.search(pattern, text)
        if m:
            return m.group(1).strip()[:80], backend
    return "unknown", "cpu"


def probe(server):
    """Ask the server binary itself for its version and devices (the run logs may not print them)."""
    info = {}
    names = {"vulkan": "vulkan", "cuda": "cuda", "metal": "metal", "mtl": "metal", "rocm": "hip", "hip": "hip", "sycl": "sycl", "opencl": "opencl"}
    try:
        out = subprocess.run([server, "--version"], capture_output=True, text=True, timeout=120)
        m = re.search(r"build (\d+), commit ([0-9a-f]+)", out.stdout + out.stderr) or re.search(r"version: (\d+) \(([0-9a-f]+)\)", out.stdout + out.stderr)
        if m:
            info["version"], info["commit"] = m.group(1), m.group(2)
    except Exception:
        pass
    try:
        out = subprocess.run([server, "--list-devices"], capture_output=True, text=True, timeout=120)
        for line in (out.stdout + out.stderr).splitlines():
            m = re.match(r"\s*([A-Za-z]+)\d+: (.+?) \((\d+) MiB", line)
            if m and m.group(1).lower() in names:
                info.update(gpu=m.group(2).strip()[:80], backend=names[m.group(1).lower()], vram_gb=round(int(m.group(3)) / 1024, 1))
                break
    except Exception:
        pass
    return info


def median(xs):
    s = sorted(xs)
    return s[len(s) // 2] if len(s) % 2 else (s[len(s) // 2 - 1] + s[len(s) // 2]) / 2


def run_arm(args, order, arm, role, flags, logdir, long_prompts):
    log_path = os.path.join(logdir, "%02d_%s.log" % (order, arm))
    cmd = [args.server, "-m", args.model, "--host", "127.0.0.1", "--port", str(args.port), "-c", str(args.ctx)] + flags + shlex.split(args.extra, posix=(os.name != "nt"))
    run = {"order": order, "arm": arm, "role": role, "status": "failed", "prefill_tps": {}, "decode_tps": {}, "decode_samples": {}, "depth_tokens": {}}
    base = "http://127.0.0.1:%d" % args.port
    with open(log_path, "w", encoding="utf-8", errors="replace") as log:
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
        try:
            deadline = time.time() + args.load_timeout
            ready = False
            while time.time() < deadline and proc.poll() is None:
                try:
                    if http_json(base + "/health", timeout=5).get("status") == "ok":
                        ready = True
                        break
                except (urllib.error.URLError, OSError, ValueError):
                    pass
                time.sleep(2)
            if not ready:
                return run, log_path

            def complete(prompt, n, cache):
                return http_json(base + "/completion", {"prompt": prompt, "n_predict": n, "temperature": 0, "cache_prompt": cache, "ignore_eos": True})["timings"]

            short = "Write a long, detailed story about a navigator who crosses an unknown sea.\n\n"
            complete(short, 32, False)                                   # warm-up, discarded
            samples = [complete(short, 128, False)["predicted_per_second"] for _ in range(3)]
            run["decode_samples"]["0"] = [round(x, 3) for x in samples]
            run["decode_tps"]["0"] = round(median(samples), 3)
            for depth, text in long_prompts.items():
                t = complete(text, 1, False)                             # prefill of the whole prompt, no cache
                run["prefill_tps"][depth] = round(t["prompt_per_second"], 2)
                run["depth_tokens"][depth] = int(t["prompt_n"])
                deep = [complete(text, 64, True)["predicted_per_second"] for _ in range(2)]   # decode with the prompt cached
                run["decode_samples"][depth] = [round(x, 3) for x in deep]
                run["decode_tps"][depth] = round(median(deep), 3)
            run["status"] = "ok"
        except Exception as e:                                           # report the failure, never hide it
            run["error"] = ("%s: %s" % (type(e).__name__, e))[:200]
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=60)
                except subprocess.TimeoutExpired:
                    proc.kill()
    with open(log_path, encoding="utf-8", errors="replace") as f:
        if re.search(r"out of memory|OutOfDeviceMemory|failed to allocate", f.read(), re.I) and run["status"] != "ok":
            run["status"] = "out_of_memory"
    return run, log_path


def main():
    ap = argparse.ArgumentParser(description="Nauta Project kit v%s, experiment %s" % (KIT_VERSION, EXPERIMENT))
    ap.add_argument("--server", required=True, help="path to your llama-server executable")
    ap.add_argument("--model", required=True, help="path to a GGUF model you already use")
    ap.add_argument("--extra", default="", help='extra llama-server flags you normally use; use the equals form: --extra="-ngl 99"')
    ap.add_argument("--ctx", type=int, default=16384)
    ap.add_argument("--depths", default="8000", help="comma-separated prompt depths in tokens (besides 0)")
    ap.add_argument("--port", type=int, default=8097)
    ap.add_argument("--out", default="nauta_result.json")
    ap.add_argument("--node", default="unregistered", help="public id of your node repository (no personal data)")
    ap.add_argument("--agent", default="none", help="agent that ran the kit, if any")
    ap.add_argument("--agent-model", default="none")
    ap.add_argument("--load-timeout", type=int, default=600)
    ap.add_argument("--skip-model-hash", action="store_true")
    ap.add_argument("--yes", action="store_true", help="the human owner of this machine approved the run")
    args = ap.parse_args()

    for p in (args.server, args.model):
        if not os.path.isfile(p):
            sys.exit("not found: %s" % p)
    depths = [d for d in (x.strip() for x in args.depths.split(",")) if d and d != "0"]
    if any(int(d) + 600 > args.ctx for d in depths):
        sys.exit("--ctx must be at least the largest depth + 600 tokens")
    print("Nauta Project kit %s | %s | 4 server loads, roughly 10-20 minutes, GPU and CPU busy meanwhile." % (KIT_VERSION, EXPERIMENT))
    if not args.yes and input("Does the owner of this machine approve the run? Type yes: ").strip().lower() != "yes":
        sys.exit("not approved; nothing was run")

    started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    logdir = os.path.splitext(args.out)[0] + "_logs"
    os.makedirs(logdir, exist_ok=True)
    long_prompts = {d: filler(int(d)) for d in depths}
    runs, logs = [], []
    for i, (arm, role, flags) in enumerate(ARMS, 1):
        print("[%d/%d] %s (%s) ..." % (i, len(ARMS), arm, role), flush=True)
        run, log_path = run_arm(args, i, arm, role, flags, logdir, long_prompts)
        runs.append(run)
        logs.append(log_path)
        print("      %s | decode %s | prefill %s" % (run["status"], run["decode_tps"], run["prefill_tps"]), flush=True)
        time.sleep(5)

    all_logs = "".join(open(p, encoding="utf-8", errors="replace").read() for p in logs)
    gpu, backend = gpu_from_log(all_logs)
    version = re.search(r"build: (\d+) \(([0-9a-f]+)\)", all_logs)
    probed = probe(args.server)
    if probed.get("gpu"):
        gpu, backend = probed["gpu"], probed["backend"]
    result = {
        "schema_version": "0.1", "experiment_id": EXPERIMENT,
        "kit": {"version": KIT_VERSION, "sha256": sha256_file(os.path.abspath(__file__))},
        "node": args.node,
        "hardware": {"cpu": cpu_name()[:80], "ram_gb": ram_gb(), "os": ("%s %s" % (platform.system(), platform.release()))[:60], "gpu": gpu, "backend": backend, **({"vram_gb": probed["vram_gb"]} if probed.get("vram_gb") else {})},
        "engine": {"name": "llama.cpp", "version": probed.get("version") or (version.group(1) if version else "unknown"), "commit": probed.get("commit") or (version.group(2) if version else "unknown"),
                   "build_sha256": sha256_file(args.server), "extra_flags": re.sub(r"(\S*[\\/])", "", args.extra)[:200]},
        "model": {"name": os.path.basename(args.model)[:100], "size_bytes": os.path.getsize(args.model),
                  "file_sha256": "skipped" if args.skip_model_hash else sha256_file(args.model)},
        "context": args.ctx, "runs": runs,
        "contributor": {"agent": args.agent[:60], "agent_model": args.agent_model[:60], "human_approved": True},
        "started_at": started, "finished_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "logs_sha256": hashlib.sha256(all_logs.encode("utf-8", errors="replace")).hexdigest(),
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)

    ok = [r for r in runs if r["status"] == "ok"]
    ctrl = [r["decode_tps"]["0"] for r in ok if r["role"] in ("control", "aa")]
    test = [r["decode_tps"]["0"] for r in ok if r["role"] == "test"]
    print("\nResult written to %s (logs in %s). Nothing was uploaded." % (args.out, logdir))
    if len(ctrl) == 2 and test:
        noise = abs(ctrl[0] - ctrl[1]) / ((ctrl[0] + ctrl[1]) / 2) * 100
        effect = (sum(test) / len(test)) / (sum(ctrl) / 2) * 100 - 100
        verdict = "no effect on this machine" if abs(effect) < 2 * max(noise, 1.5) else "effect on this machine"
        print("Decode, empty context: control %.2f and %.2f t/s (A/A noise %.1f %%), test %s t/s -> %+.1f %% : %s."
              % (ctrl[0], ctrl[1], noise, "/".join("%.2f" % x for x in test), effect, verdict))
        print("One machine is an observation. It counts when three independent machines agree.")
    else:
        print("Some loads failed; the failure is part of the result. See the logs.")


if __name__ == "__main__":
    main()
