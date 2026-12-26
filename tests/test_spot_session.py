# SPDX-License-Identifier: GPL-3.0-or-later
"""Journal path of the historical Spot session: same bytes, independent records, bounded cost."""

from copy import deepcopy
from decimal import Decimal
from time import process_time

import pytest
from koval.engine.backtest_engine import load_backtest_engine
from koval.engine.spot_multi_order import SpotPaperSessionV1, spot_content_hash

from tests.test_spot_multi_order import case_named, historical_session, rebind, spec_for

STATE_V1 = "koval_spot_session_state_v1"
STATE_V2 = "koval_spot_session_state_v2"


def sawtooth(count, *, low="83", high="119", start="115.4"):
    """Closes move by 1.7 inside the band, so a 20-slot Grid trades in almost every candle."""
    price, step, wick = Decimal(start), Decimal("1.7"), Decimal("0.3")
    steps = []
    for index in range(count):
        if not Decimal(low) <= price + step <= Decimal(high):
            step = -step
        close = price + step
        high_low = max(price, close) + wick, min(price, close) - wick
        candle = [index * 60000, *map(str, (price, *high_low, close)), "1000"]
        steps.append({"kind": "candle", "candle": candle, "mark": str(close)})
        price = close
    return steps


def long_case(kind, observations, *, volume="1000", costs=None, terminal="stop_and_hold", **params):
    case = case_named(f"{kind}_control")
    case["graph"]["blocks"][-1]["params"].update(params)
    case["instrument"].update(price_tick="0.01", quantity_step="0.0001")
    case["instrument"].update(market_quantity_step="0.0001", minimum_quantity="0.0001")
    case["policy"].update(maker_fee_bps="10", taker_fee_bps="10", buy_quote_fee_cap_bps="10")
    case["policy"].update(costs or {})
    case["binding"].update(initial_quote_cash=params["budget_quote"], end_of_data_policy=terminal)
    case["observations"] = observations
    for step in observations:
        step["candle"][5] = volume
    return rebind(case)


def grid_case(count, **overrides):
    recipe = {
        "budget_quote": "20000",
        "fee_reserve_quote": "10",
        "lower_price": "80",
        "upper_price": "120",
        "intervals": 20,
        "quantity_per_slot": "1",
        "stop_price": "50",
    }
    return long_case("grid", sawtooth(count), **{**recipe, **overrides})


def costly_grid():
    """Partial fills by volume and an end-of-data liquidation that the volume cuts short."""
    costs = {"spread_bps": "4", "slippage_bps": "3"}
    return grid_case(120, intervals=8, volume="0.8", costs=costs, terminal="stop_and_flatten")


def costly_dca():
    """Eleven baskets with additions, partial targets and market closes of the remainder."""
    return long_case(
        "dca",
        sawtooth(120, low="95", high="107", start="100"),
        volume="0.6",
        costs={"spread_bps": "4", "slippage_bps": "3"},
        budget_quote="1000",
        fee_reserve_quote="5",
        base_quote="100",
        addition_quote="100",
        max_additions=2,
        deviation_pct="3",
        take_profit_pct="2",
        stop_loss_pct="30",
    )


# Results of adapter 0.12.6, before the journal path was changed. Engines 0.12.7 and 0.12.8
# export the first state format, 0.12.13 the second. A difference here is a change of results.
FROZEN = {
    (STATE_V1, costly_grid): {
        "records": 2164,
        "last_record": "b3c4493d2e00661594374e4e7a400a2e9186531089046ffec35a5bdc349f5d9a",
        "report": "bc8c238cc9a1f9da00fb75d78c07479213d90a8e1a1c57d517850443ba5bc666",
        "equity_curve": "ed2b72930e2eb206d6637d47f2b9866bcf50ea0f3470f01c5f52c27f50a7d632",
        "events": "4cdbf2f342bcd59ca28dfb72a27abcf51fce4932ae0f7e5bdcdc9e30f187c14b",
        "result": "086ef712be31e47d340824d059341a6a563a34660d4b43558afb884b3a1548ff",
    },
    (STATE_V1, costly_dca): {
        "records": 2390,
        "last_record": "08f364eafefe97331a446faf5b8b5244fdd12370a78d6606f4ca30c1e10ffab2",
        "report": "4fa8abb140e693756a2c9bad1ec4c40c355ec734059689239e24f0db95ca508d",
        "equity_curve": "4ad4db6fce364ab400f88c6a26161bc9450295a8aee630d1ceb819fbdb5c1d36",
        "events": "0b3cd8e2dae06be2ab5f9e06c3dfaf5572650bcefead427c75821325d0ae71df",
        "result": "a9927852b36aba0551a3c4dea4286da6a32dd77f692f30e79e7a9afa4282a47e",
    },
    (STATE_V2, costly_grid): {
        "records": 2164,
        "last_record": "dede8e970c7c5e19ea39eb0eb92f730e005f8b8969612d56b8a8c7aec19fdfc8",
        "report": "82543d9c2a15fab1047ef0d75e1cc3d748f0a8fb46fcb95d1f890f75571fea14",
        "equity_curve": "ed2b72930e2eb206d6637d47f2b9866bcf50ea0f3470f01c5f52c27f50a7d632",
        "events": "d88d078044d6ea8c5e8207fe152a0dfbf4d080f32589b8cc7082221667d6e06b",
        "result": "fbda844ffce4dbac25682738fee47aac5b63cde061347628f8d727ef082912b6",
    },
    (STATE_V2, costly_dca): {
        "records": 2390,
        "last_record": "fa7a08e23ef4bc52b2859d33c89da43f01bacf78cbdca75f1d107f5a30f4f54e",
        "report": "81aff0d2483cd4919ef55a80eb687b32f881c2e08a82e1fb4248bf2a828d2990",
        "equity_curve": "4ad4db6fce364ab400f88c6a26161bc9450295a8aee630d1ceb819fbdb5c1d36",
        "events": "cf130e96c8e9c014df0b6f0816195656a33a295a5f7a89104b0c9a5f0fed0cb0",
        "result": "8d6c0bd3cc8d159752ba436ef3f532f6b19c12233ccdff50502e08199e17b6fb",
    },
}


