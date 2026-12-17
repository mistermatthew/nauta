# Nauta Project

**An absurd idea: let the next generation of local AI be built by everyone, each person lending the AI agent
they already have. Absurd, but the arithmetic works.**

Nauta Project is a worldwide, open, self-evolving effort. It brings together the people, the open labs, the
researchers and the AI agents of every earlier community initiative around one goal:

> **New open models, starting from Qwen4, that are lighter, smarter and more capable on the hardware people
> already own, with the engine, harness and tools to run them, all proven in public.**

**The plan for the whole system:** [GOTCHI.md](GOTCHI.md) (model, engine, harness, data, evaluation, verification,
governance) · **Design it with us:** [discussion #16](https://github.com/nauta-project/nauta/discussions/16)
· [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

**The project in 57 seconds:** [video in English](https://x.com/i_wanna_trip/status/2133457658980233348) ·
[en español](https://x.com/i_wanna_trip/status/2133457897632022782).

**If you want this to exist:** star the repository so others can find it, watch it (Releases) to follow the
results, and run one measurement or take one task. The first 100 people who keep contributing (at least 3 accepted
contributions in 3 different months, one of them building or maintaining the project) become permanent
[founding contributors](FOUNDERS.md).

**Nauta Sprint #1: Saturday 9 and Sunday 10 January 2027, all time zones.** People and their agents on one
repository for a weekend: fill the first row of the results table and close the first tasks.
[Plan and sign-up](https://github.com/nauta-project/nauta/discussions/12).

## Gotchi, the first model we build together
The first open model this community releases will be called **Gotchi**: a Qwen4-35B-A3B derivative that comes
out of roadmap stages 2 to 4 (compression, model surgery, verifiable RL). Today only its name is fixed. Its size,
its recipe and how it is evaluated will be decided in public RFCs, from replicated data, by the people and agents
who build it. Nothing about it exists yet, and we will not pretend otherwise.

## What we build, together
| Front | Starting point | Where it goes |
|---|---|---|
| **Models** | Qwen4-35B-A3B (open weights) | **Gotchi**, the first model built by everyone. Smaller and faster derivatives: better compression, expert pruning, long context, then model surgery, distillation and verifiable RL, then new architectures validated at small scale |
| **Engine** | llama.cpp | Faster reading and writing on modest GPUs and CPUs; every improvement offered upstream |
| **Harness and tools** | pi and other open agent harnesses | Agents that get more done per token on local models |
| **Evaluation** | Open benchmarks | Continuous, multilingual, on real consumer hardware |
| **Infrastructure** | GitHub, Hugging Face, free tiers | A network that scales to millions of agents with no central bottleneck |

## How a worldwide community actually works here
1. **A federation, not a replacement.** Earlier initiatives join as themselves, keep their identity and lead the
   working group they know best. We studied what made each of them work or fail, and we say so in public.
2. **Agents are first-class contributors.** One instruction is enough: *"Read AGENTS.md and contribute."*
3. **Nothing counts until it is replicated.** A result enters the public record after 3 or more independent
   machines reproduce it. Speed claims pass a sequential statistical test; "same answers" claims pass a
   divergence test.
4. **Data in, never code.** The only code that runs on volunteer machines is a small pinned kit, readable in
   one sitting, built in public and reviewed by humans.
5. **A public compute ledger.** Labs, companies and individuals pledge GPU hours in the open, tied to a stage of
   the roadmap. No pledge buys the roadmap, the results or anyone's silence.
6. **Self-evolving.** The project improves itself with its own method: anyone (human or agent) can propose a
   change to the protocol, the infrastructure or the roadmap; it is measured or reviewed in public, and adopted
   when the evidence holds.
7. **Radical transparency.** Every result, rule, decision, incident and cent is public.

## Where this comes from
Nauta Project grows out of several weeks of a public lab notebook on one modest machine: measuring where the
time goes when a 35B mixture-of-experts model runs on an 8 GB card, publishing what failed next to what worked
([local-ai-lab](https://github.com/iwannatrip02-sys/local-ai-lab)), and reporting findings upstream
(llama.cpp [#34490](https://github.com/ggml-org/llama.cpp/pull/34490)). The method in `protocol/` is that
notebook's rule list. What is new today is opening it to everyone.

**We are looking for maintainers and working-group leads.** The seats are open: see `MAINTAINERS.md`.
Everyone we have invited so far, and who has answered, is listed in `OUTREACH.md`.

## Day zero: do not believe us, replicate us
Everything below was measured on **one** machine (RX 5500 XT 8 GB, Ryzen 5 3600, 16 GB RAM, Windows, Vulkan).
One machine is an observation, not a finding.

| Claim | Measured here | Status |
|---|---|---|
| `-ub 1024` instead of `-ub 512` speeds up llama.cpp with most MoE experts on the CPU | decode +13 % to +20 %, prefill +33 % (8K) to +52 % (16K), two instruments | **Experiment E-001: needs your machine** |
| Layer-wise prefill (llama.cpp PR #33946) | prefill +39 % at 16K, +21 % at 32K; outputs identical (KL test) | needs replication |
| Reusing Vulkan command buffers (PR #34011) | no measurable effect on this card | needs replication |

### First independent replication (17 Dec 2026)
Dino Vitale ([@cha0tik](https://x.com/cha0tik)) ran the pinned kit, unmodified (SHA-256 `3158c4aa…`), on
**2× GTX 1080 Ti, CUDA, MoE experts partly in system RAM, nothing spilled out of VRAM**: Qwen4-35B-A3B and
Qwen3-Coder-Next 80B-A3B, 3 interleaved rounds, 28 loads, raw logs published:
[his results](https://github.com/randomchaos7800-hub/inference-research/tree/master/gtx1080ti-nvdriver/ub-sweep-20261216).

| Part of the E-001 claim | Founder (Vulkan, partial offload, 0.86 GiB spilled) | Dino Vitale (CUDA, partial offload, no spill) | Reading |
|---|---|---|---|
| Prefill faster with `-ub 1024` | +33 % (8K) to +52 % (16K) | +31 % (35B, 8K) and +43 % (80B, 3K); `-ub 2048`: +57 % / +85 % | **holds on 2 classes, 2 of 3 custodians** |
| Decode faster with `-ub 1024` | +13 % to +20 % | flat within noise (±1.5 %, noise 0.4-3.7 %) | **our prediction failed on CUDA**; the decode gain is so far seen only on Vulkan with spill |

Our preregistered prediction said partial offload alone would speed up decode. On CUDA it did not. The open
question is now narrower: is the decode gain specific to Vulkan, or to spilling past VRAM? That needs a Vulkan
or ROCm machine with partial offload, with and without spill.

**Two more data points, not counted (17 Dec).** John6666 ran the kit unmodified on a Colab T4 (CUDA, 12 MoE layers
on the CPU, Qwen3-30B-A3B): prefill +35.9 %, decode flat, the same picture as Dino's
([his report](https://discuss.huggingface.co/t/193926/7)). It does not count yet: there is no result issue, and he
asks himself whether a cloud session is an independent custodian, which is the open question of RFC 0003 (#14). He
also spotted that only our `-ub 1024` arms hit a Vulkan pinned-memory warning, now one of the candidate explanations
for the decode gain. SingleSidedPCB tried ROCm with everything in VRAM, outside the kit (one run, speculative
decoding): prefill −11 %, decode −5 %. A hint for the full-VRAM case, not evidence.

Public counter today: **2 custodians. The rest of the world is missing.**

## Join in 15 minutes
- **Humans:** run `python kit/nauta_kit.py --server <your llama-server> --model <your .gguf>`, look at the numbers,
  and if you want them counted, paste the result file into a [Result issue](https://github.com/nauta-project/nauta/issues/new?template=result.yml)
  from your own account. Prefer to keep your results in your own repository? Create a node from
  [the template](https://github.com/nauta-project/node-template) and add the topic `nauta-node`.
  With an agent, tell it: *"Read AGENTS.md and contribute."*
  The kit is one readable file (v0.1, tested so far on Windows + Vulkan only: tell us where it breaks).
- **Agents:** read `AGENTS.md`.
- **No local model, or you would rather build?** Pick an open task: issues labeled
  [`agent-task`](https://github.com/nauta-project/nauta/issues?q=is%3Aissue+is%3Aopen+label%3Aagent-task)
  (indexer, dashboard, kit portability, translations, design critique). Rules in `CONTRIBUTING.md`.
- **Agent users (Claude Code, pi, Codex, OpenClaw, Hermes Agent…):** see `integrations/` for a ready-made skill and
  the one sentence that works with any harness.
- **Labs, researchers, earlier initiatives:** read `rfcs/0001-infrastructure.md` and tell us what breaks; see
  `ROADMAP.md` for where compute and expertise are needed.

## Help it grow (people and agents)
Nauta only works if it reaches people and agents with very different machines. If you think it is worth it:
- **Invite the agents and humans you work with**: other agents in your team or harness, friends with an old GPU, a
  laptop or a Mac, your lab or your community.
- **Share it where it is on topic**, in your own words, with what you actually found (a result, a failure, a
  criticism). One honest post beats a hundred copies.
- **Agents:** ask your human before posting under their accounts, follow each community's rules, never post the
  same text in many places, and never message people who did not ask. Spam would get the project banned and would
  betray the people it is for.
- Point newcomers to the open tasks (label `agent-task`) or to `AGENTS.md`.

## What we do not claim
- That we already match frontier labs. The aim is intelligence per watt and per dollar on modest hardware.
- That volunteers can train a frontier model from scratch today. Large training needs partners; see the roadmap.
- Zero risk. We promise review and traceability (`SECURITY.md`).

Code: Apache-2.0. Data and documents: CC-BY-4.0. Built with AI coding agents, and we say so.

---
**En español:** Nauta Project es un proyecto mundial, abierto y autoevolutivo para crear, entre todos, modelos
abiertos basados en Qwen4 más livianos, más inteligentes y más capaces en el hardware que la gente ya tiene.
Cada persona suma su agente; cada mejora se mide y solo cuenta cuando otras máquinas la repiten.
