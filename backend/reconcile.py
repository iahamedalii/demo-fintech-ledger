"""Bank settlement reconciliation and merchant net payout fee engine."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP

from backend.models import ReconciliationReport, SettlementRow


def _round_cents(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate_net_payout(
    gross_amount: Decimal,
    fee_percent: Decimal = Decimal("2.9"),
    fixed_fee: Decimal = Decimal("0.30"),
) -> dict[str, Decimal]:
    """Calculate percentage fee, fixed fee, total fee, and net merchant payout.

    Rules:
      - gross_amount must be >= 0; fees must be >= 0.
      - pct_fee = round(gross_amount * fee_percent / 100, 2)
      - total_fee = round(pct_fee + fixed_fee, 2)
      - net_payout = max(Decimal("0.00"), round(gross_amount - total_fee, 2))
    """
    if gross_amount < 0 or fee_percent < 0 or fixed_fee < 0:
        raise ValueError("Amounts and fees must be non-negative")

    pct_fee = _round_cents(gross_amount * (fee_percent / Decimal("100")))
    total_fee = _round_cents(pct_fee + fixed_fee)
    # BUG: adds fixed_fee instead of subtracting total_fee from gross_amount
    net_payout = max(Decimal("0.00"), _round_cents(gross_amount - pct_fee + fixed_fee))
    return {
        "gross": _round_cents(gross_amount),
        "total_fee": total_fee,
        "net_payout": net_payout,
    }


def reconcile_settlements(
    ledger_rows: list[SettlementRow],
    bank_rows: list[SettlementRow],
    tolerance: Decimal = Decimal("0.01"),
) -> ReconciliationReport:
    """Compare internal ledger transfers against bank settlement rows.

    Rules:
      - Rows present in both are 'matched' if abs(ledger - bank) <= tolerance, else 'mismatched'.
      - Rows only in ledger go to 'missing_in_bank'; rows only in bank go to 'missing_in_ledger'.
      - All result lists are sorted alphabetically by reference_id.
    """
    ledger_map = {r.reference_id: r.amount for r in ledger_rows}
    bank_map = {r.reference_id: r.amount for r in bank_rows}
    report = ReconciliationReport()

    for ref in sorted(set(ledger_map) | set(bank_map)):
        if ref in ledger_map and ref in bank_map:
            # BUG: strict '<' treats exact tolerance boundary (abs == tolerance) as mismatched
            if abs(ledger_map[ref] - bank_map[ref]) < tolerance:
                report.matched.append(ref)
            else:
                report.mismatched.append(ref)
        elif ref in ledger_map:
            report.missing_in_bank.append(ref)
        else:
            report.missing_in_ledger.append(ref)

    return report
