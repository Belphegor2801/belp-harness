# Security & Git Management Rules

## Data Security & Secret Management
- **DO NOT log sensitive data**: Strictly never log Personally Identifiable Information (PII), access tokens, session IDs, private keys, or payloads containing confidential data. Logs must only record entity identifiers, error codes, and trace IDs.
- **DO NOT hardcode secrets**: Never embed passwords, API keys, JWT secrets, or connection strings into source code or committed configuration files. Secrets must be managed via environment variables in `.env` (properly gitignored) or secret management systems.
- **Safe Template Files**: Configuration template files (`.env.example`) must only contain variable names and harmless placeholders, never actual secret values.
- **Prevent Data Leakage**: Never send real or production data to uncontrolled third-party services. Always use mock data and fixtures in development and testing environments.
- **Execution Safety**: Do not execute scripts from untrusted or uninspected sources (e.g., `curl | sh`). Request user confirmation before installing new global tools.

## Git Standards & Commit Discipline
- **Commit Conventions**: Use Conventional Commits (`feat`, `fix`, `refactor`, `chore`, `docs`, `test`). Write concise commit messages in English that accurately represent a completed unit of work.
- **Pre-commit Verification**: Thoroughly review differences using `git status` and `git diff` to ensure no secrets, local configs, temp files, logs, or scratch files are committed.
- **Preserve History**: Never use `git push --force` on shared branches. Never amend or rebase commits that have already been pushed to a remote without explicit user authorization.
- **Secret Leak Remediation**: If a secret is accidentally committed, immediately warn the user to revoke and rotate the credential — simply deleting the file in a subsequent commit is insufficient as Git history preserves it.

## Ignore File Management (.gitignore)
- Verify that `.gitignore` comprehensively covers:
  - Secrets: `.env`, `.env.*` (except `.env.example`), `*.pem`, `*.key`, `*.pfx`.
  - Learning history & execution telemetry: `agy/history/*.jsonl`, `user_corrections.jsonl`, `records.jsonl`, `slow_loop_runs.jsonl`, `simulation_history.jsonl`, `*.jsonl`.
  - Local machine & hardware configurations: `config.json` (except `config.example.json`), `*.local.json`.
  - IDE & local environment: `.idea/`, `.vscode/` (if containing local configs), `*.local.*`.
  - Build & dependencies: `node_modules/`, `dist/`, `build/`, `bin/`, `obj/`, `__pycache__/`, `.venv/`.
  - OS artifacts: `.DS_Store`, `Thumbs.db`.
- Never weaken `.gitignore` or use `git add -f` on ignored files.

## Enforcement & Verification Mechanism
- **Automated AST & Secret Scan**: Source code and commits are scanned via `harness check` (or shared harness `python "Z:\Z, general\harness\agy\eval\ast_safety_guard.py"`) before completion.
- **Zero Leak Gate**: Detection of unmasked private keys, raw API tokens, or hardcoded passwords triggers immediate exit code 1 and blocks task completion.
- **Git Hook & Pre-Push Check**: Verified via `git status` and `git diff` prior to remote synchronization; force-push is rejected with exit code 1.

