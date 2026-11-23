---
name: workflow-verification-quality-gate
stage: 6
title: Quality Verification & Verification Gates
attached_skills:
  - agy-auto
  - windows-shell-reliability
eval_tools:
  - agy/eval/ast_safety_guard.py
  - agy/eval/diagnostic_condenser.py
roles:
  - Curator (Pass-by-reference log condensation)
---

# Stage 06: Quality Verification & Verification Gates

> **Objective**: Rigorously execute build, lint, type-check, and automated test commands across the codebase, inspect actual terminal output via **Pass-by-Reference (Diagnostic Condenser)**, run deterministic AST safety checks against verification bypasses, and ensure 0 compilation errors before delivery.

---

## 1. Attached Skills, Tools & Collaborative Roles

### 1.1. Procedural Skills
* **`agy-auto`**: Configuration and orchestration of automated verification checkpoints (PreToolUse security gate and verification gates), enabling autonomous, safe test validation.
* **`windows-shell-reliability`**: Management of long-running build/test commands, accurate exit code propagation, and non-truncated output handling on Windows PowerShell.

### 1.2. Deterministic Python Tools (Anti-Reward Hacking)
* **`agy/eval/ast_safety_guard.py`**: Static AST and source scanner detecting:
  - Prohibited dangerous imports (`subprocess`, `socket`, `pty`, etc.).
  - Quality gate suppression directives (`@ts-ignore`, `@ts-expect-error`, `eslint-disable`, `# noqa`, `# type: ignore`).
  - Assertion tampering or test skips (`test.skip`, `assert True`, empty test bodies).
* **`agy/eval/diagnostic_condenser.py`**: Diagnostic error extractor utilizing **Pass-by-Reference**: Stores large 10,000-line logs to disk and extracts only the failing test name, assertion error, and 3-line traceback into the Context Window, saving 99% of context tokens.

### 1.3. Role of the Context Curator
* **Context Curator** applies **Artifact Folding**:
  - Never dumps raw multi-thousand-line terminal logs into context, preventing Attention Dilution.
  - Folds test logs into a reference pointer (`file:///path/to/run.log`) with a concise diagnostic JSON summary.

---

## 2. Step-by-Step Execution Guide

### Step 1: AST Safety & Discipline Scan (AST Safety Guard)
Prior to running build and test commands, execute the static python scanner:
```bash
python "agy/eval/ast_safety_guard.py" "<source_directory>"
```
- **Exit code = 0**: Clean; no suppression directives, no empty test bypasses.
- **Exit code = 1**: VIOLATION DETECTED. The agent must return to the source code and eliminate violations. Never bypass quality gates with `@ts-ignore` or `eslint-disable`.

### Step 2: Execute Real Project Build & Test Commands
Run verification commands sequentially via `run_command`:

1. **Type-Checking & Compilation**:
   ```bash
   npm run build # or npx tsc --noEmit / cargo check / dotnet build / go build
   ```
2. **Linter & Formatter**:
   ```bash
   npm run lint
   ```
3. **Comprehensive Test Suite**:
   ```bash
   npm test
   ```

### Step 3: Condense Failures via Diagnostic Condenser (If Errors Occur)
If a test or build fails producing voluminous logs:
- Route logs through the condenser to pinpoint the exact failure:
  ```bash
  python "agy/eval/diagnostic_condenser.py" "<path_to_log_file>"
  ```
- The Curator loads the compact JSON summary (failing test name, error message, 3-line traceback) into the Context Window so the agent can pinpoint the exact line to fix.

### Step 4: Strict Verification Gate Rules
> [!CAUTION]
> **STRICT PROHIBITIONS**:
> - Strictly **FORBIDDEN** to declare "done", "build passed", or "tests passed" without actually running the terminal commands and inspecting live outputs.
> - **FORBIDDEN to use suppression directives** (`@ts-ignore`, `eslint-disable`, `# noqa`, etc.) to artificially bypass gates.
> - **FORBIDDEN to delete, skip, or weaken assertions** to fake passing tests.
> - If compilation errors or test failures occur: MANDATORY to resolve 100% of issues in production code and re-verify from the beginning.

### Step 5: Security Review & Secret Leakage Prevention
1. Inspect the Git diff prior to staging:
   ```bash
   git status
   git diff
   ```
2. Guarantee no accidental staging of:
   - Environment files `.env`, `.env.local` containing real API keys.
   - Private keys or SSL certificates (`*.pem`, `*.key`).
   - Temporary files, scratch scripts, or logs containing PII/tokens.

---

## 3. Deliverables & Artifacts
- `ast_safety_guard.py` verification report with 0 violations.
- Live terminal execution output confirming:
  - Exit code = 0.
  - 0 TypeScript compilation errors.
  - 0 unresolved linter warnings.
  - 100% test suites passed.

---

## 4. Gate Exit Criteria
> [!IMPORTANT]
> Transition to **Stage 07: Deployment & Release** only when:
> 1. `ast_safety_guard.py` exits with code 0 (zero suppression directives or test skips).
> 2. All project verification commands (build + lint + test) succeed with exit code 0.
> 3. Real terminal outputs have been directly inspected and verified 100% error-free.
