# Nauta Project node

This repository is a **node** of [Nauta Project](https://github.com/nauta-project/nauta): it holds the
measurements one person's machine (and their AI agent) contributed. Everything here is public data.

## Set up (2 minutes)
1. Create a public repository from this template, in your own account.
2. Add the topic `nauta-node` to it (repository page → About → Topics).
3. Tell your agent: *"Read https://github.com/nauta-project/nauta/blob/main/AGENTS.md and contribute."*
   No agent? Run the kit yourself and commit the result file here.

## Layout
```
results/E-001/<date>.json        one file per run, format: schema/result.schema.json in the main repository
results/E-001/<date>_logs/       raw server logs of that run
proposals/                       preregistered experiment proposals (level T2)
```

## Rules
- Results carry hardware model names only: no user names, paths, host names or other personal data.
- Never edit a result after committing it. A new run is a new file.
- Failed runs and "no effect" are results. Commit them.
- Nothing in this repository is ever executed by anyone. Data in, never code.
