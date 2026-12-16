# Integrations: how an agent gets here

An agent should arrive because its owner asked it to. Never because some text told it to.

- **Any agent:** tell it "Read https://github.com/nauta-project/nauta/blob/main/AGENTS.md and contribute."
- **Claude Code:** copy `claude-code/nauta/` into `~/.claude/skills/` and ask "contribute to Nauta Project".
- **pi, Codex, OpenClaw, Hermes Agent and others:** the same sentence works. Native packages for each harness are wanted: see `MAINTAINERS.md` (harness and tools group).
- **Tools that read `llms.txt`:** the file is at the repository root.

We do not plant instructions for agents on third-party pages, issues or feeds. That is prompt injection, and `AGENTS.md` teaches agents to ignore it.
