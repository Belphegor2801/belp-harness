---
name: workflow-backend-storage
stage: 4
title: Data & Storage Consistency
attached_skills:
  - data-storage-consistency
---

# Stage 04: Data & Storage Consistency

> **Objective**: Design durable, consistent data models guaranteeing mathematical precision for financial computations, normalized UTC timestamps, concurrency conflict prevention, and safe transactional semantics.

---

## 1. Attached Skills

* **`data-storage-consistency`**: Comprehensive reference for storage and data consistency: exact decimal types, UTC ISO-8601 timestamps, UUIDv7 entity IDs, database migration workflows, database-enforced unique constraints, optimistic locking (concurrency), soft deletion, transaction boundaries, outbox pattern, idempotent consumers, and cache invalidation.

---

## 2. Step-by-Step Execution Guide

### Step 1: Data Types & Mathematical Precision
1. **Currency & Numeric Quantities**:
   - Database: Mandatory `decimal` / `numeric` / `BigDecimal`. **STRICTLY PROHIBIT `float` / `double`**.
   - TypeScript/JS: Do not perform arithmetic on currency using primitive `number` floats — compute on backend or use precision libraries (Decimal.js / Big.js).
2. **Normalized UTC Timestamps**:
   - All timestamps stored in databases and transmitted via APIs must be **UTC in ISO-8601 format** (ending with `Z`).
   - Retrieve current time via injectable Clock / TimeProvider abstractions to ensure testability.
   - Convert to local time only at presentation layer.
3. **Entity Identification**:
   - Prefer UUIDs (specifically time-ordered UUIDv7) for domain entities rather than auto-incrementing integers.

### Step 2: Schema Management & Database Integrity
1. **Mandatory Migrations**:
   - All schema modifications must occur via migration tools (Liquibase, Flyway, EF Core Migrations, Prisma, Drizzle, etc.).
   - **STRICTLY FORBIDDEN**: In-place manual alterations on the database.
2. **Database-Enforced Uniqueness**:
   - Uniqueness guarantees must be enforced by **Unique Constraints / Unique Indexes in the Database**. Application validation serves only for early feedback.
3. **Concurrency Conflict Handling (Optimistic Locking)**:
   - Introduce a `version` or `etag` column when concurrent updates are expected.
   - Return HTTP 409 Conflict when a version mismatch occurs; never allow silent overwrites.
4. **Safe Deletion (Soft Delete)**:
   - Use soft delete flags (`deleted_at` / `is_deleted`) for core business entities. Prevent deletion if active foreign key references exist.

### Step 3: Transaction Boundaries & Event Integrity
1. **Unit of Work**: One use case corresponds to a single atomic database transaction. Avoid fragmented transactions or partial saves.
2. **Atomic Event Publishing**: State mutations and event emissions must be atomic (Outbox Pattern). Do not invoke external message brokers directly inside open database transactions.
3. **Idempotency**: Webhook and queue consumers must verify `message_id` or `idempotency_key` to prevent duplicate processing on retries.
4. **Cache Invalidation**: Cache keys must include complete tenant/user scope; invalidate related caches immediately after successful mutations.

---

## 3. Deliverables & Artifacts
- Database migration scripts (Drizzle, Prisma, Flyway, EF Migrations, or SQL).
- Entity models, schema definitions, and DTO contracts.
- Repository / Data Access layer implementing Unit of Work and Optimistic Locking.

---

## 4. Gate Exit Criteria
> [!IMPORTANT]
> Transition to **Stage 05: Implementation & TDD** only when:
> 1. All monetary and quantity columns use exact decimal types; timestamps are standardized to UTC.
> 2. All uniqueness requirements are protected by unique indexes in the migration scripts.
> 3. Schema migrations execute successfully in local/test environments.
