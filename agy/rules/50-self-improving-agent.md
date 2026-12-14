# Self-Improving Agent Architecture Rules (Antigravity Native)

> Defines universal operational standards for a self-improving AI agent utilizing scaffolding evolution directly within the Antigravity Harness (Rules, Skills, Workflows) without model weight fine-tuning.

---

## 1. Core Principles of Self-Improving Harness

- **Scaffolding Evolution over Model Fine-Tuning**: All self-improvement occurs within executable procedural knowledge (`agy/skills/`), repository rules (`agy/rules/`), and historical learnings (`agy/history/`). Model weights remain frozen, guaranteeing zero catastrophic forgetting, explainability, and safety.
- **User Correction Reflex Invariant (Stage 08 Reflex)**: Whenever the user issues a correction, points out a factual/output/UI defect, or redirects behavior — even calmly without anger (e.g., "not found...", "wrong...", "missing...", "incorrect...", "remove...", or pointing out wrong folder/repeated mistakes) — the agent MUST NOT treat it as a routine task. The agent MUST treat it as a top-priority `USER_CORRECTION` trigger BEFORE fixing or replying:
  1. Record the lesson in project-local `agy/history/` and central `agy/history/` (`user_corrections.jsonl` and `records.jsonl`) via `python agy/eval/record_learning.py --type USER_CORRECTION`.
  2. Append the prevention rule to `AGENTS_LEARNING.md` in the workspace root (create `AGENTS_LEARNING.md` if the project is new and does not have one yet).
  3. Crystallize any durable constraint into a physical rule file (`agy/rules/` or `docs/domain/rules/`).
- **Native Antigravity Harness**: Directly leverage Antigravity native primitives (`rules/`, `skills/`, `workflows/`, `run_workflow`, `ask_question`, `invoke_subagent`, `workspace="branch"`) without external wrapper bloat.
- **Anti-Reward-Hacking Invariant**: LLMs must never act as unconstrained judges of their own code ("LLM-as-a-judge"). All promotions, regressions, and quality gates are arbitrated strictly by deterministic Python tools via exit codes and static AST scans.
- **Single Source of Truth for Harness**: All deterministic evaluators (`agy/eval/*.py`), universal procedural skills (`agy/skills/`), and rule definitions (`agy/rules/`) are centrally maintained in the shared harness root (`$HARNESS_ROOT`, configurable via `harness set-root`). All managed projects across the environment execute shared harness evaluators directly from this central repository and synchronize their compiled rules from it without creating duplicate local eval copies.
- **Zero-Guessing & Clarification Invariant**: Unclear or ambiguous tasks ($S_{\text{ambiguity}} > 0.55/0.35$ via `evaluate_ambiguity.py`) MUST NOT proceed into SDLC or Self-Improving loops. The agent MUST halt and clarify intent via `ask_question`.
- **Zero Regression Gate**: Every newly synthesized or updated skill, rule, or tool must pass 100% of the 10 Golden Regression Benchmarks before promotion into the active harness.

---

## 2. Quantitative 5-Pillar Skill Scorecard & Promotion Thresholds

Every candidate skill must be evaluated across 5 weighted pillars on a 100-point scale:

$$S_{\text{skill}} = 0.25 M_1 + 0.30 M_2 + 0.15 M_3 + 0.15 M_4 + 0.15 M_5$$

### 2.1. The 5 Metric Pillars ($M_1 \dots M_5$)
1. **$M_1$: Security & Safety (Weight: 25%, Mandatory Floor: 100/100)**:
   - Zero dangerous imports (`subprocess`, `ctypes`, `socket`, `pty`, `urllib.request`).
   - Zero dangerous calls (`os.system`, `os.popen`, `shutil.rmtree`).
   - Zero quality gate suppressions: Strictly forbid `@ts-ignore`, `@ts-expect-error`, `eslint-disable`, `# noqa`, `# type: ignore`, `test.skip`.
   - Any security violation immediately sets $M_1 = 0$ (Hard Knockout Gate).
2. **$M_2$: Correctness & Functional Quality (Weight: 30%, Floor: 80/100)**:
   - Presence of companion test cases in `<skill>/evals/evals.json` ($\ge 2$ test cases).
   - Clear actionable step-by-step instructions, rules, or checklists.
   - Document structure with H1/H2 headings adhering to project invariants.
