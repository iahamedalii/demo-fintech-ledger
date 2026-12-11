"""Double-entry immutable ledger with idempotency protection."""

from __future__ import annotations

from decimal import Decimal
import uuid

from backend.models import JournalEntry, Posting


class UnbalancedEntryError(ValueError):
    """Raised when total debits do not equal total credits."""


class DoubleEntryLedger:
    """Tracks double-entry journal postings and account balances."""

    def __init__(self) -> None:
        self._entries: list[JournalEntry] = []
        self._by_idempotency_key: dict[str, JournalEntry] = {}
        self._balances: dict[str, Decimal] = {}

    def post(
        self,
        idempotency_key: str,
        description: str,
        postings: list[Posting],
    ) -> JournalEntry:
        """Record an immutable, balanced journal entry.

        Rules:
          - If idempotency_key was already posted, return the existing JournalEntry without modifying balances.
          - Must contain at least 2 postings, all amounts > 0, and direction in {"DEBIT", "CREDIT"}.
          - Sum of DEBIT amounts must equal sum of CREDIT amounts; otherwise raise UnbalancedEntryError.
          - Account balance increases on CREDIT and decreases on DEBIT (credit-normal ledger convention).
        """
        if len(postings) < 2:
            raise ValueError("A journal entry requires at least two postings")

        debit_total = Decimal("0.00")
        credit_total = Decimal("0.00")
        for p in postings:
            if p.amount <= 0:
                raise ValueError("Posting amount must be positive")
            if p.direction == "DEBIT":
                debit_total += p.amount
            elif p.direction == "CREDIT":
                credit_total += p.amount
            else:
                raise ValueError(f"Unsupported direction: {p.direction}")

        # BUG 1: Does not reject unbalanced entries (debit_total != credit_total)
        # BUG 2: Does not return cached entry for duplicate idempotency_key (double-posts instead!)

        entry = JournalEntry(
            entry_id=f"je_{uuid.uuid4().hex[:10]}",
            idempotency_key=idempotency_key,
            description=description,
            postings=tuple(postings),
        )
        self._entries.append(entry)
        self._by_idempotency_key[idempotency_key] = entry

        for p in postings:
            current = self._balances.get(p.account, Decimal("0.00"))
            delta = p.amount if p.direction == "CREDIT" else -p.amount
            self._balances[p.account] = current + delta

        return entry

    def balance(self, account: str) -> Decimal:
        return self._balances.get(account, Decimal("0.00"))

    @property
    def entries(self) -> list[JournalEntry]:
        return list(self._entries)
