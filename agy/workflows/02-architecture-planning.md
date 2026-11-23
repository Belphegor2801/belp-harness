---
name: workflow-architecture-planning
stage: 2
title: Architecture, Planning & Documentation
attached_skills:
  - antigravity-workflows
  - writing-skills
---

# Stage 02: Architecture, Planning & Documentation

> **Objective**: Design the solution architecture, update technical documentation following the **Documentation First** rule, decompose granular actionable tasks, and verify Git safety boundaries.

---

## 1. Attached Skills

* **`antigravity-workflows`**: Guidance for constructing and orchestrating multi-step workflows, setting verified checkpoints, and branching logic across complex tasks.
* **`writing-skills`**: Standards for technical documentation, requirements specification, operational runbooks, and clear, maintainable markdown structures.

---

## 2. Step-by-Step Execution Guide

### Step 1: Mandatory Principle: Documentation First
> [!IMPORTANT]
> **STRICTLY DO NOT write production implementation code before the relevant documentation is prepared and updated.**
> All design decisions, API contracts, and data structures must be documented first.

Update or create documentation files under `docs/`:
1. **`docs/REQUIREMENTS.md`**:
   - Add Functional Requirements (FR) and Non-Functional Requirements (NFR).
   - Document edge cases, failure modes, and expected system behavior.
2. **`docs/ARCHITECTURE.md`**:
   - Render Mermaid architecture diagrams illustrating relations between new components/services.
   - Specify API Contracts (Endpoints, Request/Response payloads, HTTP status codes, error models).
   - Detail data flows, state machines, and sequence diagrams.
3. **`docs/TASKS.md`**:
   - Decompose high-level goals into small, independent, testable tasks.
   - Maintain progress status: `[ ]` (pending), `[/]` (in-progress), `[x]` (completed).

### Step 2: Establish Git Safety & `.gitignore` Baseline
1. Check whether the project repository is initialized:
   - If not initialized: run `git init`.
2. Inspect `.gitignore` to guarantee secrets and temporary artifacts are excluded:
   - Secrets & environments: `.env`, `.env.*` (excluding `.env.example`), `*.pem`, `*.key`.
   - Build artifacts & dependencies: `node_modules/`, `dist/`, `build/`, `bin/`, `obj/`, `__pycache__/`, `.venv/`.
   - OS & editor files: `.DS_Store`, `Thumbs.db`.

---

## 3. Deliverables & Artifacts
- Updated `docs/REQUIREMENTS.md`.
- Updated `docs/ARCHITECTURE.md` with Mermaid diagrams and API specifications.
- Updated `docs/TASKS.md` with sequential, verifiable task lists.
- Secure `.gitignore` preventing accidental secret commits.

---

## 4. Gate Exit Criteria
> [!IMPORTANT]
> Transition to the next stage only when:
> 1. Documents in `docs/` completely articulate the intended design and contracts.
> 2. `docs/TASKS.md` provides an actionable task breakdown for tracking progress.
> 3. *If the feature involves frontend UI*: Transition to **Stage 03: UI/UX & Frontend Design**.
> 4. *If the feature is pure backend / database / CLI*: Skip directly to **Stage 04: Data Architecture & Storage**.
