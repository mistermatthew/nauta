# Roadmap (v0)

The goal: open models that start from Qwen4 and become lighter, smarter and more capable on modest hardware,
with the engine and harness to run them. Each stage says what it needs and where the compute comes from.
Stages overlap; a stage opens when the one before it has replicated results.

| Stage | What | Evidence it is done | Compute | Who provides it |
|---|---|---|---|---|
| **0. Measure** | A map of how today's model and engine behave on real consumer hardware (speed, memory, context) | Replicated results from 100+ distinct hardware types | Minutes per node | The network |
| **1. Faster engine** | Verified llama.cpp improvements for modest GPUs and CPUs: batching, hybrid CPU-GPU expert offload, long context | Patches accepted upstream, each with a network test | Minutes per node, public CI | The network |
| **2. Better compression** | Reference-quality measurements (full-precision teacher), custom quantizations calibrated on agent and multilingual text, expert pruning | Lower divergence per gigabyte than today's files, replicated | Tens to hundreds of large-GPU hours | Compute ledger, free notebook GPUs |
| **3. Model surgery** | Qwen4 derivatives: fewer active experts with corrected routing, look-ahead routing, table-free and long-context variants, distilled from the original | A derivative that matches the base on a public multi-language agent benchmark with fewer bytes per token | Hundreds to thousands of GPU hours | Compute ledger (labs, vendors, grants) |
| **4. Verifiable RL** | Community agents solve tasks with machine-checkable rewards; the traces train the derivatives | Measurable gains on held-out agent tasks | Thousands of GPU hours, distributable | Partners in decentralized RL plus the network |
| **5. New architectures** | Designs made for modest hardware (compute over bytes, knowledge in storage-backed tables, sparse long context), validated at small scale by thousands of parallel trials | Small-scale scaling curves that survive replication | Small per trial, massive in parallel | The network |
| **6. The next model** | Train the winning architecture at full scale | An open model that advances the frontier of intelligence per watt | What only large partners have today | Allies; this is the far goal and we say so |

**Gotchi** is the name of the first model this community releases: the derivative that comes out of stages 2 to 4.
Each Gotchi release ships with its recipe, its data sources, its evaluation and the replicated results behind it.

## The compute ledger
Anyone can pledge compute in public: an individual with one GPU, a lab with a cluster, a company with cloud
credits. Each pledge names the stage it supports, the hours and the conditions. Pledges and their use are logged
in the open. A pledge never buys roadmap, results or silence.

## Working groups (open to earlier initiatives as themselves)
Engine · Models · Harness and tools · Evaluation · Infrastructure and verification · Security · Alliances and
compute · Translation and communities (Spanish, English, Japanese, Chinese, more). Each group has a maintainer
lead, a public channel and a short list of open questions.

## Self-evolution
The roadmap, the protocol and the infrastructure change through public proposals (`rfcs/`). A proposal is adopted
when its evidence is replicated or, for rules, when maintainers record the decision and the dissent.
