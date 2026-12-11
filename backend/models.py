"""Domain models for double-entry ledger and settlement reconciliation."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal


@dataclass(frozen=True)
class Posting:
    """Single debit or credit leg of a journal entry (positive amount in minor/major Decimal)."""
    account: str
    direction: str  # "DEBIT" or "CREDIT"
    amount: Decimal


@dataclass(frozen=True)
class JournalEntry:
    entry_id: str
    idempotency_key: str
    description: str
    postings: tuple[Posting, ...]


@dataclass(frozen=True)
class SettlementRow:
    reference_id: str
    amount: Decimal


@dataclass
class ReconciliationReport:
    matched: list[str] = field(default_factory=list)
    mismatched: list[str] = field(default_factory=list)
    missing_in_bank: list[str] = field(default_factory=list)
    missing_in_ledger: list[str] = field(default_factory=list)
