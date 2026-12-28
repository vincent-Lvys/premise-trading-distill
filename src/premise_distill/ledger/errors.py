"""Ledger error type (REQ-20261229-05 §4.1.1 / §4.1.8)."""

from __future__ import annotations


class LedgerError(ValueError):
    """Error raised for any ledger format or data problem.

    Attributes:
        code: one of the frozen error codes in REQ §4.1.8.
        detail: human-readable explanation.
        row: 1-based source row number, or ``None``.
        field: canonical field name, or ``None``.
    """

    def __init__(
        self,
        code: str,
        detail: str,
        *,
        row: int | None = None,
        field: str | None = None,
    ) -> None:
        self.code = code
        self.detail = detail
        self.row = row
        self.field = field
        # ``str(err)`` must always contain both the code and the detail.
        super().__init__(f"{code}: {detail}")
