"""Ledger parsing tests (Iteration 5).

Covers ``parse_ledger``, ``load_trades`` and ``LedgerError`` for CSV ledgers:
seed regression, 部分出场, FIFO 配对, 反手, 去重, 费用分摊, R 计算与对账 flags,
中英文列名别名, 时间/数值量化, all error codes and the CLI.  Every input is a
synthetic 2030 fixture or a ``tmp_path`` file; the tests never read
``$XINSHEN_CORPUS_DIR`` or real trading data.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.ledger import LedgerError, load_trades, parse_ledger  # noqa: E402

SEED_LEDGER = REPO_ROOT / "evals" / "seed" / "synthetic_ledger.csv"
SYNTHETIC_DIR = REPO_ROOT / "tests" / "fixtures" / "synthetic"
PLACEHOLDER_LEDGER = SYNTHETIC_DIR / "synthetic-ledger.csv"
FILL_FIXTURE = SYNTHETIC_DIR / "ledger_fill_level.csv"
ALIAS_FIXTURE = SYNTHETIC_DIR / "ledger_aliases.csv"
BAD_MISSING_FIXTURE = SYNTHETIC_DIR / "ledger_bad_missing_column.csv"
FILL_XLSX_FIXTURE = SYNTHETIC_DIR / "ledger_fill_level.xlsx"

TRADE_HEADER = (
    "trade_id,symbol,side,entry_time,entry_price,exit_time,exit_price,"
    "quantity,stop_price,fees,pnl_usd,r_multiple"
)
FILL_HEADER = "fill_id,symbol,side,action,time,price,quantity,fee,stop_price"


def _csv(header: str, rows: list[str]) -> str:
    return "\n".join([header] + list(rows)) + "\n"


def _write(tmp_path: Path, name: str, text: str) -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def _trade_row(
    trade_id: str = "T",
    symbol: str = "NQZ30",
    side: str = "LONG",
    et: str = "2030-04-01T14:00:00Z",
    ep: str = "21000.00",
    xt: str = "2030-04-01T14:30:00Z",
    xp: str = "21020.00",
    q: str = "1",
    stop: str = "20990.00",
    fee: str = "",
    pnl: str = "",
    r: str = "",
) -> str:
    return ",".join(
        [trade_id, symbol, side, et, ep, xt, xp, q, stop, fee, pnl, r]
    )


def _close(actual, expected, tol: float = 1e-6) -> bool:
    return (
        isinstance(actual, (int, float))
        and not isinstance(actual, bool)
        and abs(float(actual) - float(expected)) <= tol
    )


def _error(path, fmt: str = "auto") -> LedgerError:
    with pytest.raises(LedgerError) as excinfo:
        parse_ledger(path, fmt=fmt)
    return excinfo.value


# ---------------------------------------------------------------------------
# Seed regression
# ---------------------------------------------------------------------------


def test_seed_six_trades_regression():
    doc = parse_ledger(SEED_LEDGER)
    assert doc["schema_version"] == "1.0"
    assert doc["source_format"] == "csv"
    assert doc["mode"] == "trade"
    assert (
        doc["rows_total"],
        doc["rows_kept"],
        doc["duplicates_removed"],
    ) == (6, 6, 0)
    trades = doc["trades"]
    assert len(trades) == 6
    expected = [
        (
            "SYN-0001", "NQ", "LONG",
            "2030-01-15T14:30:00Z", "2030-01-15T14:48:00Z",
            21500.25, 21520.25, 1, 21490.25, 400.0, 2.0,
        ),
        (
            "SYN-0002", "NQ", "SHORT",
            "2030-01-16T15:10:00Z", "2030-01-16T15:42:00Z",
            21540.0, 21550.0, 1, 21550.0, -200.0, -1.0,
        ),
        (
            "SYN-0003", "ES", "LONG",
            "2030-02-03T14:45:00Z", "2030-02-03T15:20:00Z",
            5420.5, 5432.5, 2, 5416.5, 1200.0, 3.0,
        ),
        (
            "SYN-0004", "ES", "SHORT",
            "2030-02-04T15:00:00Z", "2030-02-04T15:25:00Z",
            5432.0, 5432.0, 1, 5437.0, 0.0, 0.0,
        ),
        (
            "SYN-0005", "NQ", "LONG",
            "2030-02-11T14:35:00Z", "2030-02-11T15:05:00Z",
            21800.0, 21815.0, 1, None, 300.0, None,
        ),
        (
            "SYN-0006", "MNQ", "LONG",
            "2030-02-18T14:40:00Z", "2030-02-18T15:12:00Z",
            22000.0, 22025.0, 1, 21990.0, 50.0, 2.5,
        ),
    ]
    for trade, row in zip(trades, expected):
        (
            trade_id, root, side, entry_time, exit_time,
            entry_price, exit_price, quantity, stop_price, pnl, r_multiple,
        ) = row
        assert trade["trade_id"] == trade_id
        assert trade["root"] == root
        assert trade["side"] == side
        assert trade["entry_time"] == entry_time
        assert trade["exit_time"] == exit_time
        assert _close(trade["entry_price"], entry_price)
        assert _close(trade["exit_price"], exit_price)
        assert trade["quantity"] == quantity
        if stop_price is None:
            assert trade["stop_price"] is None
        else:
            assert _close(trade["stop_price"], stop_price)
        assert _close(trade["fees"], 0.0)
        assert _close(trade["pnl_usd"], pnl)
        if r_multiple is None:
            assert trade["r_multiple"] is None
        else:
            assert _close(trade["r_multiple"], r_multiple)
        assert trade["flags"] == []
        fills = trade["fills"]
        assert [fill["action"] for fill in fills] == ["OPEN", "CLOSE"]
    assert doc["open_positions"] == []


def test_seed_load_trades_determinism_and_schema_keys():
    first = parse_ledger(SEED_LEDGER)
    second = parse_ledger(str(SEED_LEDGER))
    assert (
        json.dumps(first, ensure_ascii=False, indent=2)
        == json.dumps(second, ensure_ascii=False, indent=2)
    )
    assert load_trades(SEED_LEDGER) == first["trades"]
    assert list(first.keys()) == [
        "schema_version",
        "source_format",
        "mode",
        "rows_total",
        "rows_kept",
        "duplicates_removed",
        "trades",
        "open_positions",
    ]
    for trade in first["trades"]:
        assert list(trade.keys()) == [
            "trade_id",
            "symbol",
            "root",
            "side",
            "entry_time",
            "exit_time",
            "entry_price",
            "exit_price",
            "quantity",
            "stop_price",
            "fees",
            "pnl_usd",
            "r_multiple",
            "fills",
            "flags",
        ]
        for fill in trade["fills"]:
            assert list(fill.keys()) == [
                "fill_id",
                "action",
                "time",
                "price",
                "quantity",
                "fee",
                "stop_price",
                "source_row",
            ]


# ---------------------------------------------------------------------------
# 部分出场 / FIFO / 反手
# ---------------------------------------------------------------------------


def test_partial_exit_with_fees_probe(tmp_path):
    """部分出场探针：1 笔入场 + 2 笔部分出场，费用 2+1+1，净盈亏 596。"""
    path = _write(
        tmp_path,
        "partial.csv",
        _csv(
            FILL_HEADER,
            [
                "P1-E,NQZ30,LONG,OPEN,2030-03-01T14:30:00Z,21000.00,2,2.00,20995.00",
                "P1-X1,NQZ30,LONG,CLOSE,2030-03-01T14:40:00Z,21010.00,1,1.00,",
                "P1-X2,NQZ30,LONG,CLOSE,2030-03-01T14:50:00Z,21020.00,1,1.00,",
            ],
        ),
    )
    doc = parse_ledger(path)
    assert doc["mode"] == "fill"
    trades = doc["trades"]
    assert len(trades) == 1
    trade = trades[0]
    assert _close(trade["entry_price"], 21000.0)
    assert _close(trade["exit_price"], 21015.0)
    assert trade["quantity"] == 2
    assert _close(trade["stop_price"], 20995.0)
    assert _close(trade["fees"], 4.0)
    assert _close(trade["pnl_usd"], 596.0)
    assert _close(trade["r_multiple"], 3.0)
    assert len(trade["fills"]) == 3
    assert trade["flags"] == []
    assert doc["open_positions"] == []


def test_fifo_partial_close_leaves_remaining_lot_at_original_price(tmp_path):
    """FIFO：先平最早 lot（5000），剩余 lot 保留 5010 而不是加权均价。"""
    path = _write(
        tmp_path,
        "fifo_open.csv",
        _csv(
            FILL_HEADER,
            [
                "F1,ESZ30,LONG,OPEN,2030-03-02T14:00:00Z,5000.00,1,0,4990.00",
                "F2,ESZ30,LONG,OPEN,2030-03-02T14:05:00Z,5010.00,1,0,",
                "F3,ESZ30,LONG,CLOSE,2030-03-02T14:10:00Z,5020.00,1,0,",
            ],
        ),
    )
    doc = parse_ledger(path)
    assert doc["trades"] == []
    positions = doc["open_positions"]
    assert len(positions) == 1
    position = positions[0]
    assert _close(position["entry_price"], 5010.0)
    assert position["quantity"] == 1
    assert _close(position["realized_pnl_usd"], 1000.0)
    assert _close(position["fees"], 0.0)
    assert _close(position["stop_price"], 4990.0)
    assert [fill["action"] for fill in position["fills"]] == [
        "OPEN",
        "OPEN",
        "CLOSE",
    ]


def test_multi_entry_multi_exit_fifo_trade(tmp_path):
    path = _write(
        tmp_path,
        "fifo_trade.csv",
        _csv(
            FILL_HEADER,
            [
                "G1,ESZ30,LONG,OPEN,2030-03-03T14:00:00Z,5000.00,1,0,4995.00",
                "G2,ESZ30,LONG,OPEN,2030-03-03T14:05:00Z,5010.00,1,0,",
                "G3,ESZ30,LONG,CLOSE,2030-03-03T14:10:00Z,5020.00,1,0,",
                "G4,ESZ30,LONG,CLOSE,2030-03-03T14:15:00Z,5030.00,1,0,",
            ],
        ),
    )
    doc = parse_ledger(path)
    assert len(doc["trades"]) == 1
    trade = doc["trades"][0]
    assert _close(trade["entry_price"], 5005.0)
    assert _close(trade["exit_price"], 5025.0)
    assert trade["quantity"] == 2
    assert _close(trade["pnl_usd"], 2000.0)
    assert _close(trade["r_multiple"], 2.0)
    assert len(trade["fills"]) == 4


def test_explicit_reversal_same_second_close_before_open(tmp_path):
    """显式反手：同秒 CLOSE 行排在 OPEN 行之后，仍先平后开，两笔各 400。"""
    path = _write(
        tmp_path,
        "reversal_explicit.csv",
        _csv(
            FILL_HEADER,
            [
                "R1,NQZ30,LONG,OPEN,2030-03-04T14:00:00Z,21000.00,1,0,20990.00",
                "R3,NQZ30,SHORT,OPEN,2030-03-04T14:30:00Z,21020.00,1,0,21030.00",
                "R2,NQZ30,LONG,CLOSE,2030-03-04T14:30:00Z,21020.00,1,0,",
                "R4,NQZ30,SHORT,CLOSE,2030-03-04T15:00:00Z,21000.00,1,0,",
            ],
        ),
    )
    trades = parse_ledger(path)["trades"]
    assert len(trades) == 2
    first, second = trades
    assert first["side"] == "LONG"
    assert second["side"] == "SHORT"
    assert first["exit_time"] == "2030-03-04T14:30:00Z"
    assert second["entry_time"] == "2030-03-04T14:30:00Z"
    assert _close(first["pnl_usd"], 400.0)
    assert _close(second["pnl_usd"], 400.0)


def test_implicit_reversal_opposite_open_equal_quantity(tmp_path):
    """q == Q 反向 OPEN 只平旧仓、不新开（REQ §4.1.5）：1 笔旧方向 trade；
    其后无持仓的 CLOSE → unmatched_exit。"""
    base_rows = [
        "I1,NQZ30,LONG,OPEN,2030-03-05T14:00:00Z,21000.00,1,0,20990.00",
        "I2,NQZ30,SHORT,OPEN,2030-03-05T14:30:00Z,21020.00,1,0,21030.00",
    ]
    path = _write(
        tmp_path,
        "reversal_implicit_equal.csv",
        _csv(FILL_HEADER, base_rows),
    )
    doc = parse_ledger(path)
    trades = doc["trades"]
    assert len(trades) == 1
    assert doc["open_positions"] == []
    trade = trades[0]
    assert trade["side"] == "LONG"
    assert trade["quantity"] == 1
    assert _close(trade["pnl_usd"], 400.0)
    assert _close(trade["r_multiple"], 2.0)
    assert _close(trade["stop_price"], 20990.0)
    fills = trade["fills"]
    assert len(fills) == 2
    assert fills[0]["action"] == "OPEN"
    assert fills[0]["fill_id"] == "I1"
    assert fills[0]["source_row"] == 2
    assert fills[0]["quantity"] == 1
    assert fills[1]["action"] == "CLOSE"
    assert fills[1]["fill_id"] == "I2"
    assert fills[1]["source_row"] == 3
    assert fills[1]["quantity"] == 1
    assert fills[1]["stop_price"] in (None, 21030.0)
    # 若在 I2 之后仅接 I3（SHORT CLOSE 1）：旧仓已平、无持仓 → unmatched_exit
    path_after = _write(
        tmp_path,
        "reversal_implicit_equal_then_close.csv",
        _csv(
            FILL_HEADER,
            base_rows
            + ["I3,NQZ30,SHORT,CLOSE,2030-03-05T15:00:00Z,21000.00,1,0,"],
        ),
    )
    err = _error(path_after)
    assert err.code == "unmatched_exit"


def test_reversal_larger_fill_splits_fee_and_opens_remainder(tmp_path):
    """反手数量大于持仓：余量开新周期，费用按数量比例拆分。"""
    path = _write(
        tmp_path,
        "reversal_split.csv",
        _csv(
            FILL_HEADER,
            [
                "RV1,NQZ30,LONG,OPEN,2030-08-01T14:00:00Z,100.00,2,0,95.00",
                "RV2,NQZ30,SHORT,OPEN,2030-08-01T14:10:00Z,110.00,4,1.00,115.00",
                "RV3,NQZ30,SHORT,CLOSE,2030-08-01T14:20:00Z,100.00,2,0,",
            ],
        ),
    )
    trades = parse_ledger(path)["trades"]
    assert len(trades) == 2
    old, new = trades
    assert old["side"] == "LONG"
    assert old["quantity"] == 2
    assert _close(old["fees"], 0.5)
    assert _close(old["pnl_usd"], 399.5)
    assert old["flags"] == []
    assert new["side"] == "SHORT"
    assert new["quantity"] == 2
    assert _close(new["fees"], 0.5)
    assert _close(new["pnl_usd"], 399.5)
    assert new["flags"] == []
    old_close = old["fills"][1]
    new_open = new["fills"][0]
    assert old_close["fill_id"] == "RV2" == new_open["fill_id"]
    assert old_close["source_row"] == 3 == new_open["source_row"]
    assert old_close["action"] == "CLOSE"
    assert new_open["action"] == "OPEN"
    assert old_close["quantity"] == 2
    assert new_open["quantity"] == 2
    assert _close(old_close["fee"], 0.5)
    assert _close(new_open["fee"], 0.5)


def test_reversal_smaller_fill_reduces_position_only(tmp_path):
    path = _write(
        tmp_path,
        "reversal_reduce.csv",
        _csv(
            FILL_HEADER,
            [
                "RS1,NQZ30,LONG,OPEN,2030-08-02T14:00:00Z,100.00,3,0,95.00",
                "RS2,NQZ30,SHORT,OPEN,2030-08-02T14:10:00Z,110.00,1,1.00,115.00",
            ],
        ),
    )
    doc = parse_ledger(path)
    assert doc["trades"] == []
    positions = doc["open_positions"]
    assert len(positions) == 1
    position = positions[0]
    assert position["side"] == "LONG"
    assert position["quantity"] == 2
    assert _close(position["entry_price"], 100.0)
    assert _close(position["fees"], 0.0)
    assert _close(position["realized_pnl_usd"], 199.0)
    assert len(position["fills"]) == 2
    assert position["fills"][1]["action"] == "CLOSE"
    assert _close(position["fills"][1]["fee"], 1.0)


def test_partial_lot_entry_fee_allocation_rounding(tmp_path):
    path = _write(
        tmp_path,
        "fee_alloc.csv",
        _csv(
            FILL_HEADER,
            [
                "PF1,NQZ30,LONG,OPEN,2030-08-03T14:00:00Z,21000.00,2,1.00,20990.00",
                "PF2,NQZ30,LONG,CLOSE,2030-08-03T14:10:00Z,21010.00,1,0,",
            ],
        ),
    )
    first = parse_ledger(path)
    assert first["trades"] == []
    position = first["open_positions"][0]
    assert position["quantity"] == 1
    assert _close(position["fees"], 0.5)
    assert _close(position["realized_pnl_usd"], 199.5)

    path2 = _write(
        tmp_path,
        "fee_alloc_full.csv",
        _csv(
            FILL_HEADER,
            [
                "PF1,NQZ30,LONG,OPEN,2030-08-03T14:00:00Z,21000.00,2,1.00,20990.00",
                "PF2,NQZ30,LONG,CLOSE,2030-08-03T14:10:00Z,21010.00,1,0,",
                "PF3,NQZ30,LONG,CLOSE,2030-08-03T14:20:00Z,21020.00,1,0,",
            ],
        ),
    )
    trade = parse_ledger(path2)["trades"][0]
    assert _close(trade["fees"], 1.0)
    assert _close(trade["pnl_usd"], 599.0)
    assert _close(trade["exit_price"], 21015.0)
    assert _close(trade["r_multiple"], 1.5)


# ---------------------------------------------------------------------------
# 去重
# ---------------------------------------------------------------------------


def test_dedupe_same_fill_id_duplicate_row(tmp_path):
    path = _write(
        tmp_path,
        "dedupe_id.csv",
        _csv(
            FILL_HEADER,
            [
                "D1,NQZ30,LONG,OPEN,2030-03-06T14:00:00Z,21000.00,1,0,20990.00",
                "D2,NQZ30,LONG,CLOSE,2030-03-06T14:30:00Z,21020.00,1,0,",
                "D1,NQZ30,LONG,OPEN,2030-03-06T14:00:00Z,21000.00,1,0,20990.00",
            ],
        ),
    )
    doc = parse_ledger(path)
    assert (
        doc["rows_total"],
        doc["rows_kept"],
        doc["duplicates_removed"],
    ) == (3, 2, 1)
    assert len(doc["trades"]) == 1
    assert _close(doc["trades"][0]["pnl_usd"], 400.0)


def test_dedupe_trade_mode_exact_duplicate_row(tmp_path):
    row = _trade_row(
        trade_id="T-1",
        et="2030-03-07T14:00:00Z",
        xt="2030-03-07T14:30:00Z",
    )
    path = _write(tmp_path, "dedupe_trade.csv", _csv(TRADE_HEADER, [row, row]))
    doc = parse_ledger(path)
    assert (
        doc["rows_total"],
        doc["rows_kept"],
        doc["duplicates_removed"],
    ) == (2, 1, 1)
    assert len(doc["trades"]) == 1


def test_dedupe_same_fill_id_conflict(tmp_path):
    path = _write(
        tmp_path,
        "dedupe_conflict.csv",
        _csv(
            FILL_HEADER,
            [
                "C1,NQZ30,LONG,OPEN,2030-03-06T14:00:00Z,21000.00,1,0,20990.00",
                "C1,NQZ30,LONG,OPEN,2030-03-06T14:00:00Z,21001.00,1,0,20990.00",
            ],
        ),
    )
    error = _error(path)
    assert error.code == "duplicate_conflict"
    assert "C1" in error.detail
    assert "2" in error.detail  # first row number


def test_dedupe_trade_mode_same_trade_id_different_content_conflicts(tmp_path):
    path = _write(
        tmp_path,
        "dedupe_trade_conflict.csv",
        _csv(
            TRADE_HEADER,
            [
                _trade_row(trade_id="T-9", ep="21000.00", xp="21020.00"),
                _trade_row(trade_id="T-9", ep="21000.00", xp="21025.00"),
            ],
        ),
    )
    error = _error(path)
    assert error.code == "duplicate_conflict"
    assert "T-9" in error.detail


def test_dedupe_without_ids_uses_content_key(tmp_path):
    header = "symbol,side,action,time,price,quantity,fee,stop_price"
    path = _write(
        tmp_path,
        "dedupe_noid.csv",
        _csv(
            header,
            [
                "NQZ30,LONG,OPEN,2030-09-03T14:00:00Z,21000.00,1,0,20990.00",
                "NQZ30,LONG,OPEN,2030-09-03T14:00:00Z,21000.00,1,0,20990.00",
                "NQZ30,LONG,CLOSE,2030-09-03T14:10:00Z,21010.00,1,0,",
            ],
        ),
    )
    doc = parse_ledger(path)
    assert (
        doc["rows_total"],
        doc["rows_kept"],
        doc["duplicates_removed"],
    ) == (3, 2, 1)
    trade = doc["trades"][0]
    assert trade["fills"][0]["fill_id"] == "AUTO-F2"
    assert trade["fills"][0]["source_row"] == 2
    assert trade["fills"][1]["fill_id"] == "AUTO-F4"
    assert trade["fills"][1]["source_row"] == 4


def test_dedupe_different_fill_ids_same_content_are_not_duplicates(tmp_path):
    path = _write(
        tmp_path,
        "not_duplicates.csv",
        _csv(
            FILL_HEADER,
            [
                "K1,NQZ30,LONG,OPEN,2030-09-04T14:00:00Z,21000.00,1,0,20990.00",
                "K2,NQZ30,LONG,OPEN,2030-09-04T14:00:00Z,21000.00,1,0,20990.00",
                "K3,NQZ30,LONG,CLOSE,2030-09-04T14:10:00Z,21020.00,2,0,",
            ],
        ),
    )
    doc = parse_ledger(path)
    assert (
        doc["rows_total"],
        doc["rows_kept"],
        doc["duplicates_removed"],
    ) == (3, 3, 0)
    trade = doc["trades"][0]
    assert trade["quantity"] == 2
    assert _close(trade["pnl_usd"], 800.0)
    assert len(trade["fills"]) == 3


def test_dedupe_unidentified_row_matching_identified_row_content(tmp_path):
    path = _write(
        tmp_path,
        "dedupe_mixed.csv",
        _csv(
            FILL_HEADER,
            [
                "K1,NQZ30,LONG,OPEN,2030-09-05T14:00:00Z,21000.00,1,0,20990.00",
                ",NQZ30,LONG,OPEN,2030-09-05T14:00:00Z,21000.00,1,0,20990.00",
                "K3,NQZ30,LONG,CLOSE,2030-09-05T14:10:00Z,21010.00,1,0,",
            ],
        ),
    )
    doc = parse_ledger(path)
    assert (
        doc["rows_total"],
        doc["rows_kept"],
        doc["duplicates_removed"],
    ) == (3, 2, 1)
    assert len(doc["trades"]) == 1


# ---------------------------------------------------------------------------
# trade_id 生成与后缀
# ---------------------------------------------------------------------------


def test_auto_trade_id_generation_and_source_order(tmp_path):
    header = (
        "symbol,side,entry_time,entry_price,exit_time,exit_price,"
        "quantity,stop_price"
    )
    path = _write(
        tmp_path,
        "auto_ids.csv",
        _csv(
            header,
            [
                "NQZ30,LONG,2030-09-02T15:00:00Z,21000,2030-09-02T15:10:00Z,21010,1,20990",
                "NQZ30,LONG,2030-09-02T14:00:00Z,21000,2030-09-02T14:10:00Z,21010,1,20990",
            ],
        ),
    )
    trades = parse_ledger(path)["trades"]
    assert [trade["trade_id"] for trade in trades] == [
        "AUTO-000001",
        "AUTO-000002",
    ]
    assert [trade["entry_time"] for trade in trades] == [
        "2030-09-02T14:00:00Z",
        "2030-09-02T15:00:00Z",
    ]
    assert trades[0]["fills"][0]["fill_id"] == "AUTO-F3-E"
    assert trades[0]["fills"][0]["source_row"] == 3
    assert trades[0]["fills"][1]["fill_id"] == "AUTO-F3-X"
    assert trades[1]["fills"][0]["fill_id"] == "AUTO-F2-E"


def test_shared_trade_id_gets_numeric_suffix(tmp_path):
    header = "fill_id,trade_id,symbol,side,action,time,price,quantity,fee,stop_price"
    path = _write(
        tmp_path,
        "shared_trade_id.csv",
        _csv(
            header,
            [
                "X1,T1,NQZ30,LONG,OPEN,2030-09-01T14:00:00Z,21000.00,1,0,20990.00",
                "X2,T1,NQZ30,LONG,CLOSE,2030-09-01T14:10:00Z,21010.00,1,0,",
                "X3,T1,NQZ30,LONG,OPEN,2030-09-01T14:20:00Z,21020.00,1,0,21010.00",
                "X4,T1,NQZ30,LONG,CLOSE,2030-09-01T14:30:00Z,21030.00,1,0,",
            ],
        ),
    )
    trades = parse_ledger(path)["trades"]
    assert [trade["trade_id"] for trade in trades] == ["T1", "T1#2"]
    assert all(_close(trade["pnl_usd"], 200.0) for trade in trades)


# ---------------------------------------------------------------------------
# R / 对账 flags / stop_conflict
# ---------------------------------------------------------------------------


def test_missing_stop_with_recorded_r_is_unverifiable(tmp_path):
    path = _write(
        tmp_path,
        "r_missing_stop.csv",
        _csv(
            TRADE_HEADER,
            [
                _trade_row(
                    trade_id="X1",
                    et="2030-03-08T14:00:00Z",
                    xt="2030-03-08T14:30:00Z",
                    stop="",
                    pnl="",
                    r="2.0",
                )
            ],
        ),
    )
    trade = parse_ledger(path)["trades"][0]
    assert trade["stop_price"] is None
    assert trade["r_multiple"] is None
    assert "r_unverifiable" in trade["flags"]
    assert _close(trade["pnl_usd"], 400.0)


def test_recorded_r_and_pnl_mismatch_flags(tmp_path):
    path = _write(
        tmp_path,
        "r_pnl_mismatch.csv",
        _csv(
            TRADE_HEADER,
            [
                _trade_row(
                    trade_id="X2",
                    et="2030-03-09T14:00:00Z",
                    xt="2030-03-09T14:30:00Z",
                    pnl="999",
                    r="5.0",
                )
            ],
        ),
    )
    trade = parse_ledger(path)["trades"][0]
    assert _close(trade["r_multiple"], 2.0)
    assert _close(trade["pnl_usd"], 400.0)
    assert set(trade["flags"]) == {"r_mismatch", "pnl_mismatch"}
    assert trade["flags"] == ["pnl_mismatch", "r_mismatch"]


def test_stop_equal_entry_marks_stop_invalid(tmp_path):
    path = _write(
        tmp_path,
        "stop_invalid.csv",
        _csv(
            TRADE_HEADER,
            [
                _trade_row(
                    trade_id="X3",
                    et="2030-03-09T15:00:00Z",
                    xt="2030-03-09T15:30:00Z",
                    stop="21000.00",
                )
            ],
        ),
    )
    trade = parse_ledger(path)["trades"][0]
    assert trade["r_multiple"] is None
    assert "stop_invalid" in trade["flags"]


def test_stop_invalid_with_recorded_r_adds_unverifiable(tmp_path):
    path = _write(
        tmp_path,
        "stop_invalid_r.csv",
        _csv(
            TRADE_HEADER,
            [
                _trade_row(
                    trade_id="X4",
                    side="SHORT",
                    et="2030-03-09T16:00:00Z",
                    xt="2030-03-09T16:30:00Z",
                    ep="21000.00",
                    xp="20980.00",
                    stop="20990.00",
                    r="1.0",
                )
            ],
        ),
    )
    trade = parse_ledger(path)["trades"][0]
    assert trade["r_multiple"] is None
    assert set(trade["flags"]) == {"stop_invalid", "r_unverifiable"}


def test_reconciliation_tolerance_ignores_tiny_r_difference(tmp_path):
    path = _write(
        tmp_path,
        "r_tolerance.csv",
        _csv(
            TRADE_HEADER,
            [
                _trade_row(
                    trade_id="X5",
                    et="2030-03-09T17:00:00Z",
                    xt="2030-03-09T17:30:00Z",
                    pnl="400.00",
                    r="2.0001",
                )
            ],
        ),
    )
    trade = parse_ledger(path)["trades"][0]
    assert _close(trade["r_multiple"], 2.0)
    assert trade["flags"] == []


def test_stop_conflict_keeps_first_stop_and_flags(tmp_path):
    path = _write(
        tmp_path,
        "stop_conflict.csv",
        _csv(
            FILL_HEADER,
            [
                "SC1,NQZ30,LONG,OPEN,2030-08-04T14:00:00Z,21000.00,1,0,20990.00",
                "SC2,NQZ30,LONG,OPEN,2030-08-04T14:05:00Z,21010.00,1,0,20995.00",
                "SC3,NQZ30,LONG,CLOSE,2030-08-04T14:20:00Z,21030.00,2,0,",
            ],
        ),
    )
    trade = parse_ledger(path)["trades"][0]
    assert _close(trade["stop_price"], 20990.0)
    assert _close(trade["entry_price"], 21005.0)
    assert _close(trade["pnl_usd"], 1000.0)
    assert _close(trade["r_multiple"], 1.6667)
    assert trade["flags"] == ["stop_conflict"]


def test_stop_conflict_ignores_null_earlier_entry(tmp_path):
    path = _write(
        tmp_path,
        "stop_null_first.csv",
        _csv(
            FILL_HEADER,
            [
                "SN1,NQZ30,LONG,OPEN,2030-08-05T14:00:00Z,21000.00,1,0,",
                "SN2,NQZ30,LONG,OPEN,2030-08-05T14:05:00Z,21010.00,1,0,20995.00",
                "SN3,NQZ30,LONG,CLOSE,2030-08-05T14:20:00Z,21030.00,2,0,",
            ],
        ),
    )
    trade = parse_ledger(path)["trades"][0]
    assert _close(trade["stop_price"], 20995.0)
    assert _close(trade["r_multiple"], 2.5)
    assert trade["flags"] == []


# ---------------------------------------------------------------------------
# 别名
# ---------------------------------------------------------------------------


def test_chinese_alias_probe_two_rows(tmp_path):
    header = "交易编号,合约,方向,开仓时间,开仓价,平仓时间,平仓价,数量,止损价,手续费,盈亏,R,备注"
    path = _write(
        tmp_path,
        "zh_alias.csv",
        _csv(
            header,
            [
                "A-1,ESZ30,多,2030-03-10T14:00:00Z,5420.50,2030-03-10T14:30:00Z,5428.50,1,5416.50,2.10,397.9,2.0,合成别名",
                "A-2,NQZ30,空,2030-03-10T15:00:00Z,21100.00,2030-03-10T15:20:00Z,21090.00,1,21110.00,0,200,1.0,合成别名",
            ],
        ),
    )
    doc = parse_ledger(path)
    assert doc["mode"] == "trade"
    trades = doc["trades"]
    assert len(trades) == 2
    first, second = trades
    assert first["side"] == "LONG"
    assert _close(first["pnl_usd"], 397.9)
    assert _close(first["r_multiple"], 2.0)
    assert first["flags"] == []
    assert second["side"] == "SHORT"
    assert _close(second["pnl_usd"], 200.0)
    assert _close(second["r_multiple"], 1.0)
    assert second["flags"] == []


def test_english_alias_probe(tmp_path):
    header = "trade_id,symbol,side,open_time,open_price,close_time,close_price,qty,stop_loss,commission,pnl,r,notes"
    path = _write(
        tmp_path,
        "en_alias.csv",
        _csv(
            header,
            [
                "B-1,MNQZ30,buy,2030-03-11T14:00:00Z,22000,2030-03-11T14:30:00Z,22025,2,21990,1.5,98.5,2.5,合成英文别名",
            ],
        ),
    )
    trade = parse_ledger(path)["trades"][0]
    assert trade["side"] == "LONG"
    assert trade["root"] == "MNQ"
    assert trade["quantity"] == 2
    assert _close(trade["pnl_usd"], 98.5)
    assert _close(trade["r_multiple"], 2.5)
    assert _close(trade["fees"], 1.5)
    assert trade["flags"] == []


def test_alias_fixture_parses_four_trades():
    doc = parse_ledger(ALIAS_FIXTURE)
    assert doc["mode"] == "trade"
    assert (doc["rows_total"], doc["rows_kept"]) == (4, 4)
    trades = doc["trades"]
    assert len(trades) == 4
    summary = [
        (trade["trade_id"], trade["root"], trade["side"], trade["pnl_usd"], trade["r_multiple"], trade["flags"])
        for trade in trades
    ]
    assert summary == [
        ("A-1", "ES", "LONG", 397.9, 2.0, []),
        ("A-2", "NQ", "SHORT", 200.0, 1.0, []),
        ("A-3", "MNQ", "LONG", 79.0, 2.0, []),
        ("A-4", "ES", "SHORT", 495.8, 1.0, []),
    ]
    for trade in trades:
        assert [fill["action"] for fill in trade["fills"]] == ["OPEN", "CLOSE"]


# ---------------------------------------------------------------------------
# 既有夹具 / fill 夹具
# ---------------------------------------------------------------------------


def test_existing_placeholder_fixture():
    doc = parse_ledger(PLACEHOLDER_LEDGER)
    assert doc["mode"] == "trade"
    trades = doc["trades"]
    assert len(trades) == 4
    expected = [
        ("SYN-0001", 2.1, 242.9),
        ("SYN-0002", 2.1, 222.9),
        ("SYN-0003", 4.2, -229.2),
        ("SYN-0004", 2.1, -452.1),
    ]
    for trade, (trade_id, fees, pnl) in zip(trades, expected):
        assert trade["trade_id"] == trade_id
        assert _close(trade["fees"], fees)
        assert _close(trade["pnl_usd"], pnl)
        assert trade["r_multiple"] is None
        assert trade["stop_price"] is None
        assert trade["flags"] == []


def test_fill_level_fixture_contains_required_scenarios():
    doc = parse_ledger(FILL_FIXTURE)
    assert doc["mode"] == "fill"
    assert doc["rows_total"] > doc["rows_kept"]
    assert doc["duplicates_removed"] == 1
    trades = doc["trades"]
    assert len(trades) >= 3
    assert any(len(trade["fills"]) >= 3 for trade in trades)
    assert any(trade["r_multiple"] is None for trade in trades)
    assert any(trade["fees"] > 0 for trade in trades)
    reversal = False
    for left in trades:
        for right in trades:
            if (
                left is not right
                and left["symbol"] == right["symbol"]
                and left["side"] != right["side"]
                and left["exit_time"] == right["entry_time"]
            ):
                reversal = True
    assert reversal
    allowed_flags = {
        "r_mismatch",
        "r_unverifiable",
        "pnl_mismatch",
        "stop_conflict",
        "stop_invalid",
    }
    for trade in trades:
        assert trade["entry_time"].startswith("2030-")
        assert set(trade["flags"]) <= allowed_flags


def test_fill_level_fixture_exact_numbers():
    doc = parse_ledger(FILL_FIXTURE)
    trades = doc["trades"]
    assert [trade["trade_id"] for trade in trades] == [
        "AUTO-000001",
        "AUTO-000002",
        "AUTO-000003",
        "AUTO-000004",
        "AUTO-000005",
    ]
    partial, multi, long_side, short_side, no_stop = trades
    assert _close(partial["pnl_usd"], 596.0)
    assert _close(partial["r_multiple"], 3.0)
    assert _close(partial["fees"], 4.0)
    assert len(partial["fills"]) == 3
    assert _close(multi["entry_price"], 5005.0)
    assert _close(multi["exit_price"], 5025.0)
    assert _close(multi["pnl_usd"], 1998.0)
    assert _close(multi["r_multiple"], 2.0)
    assert len(multi["fills"]) == 4
    assert long_side["side"] == "LONG"
    assert short_side["side"] == "SHORT"
    assert long_side["exit_time"] == short_side["entry_time"]
    assert _close(long_side["pnl_usd"], 398.0)
    assert _close(short_side["pnl_usd"], 398.0)
    assert no_stop["r_multiple"] is None
    assert _close(no_stop["pnl_usd"], 40.0)
    assert all(trade["flags"] == [] for trade in trades)


# ---------------------------------------------------------------------------
# 时间 / 数值量化 / 行号
# ---------------------------------------------------------------------------


def test_timestamp_offsets_fractional_truncation_and_space_separator(tmp_path):
    path = _write(
        tmp_path,
        "times.csv",
        _csv(
            TRADE_HEADER,
            [
                _trade_row(
                    trade_id="TIME-1",
                    symbol="NQZ30",
                    et="2030-04-01T16:00:00.987654+02:00",
                    xt="2030-04-01 14:30:00",
                ),
                _trade_row(
                    trade_id="TIME-2",
                    symbol="ESZ30",
                    et="2030-04-02T14:00:00.999999Z",
                    xt="2030-04-02T09:05:00-05:00",
                ),
            ],
        ),
    )
    trades = parse_ledger(path)["trades"]
    assert trades[0]["entry_time"] == "2030-04-01T14:00:00Z"
    assert trades[0]["exit_time"] == "2030-04-01T14:30:00Z"
    assert trades[1]["entry_time"] == "2030-04-02T14:00:00Z"
    assert trades[1]["exit_time"] == "2030-04-02T14:05:00Z"


def test_half_up_quantization_for_prices_fees_and_r(tmp_path):
    path = _write(
        tmp_path,
        "quant.csv",
        _csv(
            TRADE_HEADER,
            [
                _trade_row(
                    trade_id="Q1",
                    et="2030-04-03T14:00:00Z",
                    ep="100.00005",
                    xt="2030-04-03T14:30:00Z",
                    xp="100.00015",
                    stop="99.99995",
                    fee="0.005",
                )
            ],
        ),
    )
    trade = parse_ledger(path)["trades"][0]
    assert _close(trade["entry_price"], 100.0001)
    assert _close(trade["exit_price"], 100.0002)
    assert _close(trade["stop_price"], 100.0)
    assert _close(trade["fees"], 0.01)
    assert _close(trade["r_multiple"], 1.0)
    assert _close(trade["pnl_usd"], -0.01)


def test_utf8_bom_blank_lines_and_source_row_numbers(tmp_path):
    text = (
        "\n"
        + FILL_HEADER
        + "\n"
        + "B1,NQZ30,LONG,OPEN,2030-04-05T14:00:00Z,21000.00,1,0,20990.00\n"
        + "\n"
        + "B2,NQZ30,LONG,CLOSE,2030-04-05T14:10:00Z,21010.00,1,0,\n"
    )
    path = tmp_path / "bom_blank.csv"
    path.write_bytes(b"\xef\xbb\xbf" + text.encode("utf-8"))
    doc = parse_ledger(path)
    assert doc["rows_total"] == 2
    fills = doc["trades"][0]["fills"]
    assert [fill["source_row"] for fill in fills] == [3, 5]


def test_trade_mode_equal_entry_and_exit_time_is_allowed(tmp_path):
    path = _write(
        tmp_path,
        "same_second.csv",
        _csv(
            TRADE_HEADER,
            [
                _trade_row(
                    trade_id="SAME",
                    et="2030-04-04T14:00:00Z",
                    xt="2030-04-04T14:00:00Z",
                    ep="21000.00",
                    xp="21010.00",
                )
            ],
        ),
    )
    trade = parse_ledger(path)["trades"][0]
    assert trade["entry_time"] == "2030-04-04T14:00:00Z"
    assert trade["exit_time"] == "2030-04-04T14:00:00Z"
    assert _close(trade["pnl_usd"], 200.0)
    assert _close(trade["r_multiple"], 1.0)
    assert [fill["action"] for fill in trade["fills"]] == ["OPEN", "CLOSE"]


def test_open_positions_schema_and_sorting(tmp_path):
    path = _write(
        tmp_path,
        "open_sorted.csv",
        _csv(
            FILL_HEADER,
            [
                "P1,NQZ30,LONG,OPEN,2030-07-01T14:00:00Z,21000.00,1,0,20990.00",
                "P2,ESZ30,LONG,OPEN,2030-07-01T14:00:00Z,5000.00,1,0,4990.00",
                "P3,MNQZ30,SHORT,OPEN,2030-07-01T13:00:00Z,22000.00,1,0,22010.00",
            ],
        ),
    )
    doc = parse_ledger(path)
    assert doc["trades"] == []
    positions = doc["open_positions"]
    assert [position["symbol"] for position in positions] == [
        "MNQZ30",
        "ESZ30",
        "NQZ30",
    ]
    for position in positions:
        assert list(position.keys()) == [
            "symbol",
            "root",
            "side",
            "entry_time",
            "entry_price",
            "quantity",
            "stop_price",
            "fees",
            "realized_pnl_usd",
            "fills",
            "flags",
        ]
        assert position["quantity"] == 1
        assert len(position["fills"]) == 1
        assert position["fills"][0]["action"] == "OPEN"
        assert position["flags"] == []


# ---------------------------------------------------------------------------
# 错误码
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "filename,content,expected_code",
    [
        ("empty.csv", "", "empty_file"),
        ("header_only.csv", TRADE_HEADER + "\n", "empty_file"),
        ("bad_number.csv", _csv(TRADE_HEADER, [_trade_row(ep="abc")]), "bad_number"),
        ("price_zero.csv", _csv(TRADE_HEADER, [_trade_row(ep="0")]), "bad_number"),
        ("fee_negative.csv", _csv(TRADE_HEADER, [_trade_row(fee="-1")]), "bad_number"),
        (
            "bad_timestamp.csv",
            _csv(TRADE_HEADER, [_trade_row(et="2030-13-40T99:00:00Z")]),
            "bad_timestamp",
        ),
        (
            "exit_before_entry.csv",
            _csv(
                TRADE_HEADER,
                [_trade_row(et="2030-04-01T15:00:00Z", xt="2030-04-01T14:30:00Z")],
            ),
            "bad_timestamp",
        ),
        (
            "bad_time_format.csv",
            _csv(TRADE_HEADER, [_trade_row(et="2030/04/01 14:00:00")]),
            "bad_timestamp",
        ),
        ("bad_side.csv", _csv(TRADE_HEADER, [_trade_row(side="sideways")]), "bad_side"),
        (
            "bad_action.csv",
            _csv(
                FILL_HEADER,
                ["H1,NQZ30,LONG,HOLD,2030-04-01T14:00:00Z,21000.00,1,0,20990.00"],
            ),
            "bad_action",
        ),
        ("qty_zero.csv", _csv(TRADE_HEADER, [_trade_row(q="0")]), "bad_quantity"),
        ("qty_fraction.csv", _csv(TRADE_HEADER, [_trade_row(q="1.5")]), "bad_quantity"),
        ("qty_negative.csv", _csv(TRADE_HEADER, [_trade_row(q="-1")]), "bad_quantity"),
        (
            "bad_symbol.csv",
            _csv(TRADE_HEADER, [_trade_row(symbol="EURUSD")]),
            "unsupported_symbol",
        ),
        ("missing_ep.csv", _csv(TRADE_HEADER, [_trade_row(ep="")]), "missing_value"),
        ("missing_side.csv", _csv(TRADE_HEADER, [_trade_row(side="")]), "missing_value"),
        (
            "duplicate_column.csv",
            "trade_id,symbol,Symbol,side,entry_time,entry_price,exit_time,exit_price,quantity,stop_price\n",
            "duplicate_column",
        ),
        (
            "mode_undetermined.csv",
            _csv(
                "trade_id,symbol,side,entry_time,entry_price,quantity",
                ["T,NQZ30,LONG,2030-04-01T14:00:00Z,21000,1"],
            ),
            "missing_required_column",
        ),
        (
            "missing_required.csv",
            _csv(
                "trade_id,symbol,side,entry_time,entry_price,exit_time,quantity,stop_price",
                ["T,NQZ30,LONG,2030-04-01T14:00:00Z,21000,2030-04-01T14:30:00Z,1,20990"],
            ),
            "missing_required_column",
        ),
        (
            "duplicate_conflict.csv",
            _csv(
                FILL_HEADER,
                [
                    "C1,NQZ30,LONG,OPEN,2030-03-06T14:00:00Z,21000.00,1,0,20990.00",
                    "C1,NQZ30,LONG,OPEN,2030-03-06T14:00:00Z,21001.00,1,0,20990.00",
                ],
            ),
            "duplicate_conflict",
        ),
        (
            "unmatched_exit.csv",
            _csv(
                FILL_HEADER,
                ["U1,NQZ30,LONG,CLOSE,2030-04-01T14:00:00Z,21000.00,1,0,"],
            ),
            "unmatched_exit",
        ),
        (
            "over_close.csv",
            _csv(
                FILL_HEADER,
                [
                    "O1,NQZ30,LONG,OPEN,2030-04-01T14:00:00Z,21000.00,1,0,20990.00",
                    "O2,NQZ30,LONG,CLOSE,2030-04-01T14:30:00Z,21020.00,2,0,",
                ],
            ),
            "over_close",
        ),
    ],
)
def test_error_codes_from_frozen_table(tmp_path, filename, content, expected_code):
    path = _write(tmp_path, filename, content)
    error = _error(path)
    assert isinstance(error, ValueError)
    assert error.code == expected_code
    assert expected_code in str(error)
    assert error.detail
    assert error.row is not None or expected_code in {"empty_file", "unsupported_format"}


def test_missing_column_fixture_raises_missing_required_column():
    error = _error(BAD_MISSING_FIXTURE)
    assert error.code == "missing_required_column"
    assert "exit_price" in error.detail
    assert error.field == "exit_price"


def test_bad_encoding_raises(tmp_path):
    path = tmp_path / "bad_bytes.csv"
    path.write_bytes(b"\xff\xfe\x00\x81bad-bytes")
    error = _error(path)
    assert error.code == "bad_encoding"


def test_unsupported_format_and_file_not_found(tmp_path):
    text_file = _write(tmp_path, "notes.txt", "not a ledger\n")
    assert _error(text_file).code == "unsupported_format"
    assert _error(SEED_LEDGER, fmt="tsv").code == "unsupported_format"
    assert _error(SEED_LEDGER, fmt="CSV").code == "unsupported_format"
    assert _error(tmp_path / "missing.csv").code == "file_not_found"
    assert _error(tmp_path / "missing.xlsx").code == "file_not_found"
    assert _error(tmp_path / "missing.txt").code == "unsupported_format"


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _cli_env() -> dict[str, str]:
    return {**os.environ, "PYTHONPATH": str(SRC_DIR.resolve())}


def test_cli_success_stdout_and_out_json(tmp_path):
    out_path = tmp_path / "ledger.json"
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "premise_distill.ledger",
            "--ledger",
            str(SEED_LEDGER),
            "--out",
            str(out_path),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=_cli_env(),
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == (
        "trades=6 open_positions=0 rows_total=6 rows_kept=6 duplicates_removed=0"
    )
    assert out_path.is_file()
    text = out_path.read_text(encoding="utf-8")
    assert text == json.dumps(parse_ledger(SEED_LEDGER), ensure_ascii=False, indent=2) + "\n"
    assert json.loads(text) == parse_ledger(SEED_LEDGER)


def test_cli_is_deterministic_across_runs(tmp_path):
    out_a = tmp_path / "a.json"
    out_b = tmp_path / "b.json"
    for out in (out_a, out_b):
        proc = subprocess.run(
            [
                sys.executable,
                "-m",
                "premise_distill.ledger",
                "--ledger",
                str(FILL_FIXTURE),
                "--out",
                str(out),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=_cli_env(),
            check=False,
        )
        assert proc.returncode == 0, proc.stderr
        assert "trades=5" in proc.stdout
    assert out_a.read_bytes() == out_b.read_bytes()


def test_cli_error_exit_code_and_message(tmp_path):
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "premise_distill.ledger",
            "--ledger",
            str(BAD_MISSING_FIXTURE),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=_cli_env(),
        check=False,
    )
    assert proc.returncode == 2
    assert "ERROR:" in proc.stderr
    assert "missing_required_column" in proc.stderr
    assert proc.stdout == ""

    missing = subprocess.run(
        [
            sys.executable,
            "-m",
            "premise_distill.ledger",
            "--ledger",
            str(tmp_path / "missing.csv"),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=_cli_env(),
        check=False,
    )
    assert missing.returncode == 2
    assert "ERROR: file_not_found:" in missing.stderr

    bad_format = subprocess.run(
        [
            sys.executable,
            "-m",
            "premise_distill.ledger",
            "--ledger",
            str(SEED_LEDGER),
            "--format",
            "tsv",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=_cli_env(),
        check=False,
    )
    assert bad_format.returncode == 2
    assert "ERROR: unsupported_format:" in bad_format.stderr


def test_cli_help_lists_required_options():
    proc = subprocess.run(
        [sys.executable, "-m", "premise_distill.ledger", "--help"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=_cli_env(),
        check=False,
    )
    assert proc.returncode == 0
    combined = proc.stdout + proc.stderr
    assert "--ledger" in combined
    assert "--out" in combined
    assert "--format" in combined


def test_cli_format_override_and_xlsx_fixture(tmp_path):
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "premise_distill.ledger",
            "--ledger",
            str(FILL_XLSX_FIXTURE),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=_cli_env(),
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == (
        "trades=5 open_positions=0 rows_total=14 rows_kept=13 duplicates_removed=1"
    )
