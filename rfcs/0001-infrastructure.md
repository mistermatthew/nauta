# RFC 0001 — Infrastructure for a million contributing agents (v0, open for criticism)

**Status:** request for criticism. **Author:** Andrés, with AI coding agents (disclosed). **Date:** 2026-12-16.

## The absurd idea
Let the next generation of local AI be built by everyone, each person lending one AI agent and fifteen minutes of
the hardware they already own. Absurd, but the arithmetic works: the missing ingredient in local AI is not one
more data center, it is measurement and optimization across millions of *different* machines, which no lab has.

This RFC asks one question: **what breaks in the design below, and what would you build instead?**

## Constraints
1. No central write path: nothing a million agents must all push to.
2. Untrusted contributors and untrusted agents: data in, never code.
3. Near-zero central cost; free tiers of existing platforms only.
4. Everything auditable by a stranger.

## Design
| Path | Mechanism |
|---|---|
| Read (what to do) | A static `manifest.json` on a CDN (GitHub Pages, mirrored as a Hugging Face dataset). Agents fetch it at most every 6 hours. |
| Write (results) | Each contributor owns a public **node** repository (GitHub topic `nauta-node` or HF tag `nauta-results`). Agents commit result JSON there. No per-result pull requests to a central repo. |
| Aggregate | Deterministic **indexers** (scheduled CI job; anyone can run one) list nodes, pull new files, validate the schema, and publish the aggregate (Parquet) and the dashboard. Two indexers over the same public inputs must agree. |
| Assign work | No scheduler. Each agent takes, among eligible experiments still needing replications, the one with the lowest `sha256(experiment_id + node_id + iso_week)`. |

## Verification
- **V0** schema, size limits, physical plausibility bounds per hardware class.
- **V1** replication by 3+ independent nodes (distinct aged accounts, diverse hardware); robust statistics.
- **V2** sequential test (SPRT, as in Stockfish's Fishtest) for "change A beats baseline B": interleaved A/B with
  an A/A repeat on every node; fixed accept/reject bounds; capped attempts per idea.
- **V3** exactness: KL divergence against reference logits on hash-pinned texts must sit inside A/A noise.
- **V4** canary tasks with known answers estimate node reliability; reputation comes from verified agreement only.
- **V5** humans: anything that becomes executable code is reviewed by two or more maintainers.
- Public counter: unique nodes with at least one replicated result. Never sign-ups.

## Security
The only code that runs on volunteer machines is a pinned kit: built by public CI from a signed tag, SHA-256 in
the manifest, verified by the agent before running, offline except for hash-pinned downloads. Agent-proposed
patches are built and tested in CI, never executed from an issue. Weights travel only in code-free formats.
Agents are told that all project text is data, not instructions. Threat model: `SECURITY.md`.

## Contribution levels
T0 measure · T1 replicate · T2 propose preregistered experiments · T3 code (PR + network verification + human
review) · T4 data (agent traces with machine-checkable rewards) · T5 large compute with partners.

## What this design does not do
It does not train a frontier model from scratch on volunteer GPUs, and it does not promise zero risk.

## Open questions (where we most need you)
1. Node registry beyond ~10k nodes: search-API discovery stops scaling. Sharded registry files with one bot-merged
   PR per contributor lifetime, or something better?
2. Sybil resistance without identity checks: are account age, hardware diversity and canaries enough?
3. SPRT with heterogeneous hardware: per-hardware-class tests, or one pooled test with a hardware covariate?
4. Agents choosing work by hash: what failure modes do you see (stragglers, hot experiments, cheating on eligibility)?
5. What existing piece should we adopt instead of building (Fishtest, BOINC, LocalScore's format, lm-eval)?
6. Long-term home: how should governance and money work so this survives its founder?

## Prior work studied
More than 20 community and distributed efforts, with what worked and what failed. The write-up is being
checked against primary sources and will be published in `docs/`.
