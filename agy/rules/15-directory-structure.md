# Standard Directory & Repository Structure Rules

> Defines mandatory directory organization standards for repositories developed with Antigravity, enforcing clean architecture separation, documentation-first placement, local domain isolation, and zero root-directory clutter.

---

## 1. Core Principles of Directory Organization
- **Separation of Concerns**: Keep Presentation (UI), Application logic, Domain rules, and Infrastructure/Storage physically segregated into dedicated directories.
- **Documentation First as Code**: Every project must maintain a dedicated `docs/` directory representing the authoritative specification of requirements, architecture, tasks, and business domain knowledge.
- **Zero Root Clutter**: The repository root must strictly contain top-level configuration, entry scripts, and standard documentation files (`README.md`, `AGENTS.md`, `.gitignore`, `package.json`, etc.). Dumping loose scratch files, ad-hoc scripts, or temporary test artifacts into the root directory is strictly prohibited.
- **Global vs. Local Scoping**: Global rules, universal skills, and deterministic evaluators are centralized in the authoritative harness repository (`Z:\Z, general\harness\` and global sync `~/.gemini/`). All managed projects execute shared harness tools directly from `Z:\Z, general\harness\agy\eval\` and must NEVER create duplicate local eval copies. Project repositories maintain their own local domain rules (`docs/domain/`) and local evolution logs (`agy/history/`).

---

## 2. Standard Repository Topology

Every application repository must adhere to the following directory layout:

```
<project-root>/
├── docs/                              # Authoritative Technical Documentation & Domain KB
│   ├── REQUIREMENTS.md                # Functional & non-functional requirements
│   ├── ARCHITECTURE.md                # System architecture, tech stack & design decisions
│   ├── TASKS.md                       # Implementation task breakdown & progress tracking
│   └── domain/                        # Local Business Domain Knowledge Base (RAG Store)
│       ├── lexicon.md                 # Glossary, acronyms & domain vocabulary
│       ├── entities.md                # Entity relationship maps & state transition diagrams
│       └── rules/                     # Modular business domain rules (e.g., billing.md, kyc.md)
├── src/                               # Application Source Code
│   ├── presentation/                  # UI Components, Screens, Pages & Presenters
│   │   ├── components/                # Reusable presentation components composed from belp-ui-kit
│   │   │   └── common/                # Shared atomic widgets, layouts & feedback displays
│   │   ├── features/                  # Domain-specific screens and interactive views
│   │   └── styles/                    # Centralized styling patterns (components.css, index.css)
│   ├── application/                   # Application Use Cases, Orchestrators & DTOs
│   ├── domain/                        # Pure Business Entities, Aggregates, Events & Invariants
│   └── infrastructure/                # External APIs, DB Repositories, Third-party Adapters
├── tests/                             # Automated Test Suites (Unit, Integration & E2E)
│   ├── unit/                          # Isolated unit tests & Business Invariant tests
│   ├── integration/                   # API contract & database integration tests
│   └── e2e/                           # End-to-end user journey tests
├── migrations/                        # Database Schema Migrations (SQL / ORM migrations)
├── agy/                               # Local Antigravity Assets & Local History
│   ├── history/                       # Local project evolution history & user corrections
│   │   ├── records.jsonl              # Append-only evolution milestones
│   │   └── user_corrections.jsonl     # Local project corrections
│   └── rules/                         # Project-specific rule extensions (if applicable)
├── AGENTS.md                          # Combined Agent Rules (Global Invariants + Local Overrides)
├── README.md                          # Project Overview, Setup & Run Instructions
└── .gitignore                         # Comprehensive ignore file
```

---

## 3. Strict Directory Boundaries & Restrictions

### 3.1. Root Directory Hygiene
- **FORBIDDEN**: Creating loose scratch scripts (`test.js`, `temp.py`, `debug.txt`, `check.sh`) in the repository root.
- **MANDATORY**: Store temporary scripts or data files in `<appDataDir>/brain/<conversation-id>/scratch/` or dedicated `scripts/` directory.
- Permitted in root: Only official project configuration files (`package.json`, `tsconfig.json`, `vite.config.ts`, `Cargo.toml`, `.env.example`, `.gitignore`, `bundle.js`, `README.md`, `AGENTS.md`).

### 3.2. Presentation Layer Hygiene (`src/presentation/` or `src/components/`)
- **FORBIDDEN**: Embedding direct database queries, raw SQL, direct third-party HTTP calls, or core business calculations inside UI presentation components.
- **FORBIDDEN**: Fabricating custom primitive wrappers (`CustomButton`, `CustomModal`) in components — compose directly from `belp-ui-kit`.
- **MANDATORY**: Centralize shared component styles in `src/styles/components.css` or `@layer components` in `src/index.css`. Prohibit scattering ad-hoc inline styles.

### 3.3. Documentation First (`docs/`)
- **FORBIDDEN**: Beginning implementation without creating or updating the corresponding specification in `docs/` (`REQUIREMENTS.md`, `ARCHITECTURE.md`, `TASKS.md`).
- Business domain rules must be placed under `docs/domain/rules/<module>.md`, never scattered across inline code comments.

### 3.4. Database Migrations (`migrations/`)
- **MANDATORY**: All schema changes must be stored sequentially in `migrations/` (or ORM-specific migration directory like `prisma/migrations/`).
- In-place manual modification of database schemas without committed migration files is strictly prohibited.

### 3.5. Automated Tests (`tests/`)
- Every business domain rule documented in `docs/domain/rules/` must be locked with companion unit tests in `tests/unit/` (Business Invariant Tests) to prevent domain amnesia.

### 3.6. Ephemeral & Test Artifact Isolation (`temp/`)
- **FORBIDDEN**: Dumping ad-hoc test output files, mock fixtures, chunk audio/video fragments, or temporary data dumps directly into the project root or source directories.
- **MANDATORY**: Route 100% of ephemeral test executions, intermediate chunks, and transient scratch artifacts into a dedicated `temp/` directory (properly gitignored).
- **MANDATORY**: Automated test suites and task runners must guarantee post-execution cleanup of all transient test artifacts.

## 4. Enforcement & Verification Mechanism
- **Directory Hygiene Check**: Root directory files asserted and verified against strict whitelist by shared harness `python "Z:\Z, general\harness\agy\eval\ast_safety_guard.py"` (exit code 1 on foreign scratch scripts).
- **Domain Invariant Testing**: Domain rules in `docs/domain/rules/` must be locked with companion unit test suites in `tests/unit/`.
- **Integrity Verification**: Repository file integrity asserted via SHA-256 and Merkle root verification in shared harness `python "Z:\Z, general\harness\agy\eval\baseline_integrity_guard.py"`.
