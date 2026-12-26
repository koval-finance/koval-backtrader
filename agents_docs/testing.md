# Testing

```bash
./scripts/verify.sh                       # the full gate
.venv/bin/python -m pytest -q             # tests only
.venv/bin/python -m pytest tests/test_bt_adapter.py -q
```

## Layout

`tests/` is flat and mirrors the module names: `test_bt_adapter.py`,
`test_bt_adapter_htf.py`, `test_bt_analyzers.py`, `test_oco_patch.py`,
`test_backtest_runner.py`, `test_state_injection_arrays.py`, and
`test_block_assembler_integration.py` for the end-to-end path.

`test_execution_realism.py` characterizes legacy fills and pins versioned
price costs, input rejection, metadata, replay and reconciliation through the
real runner. `test_execution_broker.py` covers market closes beyond the current
adapter's bracket-only exit path. These use deterministic candles and no cheat
modes. V1 rejects funding evidence; v2 models it in the broker. Nonzero
analyzer-only adjustments remain invalid for costed profiles.

The [readiness review](../docs/execution-validation.md#review-findings-corrected-in-this-repository)
found two defects that a green suite had not caught: HTF tests asserted that
arrays were present but never that a bar had closed, and timestamp tests never
compared event and ledger rounding at nonzero millisecond offsets. Both are
closed and now guarded, which is the standing lesson here — a passing suite
proves only what it asserts, so a new execution rule needs a test that fails
for the exact reason the rule exists.

Repository-level guards sit alongside them: entry point, licence headers,
package metadata, public surface, public language, agent docs, release
workflow, sdist contents, version.

## No markers

Native Spot acceptance is documented in [spot_multi_order.md](spot_multi_order.md).
`test_spot_multi_order.py` consumes every independent engine fixture and compares
every candle report with paper, through the normal plugin loader.
`test_spot_session.py` freezes long Grid/DCA runs byte for byte, proves that an
`on_event` callback cannot change the journal, and bounds the CPU cost.
CI tests the published engines 0.12.7 (the floor), 0.12.8 and 0.12.13 as exact
installed wheel pairs; the normal suite installs the newest engine in the range. `test_engine_compatibility.py` executes the public level
graph and its volume-veto variant with independent fill/fee/cash assertions.
The runtime-boundary test reads its named fixture: other JSON schemas in the
engine's runtime directory describe value/state contracts, not account scenarios.

The engine excludes `backtrader`-marked tests because it must not depend on
Backtrader. Here every test needs it, so there is no subset to exclude and no
partial run to defend. `pytest -q` is the whole suite.

## What "tested" means

- Tests are written first and observed failing. This package decides where
  simulated orders fill; fill logic, bracket movement, or state transitions
  without a test that was seen failing are not accepted.
- Cover boundaries, not happy paths: the bar where a stop and a target are
  both eligible, an entry that fills at a gap, a trailing stop that would move
  backwards, an empty feed.
- Assert on observable output — emitted events, closed trades, equity points —
  not on adapter internals. Internals are free to change; the contract is not.

## Writing a Backtrader test

The established shape is a small `bt.Strategy` or `DeclarativeStrategy` probe
that records what it saw, driven over a synthetic `pd.DataFrame` feed. Build
price series that make the case unambiguous rather than realistic: a clean
trend when testing entries, a single engineered gap when testing fills.

Call `apply_oco_guard()` at module import in any test that places bracket
orders — the patch is global and the runner applies it, so a test that skips
it is testing unpatched Backtrader.

## Guards have to be seen failing

Every guard in this repository was verified by breaking the thing it protects
and watching it go red. If you add one, do the same and say so in the report.
A guard that has only ever passed is decoration.

## 0.11 conformance and artifacts

Run against the published engine in the declared dependency range. Public
fixtures are version-dispatched with no skips. The shared engine comparator
checks baseline matching; advanced evidence tests also prove funding, partial
OCO, instrument rounding, actual liquidity accounting, latency and lagged impact.
Actual LiveEngine replay verifies spot continuation, target updates and stream
identity. No active waiver remains against engine 0.11.1.
`test_runtime_conformance.py` additionally compares graph account snapshots,
trade arithmetic and shared identities with an explicit common terminal policy.

The default suite checks any local `dist/` against package source bytes and
metadata. Rebuild stale artifacts; never relax the gate. Release CI runs the
same checker after building and before upload. See
[release_process.md](release_process.md) for isolated wheel verification.

`test_runtime_boundaries.py` compares real graph callbacks, all account fields,
actual preroll, both ending policies and partial/instrument combinations.
`test_evidence_transport.py` covers typed/JSON/pickle public specs and refusal
before session start. `test_execution_trace.py` pins saved financial links.
`test_execution_causality.py` mutates future candles/funding/marks and runs an
independent Decimal cash calculator and installed public runtime fixtures.
`test_installed_pair.py` rejects changed/missing/extra wheel bytes and imports
outside the isolated environment. Run `scripts/verify_pair.py` for actual paired
installation and the full gate; old engines must reject the optional contract.

## Update this file when

The suite gains a directory, a fixture convention changes, or a new class of
guard is added.

`test_position_exit.py` exercises next-open signal fills, gap priority, absence
of targets, partial inventory and shared budgets, entry-remainder cancellation,
stale identities, completion cooldown, ordinary-stop re-entry parity, latency,
terminal policies, capability refusal and actual graph execution.
`test_execution_causality.py` mutates future intrabar extrema; `test_bt_adapter.py`
counts actual graph steps and observes injected position identity;
`test_execution_trace.py` verifies JSON export/replay and residual cost/link
reconciliation. `test_research_metrics.py` excludes protective/mixed closures
from the fully signal-closed counter. Run the full gate with an isolated exact
engine wheel before calling a local pair verified. Feature support is distinct
from release, installed application adoption and public clean-install proof.

Mixed partial closes also cover a stop fill followed by signal completion at a
binary/Decimal liquidity boundary. The regression must finish the position,
cancel protection and reconcile fees without relaxing the MIT partial-close
guard. Nearby genuine residuals, tiny holdings, zero budget, costs and signal
latency protect the allocation tolerance from becoming a dust filter.

`test_protection_chronology.py` covers both profiles, long/short exact opening
touches and gaps, adverse costs, same-bar limit entry, partial/zero liquidity,
OCO resizing/cancellation, activation delays and signal-request invariance.
`test_protection_replacement.py` covers instrument-filter refusal after partial
inventory changes: the original working stop/OCO, account state, carried-entry
protection and successful entry intent survive, while the refusal is persisted
as a separate replacement rejection. Invalid strategy instructions still raise.
`test_partial_entry_trailing_stop.py` covers entries filled in parts: a trailing
stop above the average entry, a moved target below it, and a later part that
itself gaps beyond the bracket. Expected trailing fills come from live paper.
`test_daily_risk_rollover.py` compares actual adapter and LiveEngine account
snapshots around UTC midnight, including losses, gains, fees and blocked
re-entry. Adapter 0.12.3 requires engine 0.12.6 for this acceptance. Older
engine failures remain in the historical validation record; dependency and CI
guards now enforce the corrected supported pair. No execution regression is
skipped, waived or hidden behind changed tolerances.