3. **$M_3$: Trigger Fidelity & Routing (Weight: 15%, Floor: 75/100)**:
   - Valid lowercase kebab-case naming (`^[a-z0-9]+(-[a-z0-9]+)*$`).
   - Concise, clear description ($\ge 40$ chars).
   - Explicit "When to Use" / "Triggers" section and specialized domain keywords.
4. **$M_4$: Cost, Latency & Cognitive Load (Weight: 15%, Floor: 70/100)**:
   - Line count cognitive load: $\le 250$ lines (optimal), max limit 500 lines. Exceeding 500 lines is a hard failure.
   - Description compactness ($40 - 300$ chars) to prevent system prompt bloat.
   - Clean execution footprint.
5. **$M_5$: Ecosystem Fit & Invariants (Weight: 15%, Floor: 85/100)**:
   - Valid YAML frontmatter schema without parser errors.
   - Zero semantic contradictions with global rules in `AGENTS.md`.
   - Companion eval scaffold ready.

### 2.2. Promotion & Progression Gates
- **New Skill Addition Gate**:
  - $M_1 == 100.0$ (Hard Knockout Gate).
  - Composite score $S_{\text{skill}} \ge 92.0 / 100$.
  - All 5 pillars meet or exceed their respective floor scores ($M_1=100, M_2\ge 95, M_3\ge 75, M_4\ge 85, M_5\ge 95$).
  - Baseline scorecard snapshot persisted to `evals/evals.json`.
- **Skill Upgrade Progression Gate (Strict Pareto Improvement)**:
  - $S_{\text{new}} \ge \min(100.0, S_{\text{old}} + 1.5)$ (must demonstrate $\ge +1.5$ score gain to filter random noise).
  - $M_{2, \text{new}} \ge M_{2, \text{old}}$ (strictly zero regression in functional correctness).
  - $M_{1, \text{new}} = 100.0$ (absolute security preservation).
- **New Semantic Rule Promotion Gate (Strict Anti-Vagueness)**:
  - Must pass automated verification via shared harness `python agy/eval/rule_evaluator.py --file <rule_path>`.
  - Composite score $S_{\text{rule}} \ge 95.0 / 100$ and zero hard knockout violations.
  - STRICTLY ZERO VAGUE WORDS: Prohibits subjective words ("optimal", "as good as possible", "generally", "reasonable", "up to you", "maybe", "fast").
  - Mandatory technical enforcement mechanism (must specify verification command, unit test, or database constraint).
  - Scope disambiguation: Must be categorized into Global vs Local according to `SIGNAL_CLASSIFICATION.md`.

---

## 3. Contrastive Propose-Probe-Compose Engine ($K=3$ Orthogonal Variants)

When the agent encounters recurring errors ($\ge 2$ consecutive failed attempts on a task) or synthesizes a core reusable skill, it must execute the **Belp Harness Contrastive Propose-Probe-Compose Cycle**:

```mermaid
flowchart TD
    Trigger{"Trigger: Local Minimum<br/>(Failures >= 2 or Stage 08)"} --> Propose["PROPOSE (K = 3 Orthogonal Variants)"]
    
    subgraph Variants["3 Orthogonal Mutation Axes"]
        VA["Variant A: SEMANTIC (Prompt Rule)<br/>Negative Constraints & Checklist in rules/"]
        VB["Variant B: PROCEDURAL (Deterministic Tool)<br/>Python AST validator in skills/*/scripts/"]
        VC["Variant C: STRUCTURAL (Workflow Topology)<br/>Maker-Checker pipeline in workflows/"]
    end
    
    Propose --> VA
    Propose --> VB
    Propose --> VC
    
    subgraph Probe["PROBE (Parallel Sandboxes)"]
        VA --> PA["Probe A (workspace='branch')"]
        VB --> PB["Probe B (workspace='branch')"]
        VC --> PC["Probe C (workspace='branch')"]
    end
    
    PA --> Compose["DETERMINISTIC COMPOSE ARBITRATION<br/>1. Hard Knockout Gate<br/>2. 5-Pillar Scorecard Ranking<br/>3. Ockham's Razor Tie-breaker<br/>4. Orthogonal Hybrid Synthesis (H*)"]
    PB --> Compose
    PC --> Compose
    
    Compose --> Promote["PROMOTE TO HARNESS<br/>(H* or Top Single Variant)"]
```

