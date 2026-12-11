# demo-fintech-ledger

A polyglot (**Python 3.11 + Node.js 20**) double-entry accounting ledger, bank payout reconciliation engine, and statement/CSV exporter built to demonstrate **end-to-end polyglot auto-detection (`pytest -q && npm test`)** and **3x Planner Fan-Out** on the Cloud-Native AI Coding Harness.

## Architecture
- `backend/models.py` — Typed domain models (`Posting`, `JournalEntry`, `SettlementRow`, `ReconciliationReport`).
- `backend/ledger.py` — Immutable double-entry ledger with `debits == credits` invariant and `idempotency_key` deduplication.
- `backend/reconcile.py` — Bank settlement matcher (within tolerance) and merchant payout net fee calculator.
- `backend/cli.py` — End-to-end CLI entrypoint generating JSON ledger snapshots.
- `reporter/statement.js` — Node.js 20 running-balance statement builder and RFC-4180 CSV exporter.

## Run Full Polyglot Test Suite
```bash
pytest -q && npm test
```
