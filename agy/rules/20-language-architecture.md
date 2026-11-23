# Language & Software Architecture Rules

## Language Conventions
- **Source code, identifiers, variables, functions, classes**: Strictly **English**.
- **Commit messages, technical comments in code**: **English**.
- **Technical specifications, requirements, UI text/labels**: **Vietnamese** (unless the project defines otherwise or uses internationalization/i18n).
- **Communication, analysis, and discussion with the user**: **Vietnamese**.
- **Rules, skills, and architectural workflows (`agy/rules/*.md`, `agy/skills/*/SKILL.md`, `agy/workflows/*.md`, `AGENTS.md`)**: STRICTLY **English**. Zero Vietnamese characters are permitted in rule definitions.

## Mandatory English Language Invariant for Rules and Scaffolding
- **STRICT ENGLISH INVARIANT**: All repository rules (`agy/rules/*.md`), procedural skills (`agy/skills/*/SKILL.md`), workflows (`agy/workflows/*.md`), and compiled `AGENTS.md` bundles MUST be authored strictly in English.
- **ZERO VIETNAMESE IN SYSTEM RULES**: Markdown rule definitions and specifications MUST NOT contain any Vietnamese characters or text. Vietnamese is reserved exclusively for user communication, chat analysis, and local business domain specifications (`docs/domain/rules/`).
- **MANDATORY GLOBAL SYNCHRONIZATION**: Whenever rules are updated, they MUST be automatically synchronized across the central harness `AGENTS.md`, global `~/.gemini/AGENTS.md`, global `~/.gemini/gemini.md`, and all managed project workspaces in `Z:\` via `node bundle.js`.

## Software Design Principles (SOLID & Clean Code)
- **Single Responsibility Principle (SRP)**: Each module, class, service, or component must have only one reason to change and address a single concern.
- **Layer Separation**:
  - **Presentation / UI Layer**: Responsible strictly for rendering data and capturing user interactions. Must NOT contain business rules or scattered HTTP calls.
  - **Application Layer**: Coordinates use-case execution, application orchestration, and flow control.
  - **Domain Layer**: Encapsulates core business entities, aggregates, domain events, and pure business rules. Independent of frameworks, external libraries, and infrastructure (ORM, HTTP transport).
  - **Infrastructure Layer**: Implements technical details, third-party integrations, database access, caching, and message broker communication.
- **Dependency Boundaries**: Strict adherence to project architecture. Lower layers must not depend on upper layers. Disallow circular or cross-feature imports across unrelated modules.
- **Centralized Cross-Cutting Concerns**: Shared concerns (Authentication, Authorization, Validation, Caching, Logging, Clock/Time, Error Handling) must use central project-wide infrastructure rather than ad-hoc local solutions.
- **Explicit Error Handling**: Domain and business errors must be modeled explicitly using result types or structured error codes. Avoid using exceptions for normal business control flow.
- **Full Async Pipeline**: Maintain end-to-end asynchronous pipelines. Propagate cancellation tokens / abort signals throughout; never block async execution (`.Result`, `Task.Wait()`), and never use unmonitored fire-and-forget patterns that swallow exceptions.

## API Contracts
- Strictly comply with project-wide standards for JSON formatting (camelCase / snake_case), standardized response envelopes, status codes, and authentication/authorization mechanisms.
- **Zero Unauthorized Breaking Changes**: Any modification to data types, field names, schema contracts, or endpoint deprecations requires prior user agreement.

## Configuration Externalization Discipline
- **Zero Hardcoded Runtime Configs**: User-tunable operational parameters (such as execution speeds, visual aspect ratios, UI margins, model personas, API timeouts, retry limits, or batch sizes) MUST NOT be hardcoded directly into business logic source code.
- **Example Template & Local Config**: All configurable parameters MUST be documented in a committed template (`config.example.json`) and loaded at runtime from a local gitignored file (`config.json`), falling back gracefully to standard defaults when omitted.

## Resilient Multi-tier Third-Party Service Fallback
- **Fallback Invariant for Cloud & External APIs**: When integrating third-party external services (such as Speech Synthesis, Machine Translation, Web Scraping, or LLM Providers) that are susceptible to censorship filters, rate limits, or transient network failures, the system MUST implement an automated multi-tier fallback adapter architecture.
- **Fail-Safe Pipeline Continuity**: If the primary provider fails (e.g., censorship rejection, HTTP 429 rate limit, or empty audio/payload response), the client adapter MUST automatically failover to a configured secondary provider (or documented safe fallback), preventing pipeline aborts and guaranteeing uninterrupted execution.

## Enforcement & Verification Mechanism
- **English Language Rule Gate**: Verified via automated regex scan asserting zero Vietnamese unicode characters across all files in `agy/rules/*.md`.
- **Linter & Type Checker Gate**: Architecture layering, language conventions, and async pipelines are strictly enforced and verified via project compiler (`npm run build`, `npx tsc --noEmit`).
- **Zero Suppress Directives (Anti-Suppression Invariant)**: Suppress directives (`@ts-ignore`, `eslint-disable`) are strictly forbidden and blocked with exit code 1 by `ast_safety_guard.py`.
- **API Schema Compliance & Testing**: DTO contracts and response envelopes are verified and asserted via automated integration tests in `tests/integration/` and unit test suites.

