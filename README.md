# demo-fintech-ledger

> **Intentional Polyglot Benchmark Project** for [**Cloud-Native AI Coding Harness**](https://github.com/iahamedalii/CloudNativeAIHarness).  
> A multi-component **Python 3.11 + Node.js 20** double-entry accounting ledger, bank settlement reconciliation engine, and RFC-4180 CSV statement exporter designed to demonstrate **polyglot auto-detection (`pytest -q && npm test`)** and **3x Planner Fan-Out** across two runtimes in a single autonomous run.

## Seeded Problems

| Component | Stack & Test Suite | Seeded Defects |
| --- | --- | --- |
| `backend/ledger.py` | Python (`tests/test_ledger.py`) | Does not reject unbalanced journal entries (`debit_total != credit_total` with `UnbalancedEntryError`) and double-posts instead of returning the cached entry on duplicate `idempotency_key`. |
| `backend/reconcile.py` | Python (`tests/test_reconcile.py`) | Adds `fixed_fee` instead of subtracting `total_fee` when computing `net_payout`, and uses strict `<` on the exact settlement tolerance boundary (`<= tolerance`). |
| `reporter/statement.js` | Node.js 20 (`reporter/statement.test.js`) | Subtracts `tx.amount` instead of adding it to the running balance, and does not quote/escape commas or double quotes per RFC-4180 in CSV output. |

## Try It in Cloud-Native AI Coding Harness

1. Open **New Task** → **GitHub URL / Sample**.
2. **Repository URL:** `https://github.com/iahamedalii/demo-fintech-ledger`
3. **Test Command:** *(leave blank — auto-detects `pytest -q && npm test`)*
4. **Planner Fan-Out:** Enable **`3`** subtasks.
5. **Agent Prompt:**
   ```text
   Fix unbalanced entry rejection and idempotency_key deduplication in backend/ledger.py, fix net payout fee subtraction and exact tolerance boundary matching in backend/reconcile.py, and fix running balance and RFC-4180 CSV escaping in reporter/statement.js so both pytest and npm test pass.
   ```

## Local Baseline Check
```bash
pytest -q && npm test
# Expected baseline: 4 Python failures + 2 Node.js failures (before autonomous agents patch all 3 components)
```
