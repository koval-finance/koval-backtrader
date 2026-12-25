# SPDX-License-Identifier: GPL-3.0-or-later
"""A resting stop must not fill on a candle that never reached it."""

from decimal import Decimal

import numpy as np
import pytest
from koval.engine.backtest_engine import EngineRunSpec, load_backtest_engine
from koval.engine.execution_proxy import ExecutionLatency, ExecutionProxyConfig
from koval.engine.run_boundaries import RuntimeBoundaries

from tests.test_position_exit import QUIET, run_exit_probe
from tests.test_realistic_evidence import STEP

HOUR = 3_600_000
START = 1_699_999_200_000
# fmt: off
CLOSES = [
    100, 99, 98, 97, 98, 99, 100, 101, 102, 103, 102, 101, 100, 99, 98, 97, 96, 97, 99, 101,
    103, 105, 106, 107, 106, 104, 102, 100, 98, 97, 96, 95, 96, 98, 100, 102, 104, 107, 109, 110,
    109, 107, 105, 103, 101, 99,
]
# fmt: on


def block(node_id, kind, **params):
    return {"id": node_id, "type": kind, "params": params}


def edge(source, source_port, target, target_port):
    return {"from": source, "from_port": source_port, "to": target, "to_port": target_port}


GRAPH = {
    "blocks": [
        block("close", "source.value", component="close"),
        block("ema", "source.value", component="ema", period=5),
        block("cross", "fact.cross", direction="up"),
        block("and", "interp.confluence_and"),
        block("gate", "interp.direction_gate", allow_long=True, allow_short=False),
        block(
            "order",
            "exec.order_constructor",
            sl_pct=2.0,
            risk_reward=6.6,
            risk_pct=1.0,
            trail_pct=2.0,
        ),
    ],
    "connections": [
        edge("close", "value", "cross", "left"),
        edge("ema", "value", "cross", "right"),
        edge("cross", "event", "and", "events"),
        edge("and", "agreement", "gate", "agreement"),
        edge("gate", "intent", "order", "intent"),
    ],
}


def candles():
    rows = []
    for i, close in enumerate(CLOSES):
        opened = CLOSES[i - 1] if i else close
        high, low = max(opened, close) + 0.5, min(opened, close) - 0.5
        rows.append([START + i * HOUR, opened, high, low, close, 1000 + (i % 7) * 100])
    return np.array(rows, dtype=float)


# Koval paper gives these fills on the same graph and candles.
EXPECTED = [
    (34, "entry", 98.0196, 16.0),
    (35, "entry", 100.02, 10.0),
    (36, "entry", 102.0204, 11.0),
    (37, "entry", 104.0208, 5.5826),
    (41, "stop_loss", 107.7784, 16.0),
    (42, "stop_loss", 106.9786, 10.0),
    (43, "stop_loss", 104.979, 11.0),
    (44, "stop_loss", 102.9794, 5.5826),
]


def test_a_trailing_stop_waits_for_its_price_while_the_entry_is_still_filling():
    rows = candles()
    boundaries = RuntimeBoundaries(
        version="koval_runtime_boundaries_v1",
        warmup_start_ms=START,
        evaluation_start_ms=START + 20 * HOUR,
        evaluation_end_ms=START + len(rows) * HOUR,
        decision_clock="bar_close",
        initial_balance=10_000,
        daily_baseline_equity=10_000,
        peak_equity=10_000,
        end_of_data_policy="mark_at_last_close",
    )
    result = load_backtest_engine().run(
        EngineRunSpec(
            graph=GRAPH,
            feeds={"1h": rows},
            runtime_contract=boundaries.as_dict(),
            initial_capital=10_000,
            execution_config={
                "exchange": "binance",
                "exchange_type": "spot",
                "market": {
                    "exchange": "binance",
                    "market": "spot",
                    "canonical_symbol": "BTCUSDT",
                    "contract_type": "spot",
                },
                "execution_model": {
                    "version": "ohlcv_realistic_v2",
                    "commission_bps": 10.0,
                    "spread_bps": 2.0,
                    "slippage_bps": 1.0,
                    "leverage": 1.0,
                },
                "execution_proxy": {
                    "maximum_volume_participation": "0.01",
                    "entry_remainder_policy": "carry",
                    "latency": {},
                },
            },
        )
    )
    fills = [
        (
            (fill["timestamp_ms"] - START) // HOUR,
            fill["koval_role"],
            round(fill["fill_price"], 4),
            round(fill["size"], 4),
        )
        for fill in result.metrics["execution_audit"]["fills"]
    ]
    # The stop is 101.92 during candle 37, whose low is 103.5.
    assert fills == EXPECTED


def partial_fills(monkeypatch, rows, *, activation_ms=0, **options):
    result, _, _, _ = run_exit_probe(
        monkeypatch,
        rows,
        size=2,
        signal_bars=(),
        evidence={
            "execution_proxy": ExecutionProxyConfig(
                Decimal(".1"), "carry", ExecutionLatency(protection_activation_ms=activation_ms)
            )
        },
        **options,
    )
    return [
        (fill["bar_index"], fill["koval_role"], fill["reference_price"], round(fill["size"], 9))
        for fill in result.metrics["execution_audit"]["fills"]
    ]


def test_a_part_below_the_target_does_not_take_profit_on_the_average_price(monkeypatch):
    # The target moves to 96 after the first part. The last part fills at 90 and
    # leaves volume for an exit; the average is 97.5.
    fills = partial_fills(
        monkeypatch,
        [
            QUIET,
            (100, 101, 99, 100, 15),
            (90, 94, 89, 90, 100),
            (90, 97, 89, 96, 100),
        ],
        target_updates={2: 96},
    )
    assert fills == [
        (2, "entry", 100, 1.5),
        (3, "entry", 90, 0.5),
        (4, "take_profit", 96, 2),
    ]


@pytest.mark.parametrize(
    "opened,quantity,role", [(75, 1, "stop_loss"), (125, 0.444444444, "take_profit")]
)
def test_a_later_part_beyond_the_bracket_is_closed_at_once(monkeypatch, opened, quantity, role):
    # Protection is not active yet, so only the check of the entry part can
    # contain the gap. The average stays inside the bracket of 80 to 120.
    fills = partial_fills(
        monkeypatch,
        [
            QUIET,
            (100, 101, 99, 100, 10),
            (opened, opened + 1, opened - 1, opened, 100),
            QUIET,
        ],
        activation_ms=3 * STEP,
    )
    assert fills == [
        (2, "entry", 100, 1),
        (3, "entry", opened, quantity),
        (3, role, opened, 1 + quantity),
    ]
