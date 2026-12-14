const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const repoDir = __dirname;
const bundlePath = path.join(repoDir, 'AGENTS.md');

let output = [];
output.push('# Universal AI Agent Rules (Optimized for Antigravity)');
output.push('');
output.push('> **Architecture:** Executive Micro-Kernel (< 5 KB) with Progressive Disclosure.');
output.push('> Core behavioral guardrails are active inline below. All domain specifications and procedural skills are decoupled and loaded dynamically on-demand via `read_file` only when needed.');
output.push('> Project-specific guidelines take precedence over universal rules in case of conflict.');
output.push('');

// ============================================================================
// CORE BEHAVIORAL GUARDRAILS (The 4 Non-Negotiable Pillars)
// ============================================================================

output.push('---');
output.push('');
output.push('## 1. Think Before Coding (Zero-Guessing & Clarification Gate)');
output.push('- **User Correction Reflex & Self-Improving Hook (Stage 08)**: Whenever the user corrects mistakes, points out a defect/wrong output/outdated info, or redirects behavior — **even calmly without anger** (e.g. "chưa thấy...", "sai rồi", "thiếu...", "không tìm thấy...", "không phải...", "bỏ ... đi", "sao lại làm thế", "không được...", "cấm..."):');
output.push('  1. STRICTLY MANDATORY to treat as `USER_CORRECTION` trigger immediately BEFORE fixing or replying.');
output.push('  2. Call `read_file("agy/rules/50-self-improving-agent.md")`.');
output.push('  3. Execute `python agy/eval/record_learning.py --type USER_CORRECTION` to persist to project `./agy/history/` (auto-detected) and central `records.jsonl` / `user_corrections.jsonl`.');
output.push('  4. Update (or create if missing) `AGENTS_LEARNING.md` in project root with the prevention rule so it is never repeated.');
output.push('- **Evaluate Ambiguity**: Check incoming requirements via the GSCA matrix (Goal, Scope, Constraints, Acceptance Criteria) using `python agy/eval/evaluate_ambiguity.py`.');
output.push('- **Zero Guessing Invariant**: When requirements are unclear, ambiguous, or missing boundaries, the Agent is STRICTLY FORBIDDEN from guessing or making silent assumptions. STOP and ask clarifying questions via `ask_question` (or clear text) before writing any code.');
output.push('- **Said vs. Assumed Separation**: Explicitly distinguish verified requirements from technical assumptions. If assumptions introduce risk or multiple options, clarify before coding.');
output.push('- **Local Learning Ledger**: Check `AGENTS_LEARNING.md` in project root at task start to avoid repeating past mistakes.');
output.push('- **System Prompt Tracking**: Significant rule or prompt updates are tracked with timestamp and SHA-256 hash in `agy/history/prompt_history.jsonl`.');
output.push('- **High-Risk Confirmation**: Data deletion, destructive migrations, or breaking changes require explicit user confirmation prior to execution.');
output.push('');

output.push('## 2. Simplicity First (Ponytail Discipline & YAGNI)');
output.push('- **Smallest Viable Diff**: Implement the minimum code that fully satisfies requirements. Absolutely zero speculative features, zero premature wrappers, zero unrequested abstractions.');
output.push('- **Mandatory Default Skills**: Apply ponytail and ponytail-review for minimal diffs and quality review.');
output.push('- **Decision Ladder**: (1) Skip unneeded, (2) Reuse existing codebase, (3) Language stdlib, (4) Installed packages, (5) One-liner if clear, (6) Minimal viable code.');
output.push('- **Ponytail Pre-Completion Review**: Review changed code before declaring done. Verify correctness, edge cases, zero dead code, and zero bloat.');
output.push('');

output.push('## 3. Surgical Changes & Codebase Respect');
output.push('- **Surgical Diffs**: Touch ONLY lines and files directly required for the task. Zero drive-by refactoring; never reformat unrelated code, never alter surrounding styles.');
output.push('- **Pre-Write Self-Audit**: In reasoning prior to calling `write_file` or `edit_file`, verify: minimal diff, zero suppress directives, no unrequested abstractions, Decimal for currency, UTC for timestamps.');
output.push('- **Anti-Suppression Invariant**: STRICTLY FORBIDDEN to use suppress directives: `@ts-ignore`, `@ts-expect-error`, `eslint-disable`, `# noqa`, `# type: ignore`, `#pragma warning disable`, `[SuppressMessage]`. Never loosen linters or weaken assertions.');
output.push('- **Security & Clean Git**: Zero hardcoded secrets, zero PII in logs. Conventional Commits (`feat`, `fix`, `docs`). Never `git push --force`. Whitelist repo root: zero loose scratch files; route temp artifacts to `temp/`.');
output.push('- **Language Discipline**: Code, commits, comments in **English**; User communication and UI labels in **Vietnamese**; Rule definitions strictly **English**.');
output.push('');

