"""Unit tests for DoubleEntryLedger invariants and idempotency."""

import unittest
from decimal import Decimal

from backend.ledger import DoubleEntryLedger, UnbalancedEntryError
from backend.models import Posting


class TestDoubleEntryLedger(unittest.TestCase):
    def test_rejects_unbalanced_journal_entry(self) -> None:
        ledger = DoubleEntryLedger()
        with self.assertRaises(UnbalancedEntryError):
            ledger.post(
                idempotency_key="bad-1",
                description="Unbalanced transfer",
                postings=[
                    Posting(account="cash", direction="DEBIT", amount=Decimal("100.00")),
                    Posting(account="revenue", direction="CREDIT", amount=Decimal("90.00")),
                ],
            )
        self.assertEqual(len(ledger.entries), 0)

    def test_idempotency_key_prevents_double_posting(self) -> None:
        ledger = DoubleEntryLedger()
        postings = [
            Posting(account="cash", direction="DEBIT", amount=Decimal("50.00")),
            Posting(account="merchant", direction="CREDIT", amount=Decimal("50.00")),
        ]
        first = ledger.post("idem-42", "Order #42", postings)
        second = ledger.post("idem-42", "Order #42", postings)

        self.assertEqual(first.entry_id, second.entry_id)
        self.assertEqual(len(ledger.entries), 1)
        self.assertEqual(ledger.balance("merchant"), Decimal("50.00"))
        self.assertEqual(ledger.balance("cash"), Decimal("-50.00"))


if __name__ == "__main__":
    unittest.main()
