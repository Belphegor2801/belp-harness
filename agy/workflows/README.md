# Master Workflow Guide & Skills Matrix

> **Central Orchestration Document**: Defines the complete software development lifecycle (SDLC) for the AI Agent, establishing sequential stages, expected deliverables, verification gates, and **mandatory attached skills** for every phase.

---

## 1. Workflow Invariants

1. **Read Universal Rules & Workflows First**: Mandatory to inspect `AGENTS.md` (or `agy/rules/`) and this workflow guide before executing any user instruction.
2. **Documentation First**: Always prepare or update technical documentation (`README.md`, `docs/`) BEFORE writing production code.
3. **Stage-Gated Execution**: Complete and pass the Quality Gate of the current stage before progressing to the subsequent stage.
4. **Context-Aware Skill Invocation**: At each stage, the agent actively consults and adheres to the checklists in the specified attached skills.
5. **Verification First**: Declare completion only after executing real build/test commands and directly inspecting live outputs (0 compilation errors, 0 test failures).

---

## 2. SDLC Lifecycle & Skill Interaction Diagram

```mermaid
flowchart TD
    TaskIn["User Goal / Instruction"] --> S1["Stage 1: Discovery & Requirements Analysis<br/><i>Skills: reverse-engineer-anything, notebooklm, dispatch</i>"]
    
    S1 --> Gate1{"Gate 1: GSCA Clear?"}
    Gate1 -- "Ambiguous" --> Ask["ask_question (Clarify with User)"]
    Ask --> TaskIn
    Gate1 -- "Pass" --> S2["Stage 2: Architecture, Planning & Docs<br/><i>Skills: antigravity-workflows, writing-skills</i>"]
    
    S2 --> Gate2{"Gate 2: Docs & TASKS.md Ready?"}
    Gate2 -- "Pass" --> BranchUI{"Involves Frontend UI?"}
    
    BranchUI -- "Yes (UI)" --> S3["Stage 3: UI/UX & Frontend Design<br/><i>Skills: ui-ux-pro-max, frontend-design, design-it, ui-style</i>"]
    BranchUI -- "No (Backend only)" --> S4["Stage 4: Data Architecture & Storage<br/><i>Skills: data-storage-consistency</i>"]
    S3 --> S4
    
    S4 --> Gate3{"Gate 3: Contract & Data Model Stable?"}
    Gate3 -- "Pass" --> S5["Stage 5: Implementation & TDD<br/><i>Skills: windows-shell-reliability, powershell-windows, gpu-server-management</i>"]
    
    S5 --> S6["Stage 6: Quality Verification & Build Gate<br/><i>Skills: agy-auto, windows-shell-reliability</i>"]
    
    S6 --> Gate4{"Gate 4: Build & Test Pass 100%?"}
    Gate4 -- "Errors / Failures" --> S5
    Gate4 -- "100% Pass" --> S7["Stage 7: Deployment & Release<br/><i>Skills: cloudflare-pages, cloudflare-zero-trust</i>"]
    
    S7 --> S8["Stage 8: Self-Evaluation & Skill Evolution<br/><i>Skills: skill-evolution, writing-skills, agy-auto</i>"]
    
    S8 --> Complete["Task Complete"]
```

---

## 3. Stages, Attached Skills & Quantitative Verification Matrix

| Stage | Stage Name | Primary Objective | Attached Skills | Deterministic Evaluator (Anti-Reward Hacking) | Triad Role | Detailed Playbook |
| :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| **01** | **Discovery & Requirements Analysis** | Deep intent disambiguation, GSCA decomposition, quantitative ambiguity scoring. | `reverse-engineer-anything`<br/>`notebooklm`<br/>`dispatch` | `agy/eval/evaluate_ambiguity.py` | Generator | [`01-requirements-analysis.md`](./01-requirements-analysis.md) |
| **02** | **Architecture & Planning** | Documentation-first authoring, task breakdown, git safety baseline. | `antigravity-workflows`<br/>`writing-skills` | N/A (Documentation Gate) | Generator & Curator | [`02-architecture-planning.md`](./02-architecture-planning.md) |
| **03** | **UI/UX & Frontend Design** | Dark/Light mode design complying with WCAG AA, 100% composition from `belp-ui-kit`. | `ui-ux-pro-max`<br/>`frontend-design`<br/>`design-it`<br/>`ui-style` | N/A (UI Token & Component Gate) | Generator | [`03-ui-ux-design.md`](./03-ui-ux-design.md) |
| **04** | **Data & Storage Consistency** | Exact decimals, UTC timestamps (ISO-8601), optimistic locking, schema migration tools. | `data-storage-consistency` | N/A (Schema Migration Gate) | Generator | [`04-backend-storage.md`](./04-backend-storage.md) |
| **05** | **Implementation & TDD** | Red -> Green -> Refactor cycle, impasse detection ($\ge 3$ consecutive failures). | `windows-shell-reliability`<br/>`powershell-windows`<br/>`gpu-server-management` | N/A (Unit Test Suite) | Generator & Reflector | [`05-implementation-tdd.md`](./05-implementation-tdd.md) |
| **06** | **Quality Verification & Gates** | Real build & test execution, linter/type checks, pass-by-reference log condensation. | `agy-auto`<br/>`windows-shell-reliability` | `agy/eval/ast_safety_guard.py`<br/>`agy/eval/diagnostic_condenser.py` | Curator | [`06-verification-quality-gate.md`](./06-verification-quality-gate.md) |
| **07** | **Deployment & Release** | Static/full-stack web deployment, Zero Trust policies, Conventional Git commits. | `cloudflare-pages`<br/>`cloudflare-zero-trust` | N/A (Production Build & Git Diff) | Curator | [`07-deployment-infrastructure.md`](./07-deployment-infrastructure.md) |
| **08** | **Self-Improvement & Evolution** | Capability gap analysis, 4-tier evolution (Memory, Prompt, Tool, Scaffolding), Zero Regression. | `skill-evolution`<br/>`skill-evaluation`<br/>`writing-skills`<br/>`agy-auto` | `agy/eval/regression_benchmarks.py`<br/>`agy/eval/skill_evaluator.py`<br/>`agy/eval/token_tracker.py` | Reflector & Curator | [`08-self-improving-evolution.md`](./08-self-improving-evolution.md) |

---

## 4. Stage-by-Stage Skill Activation Guide

### When starting a stage:
1. Open and review the corresponding playbook (`01-*.md` to `08-*.md`).
2. Inspect the **Attached Skills** assigned to the stage.
3. Activate and apply rules from each attached skill:
   - Complex codebases or legacy binary reverse-engineering: activate `reverse-engineer-anything`.
   - UI screen or component engineering: activate `ui-style` and `ui-ux-pro-max`.
   - Databases, schemas, currency, or timestamps: activate `data-storage-consistency`.
   - Windows PowerShell scripts and command execution: activate `windows-shell-reliability` and `powershell-windows`.
   - Web hosting or access control deployment: activate `cloudflare-pages` and `cloudflare-zero-trust`.
   - Procedural skill creation or recurring workflow standardization: activate `skill-evolution` and `writing-skills`.

---
