# agent-skills

[![CI](https://github.com/Sritejam/agent-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/Sritejam/agent-skills/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Agent Skills for building AI agents that hold up outside the demo. They work with Claude Code and other agents that support the [Agent Skills](https://code.claude.com/docs/en/skills) format.

| Skill | What it does |
|---|---|
| [**agent-architect**](skills/agent-architect/) | Interviews you, decides whether you need a single call, a workflow or an agent, gets the architecture approved, scaffolds a tested Claude/Python project, and won't call it done until a static audit and evals pass. |

```mermaid
flowchart LR
    idea([Your idea]) --> I[1. Interview]
    I --> D{2. Do you need<br/>an agent?}
    D -->|single call · workflow · agent| A[3. Architect]
    A -->|approval gate| S[4. Scaffold & build]
    S --> V[5. Audit + tests + evals]
    V -.->|fails| S
    V -->|done gate| H([6. Hand off])
```

## Install

As a Claude Code plugin (Claude Code 2.1.275+):

```
/plugin install agent-architect --marketplace Sritejam/agent-skills
```

Or with the [skills CLI](https://github.com/vercel-labs/skills) (Node 22.20+):

```bash
npx skills add Sritejam/agent-skills --skill agent-architect -a claude-code
```

Add `-g` to install for your user instead of the current project. Or copy it by hand:

```bash
git clone https://github.com/Sritejam/agent-skills
cp -r agent-skills/skills/agent-architect ~/.claude/skills/
```

Then describe what you want in Claude Code ("I want an agent that triages GitHub issues") or run `/agent-architect`. To review an existing agent repo: "review my agent in ./bot for problems".

## Quality

Every push runs [CI](.github/workflows/ci.yml):

- **Spec:** the official [`skills-ref`](https://github.com/agentskills/agentskills/tree/main/skills-ref) validator on every skill, and `claude plugin validate` on the [marketplace manifest](.claude-plugin/marketplace.json).
- **Skill tests** (`pytest`, Python 3.10 through the latest release): the audit flags each known flaw with the right rule ID and nothing on clean code; the scaffold generates every pattern and rejects bad input; the package meets the Agent Skills spec.
- **Each of the 6 patterns, generated fresh:** installs, passes its own tests without an API key, has a valid eval set, and the audit fails until scaffold placeholders are replaced, then passes.
- **Install smoke test:** installs the skill with the `skills` CLI into an empty project and runs it from there.

Two kinds of evals, both real (billed) model runs, so they are run by hand rather than in CI:

- **Behaviour** ([`skills/agent-architect/evals/`](skills/agent-architect/evals/), `claude plugin eval` format): once the skill loads, does it push back on an agent that isn't needed, hold the approval gate, audit a flawed repo, and stay honest about unsupported stacks?
- **Triggering** ([`triggers/agent-architect.json`](triggers/agent-architect.json)): does the `description` load the skill for the right requests? 20 labelled queries (half are near-miss negatives) with a fixed train/validation split, following [Optimizing skill descriptions](https://agentskills.io/skill-creation/optimizing-descriptions). Run each query about 3 times and count it as passing at a trigger rate of 0.5 or more. Change the description based on train-split failures only, and judge it on the validation split. Anthropic's [`skill-creator`](https://github.com/anthropics/skills/tree/main/skills/skill-creator) automates this loop.

## Adding a skill

1. Create `skills/<name>/SKILL.md`; `name` must equal the folder name ([spec](https://agentskills.io/specification)).
2. Add it to the table above and to [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json).
3. Add `triggers/<name>.json` with about 20 labelled queries.
4. Run `pytest`; [`tests/test_repo.py`](tests/test_repo.py) checks all three for every skill.

## Credits

Inspired by:
- **Jacob Bushong**: *Claude Certified Developer Foundations (CCDV-F)* certification prep course (Udemy / [certmasterclass.com](https://certmasterclass.com/certification/claude-certified-developer-foundations)), covering all 8 domains: agents and workflows, applications and integration, and more.
- **neuraldev**: [*90% of Developers Don't Know These 20 AI Agent GitHub Repos*](https://medium.com/@neuraldev/90-of-developers-dont-know-these-20-ai-agent-github-repos-1b43b1882b80) (Medium).

Open-source projects referenced: see [credits.md](skills/agent-architect/references/credits.md). This is a personal/educational project.
