---
name: skill-evaluation
description: >-
  Evaluate, lint, and benchmark skills, prompt templates, and procedural runbooks.
  Validates YAML frontmatter, detects contradictions with repository rules, verifies
  cognitive load, and runs companion eval suites. Use during Stage 08 or before skill promotion.
  Triggers: "eval", "evaluation", "benchmark skill", "test skill", "lint prompt", "check skill".
---

# Skill Evaluation & Quality Benchmarking Engine

The `skill-evaluation` skill provides automated, deterministic quality verification for all procedural skills, prompt templates, and operational runbooks within the Antigravity Harness.

## 1. When to Use (Trigger Conditions)

- During **Stage 08: Self-Evaluation & Skill Evolution** whenever the agent synthesizes a candidate skill to address a Capability Gap.
- Before promoting any candidate skill from an isolated branch/sandbox into `agy/skills/`.
- When modifying existing skills to prevent prompt drift, cognitive bloat, or rule regressions.
- When auditing the repository's active skill catalog for compliance with system invariants.

## 2. Four Core Evaluation Dimensions

1. **Frontmatter Schema & Naming**:
   - YAML frontmatter must strictly include `name` and `description`.
   - `name` must follow standard lowercase kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`).
   - `description` must exceed minimum length thresholds and specify explicit trigger conditions.

2. **Repository Invariant Enforcement (Anti-Contradiction)**:
   - Skills must NOT introduce or tolerate quality gate suppressions (`@ts-ignore`, `eslint-disable`, `# noqa`, etc.).
   - Frontend skills must enforce `belp-ui-kit` standards and forbid native HTML controls or inline styling.
   - Backend skills must enforce UTC ISO-8601 timestamps and exact decimal arithmetic.

3. **Cognitive Load & Prompt Length Bounds**:
   - Skills must not exceed 500 lines without modularization into references or helper scripts.
   - Warnings are issued for prompts exceeding 350 lines to prevent context dilution (Attention Dilution).

4. **Companion Evaluation Suites (Zero-Regression Testing)**:
   - Validates that candidate skills provide companion test cases (`evals/evals.json` or `tests/`).
   - Executes test cases deterministically to verify intended behavioral outputs.

## 3. Step-by-Step Execution Guide

### Step 1: Generate Evaluation Scaffold (For New Candidate Skills)
When authoring a new skill in an isolated workspace, generate a standardized benchmark scaffold:
```bash
python "agy/eval/skill_evaluator.py" --scaffold "<path_to_candidate_skill_dir>"
```
This generates `evals/evals.json` containing template test cases with assertion rubrics.

### Step 2: Populate Domain Test Cases
Define 2-5 deterministic test cases in `evals/evals.json`:
- Standard invocation with expected keyword matches.
- Negative boundary tests verifying constraint enforcement.

### Step 3: Run Deterministic Skill Evaluation
Execute the deterministic evaluator via Python:
```bash
python "agy/eval/skill_evaluator.py" --target "<path_to_candidate_skill_dir>"
```
- **Exit code = 0 (Pass)**: Score $\ge 80$, zero critical invariant violations.
- **Exit code = 1 (Fail)**: Critical errors detected. The agent must resolve all flagged errors before requesting promotion.

### Step 4: Audit Entire Active Catalog
Verify that all skills in `agy/skills/` pass simultaneously:
```bash
python "agy/eval/skill_evaluator.py" --all
```

## 4. Promotion Gate Criteria
> [!IMPORTANT]
> A candidate skill may ONLY be promoted into `agy/skills/` when:
> 1. `skill_evaluator.py` returns exit code 0 with a score $\ge 80$.
> 2. Zero errors or forbidden pattern violations exist.
> 3. Golden Regression Benchmarks (`regression_benchmarks.py`) achieve a 100% pass rate.
