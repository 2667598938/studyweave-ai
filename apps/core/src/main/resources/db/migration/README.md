# db/migration

## AUTH-A0 (historical)

A0 only rehearsed the empty-DB baseline with Flyway (baseline-on-migrate).
No business tables were created at that stage, and historical R2 SQL was never
executed from this directory.

## AUTH-A1 (C5 candidate implementation)

`V1__a1_core.sql` creates the A1 authentication tables:

| table | purpose |
|---|---|
| `a1_users` | account row, stable ULID exposed to clients |
| `a1_login_identities` | verified email namespace, keyed by SHA-256 digests |
| `a1_email_challenges` | OTP challenges, hash-only storage |
| `a1_auth_sessions` | BFF sessions, hash-only secret, U64 version |
| `a1_auth_receipts` | idempotency receipts per request_key |
| `a1_outbox` | domain events, `event_key` UNIQUE, U64 aggregate_version |
| `a1_auth_limit_buckets` | token buckets, composite PK, window CHECK |

Status: **candidate**. The schema adapts the G02 probe constraints (verified on
real MySQL 8.0.46) to what the runtime needs; the differences are documented at
the top of the migration. Neither this migration nor the probe schema is claimed
as a frozen production contract, and no acceptance row is marked PASS by it.

`IsolationGuard.APPLICATION_TABLES` must be kept in sync with this file: the guard
refuses to start if the schema contains a table this list does not know.
