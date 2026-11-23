# Data Storage & Consistency Rules

> For technical implementation details and patterns, refer to the skill: `data-storage-consistency`.

## Data Types & Precision
- **Exact Decimals**: Use fixed-point decimal types (`decimal`, `numeric`, `BigDecimal`) for values requiring absolute mathematical precision (currency, exchange rates, weight, quantities). Strictly DO NOT use `float` or `double`. In JavaScript/TypeScript, never compute monetary math using primitive float `number` types; calculate on the backend or use dedicated libraries (such as Decimal.js or Big.js).
- **Explicit Rounding**: Specify explicit rounding strategies (Half-up, Banker's rounding) and target scale; avoid implicit or floating-point rounding.
- **Normalized UTC Timestamps**: All timestamps stored in databases and transmitted via APIs MUST be **UTC** (ISO-8601 UTC format). Current time must be retrieved via injectable/mockable TimeProvider or Clock abstractions to facilitate unit testing. Convert to local time only at the presentation layer for display.
- **Entity Identification (ID)**: Prefer UUIDs (especially time-ordered UUIDv7) over plain auto-incrementing integers for independent business entities.

## Schema Management & Data Integrity
- **Mandatory Migrations**: Every database schema change must be executed through a migration tool (Liquibase, Flyway, EF Core Migrations, Prisma, Drizzle, etc.). Manual in-place schema modifications in databases are strictly prohibited.
- **Database-Enforced Uniqueness**: Uniqueness constraints must be enforced at the **Database level via Unique Constraints / Unique Indexes**. Application-level checks serve only as early user validation.
- **Concurrency & Conflict Handling**: When concurrent updates are possible, implement Optimistic Locking (versioning / etag) to detect conflicts and return Conflict (HTTP 409), preventing silent data loss or overwrites.
- **Safe Deletion**: Prefer soft delete for critical business records. Block hard deletes if the record is referenced by existing foreign key relationships.

## Transactions & Execution Integrity
- **Explicit Transaction Boundaries**: One business use-case corresponds to one atomic transaction (via Unit of Work). Avoid fragmented or half-saved transactions.
- **Atomic Event Publishing**: State persistence and event publishing must be atomic (e.g., using the Outbox Pattern). Never call external message brokers synchronously inside an open database transaction.
- **Idempotency**: Ingress data streams, queue consumers, and webhooks must implement idempotency (checking deduplication keys or idempotency keys) to prevent duplicate processing on retries.
- **Cache Invalidation**: Cache keys must include the complete authorization/tenant scope. Immediately invalidate or update related cache entries upon successful data mutation.

## Exact Currency Decimal & Float Drift Prevention Invariant
- **Strict Decimal Math**: FORBIDDEN to use IEEE 754 floating-point types (`float`, `double`) for monetary calculations or financial ledgers.
- **Fixed-Point Precision**: MANDATORY to use exact fixed-point decimals (`Decimal` / `numeric`) with standard rounding (Half-even or Half-up) to 2 decimal places.
- **Output Formatting**: MANDATORY to format currency outputs with standard thousands separators and unit currency symbols without floating-point precision leakage.

### Enforcement Checkpoints
- Verified via AST Safety Guard and companion decimal precision unit tests in `test_business_invariants.py`.


## Enforcement & Verification Mechanism
- **Database Unique Constraints**: Uniqueness is strictly enforced at the database layer via unique indexes; verified via migration scripts in `migrations/`.
- **Decimal Precision Tests**: Currency calculations are validated via unit tests asserting zero floating-point precision drift.
- **UTC Enforcement**: Timestamps are checked for ISO-8601 UTC format (`Z` suffix) in API test suites; non-UTC payloads fail contract tests.

- **Quality Gate**: DB constraint check and unit tests must exit with exit code 0 before migration apply.