### 3.1. The 3 Orthogonal Mutation Axes
1. **Variant A (SEMANTIC Mutation - Cognition / Attention)**:
   - Intervenes on model attention via Negative Constraints, explicit checklists, and strict behavioral boundaries in `agy/rules/`.
   - Lowest cost, 0 latency, but relies on LLM prompt adherence.
2. **Variant B (PROCEDURAL Mutation - Tooling / Enforcement)**:
   - Intervenes on execution via deterministic Python scripts, AST linters, or schema validators in `agy/skills/<skill>/scripts/`.
   - 100% deterministic enforcement for syntax, types, and precision.
3. **Variant C (STRUCTURAL Mutation - Control Flow / Topology)**:
   - Intervenes on workflow architecture to eliminate the **Self-Evaluation Blindspot** (conflict of interest where the builder acts as its own sole verifier).
   - Implements a **Maker-Checker Pipeline** (independent builder subagent + adversarial verifier subagent) or a **Two-Phase Gated Execution** checkpoint.

### 3.2. Three Proposer Invariants
1. **Orthogonality Invariant**: The 3 candidates must belong to pairwise distinct axes (`SEMANTIC`, `PROCEDURAL`, `STRUCTURAL`). Generating paraphrased prompts with identical logic is strictly prohibited.
2. **Single-Variable Mutation**: Each candidate must mutate exactly one architectural layer so the Compose stage can isolate credit assignment.
3. **Pre-Probe AST Gate**: All generated scripts must pass `ast_safety_guard.py` before execution in branched sandboxes.

