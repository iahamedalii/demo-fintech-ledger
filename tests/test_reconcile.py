"""Unit tests for payout fee calculation and bank settlement reconciliation."""

import unittest
from decimal import Decimal

from backend.models import SettlementRow
from backend.reconcile import calculate_net_payout, reconcile_settlements


class TestReconciliation(unittest.TestCase):
    def test_calculate_net_payout_subtracts_pct_and_fixed_fee(self) -> None:
        # gross=100.00, 2.9% = 2.90, fixed = 0.30, total_fee = 3.20, net = 96.80
        res = calculate_net_payout(Decimal("100.00"), Decimal("2.9"), Decimal("0.30"))
        self.assertEqual(res["total_fee"], Decimal("3.20"))
        self.assertEqual(res["net_payout"], Decimal("96.80"))

    def test_reconcile_accepts_exact_tolerance_boundary(self) -> None:
        ledger_rows = [
            SettlementRow("tx-1", Decimal("100.00")),
            SettlementRow("tx-2", Decimal("50.00")),
            SettlementRow("tx-3", Decimal("25.00")),
        ]
        bank_rows = [
            SettlementRow("tx-1", Decimal("100.01")),  # exact 0.01 tolerance -> matched
            SettlementRow("tx-2", Decimal("49.50")),   # 0.50 diff -> mismatched
            SettlementRow("tx-4", Decimal("10.00")),   # only in bank
        ]
        report = reconcile_settlements(ledger_rows, bank_rows, tolerance=Decimal("0.01"))
        self.assertEqual(report.matched, ["tx-1"])
        self.assertEqual(report.mismatched, ["tx-2"])
        self.assertEqual(report.missing_in_bank, ["tx-3"])
        self.assertEqual(report.missing_in_ledger, ["tx-4"])


if __name__ == "__main__":
    unittest.main()
