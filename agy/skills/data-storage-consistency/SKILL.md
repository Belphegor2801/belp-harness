---
name: data-storage-consistency
description: >-
  Data storage & consistency rules — data types (decimal/UTC/UUID), schema & migration,
  unique constraints, optimistic locking, soft delete, transactions, outbox pattern, idempotent consumers, caching.
  Use when working with DB, schemas, currency/quantities, timestamps, events/messages, and transactions.
  Triggers: "schema", "migration", "DB", "money", "currency", "decimal", "UTC", "transaction", "event",
  "message broker", "cache", "unique", "delete data".
---

# Data Storage & Consistency Rules

## Data Types & Precision
- **Currency and Quantities**: Use exact decimal types (`decimal`, `BigDecimal`, `numeric`...), strictly DO NOT use `double` or `float`. In JavaScript/TypeScript, never calculate monetary values using primitive `number` float types — compute on the backend; the frontend only formats and displays.
- **Explicit Rounding**: Clearly specify target scale and rounding rules (half-up, banker's rounding, etc.). Never rely on implicit rounding.
- **Timestamps**: Stored and transmitted strictly in **UTC** (DB stores UTC, API returns ISO-8601 UTC). Access the current time via an injectable Clock/TimeProvider abstraction so it can be mocked in unit tests. Only the presentation client converts UTC to local time for display. Pure calendar dates (without time) must use date-only types.
- **Entity Identification**: Use UUIDs (prefer time-ordered UUIDv7 where supported) rather than auto-incrementing integers for domain entities.

## Schema & Storage Integrity
- **Database Schema Changes**: Must be executed via project migration tools (Liquibase, EF Core migrations, Flyway, Prisma, Drizzle, etc.) following standard code review. Manual in-place schema changes are strictly prohibited.
- **Uniqueness Enforcement**: Uniqueness checks (codes, document numbers, emails, etc.) may be validated at the application level for early user feedback, but the definitive barrier is a **Unique Index / Constraint at the Database level** — database rejects concurrency races with HTTP 409 Conflict.
- **Concurrent Updates**: Use Optimistic Locking (row version / ETag). The client sends back the previously read version; on mismatch, return HTTP 409 Conflict rather than silently overwriting data.
- **Business Data Deletion**: Prefer soft delete for business entities. If a record is currently referenced by other entities, BLOCK deletion (return Conflict) rather than performing unverified cascading hard deletes.
- **Settled / Closed Records**: Financial ledgers, posted vouchers, and finalized transactions are immutable — do not modify or delete directly; adjust only via new compensating/adjustment records.

## Transactions & Event Consistency
- **Transaction Boundaries**: One use case = one transaction, managed via the project's Unit of Work or transaction middleware. Do not open ad-hoc manual transactions in handlers; do not perform partial saves.
- **Atomic Event Publishing**: State persistence and event publishing must be atomic: use the **Outbox Pattern** (record events in the same database transaction, relay them asynchronously). DO NOT publish directly to an external message broker inside an open database transaction.
- **Idempotent Consumers**: Consumers must be idempotent: verify deduplication keys / message IDs against an inbox/dedup table before processing. Unhandled exceptions represent transient failures for retry/DLQ handling.
- **Message Scoping**: One message = one processing unit = one transaction. Do not execute external HTTP requests or long-running tasks inside an active database transaction.
- **Event Contracts**: Event names and payloads already published must not undergo breaking changes. When breaking changes are required, release a new version (`.v2`).
- **Cache Invalidation**: Cache keys must include complete scope (tenant, user, permissions) to prevent data leakage. Invalidate or update related cache keys immediately after successful state mutations.