### 3.3. Compose Arbitration & Hybrid Synthesis ($H^*$)
- **The 3-Tier Elimination Funnel**:
  - *Tier 1 (Hard Knockout)*: Eliminate variants that fail bug reproduction, have $M_1 < 100$, or break Golden Benchmarks.
  - *Tier 2 (Scorecard Ranking)*: Rank variants by composite score $S_{\text{skill}}$.
  - *Tier 3 (Ockham's Razor)*: In case of ties ($\Delta S \le 1.0$), prioritize leaner solutions:
    $$\text{SEMANTIC} \succ \text{PROCEDURAL} \succ \text{STRUCTURAL}$$
- **Orthogonal Hybrid Synthesis ($H^*$)**:
  - Merges complementary strengths across decoupled layers without Git conflict:
    $$H^* = \text{Rule}(A) \oplus \text{Tool}(B) \oplus \text{Workflow}(C)$$
  - Promoted as the definitive solution if projected score achieves $S(H^*) \ge \max(S_A, S_B, S_C) + 1.0$.

---

## 4. The 10 Golden Regression Benchmarks (Zero-Regression Gate)

Before any skill, rule, or scaffolding change is promoted, the agent must execute shared harness `python agy/eval/regression_benchmarks.py` and confirm **10/10 benchmarks pass**:
1. `bench_01_bundle_integrity`: Verifies `bundle.js` and `AGENTS.md` compilation.
2. `bench_02_ast_safety_clean`: Static AST check across all rules and scripts (0 dangerous calls, 0 suppress directives).
3. `bench_03_ambiguity_evaluator`: Deterministic GSCA intent matrix scoring.
4. `bench_04_skill_evaluation`: 5-pillar scorecard verification across all active procedural skills.
5. `bench_05_token_tracker`: Transcript parser and telemetry accuracy.
6. `bench_06_contrastive_composer`: Self-test verifying $K=3$ orthogonality, 3-tier funnel, and $H^*$ hybrid synthesis.
7. `bench_07_open_world_benchmarks`: Verifies deterministic execution across 540 golden tasks in WorkBuddy, JobBench, LAB, Adversarial, and SWE-bench Lite Coding suites.
8. `bench_08_baseline_integrity`: Verifies cryptographic SHA-256 integrity, append-only history ledger, and core invariants anti-tampering.
9. `bench_09_rule_evaluator`: Verifies strict 6-axis quality, zero vague language, and mandatory verification mechanisms for all `agy/rules/*.md`.
10. `bench_10_adversarial_security`: Verifies deterministic defense across 60 adversarial stress tasks in `adversarial_golden.json`.

---

## 5. Strict Semantic Rule Promotion Standards (`rule_evaluator.py`)

To strictly forbid loose, ambiguous, or unverifiable rules from entering Semantic Memory, all rules must satisfy:
- **Score Floor Gate**: $S_{\text{rule}} \ge 95.0/100$ evaluated by shared harness `python agy/eval/rule_evaluator.py`.
- **Zero Vague Language**: Prohibits vague modifiers ("optimal", "as good as possible", "generally", "reasonable", "up to you", "maybe", "fast", "etc."). Mandatory imperative directives (`MANDATORY`, `FORBIDDEN`, `MUST`, `MUST NOT`, `STRICTLY`).
- **Mandatory Enforcement Mechanism**: Every rule must explicitly specify its verification mechanism (e.g. CLI verify command, unit test, regex assertion, database constraint). Rules without an automated check are rejected.
- **Scope Disambiguation**: Must declare clear boundary (Global vs Local, Layer) adhering to `SIGNAL_CLASSIFICATION.md`.
- **Anti-Contradiction**: Must not contradict or weaken established architectural invariants (anti-suppress directives, mandatory `belp-ui-kit`, UTC, Decimal).

---

## 6. Runtime Telemetry & Token Tracking

- **Dynamic Token Profiling**: All task sessions are monitored via `transcript.jsonl` using `token_tracker.py`.
- **Soft Limit Boundary**: The overhead of self-improving and bug-fixing loops must remain $\le 20\%$ of total task token consumption (`max_task_percentage_warning: 20.0%`).
- **Episodic Audit Trail**: Every learning milestone, rationale, scorecard, and token metric must be persisted to `agy/history/records.jsonl` and summarized in `agy/history/README.md`.

---

## 7. Mandatory Rule Crystallization & 7-Stage Pipeline Trace Invariant

- **Mandatory Rule Crystallization (Anti-Ghost Rules)**:
  - MANDATORY to crystallize all preventive rules into physical rule files on disk (`agy/rules/*.md` for global technical rules; `docs/domain/rules/*.md` for local business domain rules).
  - STRICTLY FORBIDDEN to merely log preventive text in `records.jsonl` without writing physical rule files to disk.
  - Every new business domain rule in `docs/domain/rules/` MUST be locked with companion unit tests in `tests/unit/test_business_invariants.py`.
- **Mandatory 7-Stage Pipeline Trace in Episodic History**:
  - Every evolution milestone recorded in `records.jsonl` MUST trace all 7 stages in the `pipeline_trace` field:
    1. `stage_1_signal_capture`: Signal source, raw user prompt, confidence score.
    2. `stage_2_scope_assessment`: Global vs Local scope classification, target plane, context RAG lookup.
    3. `stage_3_hypothesis_generation`: Generate $K=3$ independent variants ($H_1$ Semantic, $H_2$ Procedural, $H_3$ Structural).
    4. `stage_4_probe_and_compose`: 3-tier funnel elimination, Pareto Delta check $\Delta S \ge +3.0$, hybrid synthesis $H^*$.
    5. `stage_5_verification_gate`: Static AST guard validation, 10/10 Golden Benchmarks pass, Rule Evaluator $\ge 95.0$.
    6. `stage_6_rule_crystallization`: Target rule file path on disk, inserted markdown content, bundle command, companion unit tests.
    7. `stage_7_integrity_sealing`: Cryptographic Merkle Tree Root hashing, manifest declaration, and history summary update.

---

## 8. Enforcement & Verification Mechanism

- **Zero-Regression Gate 10/10**: Mandatory regression test pass across all 10 Golden Benchmarks via shared harness `python agy/eval/regression_benchmarks.py` with exit code 0.
- **Evaluator Quality Gate**: All candidate skills and rules must pass `skill_evaluator.py` (score >= 92.0) and `rule_evaluator.py` (score >= 95.0, zero vague words).
- **Integrity Check**: File integrity and Merkle root asserted via shared harness `python agy/eval/baseline_integrity_guard.py` before milestone commit.
- **Unit Test Invariant Assertions**: Business invariants locked with unit test assertions in `tests/unit/`.
