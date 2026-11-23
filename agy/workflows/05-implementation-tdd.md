---
name: workflow-implementation-tdd
stage: 5
title: Implementation & TDD
attached_skills:
  - windows-shell-reliability
  - powershell-windows
  - gpu-server-management
roles:
  - Generator (Minimal code generation)
  - Reflector (Local minimum impasse detection)
---

# Stage 05: Implementation & TDD

> **Objective**: Author clean, maintainable production code following Test-Driven Development (Red -> Green -> Refactor), combining the Generator (minimal code synthesis) and Reflector (detecting local minimum traps upon $\ge 3$ consecutive failures) while executing safe shell operations on Windows environments.

---

## 1. Attached Skills & Collaborative Roles

### 1.1. Procedural Skills
* **`windows-shell-reliability`**: Reliable command execution on Windows: forward/backward slash paths, UTF-8 encoding, avoiding bash chaining (`&&`), child process timeouts, and output buffer management.
* **`powershell-windows`**: PowerShell Windows syntax reference: special operators (`<`, `>`, `|`), `$ErrorActionPreference`, and robust scripts for Node.js or Python invocation.
* **`gpu-server-management`**: Guidance for configuring, provisioning, and monitoring NVIDIA GPU resources and VRAM usage during AI/ML workloads.

### 1.2. Collaborative Self-Improving Roles
* **Generator**: Acts as the dedicated Coder Agent. Synthesizes the minimal code required to turn failing tests green while adhering to YAGNI, DRY, and SOLID principles.
* **Reflector**: Acts as the Monitor Agent. Tracks test results. If the **same failure or error repeats $\ge 3$ consecutive times**, the Reflector triggers a **Local Minimum Trap Alert** to halt repetitive trial-and-error and redirect strategy.

---

## 2. Step-by-Step Execution Guide

### Step 1: Test-Driven Development (TDD) Lifecycle
1. **RED (Fail First)**:
   - Author a test specifying the new feature or reproducing an existing defect.
   - Run the test and verify that it genuinely fails for the expected reason.
   - Strictly DO NOT fix bugs or implement features without verification tests.
2. **GREEN (Pass Test)**:
   - The Generator writes the simplest, minimal production code needed to pass the test.
   - Do not write speculative code not covered by tests (YAGNI).
3. **REFACTOR (Optimize & Clean)**:
   - Refactor code to eliminate duplication (DRY).
   - Enforce clean layer boundaries: Presentation ↔ Application ↔ Domain ↔ Infrastructure.
   - Guarantee full end-to-end async handling; propagate `AbortSignal` / `CancellationToken`; never block async threads.

### Step 2: Reflector Monitoring & Impasse Handling
- During TDD execution:
  - Count occurrences of identical error codes or assertion failures.
  - **If the same failure repeats $\ge 3$ times**:
    - STOP ad-hoc editing immediately.
    - Analyze: *Is the system missing a dedicated utility, domain concept, or library abstraction?*
    - Trigger Capability Gap analysis to prepare autonomous skill evolution rather than exhausting context tokens.

### Step 3: Language & Clean Code Conventions
1. **Source code, identifiers, variables, functions, classes**: Strictly **English**.
2. **Commit messages, technical comments in code**: **English**.
3. **User interface copy (labels, messages, titles)**: **Vietnamese** (unless i18n configured).
4. **Button Naming Pattern**: Mandatory formula `Add + <Entity Name>` (e.g., `Add Task`, `Add Category`). Forbidden: `New Task`, `+ Add`, `Create New`.

### Step 4: TypeScript Props Synchronization (Anti-TS2739) & Defensive Parsing
1. Always prefer optional props (`prop?: Type`) with safe defaults when adding child props.
2. If marked required, update all parent call sites simultaneously. Never tolerate `TS2739` or `TS2741`.
3. Defensive API envelope handling: `const items = Array.isArray(data) ? data : data?.items || [];`.

---

## 3. Deliverables & Artifacts
- Unit test suite covering happy paths and edge cases.
- Clean production code complying with SOLID.
- All unit tests passing (Green).

---

## 4. Gate Exit Criteria
> [!IMPORTANT]
> Transition to **Stage 06: Quality Verification & Gates** only when:
> 1. All newly authored unit tests pass (Green).
> 2. No unaddressed local minimum impasses ($\ge 3$ repeated failures).
> 3. Code conforms to language conventions (English identifiers, Vietnamese UI copy) with zero forbidden inline styles.
