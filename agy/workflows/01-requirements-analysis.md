---
name: workflow-requirements-analysis
stage: 1
title: Requirements Analysis & Discovery
attached_skills:
  - reverse-engineer-anything
  - notebooklm
  - dispatch
eval_tools:
  - agy/eval/evaluate_ambiguity.py
---

# Stage 01: Requirements Analysis & Discovery

> **Objective**: Comprehensively disambiguate user intent, analyze the current state of codebase and documentation, and quantitatively measure ambiguity using a deterministic algorithm (preventing LLM reward hacking) before touching production code.

---

## 1. Attached Skills & Verification Tools

### 1.1. Procedural Skills
* **`reverse-engineer-anything` (rea)**: Analyze existing codebase architecture, dissect source code, trace data flows and module dependencies when assigned tasks in complex projects.
* **`notebooklm`**: Query and synthesize knowledge from business documents, specifications, or reference docs indexed in NotebookLM via MCP.
* **`dispatch`**: Decompose large tasks into independent work streams to delegate or segment analysis across subagents when appropriate.

### 1.2. Deterministic Python Tool (Anti-Reward Hacking)
* **`agy/eval/evaluate_ambiguity.py`**: Quantitative clarity evaluator for the GSCA Matrix. The deterministic script computes the Ambiguity Score; the LLM agent never self-scores.

---

## 2. Role of the Context Generator in Stage 1
The **Context Generator** is responsible for:
1. Synthesizing context from three memory tiers:
   - **Semantic Memory**: Inspect architectural rules in `agy/rules/`.
   - **Episodic Memory**: Check whether this task has previously triggered user corrections. If so, automatically activate **Strict Mode** (tightening the ambiguity threshold to $0.35$).
   - **Procedural Memory**: Identify existing skills matching the problem domain.
2. Assembling a consolidated context brief maximizing the Signal-to-Noise Ratio (SNR).

---

## 3. Step-by-Step Execution Guide

### Step 1: Inspection & Current State Assessment
1. Use `read_file` to directly inspect existing project documentation:
   - `README.md`, `docs/REQUIREMENTS.md`, `docs/ARCHITECTURE.md`, `docs/TASKS.md`.
   - Project rule file `AGENTS.md` (if present).
2. Inspect directory structure and configured dependencies (`package.json`, `Cargo.toml`, `requirements.txt`).
3. Never guess file contents or hallucinate non-existent APIs or functions.

### Step 2: GSCA Matrix Decomposition
Construct the 4 core dimensions:
- **Goal**: The single, concrete target outcome upon task completion (formulated with active verbs).
- **Scope**:
  - *In-Scope*: Exact list of files, modules, functions, or endpoints permitted to be created or modified.
  - *Out-of-Scope*: Components that must NOT be touched (preventing uncontrolled refactoring).
- **Constraints**:
  - Mandatory UI library (`belp-ui-kit`), no native HTML elements, no inline styling.
  - Language: English code/commits, Vietnamese UI copy.
  - Data storage: UTC ISO-8601 timestamps, exact decimals for currency/quantities.
  - Quality gates: 0 linter errors, 0 TypeScript errors, 0 test failures.
- **Acceptance Criteria**:
  - Unambiguous, measurable verification criteria determining when the feature is complete.

### Step 3: Deterministic Ambiguity Evaluation via Python
Execute the ambiguity evaluation via `run_command`:
```bash
python "agy/eval/evaluate_ambiguity.py" --goal "<Goal>" --scope "<Scope>" --constraints "<Constraints>" --ac "<Acceptance Criteria>"
# If user correction history exists, add the --strict flag:
# python "agy/eval/evaluate_ambiguity.py" --goal "..." --strict
```

**Outcome Decision Rules**:
- **Exit code = 0 (PROCEED)**: Request is sufficiently clear (Ambiguity Score $\le 0.55$, or $\le 0.35$ in strict mode). Authorized to advance to Stage 02.
- **Exit code = 2 (CLARIFY)**: Ambiguity exceeds the safety threshold!
  - **STOP IMMEDIATELY**.
  - Use `ask_question` to ask targeted clarifying questions addressing the specific deficiencies flagged by the script.
  - Never hallucinate business logic while ambiguity remains above threshold.

---

## 4. Deliverables & Artifacts
- Validated and confirmed GSCA Matrix.
- `evaluate_ambiguity.py` evaluation result indicating `PROCEED`.
- Impact Analysis identifying affected files and modules in the existing codebase.

---

## 5. Gate Exit Criteria
> [!IMPORTANT]
> Transition to **Stage 02: Architecture & Planning** only when:
> 1. The GSCA Matrix receives a deterministic `PROCEED` decision from `evaluate_ambiguity.py`.
> 2. The exact list of in-scope files and modification boundaries is fully established.
