---
name: skill-evolution
description: "Automated workflow for detecting capability gaps, synthesizing candidate skills, evaluating them in isolated sandboxes, and promoting them into Procedural Memory with a deterministic Zero-Regression gate."
risk: none
source: self
date_added: "2026-11-14"
---

# Skill Evolution & Quality Gate Engine

This skill guides the AI agent through the automated Self-Improving Loop natively inside the Antigravity Harness.

## 1. Trigger Conditions

- When encountering repetitive tasks or complex patterns not covered in existing skills.
- When standardizing a multi-step workflow into a reusable procedural skill.
- When the user explicitly requests self-learning, skill creation, or prompt/scaffolding improvements.

## 2. Four-Step Skill Evolution Process

### Step 1: Candidate Skill Synthesis
Create the standard package structure in an isolated branch or temporary directory:
```
<skill-name>/
├── SKILL.md          # Task specification, step-by-step instructions, safety rules
├── scripts/           # Supporting execution scripts (if any)
└── tests/             # Automated test suite validating behavior
```
- `SKILL.md` must adhere to Antigravity Skill standards:
  - YAML frontmatter: `name`, `description`, `risk`, `source`, `date_added`.
  - Actionable instructions, concrete usage patterns, and edge case handling.

### Step 2: Isolated Sandbox Verification
- Initialize an isolated environment:
  - Use a branched workspace (`workspace="branch"` via subagent or temporary directory).
- Execute the candidate's test suite using real testing commands (`python -m unittest`, `npm test`, etc.).
- **Zero Side Effects**: The candidate must not mutate files outside its allocated scope and must not bypass security guardrails.

### Step 3: Golden Regression Benchmarks Gate
- Once the candidate's own unit tests achieve a 100% pass rate, execute the system's Golden Regression Benchmarks:
  - Verify that core capabilities, rules, and existing skills remain intact and conflict-free.
  - Required pass rate: **100% (Zero Regression)**.

### Step 4: Promotion & Memory Recording
- Promote the validated skill directory into `agy/skills/<skill-name>/`.
- Update Procedural Memory index.
- Run `node bundle.js` to bundle the updated standards into `AGENTS.md`.
- Persist an audit record to Episodic Memory (`agy/history/records.jsonl`):
  - Skill name, timestamp, motivation, test results, and validation hashes.
