# koval-backtrader

[![CI](https://github.com/koval-finance/koval-backtrader/actions/workflows/ci.yml/badge.svg)](https://github.com/koval-finance/koval-backtrader/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/koval-backtrader.svg)](https://pypi.org/project/koval-backtrader/)
[![Python](https://img.shields.io/pypi/pyversions/koval-backtrader.svg)](https://pypi.org/project/koval-backtrader/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg)](https://github.com/koval-finance/koval-backtrader/blob/main/LICENSE)
[![OpenSSF Scorecard](https://api.securityscorecards.dev/projects/github.com/koval-finance/koval-backtrader/badge)](https://scorecard.dev/viewer/?uri=github.com/koval-finance/koval-backtrader)

The [Backtrader](https://github.com/mementum/backtrader) backtest engine for
[koval-engine](https://github.com/koval-finance/koval-engine).

Give it a strategy graph and a series of candles. It replays them bar by bar
through Backtrader's `Cerebro` and returns metrics, closed trades, an equity
curve and, if you ask for it, the full stream of decisions that produced them.
No Backtrader object crosses back into your code.

## Status

**Status:** 0.12.x. Beta: the public API may change before 1.0.

| | |
|---|---|
| Latest release | [0.12.7](https://github.com/koval-finance/koval-backtrader/releases/tag/v0.12.7), 2026-12-26 |
| Engine | `koval-engine>=0.12.7,<0.13.0` |
| Python | 3.11, 3.12, 3.13 |
| Scope | Offline historical simulation. No credentials, no venue connection, no live orders |

Recent releases, in one line each. The
[changelog](https://github.com/koval-finance/koval-backtrader/blob/main/CHANGELOG.md)
has the full notes.

| Version | What changed |
|---|---|
| [0.12.7](https://github.com/koval-finance/koval-backtrader/blob/main/docs/release-0.12.7.md) | Long Spot Grid and DCA backtests take about half the time on engine 0.12.13; results are unchanged |
| [0.12.6](https://github.com/koval-finance/koval-backtrader/blob/main/docs/release-0.12.6.md) | Each part of a split entry is checked against the bracket at its own fill price, so a trailing stop no longer sells before its price is reached |
| [0.12.5](https://github.com/koval-finance/koval-backtrader/blob/main/docs/release-0.12.5.md) | Working protection survives a replacement that instrument filters refuse |
| [0.12.4](https://github.com/koval-finance/koval-backtrader/releases/tag/v0.12.4) | Native historical Spot Grid/DCA and numeric graph values |
| [0.12.3](https://github.com/koval-finance/koval-backtrader/releases/tag/v0.12.3) | Corrected opening-price protection priority and intrabar entry targets |

Fixes to the simulation can change earlier results. To reproduce an old run,
keep the exact engine and adapter versions it was made with.

## Install

```bash
pip install koval-engine koval-backtrader
```

That is the entire setup. The engine discovers this package through its entry
point: there is no environment variable to export, no module to import and no
configuration file.

## Quickstart

Both commands run offline, against the example graph and synthetic candles
that ship inside koval-engine:

```bash
koval examples --copy .
koval backtest koval-examples/graphs/ema_cross_trend.json --data koval-examples/data/sample-1h.csv --timeframe 1h
```

```
avg_loss                 -111.30727867988314
avg_win                  204.6464062326714
final_capital            10969.32757778207
initial_capital          10000.0
loss_count               6
max_drawdown             2.8042923980132675
profit_factor            2.451428857241573
total_pnl                969.3275777820709
total_trades             14
win_count                8
win_rate                 57.14285714285714
```

This excerpt shows the numeric metrics. The full output also names the
execution model and the fees it assumed.

The default `legacy_v1` profile currently depends on the computer's time zone.
The numbers above are for UTC, and another zone can give different trades. See
[troubleshooting](https://github.com/koval-finance/koval-backtrader/blob/main/docs/troubleshooting.md#the-same-backtest-gives-different-trades-on-another-computer).

[`tests/test_examples.py`](https://github.com/koval-finance/koval-backtrader/blob/main/tests/test_examples.py)
executes those two commands verbatim on every CI run, so a quickstart that has
rotted fails the build.

## From Python

```python
import json

from koval.cli.data import load_csv_candles
from koval.engine.backtest_engine import EngineRunSpec, load_backtest_engine
from koval.examples import example_path

graph = json.loads(example_path("graphs", "ema_cross_trend.json").read_text())["graph"]
candles = load_csv_candles(example_path("data", "sample-1h.csv"))

spec = EngineRunSpec(graph=graph, feeds={"1h": candles}, initial_capital=10_000.0)
result = load_backtest_engine().run(spec)

print(result.metrics["total_trades"], result.metrics["final_capital"])
```

Note what this does not contain: any mention of `koval_backtrader`. Your code
depends on the MIT engine API alone, and `load_backtest_engine()` returns this
adapter because it is installed. Install a different plugin and the same code
runs on that instead.

A bare spec like this one charges no fees, so its result differs from the
command line above. Pass `on_event=` to `run()` to receive every decision
as it happens: signals, filters, orders, fills and trades.

## What you get back

`BacktestResult` is three pieces of plain data:

| | |
|---|---|
| `metrics` | Performance metrics, `execution_model` metadata, `run_identity` (input fingerprints and a reproducibility grade), `research` (expectancy, exposure, MAE/MFE, cost share), and `execution_costs` for both costed profiles |
| `trades` | One dict per closed trade: prices, times, size, PnL, commission, exit reason, and whatever the strategy recorded about why it entered |
| `equity_curve` | Account value at every bar |

Field definitions are in the
[results reference](https://github.com/koval-finance/koval-backtrader/blob/main/docs/results.md).

## Execution costs

Costs are an explicit, versioned model rather than a hidden default. Three
profiles are available:

| Profile | What it adds |
|---|---|
| `legacy_v1` | Commission only, and only when an execution config is passed. The default |
| `ohlcv_fixed_v1` | Fixed commission, spread and slippage |
| `ohlcv_realistic_v2` | The same costs, protection from the entry bar, partial fills, and optional evidence for funding, fees, instrument rules and mark prices |

```python
execution_config = {
    "exchange": "binance",
    "exchange_type": "future",
    "execution_model": {
        "version": "ohlcv_fixed_v1",
        "commission_bps": 4.0,
        "spread_bps": 20.0,
        "slippage_bps": 10.0,
        "leverage": 1.0,
    },
}
spec = EngineRunSpec(
    graph=graph,
    feeds={"1h": candles},
    initial_capital=10_000.0,
    execution_config=execution_config,
)
result = load_backtest_engine().run(spec)
```

These rates are example assumptions, not a fee quote. Store
`result.metrics["execution_model"]` with the graph and candles to keep the
resolved assumptions and software identity.

Some features need a narrower setup and are refused before the run starts when
the configuration cannot support them:

- [Position exits and optional take-profit](https://github.com/koval-finance/koval-backtrader/blob/main/docs/execution-model.md#historical-signal-exits-and-optional-targets):
  Binance Spot, `ohlcv_realistic_v2`, leverage 1.
- [Numeric graph values](https://github.com/koval-finance/koval-backtrader/blob/main/docs/execution-model.md#numeric-values):
  the same market and profile, long only, with one timeframe.
- [Spot Grid and price-drop DCA](https://github.com/koval-finance/koval-backtrader/blob/main/docs/spot-multi-order.md):
  a separate historical lane with its own costs, reservations and recovery.

## What it does not model

Read the
[execution model](https://github.com/koval-finance/koval-backtrader/blob/main/docs/execution-model.md)
before treating a number here as a forecast. No backtest is certified to
reproduce real venue outcomes.

- Order book depth, queue priority, actual bid/ask, venue downtime, cross-asset
  fee conversion, portfolio margin, and inverse or delivery contracts.
- Hedging or portfolios: one instrument, one position and at most two
  timeframes. Spot Grid/DCA manages several lots of one instrument.
- Missing evidence. Without funding, fee, instrument or liquidity inputs, the
  result reports them as unavailable or assumed.
- Paper and sandbox execution, which belong to koval-engine. Metric definitions
  are shared with it, but paper and backtest fills can still differ.

## Why this is a separate package

koval-engine is MIT-licensed and defines backtesting as a plugin contract,
`BacktestEngineProtocol`, without shipping an implementation. Backtrader is
GPL-3.0, and linking it would make the combined work GPL. Keeping the
Backtrader-specific code in its own distribution lets the engine stay MIT while
still giving you a working backtester.

The consequence is worth stating plainly: **koval-engine on its own cannot
run a backtest.** It needs an engine plugin, and this is one.

```
koval-engine (MIT)  ──entry-point group "koval.backtest_engines"──▶  koval-backtrader (GPL-3.0)
```

## How it fits together

```
EngineRunSpec ─▶ assemble_from_graph()   koval-engine, MIT
              ─▶ BTStrategyAdapter       this package: state in, orders out
              ─▶ Cerebro                 backtrader, GPL-3.0
              ─▶ analyzers               trades + equity curve
              ─▶ BacktestResult          plain dicts, no backtrader objects
```

The [architecture guide](https://github.com/koval-finance/koval-backtrader/blob/main/docs/architecture.md)
walks through every module. One is worth a sentence here: stock Backtrader
evaluates OCO cancellation after execution, so on a bar where both a stop-loss
and a take-profit are reachable, both can fill, closing a position twice and
inventing a trade that never happened. `oco_patch.py` cancels the sibling
before it can execute.

## Documentation

**Use it**

| | |
|---|---|
| [Getting started](https://github.com/koval-finance/koval-backtrader/blob/main/docs/getting-started.md) | Install, first backtest, using your own candles |
| [Execution model](https://github.com/koval-finance/koval-backtrader/blob/main/docs/execution-model.md) | Fill rules, fees, sizing, and everything not modelled |
| [Results reference](https://github.com/koval-finance/koval-backtrader/blob/main/docs/results.md) | Every metric, trade field, and event |
| [Writing strategies](https://github.com/koval-finance/koval-backtrader/blob/main/docs/strategies.md) | Hooks, injected state, a complete working example |
| [Spot Grid and DCA](https://github.com/koval-finance/koval-backtrader/blob/main/docs/spot-multi-order.md) | The native multi-order lane, its reports and recovery |
| [Runtime assurance](https://github.com/koval-finance/koval-backtrader/blob/main/docs/runtime-assurance.md) | Warmup and evaluation windows, terminal policies, audit links |
| [Troubleshooting](https://github.com/koval-finance/koval-backtrader/blob/main/docs/troubleshooting.md) | Symptoms, causes, fixes |

**Change or replace it**

| | |
|---|---|
| [Architecture](https://github.com/koval-finance/koval-backtrader/blob/main/docs/architecture.md) | Code walkthrough, and where to change what |
| [Writing your own engine](https://github.com/koval-finance/koval-backtrader/blob/main/docs/custom-engines.md) | Replacing Backtrader behind the same contract |

**Check the evidence**

| | |
|---|---|
| [Execution validation](https://github.com/koval-finance/koval-backtrader/blob/main/docs/execution-validation.md) | Test evidence, reconciliation example and review findings |
| [Execution research](https://github.com/koval-finance/koval-backtrader/blob/main/docs/execution-research.md) | Primary sources, decision matrix and staged follow-ups |
| [Execution readiness](https://github.com/koval-finance/koval-backtrader/blob/main/docs/execution-plan.md) | Timing fixes, compatibility decisions and what stays deferred |
| [Technical review, 2026-10-30](https://github.com/koval-finance/koval-backtrader/blob/main/docs/technical-review-2026-10-30.md) | Architecture, contract findings, fixes and readiness limits |

## Compatibility

The upper bound on `koval-engine` tracks the engine's backtest protocol
version. When the engine raises it, this package needs a release rather than a
looser pin. CI installs the built package next to the exact engine 0.12.7,
0.12.8 and 0.12.13 wheels and runs the full suite against each pair.

From engine 0.12.13, a Spot Grid start that cannot be followed, for example for
lack of cash, is reported as a refusal in the result. Earlier engines raise an
error instead.

Backtrader is pinned loosely (`>=1.9.78`) but coupled tightly: `oco_patch.py`
reproduces broker internals, so treat any Backtrader upgrade as a behavioural
change and run the full suite.

## Contributing

See [CONTRIBUTING.md](https://github.com/koval-finance/koval-backtrader/blob/main/CONTRIBUTING.md).
Contributions require a DCO sign-off (`git commit -s`), and tests come first:
this package decides where simulated orders fill, and those numbers are what
people use to judge whether a strategy is worth money. `./scripts/verify.sh`
exiting 0 is the definition of done.

Strategy blocks and metric definitions belong to
[koval-engine](https://github.com/koval-finance/koval-engine/issues), so file
those there and every backtest engine benefits. Report vulnerabilities
privately, as described in
[SECURITY.md](https://github.com/koval-finance/koval-backtrader/blob/main/SECURITY.md).

## Licence

GPL-3.0-or-later. See [LICENSE](https://github.com/koval-finance/koval-backtrader/blob/main/LICENSE).

Note the asymmetry: this package is GPL because it links Backtrader, while
koval-engine remains MIT. Using koval-engine alone does not subject your code
to the GPL; distributing something that links this package does. If that is a
problem for you, the plugin seam is the way out: write an engine against the
same protocol on a permissively licensed simulator, and the engine will load
it instead.

This repository starts at v0.9.0 with a clean history; prior development
happened in a private monorepo. [koval.finance](https://koval.finance) is a
separate commercial hosted product built on these components.
