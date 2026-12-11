"""Simple CLI entrypoint demonstrating end-to-end ledger posting and snapshot export."""

from __future__ import annotations

import json
from decimal import Decimal

from backend.ledger import DoubleEntryLedger
from backend.models import Posting


def build_sample_snapshot() -> str:
    ledger = DoubleEntryLedger()
    ledger.post(
        idempotency_key="tx-init-1",
        description="Initial customer payment",
        postings=[
            Posting(account="cash", direction="DEBIT", amount=Decimal("250.00")),
            Posting(account="merchant_payable", direction="CREDIT", amount=Decimal("250.00")),
        ],
    )
    return json.dumps(
        {
            "entries": len(ledger.entries),
            "merchant_payable": str(ledger.balance("merchant_payable")),
            "cash": str(ledger.balance("cash")),
        },
        indent=2,
    )


if __name__ == "__main__":
    print(build_sample_snapshot())
