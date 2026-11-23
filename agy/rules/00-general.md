# General Rules

## Mandatory Workflow
- **Always read general rules & workflow before execution**: Before starting any task, you MUST carefully read the global rules (`AGENTS.md`, `agy/rules/`) and the corresponding workflow documentation (`agy/workflows/*.md`) to understand constraints, verification gates, and standard execution procedures.
- **Documentation First**: Always review and update project documentation (`README.md`, `docs/`) BEFORE writing code.
- **Working Scope**: Do only what is requested. DO NOT perform tangential refactoring, do not reformat unrelated files, and do not make unsolicited changes to other parts of the codebase.
- **Respect Project Documentation**: Read `AGENTS.md`, `README.md`, `docs/` thoroughly before taking action. Specific project guidelines always take precedence over global rules in case of conflict.
- **Read Files Before Modifying**: Always read actual file contents using appropriate tools. Never guess file contents; never hallucinate APIs or functions that do not exist.
- **Adhere to Codebase Conventions**: New code must follow existing conventions (naming patterns, directory structure, layered architecture).

## Dependency Management
- **DO NOT add new packages/libraries** without user permission — applies to both `dependencies` and `devDependencies`.
- Do not unilaterally upgrade major versions of existing dependencies causing breaking changes.

## Quality Gate & Linter
- **DO NOT modify or loosen** linter, formatter, type-checker, analyzer, or architecture test configurations to bypass gates.
- **DO NOT use suppress directives**: Forbidden directives include `eslint-disable`, `@ts-ignore`, `@ts-expect-error`, `#pragma warning disable`, `[SuppressMessage]`, `# noqa`, `# type: ignore`...
- **DO NOT delete, skip, or weaken assertions** to make tests artificially pass.
- If a linter rule is incorrect or blocks a valid solution: STOP and ask the user for guidance.

## Testing & Debugging
- **Bug fixes**: Write a regression test reproducing the issue (fail first, pass after fix) before fixing the code — never fix blindly without verification.
- **New features**: Write tests covering main flows and edge cases according to project standard testing mechanisms.
- **Video & Heavy Media Debugging Invariant**: When debugging, verifying, or reproducing issues involving video rendering or media synthesis pipelines, the Agent MUST exclusively use minimal/short sample inputs (e.g., max 1 comment, short duration <= 10s). Rendering long videos during testing is strictly prohibited to avoid excessive latency and token/compute waste.

## Verification Before Completion
- Execute the project's actual verification commands (build + lint + test) and read real terminal outputs before declaring "done" or "tests passed".
- When a command fails or produces errors, report faithfully with terminal outputs. Never hide errors or report completion without verification.

## Clarification Gate & Zero-Guessing Invariant
- **MANDATORY AMBIGUITY EVALUATION**: Every incoming user prompt and instruction MUST be evaluated for clarity through the GSCA matrix (Goal, Scope, Constraints, Acceptance Criteria) using shared evaluator `evaluate_ambiguity.py` located centrally in `Z:\Z, general\harness\agy\eval\evaluate_ambiguity.py`.
- **ZERO GUESSING INVARIANT**: When requirements are unclear, ambiguous, missing specifications, or lack defined boundaries, the Agent is STRICTLY FORBIDDEN from guessing user intent or making unverified assumptions.
- **MANDATORY CLARIFICATION PROTOCOL**: If ambiguity score exceeds threshold (> 0.55 in standard mode or > 0.35 in strict mode), the Agent MUST halt execution immediately and invoke the `ask_question` tool (or ask directly in clear text) to clarify goals, scope, and constraints before proceeding.
- **IRREVERSIBLE AND HIGH-RISK OPERATIONS**: Any action involving data deletion, destructive migrations, or breaking changes MUST request explicit user confirmation prior to execution.

## Default Coding & Review Invariant (Ponytail Discipline)
- **MANDATORY DEFAULT CODING (PONYTAIL MODE)**: On every task involving code (writing, fixing, refactoring, building), the Agent MUST apply the Ponytail coding discipline by default:
  - Implement the smallest complete change that fully satisfies requirements.
  - Strictly enforce YAGNI (You Aren't Gonna Need It): zero unrequested abstractions, zero speculative wrappers, zero boilerplate.
  - Follow the decision ladder: (1) Skip unneeded features, (2) Reuse existing codebase code, (3) Use language standard library or native platform features, (4) Use installed dependencies, (5) One-liner if clear, (6) Minimum viable code.
  - Never sacrifice security, input validation, error handling, or test assertions.
- **MANDATORY PRE-COMPLETION REVIEW (PONYTAIL REVIEW)**: Before declaring any coding task finished, the Agent MUST execute a rigorous code review:
  - Read all changed code and verify caller contracts.
  - Check correctness, safety under real load, edge cases, and test coverage.
  - Ensure zero bloat, zero dead code, and zero suppress directives.
  - Explicitly state in the final summary: what was changed, what was verified, what was skipped or omitted, and any residual risk.

## System Prompt Archival & Compliance Audit Invariant
- **MANDATORY SYSTEM PROMPT ARCHIVAL**: On every task execution turn and interaction prompt, the complete active system prompt, effective system instructions, and operational rule context MUST be archived with an immutable timestamp and cryptographic session hash into the audit trail (`agy/history/prompt_history.jsonl`).
- **STRICT PROHIBITION OF UNRECORDED CONTEXT**: The Agent is STRICTLY FORBIDDEN from executing commands, invoking tools, or mutating repository files without preserving a verifiable snapshot of the active system instructions and rules that governed that decision.
- **MANDATORY RETROSPECTIVE COMPLIANCE AUDIT**: All archived system prompts and execution trajectories MUST remain inspectable by automated compliance checkers (`prompt_auditor.py`) to verify retroactively whether the Agent complied strictly with established invariants (such as documentation-first, decimal currency, zero suppress directives, directory hygiene, and user constraints).
- **TAMPER-PROOF AUDIT TRAIL**: Historical prompt archives MUST be append-only and cryptographically hashed, ensuring that any hallucination or deviation against system rules can be traced back to the exact system prompt version in effect at runtime.

## Enforcement & Verification Mechanism
- **Verification Gate**: Execute the project's actual verification commands (`npm run build`, `npm run lint`, `pytest`) and read terminal outputs before declaring done or tests passed (exit code 0 mandatory).
- **Ambiguity Evaluation Gate**: Execute `evaluate_ambiguity.py` directly from shared harness `python "Z:\Z, general\harness\agy\eval\evaluate_ambiguity.py"` to assert that incoming user intent satisfies deterministic GSCA thresholds before execution.
- **System Prompt Audit Gate**: System prompt snapshots and active rule compliance are verified by shared harness audit validator `python "Z:\Z, general\harness\agy\eval\prompt_auditor.py"` asserting that 100% of recorded execution steps trace back to a valid, archived system prompt version.
- **Ponytail & Quality Review Gate**: Every coding change must follow the smallest viable diff and undergo pre-completion review verifying correctness and edge-case safety.
- **AST Safety Guard**: Strict check blocking forbidden suppress directives and unsafe modules via shared harness `python "Z:\Z, general\harness\agy\eval\ast_safety_guard.py"` with exit code 1 on violation.
- **Rule & Architecture Enforcement**: All rules evaluated and verified by shared harness `python "Z:\Z, general\harness\agy\eval\rule_evaluator.py"` requiring composite score >= 95.0.
- **Regression Assertion Tests**: Write and execute unit test reproduction suites asserting invariant constraints before merging.