def run(case, on_event=None):
    return load_backtest_engine().run(spec_for(case, finish=True), on_event)


def without_software(metrics):
    """The software identity holds digests of the source files, which every release changes."""
    metrics = deepcopy(metrics)
    del metrics["execution_model"]["software"]
    del metrics["execution_audit"]["checkpoint"]["software"]
    return metrics


def assert_complete_chain(records):
    assert [r["sequence"] for r in records] == list(range(1, len(records) + 1))
    assert [r["previous_sha256"] for r in records[1:]] == [r["sha256"] for r in records[:-1]]


@pytest.mark.parametrize("make", [costly_grid, costly_dca])
def test_results_events_and_journal_equal_the_frozen_bytes(make):
    events = []
    result = run(make(), lambda event: events.append(spot_content_hash({"event": event})))
    audit = result.metrics["execution_audit"]
    actual = {
        "records": len(audit["records"]),
        "last_record": audit["records"][-1]["sha256"],
        "report": spot_content_hash(result.metrics["spot_execution_v1"]),
        "equity_curve": spot_content_hash(result.equity_curve),
        "events": spot_content_hash(events),
        "result": spot_content_hash(without_software(result.metrics)),
    }
    assert actual == FROZEN[audit["checkpoint"]["engine_state"]["version"], make]


def test_callback_that_empties_its_payload_changes_nothing():
    def destroy(event):
        record = event["payload"]
        record["state"]["state"].clear()
        record["state"].clear()
        record.clear()
        event.clear()

    case = grid_case(30, intervals=8)
    expected, actual = run(case), run(case, destroy)
    assert actual == expected
    assert_complete_chain(actual.metrics["execution_audit"]["records"])


def test_session_chain_survives_a_sink_that_empties_its_record():
    case = grid_case(12, intervals=8)
    expected, actual = historical_session(case), historical_session(case, dict.clear)
    for step in case["observations"]:
        expected.on_candle(step["candle"])
        actual.on_candle(step["candle"])
    assert actual.export_state() == expected.export_state()


def test_kept_records_stay_independent_of_the_rest_of_the_run():
    records, received = [], []

    def keep(event):
        records.append(event["payload"])
        received.append(deepcopy(event["payload"]))

    result = run(grid_case(30, intervals=8), keep)
    assert records == received
    for record in records:
        unsigned = {key: value for key, value in record.items() if key != "sha256"}
        assert spot_content_hash(unsigned) == record["sha256"]
    assert_complete_chain(records)
    headers = [{k: v for k, v in record.items() if k != "state"} for record in records]
    assert result.metrics["execution_audit"]["records"] == headers


def test_backtest_costs_a_bounded_multiple_of_the_paper_session():
    case = grid_case(500)
    paper = SpotPaperSessionV1(
        case["binding"], case["graph"], case["instrument"], case["policy"], on_record=lambda _: None
    )
    if paper.export_state()["version"] == STATE_V1:
        pytest.skip("the state of this engine grows with the run")

    started = process_time()
    for step in case["observations"]:
        paper.on_candle(step["candle"])
    paper.finish()
    expected = process_time() - started

    started = process_time()
    run(case, lambda event: None)
    actual = process_time() - started
    assert actual <= 3.5 * expected, f"adapter {actual:.1f} s, paper {expected:.1f} s"
