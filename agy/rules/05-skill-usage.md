# Skill Guidelines & Agent Coordination

## Principles of Skill Usage
- **Evaluate Before Action**: Before starting a complex task, review the available skills catalog. When a skill matches the task, proactively activate it and follow its instructions.
- **Disciplined Execution**: Call skills via standard agent mechanisms. When using a skill, strictly follow all checklists, gates, and verification workflows defined within the skill — do not skip verification steps.
- **Do Not Hallucinate Skills**: Only invoke skills that actually exist in the provided catalog; do not invent skill names.
- **Precedence Order in Case of Conflict**:
  1. Direct instructions from the user.
  2. Specific project rules (`AGENTS.md`, `agy/rules/`).
  3. Skill instructions and guidelines.
  4. Default agent behavior.
- **Reporting Impediments**: If skill contents are outdated, conflicting, or blocking a valid action, stop and report to the user instead of deviating arbitrarily.

## Mandatory Default Skills
- **Always Active by Default**: `ponytail` (minimalist coding discipline) and `ponytail-review` (pre-completion code review) are MANDATORY DEFAULT SKILLS on every task. The Agent MUST invoke and apply them automatically on all coding actions without requiring explicit user prompt triggers.

## Enforcement & Verification Mechanism
- **Verification Command**: Every active skill must pass automated static verification via shared harness `python "Z:\Z, general\harness\agy\eval\skill_evaluator.py" --all` (minimum score >= 80.0, zero hard knockout violations).
- **Zero-Hallucination Gate**: Agent invocations referencing non-existent skills are blocked by AST and runtime dispatcher with exit code 1.
- **Companion Evaluation**: Each skill must maintain valid benchmark test cases in `<skill>/evals/evals.json`.
- **Quality Gate & Assertions**: Companion unit test assertions in `tests/unit/` verify skill runtime constraints.
