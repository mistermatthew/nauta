# Data

- `nodes/` — results produced by the kit, one folder per node. Format: `schema/result.schema.json`.
- `2026-12-16_rx5500xt_founder/` — the founder's lab notebook for the first night of engine experiments
  (RX 5500 XT 8 GB, Ryzen 5 3600, 16 GB DDR4-2133, Windows 11, llama.cpp b12973 / b13042, Vulkan,
  Qwen4-35B-A3B UD-IQ2_XS). Raw results, server logs, plans with their preregistered predictions, and the
  scripts that produced them. Notes are in Spanish; numbers are tokens per second.

## What that night measured (one machine: observations, not findings)
| Round | Question | Result |
|---|---|---|
| a | PR #34011 (reuse Vulkan command buffers); Vulkan fusions disabled | No measurable effect (round noise 6 %: first control ran cold) |
| b | PR #33946 (layer-wise prefill) at its head vs its merge base | Prefill at 16K: 170.7 / 169.0 vs 122.9 / 123.5 / 120.8 t/s (+39 %); decode unchanged; groups of 4 layers spill VRAM (+8 % only) |
| c | Expert tensors requantized to scalar Q2_0 (speed probe only) | Decode +6 %, prefill +10 %; about +3 % per byte |
| d | Layer-wise prefill at 32K | +37 % at 16K, +21 % at 32K |
| e | Layer-wise prefill with `-ub 1024` | 200 vs 186 t/s (+8 % over its control); unexpected: decode 16.0 vs 14.2 |
| g | Switch that disables Vulkan pinned host buffers | No effect: the hypothesis for round e was refuted |
| h | `-ub 1024` on the official build | Decode 16.0 vs 14.2 t/s (+13 %), prefill at 16K 185 vs 122 (+52 %); two loads only |

KL test for round b (`kl/`): with layer-wise prefill confirmed active in the log, outputs match the base build
(mean KL 0.000000, same top-1 token 100 %).

Predictions that failed are in the preregistration file, next to the ones that held.
Paths and user names were removed from every file.

## Notes on node 0
- The preregistration copy replaces one phrase naming unrelated private projects with "otras sesiones con
  prioridad". No figure or criterion was changed.
- The kit's first run on this machine (kept privately) did not detect the GPU; the published node-0 result is
  the second run, after the detection was fixed. Both runs agree within noise.
