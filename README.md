# agent-cost-check

> Should you build an AI agent for this — or is it overkill?

Most teams find out the answer after spending days building something. This tool tells you before you start.

## The problem

AI agents are powerful, but they cost money per run. For some tasks, a simple script is faster, cheaper, and more reliable. For others, the judgment an agent provides is worth every cent. The hard part is knowing which is which *before* you commit to building.

## What this does

Fill in a short profile of your task — what it is, how often it runs, how long a human takes to do it manually, and your labor cost. The tool runs one AI call and gives you a comparison:

| Approach | Cost/run | Time/run | Verdict |
|---|---|---|---|
| AI Agent | ~$0.04 | ~30s | ✓ Recommended |
| Script | ~$0.00 | ~1s | ⚠ Limited |
| Manual | ~$28.00 | 5 min | ✗ Not scalable |

*(Example output — your actual numbers will reflect the task you describe.)*

Plus a monthly cost projection so you can see the numbers at scale.

## When to use it

- Before starting any automation project
- When someone asks "can't we just use AI for this?"
- When you're not sure if the task needs judgment or just rules

## Install

Requires Python 3.11+ and an [Anthropic API key](https://console.anthropic.com).

```bash
pip install -e .
export ANTHROPIC_API_KEY=your-key-here
agent-cost-check
```

Or load a saved profile:

```bash
agent-cost-check --profile my-task.yaml
```

## How it works

1. You describe your task (interactively or via YAML)
2. One call to `claude-haiku` estimates cost and feasibility for each approach
3. The result is printed as a formatted table with a monthly projection

No server. No database. No configuration beyond your API key.

## Save and reuse profiles

```bash
agent-cost-check --save my-task.yaml        # save after running
agent-cost-check --profile my-task.yaml     # reuse later
```