output.push('## 4. Goal-Driven Verification & Quality Gate');
output.push('- **Test-First for Bug Fixes**: Write a regression test reproducing the issue (fail first, pass after fix) before modifying code.');
output.push('- **Verification Before Completion**: Execute project build, lint, and test commands (`npm test`, `pytest`). Read real terminal outputs (exit code 0 mandatory) before reporting completion.');
output.push('- **Media Debugging Invariant**: Video rendering and media synthesis debugging MUST use minimal samples (video <= 10s, max 1 comment).');
output.push('');

// ============================================================================
// PROGRESSIVE DISCLOSURE RULE ROUTER (Load On-Demand Via read_file Only When Needed)
// ============================================================================

output.push('---');
output.push('');
output.push('## Progressive Disclosure Rule Router (Load On-Demand Only When Needed)');
output.push('');
output.push('> To keep prompt token overhead minimal (< 1,000 tokens), detailed domain specifications are decoupled.');
output.push('> The Agent MUST call `read_file` on the corresponding rule file BEFORE creating or modifying code in that domain:');
output.push('');
output.push('| Domain / Context Trigger | Detailed Rule Specification | Trigger Scenarios & Keywords | Action Before Modifying Code |');
output.push('| :--- | :--- | :--- | :--- |');
output.push('| **Database & Financial Consistency** | `agy/rules/30-data-storage-consistency.md` | Decimal currency, UTC timestamp, UUIDv7, schema, migration, outbox, cache | `read_file("agy/rules/30-data-storage-consistency.md")` |');
output.push('| **UI Design, Components & Styling** | `agy/rules/40-ui-style.md` | UI, component, CSS, Tailwind, style, button, table, form, modal, Figma | `read_file("agy/rules/40-ui-style.md")` |');
output.push('| **Repository Topology & Clean Architecture** | `agy/rules/15-directory-structure.md` | Directory, topology, refactor layers, domain rules, presentation, infrastructure | `read_file("agy/rules/15-directory-structure.md")` |');
output.push('| **Security, Secrets & Git Management** | `agy/rules/10-security.md` | Secrets, .env, auth, PII, .gitignore, crypto credentials, git commit standards | `read_file("agy/rules/10-security.md")` |');
output.push('| **Self-Improving Agent & Harness Engine** | `agy/rules/50-self-improving-agent.md` | Harness, self-improving, learn, golden benchmark, Pareto probe, telemetry | `read_file("agy/rules/50-self-improving-agent.md")` |');
output.push('| **Procedural Skills Lifecycle** | `agy/rules/05-skill-usage.md` | Skill authoring, eval, benchmark skill, tool execution, procedural memory | `read_file("agy/rules/05-skill-usage.md")` |');
output.push('| **Extended Universal Rules & Architecture** | `agy/rules/00-general.md` | Deep workflow, dependency management, clean code principles, full invariants | `read_file("agy/rules/00-general.md")` |');
output.push('');
output.push('> **Skills On-Demand Principle:** Skills in `<skills>` are not inline in AGENTS.md. When a skill is relevant, consult its description and invoke `read_file` on its `SKILL.md` before execution.');
output.push('');

const agentsContent = output.join('\n');
fs.writeFileSync(bundlePath, agentsContent, 'utf8');

const bundleSizeBytes = Buffer.byteLength(agentsContent, 'utf8');
console.log(`Successfully generated ultra-lean AGENTS.md bundle (${bundleSizeBytes} bytes / ~${Math.round(bundleSizeBytes / 4)} tokens).`);

// Ensure central harness AGENTS_LEARNING.md exists
const centralLearningPath = path.join(repoDir, 'AGENTS_LEARNING.md');
if (!fs.existsSync(centralLearningPath)) {
  const centralLearningContent = [
    '# AGENTS_LEARNING.md — Central Mistake Ledger & Corrective Invariants',
    '',
    '> This ledger records specific workspace mistakes and corrective invariants to prevent regression.',
    '> The Agent MUST read this ledger at the start of tasks to avoid repeating past mistakes.',
    '',
    '- [Initial Baseline]: No prior mistakes recorded. Maintain clean code, surgical diffs, and verification before completion.',
    ''
  ].join('\n');
  fs.writeFileSync(centralLearningPath, centralLearningContent, 'utf8');
  console.log(`Initialized central AGENTS_LEARNING.md at ${centralLearningPath}`);
}

// Synchronize with global Antigravity AGENTS.md and gemini.md if present
const geminiDir = path.join(process.env.USERPROFILE || 'C:\\Users\\ngoxu', '.gemini');
const globalAgentsPath = path.join(geminiDir, 'AGENTS.md');
const globalGeminiPath = path.join(geminiDir, 'gemini.md');

if (fs.existsSync(globalAgentsPath)) {
  const repoUnix = repoDir.replace(/\\/g, '/');
  const globalContent = agentsContent
    .replace(/`read_file\("agy\/rules\//g, `\`read_file("${repoUnix}/agy/rules/`)
    .replace(/`python agy\/eval\//g, `\`python "${repoUnix}/agy/eval/`);
  fs.writeFileSync(globalAgentsPath, globalContent, 'utf8');
  console.log(`Synchronized global AGENTS.md at ${globalAgentsPath}`);
}
if (fs.existsSync(globalGeminiPath)) {
  fs.writeFileSync(globalGeminiPath, '', 'utf8');
  console.log(`Cleared duplicate global gemini.md at ${globalGeminiPath} to prevent rule triplication`);
}

