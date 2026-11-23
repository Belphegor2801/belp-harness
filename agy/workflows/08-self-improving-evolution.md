---
name: workflow-self-improving-evolution
stage: 8
title: Self-Evaluation, Synthesis & Skill Evolution
attached_skills:
  - skill-evolution
  - skill-evaluation
  - writing-skills
  - agy-auto
eval_tools:
  - agy/eval/regression_benchmarks.py
  - agy/eval/skill_evaluator.py
  - agy/eval/token_tracker.py
roles:
  - Generator (Candidate tool & skill synthesis)
  - Reflector (Capability gap & impasse detection)
  - Curator (Curation, knowledge storage & benchmark enforcement)
memory_layers:
  - Episodic Memory
  - Semantic Memory
  - Procedural Memory
adaptation_vectors:
  - Memory Evolution
  - Prompt Evolution
  - Tool Evolution
  - Scaffolding Evolution
---

# Stage 08: Self-Evaluation, Synthesis & Skill Evolution

> **Objective**: Close the AI Agent's Self-Improving Loop: coordinate the **Generator - Reflector - Curator** triad, leverage **3 hierarchical memory tiers**, advance across **4 adaptation vectors (Memory, Prompt, Tool, Scaffolding)**, and enforce **Zero-Regression** benchmarks via independent deterministic Python tooling (anti-reward hacking).

---

## 1. Context Triad Architecture

The self-improving mechanism operates via three cognitive roles:

```mermaid
flowchart LR
    Reflector["🔍 REFLECTOR<br/>(Monitoring & Reflection)<br/>• Catches errors repeated >= 3 times<br/>• Detects Capability Gaps<br/>• Analyzes post-session mistakes"]
    
    Generator["⚡ GENERATOR<br/>(Initialization & Synthesis)<br/>• Assembles high-SNR Prompt Brief<br/>• Synthesizes candidate Tools<br/>• Authors companion Unit Tests"]
    
    Curator["🛡️ CURATOR<br/>(Curation & Storage)<br/>• Runs AST Safety & Benchmarks<br/>• Folds logs (Artifact Folding)<br/>• Promotes / Rolls back skills"]

    Reflector -->|Detects Gap / Impasse| Generator
    Generator -->|Candidate Tool + Tests| Curator
    Curator -->|Zero-Regression Passed| ProceduralStore[("Procedural Memory")]
    Curator -->|Correction Learnings| EpisodicStore[("Episodic Memory")]
```

1. **Reflector (Monitoring & Introspection)**:
   - Tracks entire execution workflows.
   - Identifies local minimum impasses (identical errors repeated $\ge 3$ times).
   - Reflects post-task to detect Capability Gaps.
2. **Generator (Synthesis & Assembly)**:
   - Aggregates insights from all three memory tiers to compose context briefs with maximal Signal-to-Noise Ratio (SNR).
   - Upon identifying a Gap: functions as a Tool Synthesizer, generating candidate utility code along with unit tests.
3. **Curator (Verification & Preservation)**:
   - Evaluates candidate tools against deterministic Golden Regression Benchmarks in Python.
   - Enforces the Zero Regression quality gate.
   - Persists validated knowledge into the appropriate memory layer.

---

## 2. Hierarchical 3-Tier Memory Architecture

1. **Episodic Memory (Events & Historical Learnings)**:
   - Persists session histories, action sequences, and notably **user corrections**.
   - Structured record format: `(misunderstood_action, correct_action, prevention_rule)`.
   - When a user issues a correction (e.g., *"Do not use inline styles"*), this rule is permanently stored and automatically injected into subsequent session prompts to prevent recurrence.
2. **Semantic Memory (Repository Standards & Structured Invariants)**:
   - Contains immutable project guidelines: SOLID, Clean Architecture, mandatory `belp-ui-kit`, UTC ISO-8601 timestamps, exact `decimal` types.
   - Located in `agy/rules/` and bundled into `AGENTS.md`.
3. **Procedural Memory (Procedural Skills & Executable Catalog)**:
   - Index of standalone invocable tools, skills, and runbooks (`agy/skills/`).
   - Managed with SemVer versioning with instant rollback capability if regressions occur.

---

## 3. The 4 Adaptation Vectors

AI Agents cannot adjust model weights directly; therefore, all self-improvement is realized across 4 scaffolding vectors:

