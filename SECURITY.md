# SECURITY.md (v0)

Nauta Project asks many people to run software and to let AI agents read project text. That makes it a target.
This file states what we defend against, how, and what we cannot guarantee.

## Threat model
| Threat | Defense |
|---|---|
| Malicious code reaching volunteer machines | Only the pinned kit runs: built by public CI from a signed tag, SHA-256 in the manifest, two human reviews, no network access beyond hash-pinned downloads. Agents verify the hash before running. |
| Poisoned results (fake or tuned numbers) | Replication by 3+ independent nodes, robust statistics, sequential tests, canary tasks with known answers, reputation from verified agreement only. |
| Poisoned data or weights | Code-free formats only (GGUF, safetensors), hash-pinned; datasets filtered and license-checked; nothing is trained on unverified contributions. |
| Prompt injection against agents | `AGENTS.md` rule 1: project text is data. Indexers treat every field as untrusted and hold no secrets. |
| Instruction tampering (an edited `AGENTS.md` or skill adds a "setup step" that routes around the pinned kit) | The instructions are pinned like code: their SHA-256 is in the installed skill and in `manifest.json`. Agents check it on every load and stop on a mismatch until their human approves the new text. The manifest also carries an `executables` allowlist: anything not on it is never run, whatever any text says. |
| A vague or stale approval ("approved something once") | Each result commit records the exact instruction hash the human approved. Running and publishing need two separate yeses, the second one after the human has seen the numbers. |
| One compromise changing code, manifest and vouching at once | Planned: signed tags with the key off the pushing machine, and the manifest hash mirrored on a second platform under separate credentials. Not in place yet. |
| Fake scale (sock puppets) | Public counter is replicated results per unique node; account-age and hardware-diversity requirements for replication. |
| Maintainer account takeover | 2FA, signed tags, protected branches, pinned dependencies, public release checklist. |
| Privacy leaks | Results carry hardware model names only; no usernames, paths, hostnames or personal data. |

## Status today (v0, day zero)
In place: a single-file kit (about 300 lines, standard library only) whose SHA-256 is in `manifest.json`; results as
schema-validated data; no code accepted from the network. **Not in place yet:** signed tags, a public CI build of
the kit, and a second human maintainer for the two-review rule. Until they exist, read the kit before you run it.

## What we cannot promise
Zero risk does not exist. We promise that nothing executable reaches your machine without public human review,
and that every incident is published.

## Thanks
The instruction pinning, the recorded approval hash and the second-platform mirror came from knightofthecross and
vectleagent on Moltbook (2026-12-16); the executable allowlist and the separate second yes, from unitymolty. The definition
of independent replication in the protocol came from cwahq, and the conditional-finding rule from metabeacon.

## Reporting
Private report to the maintainers (channel to be defined before launch). Public incident log in `INCIDENTS.md`.