// Synchronize with all active project repositories that maintain or require an AGENTS.md
const projectsRoot = process.env.HARNESS_PROJECTS_ROOT || path.resolve(__dirname, '..');
const ignoreDirs = new Set([
  'node_modules', '.git', 'dist', 'build', '.venv', 'venv', '__pycache__',
  'temp', 'tmp', 'output', '$recycle.bin', 'system volume information'
]);

function syncAgentsRecursively(dir, depth = 0) {
  if (depth > 3 || !fs.existsSync(dir)) return;
  try {
    const entries = fs.readdirSync(dir, { withFileTypes: true });
    for (const entry of entries) {
      if (entry.isDirectory() && !ignoreDirs.has(entry.name.toLowerCase()) && !entry.name.startsWith('.') && entry.name.toLowerCase() !== 'belp-harness') {
        const fullSubDir = path.join(dir, entry.name);
        
        // Check if this subfolder is a project root (has .git or package.json or docs or AGENTS.md)
        const hasGit = fs.existsSync(path.join(fullSubDir, '.git'));
        const hasAgents = fs.existsSync(path.join(fullSubDir, 'AGENTS.md'));
        const hasDocs = fs.existsSync(path.join(fullSubDir, 'docs'));
        const hasPackage = fs.existsSync(path.join(fullSubDir, 'package.json')) || fs.existsSync(path.join(fullSubDir, 'pyproject.toml'));

        // Don't overwrite central harness or protected belp-harness
        const isCentralHarness = fullSubDir.toLowerCase().includes('z, general\\harness') || fullSubDir.toLowerCase().includes('z, general/harness') || fullSubDir.toLowerCase().includes('belp-harness');

        if ((hasGit || hasAgents || hasDocs || hasPackage) && !isCentralHarness) {
          const targetAgentsPath = path.join(fullSubDir, 'AGENTS.md');
          fs.writeFileSync(targetAgentsPath, agentsContent, 'utf8');
          console.log(`Synchronized AGENTS.md to project: ${targetAgentsPath}`);

          // Also ensure local AGENTS_LEARNING.md exists
          const localLearningFile = path.join(fullSubDir, 'AGENTS_LEARNING.md');
          try {
            if (!fs.existsSync(localLearningFile)) {
              const initialLearningContent = [
                `# AGENTS_LEARNING.md — Project Mistake Ledger (${entry.name})`,
                '',
                '> This ledger records specific project mistakes and corrective invariants to prevent regression.',
                '> The Agent MUST read this ledger at the start of tasks to avoid repeating past mistakes.',
                '',
                '- [Initial Baseline]: No prior mistakes recorded. Maintain clean code, surgical diffs, and verification before completion.',
                ''
              ].join('\n');
              fs.writeFileSync(localLearningFile, initialLearningContent, 'utf8');
              console.log(`  + Initialized local AGENTS_LEARNING.md at: ${localLearningFile}`);
            }
          } catch (learnErr) {
            console.warn(`  - Warning creating local learning ledger: ${learnErr.message}`);
          }

          // Also ensure local agy/history/ directory and initial prompt_history.jsonl exist
          const localHistoryDir = path.join(fullSubDir, 'agy', 'history');
          const localPromptFile = path.join(localHistoryDir, 'prompt_history.jsonl');
          try {
            if (!fs.existsSync(localHistoryDir)) {
              fs.mkdirSync(localHistoryDir, { recursive: true });
            }
            if (!fs.existsSync(localPromptFile)) {
              const nowIso = new Date().toISOString();
              const initialRecord = {
                timestamp: nowIso,
                session_id: 'local_baseline_init',
                project_source: entry.name,
                prompt_sha256: crypto.createHash('sha256').update(agentsContent).digest('hex'),
                prompt_char_count: agentsContent.length,
                user_prompt: 'Initial Baseline Local System Prompt Archive',
                system_prompt: agentsContent,
                metadata: { type: 'local_baseline_snapshot', rule: 'System Prompt Archival & Compliance Audit Invariant' }
              };
              fs.writeFileSync(localPromptFile, JSON.stringify(initialRecord) + '\n', 'utf8');
              console.log(`  + Initialized local prompt_history.jsonl at: ${localPromptFile}`);
            }
          } catch (histErr) {
            console.warn(`  - Warning creating local prompt history: ${histErr.message}`);
          }
        }

        // Recurse deeper if not already a nested project
        if (!hasGit) {
          syncAgentsRecursively(fullSubDir, depth + 1);
        }
      }
    }
  } catch (err) {
    console.warn(`Warning scanning ${dir}: ${err.message}`);
  }
}

if (fs.existsSync(projectsRoot)) {
  syncAgentsRecursively(projectsRoot, 0);
}

console.log(`Successfully completed ultra-lean AGENTS.md and AGENTS_LEARNING.md synchronization across the entire workspace.`);