| Adaptation Vector | Mechanism | Storage & Update Target |
| :--- | :--- | :--- |
| **1. Memory Evolution** | Automatically records postmortems from failures or user corrections; expands project institutional knowledge. | `docs/`, `user_corrections.jsonl`, `AGENTS.md`. |
| **2. Prompt Evolution** | Reflector and Generator optimize prompt brief structures, automatically injecting negative constraints to prevent common errors. | Dynamic context brief, `agy/rules/`. |
| **3. Tool Evolution** | Autonomous Python tool synthesis when a Capability Gap is identified; sandboxed testing and promotion into procedural skills. | `agy/skills/<new-skill>/SKILL.md`. |
| **4. Scaffolding Evolution** | Refines workflow procedures, upgrades Golden Benchmarks, and tightens automated quality gates. | `agy/workflows/*.md`, `agy/eval/*.py`. |

---

## 4. Step-by-Step Execution Guide

### Step 1: Introspection & Lesson Recording (Reflector)
1. Post-task self-reflection questions:
   - *Did any step encounter repetitive failures ($\ge 2$ times)?*
   - *Did the user issue any corrections regarding expected behavior?*
2. Record lessons and prevention rules into [`agy/history/`](../history/README.md) with automatic token attribution:
   ```bash
   python "agy/eval/record_learning.py" \
     --type USER_CORRECTION \
     --title "<Concise Title>" \
     --trigger "<User Prompt / Correction>" \
     --misunderstood "<Flawed Behavior>" \
     --correct "<Intended Correct Behavior>" \
     --rule "<Durable Prevention Rule>" \
     --files "<Affected Files>"
   ```
   *(Note: Token consumption and task percentage are measured automatically via `token_tracker.py` and logged to `records.jsonl`).*

### Step 2: Capability Gap Assessment
1. Evaluate:
   - *Is there a recurring complex pattern that lacks a dedicated procedural skill?*
   - *Does this synthesized tool provide reusable value for future tasks?*
2. If a Gap is identified: The Generator drafts a specification for the new skill (Name, Trigger conditions, Input/Output, Golden Test Cases).

### Step 3: Candidate Synthesis & Sandboxed Verification
1. **Generator Synthesizes Implementation**: Authors candidate script, `SKILL.md`, and companion evaluation scaffold in an isolated workspace (`workspace="branch"`):
   ```bash
   python "agy/eval/skill_evaluator.py" --scaffold "<path_to_candidate_skill>"
   ```
2. **Static AST Safety Check**: Run `python agy/eval/ast_safety_guard.py` ensuring no prohibited imports or verification bypasses.
3. **Deterministic Skill Evaluation**: Run `python agy/eval/skill_evaluator.py --target "<path_to_candidate_skill>"` to verify frontmatter, rules compliance, and test cases. Score must be $\ge 80$.
4. **Internal Unit Tests**: Verify the candidate passes 100% of its own test suite.

### Step 4: Deterministic Zero-Regression Gate (Anti-Reward Hacking)
> [!CAUTION]
> **NEVER PERMIT LLM AGENT SELF-SCORING (ANTI-REWARD-HACKING)**.
> Skill promotion must be determined strictly by the deterministic Python runner `regression_benchmarks.py`.

Execute the regression benchmarks:
```bash
python "agy/eval/regression_benchmarks.py" --candidate "<path_to_candidate_skill>"
```
- **Exit code = 0 (PROMOTE)**: Candidate passes 100% of Golden Benchmarks (including `skill_evaluator.py --all`) with zero regressions $\rightarrow$ **The Curator promotes the skill into `agy/skills/`**.
- **Exit code = 1 (REJECT / ROLLBACK)**: Regressions detected $\rightarrow$ **Immediately reject promotion**, discard sandbox, and record the failure rationale to Episodic Memory.

---

## 5. Deliverables & Artifacts
- Durable lessons recorded in system history (`agy/history/`).
- `regression_benchmarks.py` execution report resulting in `PROMOTE`.
- Newly validated skill promoted to Procedural Memory (if applicable).

---

## 6. Task Completion Criteria
> [!IMPORTANT]
> The task is officially complete when:
> 1. Production feature works reliably and satisfies all verification gates.
> 2. Zero-Regression 100% pass confirmed by the deterministic Python runner.
> 3. Episodic learnings and durable rules have been safely persisted.
