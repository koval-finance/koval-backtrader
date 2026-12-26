# Execution model

## Numeric values

This source includes local artifact support for the optional MIT
`numeric_values_v1` contract. A distribution version alone does not establish
support. Inspect the object returned by the normal MIT loader:

```python
from koval.engine.backtest_engine import load_backtest_engine

engine = load_backtest_engine()
report = engine.numeric_values_capabilities()
```

The additive adapter-only signature is
`numeric_values_capabilities(self) -> dict`. It performs no simulation or venue
I/O, returns detached metadata, and leaves `BacktestEngineProtocol.run` unchanged.
Callers must require `available` and match the declared scope before launch;
`run` independently enforces the same restrictions.

| Field | Value / meaning |
|---|---|
| `schema_version` | `koval_backtrader_numeric_capabilities_v1` |
| `capability` | `numeric_values_v1` |
| `available` | Actual optional MIT contract is present, regardless of version label |
| `reason` | `null`, or `missing_engine_numeric_contract` |
| `availability_model` | `historical_ideal_close_v1` |
| `supported_modes` | `["historical"]` |
| `supported_profiles` | `["ohlcv_realistic_v2"]` |
| `supported_market` | `exchange=binance`, `market=spot`, `leverage=1`, `direction=long`, `funding=cash` |
| `supported_timeframes` | `["1m", "5m", "15m", "1h", "4h", "1d"]` |
| `history_bars` | `1000`, the actual public runner budget |
| `feed_count` | `1` |
| `timestamp_policy` | `aligned_contiguous_integer_open_ms` |
| `adapter_resume_supported` | `false` |

An explicit `required_execution_capabilities=("numeric_values_v1",)` request and
an inferred numeric graph have identical admission. Unsupported engines, modes,
profiles, markets and multiple/unsupported timeframes refuse. Numeric-only
graphs do not require Position Exit. Condition-driven exits separately require
the existing `position_exit_v1` capability and retain next-eligible-open fills,
protective opening priority, partial inventory and fees. Graph intents alone
do not establish any fill or price.

The host validates every primary candle open timestamp, including the interior
of the feed, for integer milliseconds, uniqueness, increasing order, interval
alignment and continuity before runtime construction. Gaps are rejected. Arrays
remain chronological with `[-1]` the current closed candle; `history_start_ms`
is the actual oldest retained open, and the decision clock is current open plus
the validated interval. Availability is ideal historical close, with no observed
receive-time, paper, Testnet, HTF or alternative-symbol claim.

The engine owns all value/condition formulas, units, readiness, reason and
provenance. Unavailable values remain null. Public costed `(N, 6)` ndarrays
reject absent or nonfinite volume. For custom numeric factory feeds, an absent
volume line remains an absent array/scalar NaN; a measured zero remains zero.
No new MIT context field or substitute formula is introduced.

The default history budget remains 1000; it is not the numeric period limit of
400. A period-400 channel with offset 20 needs 421 retained bars and fits.
Requirements above the accepted host budget refuse before construction, with
no silent resize or recursive seed change. EngineRunSpec has no history budget
field. The existing direct strategy factory override remains available and
numeric overrides use the existing 2..100000 host resolver. Preparation,
arrays, derived series and recorded evidence must use the same accepted budget.
Derived series require the explicit original symbol, timeframe and full prefix.

Numeric execution metadata and run identity contain `numeric_values`, the
discovery report plus `formula_version=numeric_value_v1`,
`engine_source_sha256`, and
`source_encoding=relative_path_nul_bytes_nul_py_json_checksums_v1`. This existing
source identity hashes sorted relative paths, a NUL, file bytes and another NUL
for `.py`, `.json` and `CHECKSUMS.txt` under the loaded MIT package. It is distinct
from wheel hashes and Python-only canonical fingerprints. Numeric run parameters
include this contract; legacy defaults and normalized graph hashes are unchanged.
Recorded decision evidence remains `koval_trade_decision_context_v1`.

Graph state hooks retain version 1, including cross state version 1. A restored
already-stepped bar returns an empty transient result; the next graph bar matches
uninterrupted processing. Pending submitted broker intents belong to execution
journals, not graph replay. This adapter offers deterministic full-run replay,
and does not offer numeric broker resume or crash recovery.

Native bounded Grid/DCA has a separately versioned [Spot execution model](spot-multi-order.md).
The legacy profiles described below keep their existing semantics.

Adapter 0.12.4 and later require `koval-engine>=0.12.7,<0.13.0` for native Spot and numeric
contracts, including the corrected opening-price and midnight-risk contract.
Earlier adapter releases and their
exact engine pins retain the older behavior; historical acceptance records do
not establish corrected parity. Explicit runtime boundaries are supported. See
[runtime-assurance.md](runtime-assurance.md) for windows, terminal policies,
persisted audit fields and exact-wheel acceptance.
Historical position exits and disabled take-profit additionally require an
engine exposing the corresponding MIT request, mode and capability hooks.
They are feature-negotiated; existing entry-only graphs remain supported.
It simulates one instrument from closed OHLCV bars. Matching historical and
paper results demonstrates implementation conformance, not equivalent exchange
fills. See the [verification and review record](execution-validation.md).

## Versions and resolved configuration

### Historical signal exits and optional targets

Available from adapter 0.12.2 with the published engine 0.12.4 contracts.
Adapter 0.12.4 and later include those engine contracts through their minimum dependency;
unsupported profiles still refuse them before simulation resources are created.

`position_exit_v1` and `optional_take_profit_v1` are offered only by
`ohlcv_realistic_v2` with an explicit Binance Spot market identity and leverage
1, when the paired engine supplies the MIT contracts. Legacy, fixed-v1,
unlabelled, derivative and other venue paths reject new graphs before session
or broker execution. This support does not enable paper or live execution.
Requirements are derived from the graph and checked before execution resources
are created, even when the caller omits explicit requirements.

A `PositionExitRequest` closes the identified current long. The adapter injects
actual size and direction, evaluates the graph once on the closed candle, and
queries the cached exit hook once. Accepting the request cancels any entry
remainder and prevents another entry while closing. Duplicate decisions and
requests for another position cannot create another close order.

The first eligible subsequent open supplies the market-close reference. At that
open, an active gap stop wins, then a real gap target, then the signal order.
Future high/low cannot pre-empt that market fill. Residual inventory receives
the existing conservative stop-first intrabar protection. Opening protection
has the same priority without a signal request. Ordinary protective exits
retain their existing re-entry behavior.
Submission latency and available volume can defer a signal fill to a later
open. The shared bar-volume proxy uses completed-bar volume, an explicitly
offline approximation, rather than measured open liquidity.

Signal and protection orders share the volume budget, fee schedule, fill ledger
and actual inventory cap. Partial signal fills resize protection. The signal
lifecycle blocks entry on its completion candle, including completion by
protection. Ordinary protective exits and disabled-TP-only graphs retain their
existing same-candle entry rule.

Closing allocation recovers at most two binary representable steps when a
positive bar budget differs from requested residual inventory only by roundoff.
This avoids a false partial notification on a completed mixed close. Genuine
residual holdings and zero-liquidity deferral remain protected; inventory is
never exceeded.

Only explicit `take_profit_mode="disabled"` removes the target and suppresses
RR fallback. Default/missing `bracket` and legacy `take_profit=None` retain RR
fallback. Disabled mode is retained through normalization, partial fills,
stop replacement and terminal output. A target update cannot create a target
for a disabled position. Stop updates must remain positive, finite and cannot
widen risk; no dummy target is introduced to validate them.

If no eligible next open exists, the signal remains pending and inventory is
marked at the last close. No signal fill is invented. An explicitly requested
`flatten_at_last_close` runtime policy still produces an `end_of_data` fill,
separately from the signal decision.

### Profile configuration

| Plugin profile | Paired paper profile | Protection | Optional execution evidence |
|---|---|---|---|
| `legacy_v1` | No execution-parity claim | Bar after entry fill | None |
| `ohlcv_fixed_v1` | `paper_ohlcv_fixed_v1` | Bar after entry fill | None |
| `ohlcv_realistic_v2` | `paper_ohlcv_realistic_v2` | Entry-fill bar, subject to activation latency | Funding, fees, instruments, marks, execution proxy |

A bare `EngineRunSpec` remains fee-free legacy. CLI defaults can supply legacy
fees. A versioned request states costs explicitly:

```python
execution_config = {
    "exchange": "binance",
    "exchange_type": "future",
    "market": {
        "exchange": "binance",
        "market": "future",
        "canonical_symbol": "BTCUSDT",
        "contract_type": "perpetual",
    },
    "execution_model": {
        "version": "ohlcv_realistic_v2",
        "commission_bps": 4.0,
        "spread_bps": 20.0,
        "slippage_bps": 10.0,
        "leverage": 1.0,
    },
}
```

These rates are assumptions, not an exchange fee quote. `leverage` defaults
to 1 and accepts [1, 125]. Costs must be finite, non-negative and below 10,000
bps; half spread plus slippage must also be below 10,000. Unknown fields,
versions and conflicting legacy fee overrides fail. `legacy_v1` accepts only
`version` and `commission_bps` inside its model.

Store `metrics.execution_model.resolved_config`; it is JSON-replayable,
including normalized evidence. Typed engine evidence dataclasses and equivalent
JSON mappings are accepted in the five optional top-level fields below.
Decimal values serialize as strings. Raw venue responses are not embedded:
the caller owns their archive and provenance.

`EngineRunSpec.execution_contract_version=2` can require v2. Required capability
names are `run_identity`, `same_bar_protection`, `funding`, `fee_schedule`,
`instrument_specs`, `mark_prices`, and `execution_proxy`. Evidence capabilities
are offered only when their inputs are supplied. Unsupported requests raise
`ProtocolVersionError` before simulation. A default version-1 request still
accepts an explicitly selected v2 profile; record the profile as well as the
negotiated request.

## Declaring the market

The engine's canonical identity is `{exchange, market, canonical_symbol,
contract_type}`. Supported exchanges are `binance` and `whitebit`, markets
`spot` and `future`, contracts `spot` and `perpetual`. Delivery and inverse
contracts are unsupported. Old six-field market blocks with `venue`, `symbol`,
`base_currency`, and `quote_currency` remain accepted but resolve to the engine
identity. `futures` resolves to `future`; WhiteBIT `BTC_PERP` becomes `BTCPERP`,
not `BTCUSDT`.

A declared spot market refuses leverage above one and softly rejects shorts
with `spot_short_unsupported`, allowing later long signals. Labels and market
identity must agree. Without a market block, historical label-only behavior
remains unconstrained and the run is not comparable by canonical market.
Every optional execution-evidence block requires an explicit market identity.

## Binding a result to its inputs

Every run emits `koval_run_identity_v1`: primary candle stream, empty preseed
warmup, graph, paired execution profile, evidence hashes, market, run
parameters, engine and plugin versions, and plugin source fingerprint.
The optional legacy `evidence` provenance block requires `dataset_id`, `source`,
`retrieved_at_ms` and a lowercase `content_sha256`; a caller's assertion does
not certify historical completeness.

Shared stream hashes use the engine encoding. Old plugin feed hashes remain
as extensions and include all supplied feeds. An irregular v1 stream keeps
its old encoding and is `not_comparable`. `identified_simulation` identifies
inputs; it never means venue fidelity or full reproducibility. The deprecated
plugin `reproducibility.level` is always `partial`.

## The bar clock

A primary candle is timestamped at its opening time. The broker handles that
bar, notifications update the account, then the strategy sees the closed bar
and decides. New strategy entries become eligible on a later primary bar.
Equity and decisions are recorded once per primary bar. A higher-timeframe
feed cannot extend execution past the primary dataset.

V2 equal-timestamp order follows the engine contract: funding settlement,
mark-price liquidation, entry fill, bracket activation, stop/target fill, OCO
sibling cancellation, dynamic replacement. Existing protection is evaluated
before an outstanding entry remainder. A protective fill cancels that remainder.

## Entry timing

V1 signals on N, fills on N+1, protects from N+2. V2 can open and close on N+1.
An entry already beyond its requested bracket is contained at the matched
market reference. When an entry is filled in parts, each part is judged by its
own fill price and the current bracket, never by the average entry price. For
an ordinary entry-bar stop touch, a pre-entry opening gap is not reused as the
stop fill. Likewise, a limit entry reached inside the candle cannot use an
earlier favorable open for its target: the target reference is the touched
target level. Existing stops retain gap-through behavior. This rule does not
recover the unknown intrabar tick path from OHLC.

### Where this differs from the paper broker

All published 0.11 fixtures run, selected by contract and profile version.
Baseline v1/v2 differential scenarios have no waivers. The old favorable-limit,
target-update and spot-refusal exceptions are removed. Actual `LiveEngine`
replay also covers a refused spot short followed by a long and a moved target.

Engine 0.11.1 closes the previously reported residual-mark, risk-rounding,
shared-volume and graph-account gaps. The advanced comparisons have no active
waivers. Full-runtime tests compare every AccountSnapshot field, closed-trade
arithmetic and shared input identities. See the measured scope in
[execution-validation.md](execution-validation.md#0111-paired-acceptance).

By default, backtests retain and mark final exposure. Use
`LiveEngineConfig(end_of_data_policy="mark_at_last_close", ...)` for equivalent
paper replay endings. The default paper policy still flattens and charges exit
costs; differing endings must never be presented as an execution defect.

## Fill prices

Market entries match the next eligible open. Resting limits match a favorable
open, otherwise their touched limit. Stops match a gap-through open, otherwise
the touched trigger. A stop is not a guarantee of maximum loss.

### Fixed spread and slippage

For reference `p` and buy/sell sign `s=+1/-1`, costed fills use
`p * (1 + s * (spread_bps / 2 + slippage_bps) / 10000)`.
Entry limits remain bounded by their limit. Take-profits are market-on-touch
and pay the full adjustment. Synthetic cost prices can exceed candle ranges.
V2 may then round entry prices to the supplied instrument tick. Signed price
adjustment records a favorable rounding as a benefit rather than a debit.

## Brackets, and the OCO patch

The global Backtrader patch prevents sibling double fills and cancels submitted
as well as pending siblings. V2 retains and resizes both legs after a partial
exit; a complete exit cancels its sibling. It does not delegate historical
matching to `PaperBroker`. Treat a Backtrader upgrade as a source-review event.

Both costed profiles first match already active protection at the known opening
print: stop at/beyond its trigger, then target at/beyond its trigger. Only then
are intrabar touches considered. For a long entered at 100 with SL 90 and TP
120, a later `O125 H130 L80 C100` candle exits at target reference 125. An open
exactly at 120 also gives the target priority. Shorts follow the mirrored rule.
Pending signal exits do not change this protective ordering; they follow active
opening protection and precede unresolved intrabar protection. Signal exits
remain available only in the negotiated Spot v2 path.

If the open is inside the bracket and both protection levels are touched,
stop-first matching remains. V2's ambiguity
record includes local stop/target reference PnL for the full current position,
before fees, funding and liquidity limits. These alternatives describe one bar;
they are not optimistic/pessimistic bounds on the strategy's total return.

## Moving a stop or a target

Both hooks run after broker processing, including on the entry-fill bar.
The final pair must be finite and positive, ordered stop < target for a long
and target < stop for a short. A stop cannot widen risk. Profit locks are
allowed. Invalid strategy instructions fail before cancellation. If historical
instrument filters refuse an otherwise valid replacement, the run emits
`ORDER_REJECTED` with `operation="protection_replace"` and an
`instrument_constraint` reason, retaining the working stop/target, account stop,
and carried entry remainder unchanged. This includes a partial close leaving
inventory below a replacement's minimum quantity or notional; the filter is
not bypassed. Accepted replacements rebuild the OCO pair and update a carried
entry remainder. With instrument evidence, replacement prices are normalized
before final validation.

## Position sizing

Explicit strategy size is the requested quantity. Missing size uses the engine
risk sizer and margin cap. V2 revalidates the stop-risk budget at the actual
entry price, including entry/exit fee assumptions and adverse stop costs.
Instrument quantity steps apply after both risk and volume caps. A resulting
entry below minimum quantity/notional is rejected as `instrument_constraint`.
V2 invalid prices, sizes, entry types and brackets fail loudly.

`risk_at_entry`, `actual_risk` and the legacy account `position.risk_amount`
are diagnostics based on the configured fixed costs; they are estimates when
historical fees or calibrated impact override those costs. Actual charged fees
and fills are authoritative in the execution ledger. Profit locks report zero
capital at risk when their estimated net stop outcome is positive.

## Fees

V1 uses a uniform fee; v2 can take `fee_schedule: FeeScheduleEvidence` with
maker/taker rates, interval, currency, tier, discount treatment and provenance.
A resting entry limit is *assumed* maker, other fills taker. OHLCV cannot prove
actual liquidity provision. Historical evidence must cover each charged fill;
current snapshots and configured rates remain approximations as labelled by
the engine. Fee evidence overrides configured fees in affordability checks too.
Only quote currency or the selected symbol's quote asset is accepted. Discount
rates must already incorporate the supplied treatment. Cross-asset conversion
is unsupported and is never hidden in slippage.

## Accounting, leverage and affordability

A shared append-only broker ledger is the account's source of cash, gross trade
PnL, fees and funding. Cached totals keep snapshots O(1) in trade count.
Margin is entry notional / leverage; free margin is equity minus used margin.
Both costed profiles check both directions at submission and at actual fill.
Legacy retains Backtrader's historical cash behavior.

`funding: FundingSeries` requires complete perpetual coverage. Signed payments
use archived settlement mark prices, before orders at that timestamp, against
the position held before those orders. Missing coverage fails even when flat.
Funding remains separate from trade price PnL and commission. Empty-series
coverage is a caller assertion under the engine's normalized contract.

`instrument_specs` selects time-valid tick/step/minimum/price-band evidence.
`mark_prices: MarkPriceSeries` additionally enables the engine's single-position
cross-margin maintenance calculation and liquidation fee. Marks must cover
every primary bar. Funding precedes liquidation; liquidation precedes protection
and bypasses the OHLCV volume cap. Only linear base-quantity contracts with
contract size 1 and quote-asset collateral are supported. This is a normalized subset of venue rules,
not a claim that all historical exchange filters are represented.

`execution_proxy: ExecutionProxyConfig` enables partial fills, a shared
`volume * maximum_volume_participation` budget, carry/cancel entry remainder
policy, and timeline delays. Only actual quantities consume the budget.
Protection is resized to residual exposure. Calibrated impact uses only
calibration strictly before the decision; without calibration, fixed slippage
remains. Decision/submission/acknowledgement/fill/protection delays are checked
at primary-bar boundaries. Nonzero cancellation and replacement delays are
refused: they require a further lifecycle contract.

## Drawdown cut-off

The optional adapter `max_drawdown` gate is checked after a closed trade. It is
not a continuous intrabar risk control. With the corrected engine 0.12.6,
daily PnL uses the previous supplied bar's equity as the next UTC day's baseline,
even when a full-close notification precedes that day's first account mark.
First-bar losses, gains and exit fees therefore reach the strategy's daily-risk
filter immediately. A two-unit buy at 100 before midnight and stop at 90 at
midnight, without costs, gives balance 9980, daily PnL -20 and daily loss 0.2%
from initial capital 10000. The adapter delegates this accounting to the engine.
Older engines are outside adapter 0.12.3's declared range because they do not
satisfy this corrected rollover/chronology acceptance contract. See the
[paired validation scope](execution-validation.md#spot-chronology-correction).

## What is not modelled

Depth, queue priority, observed bid/ask, exchange downtime, borrow interest,
portfolio/isolated margin, inverse/delivery contracts, currency conversion,
full venue filter sets and actual intrabar price paths remain unsupported.
A volume/impact model is an OHLCV proxy even with archived calibration.
The plugin has no credentials, network order route or live trading loop.

## Determinism and look-ahead

Costed input validation checks positive finite capital, shape `(N,6)`, coherent
positive prices, finite values, non-negative volume and increasing integer
timestamps. V2 additionally requires the engine's aligned contiguous streams.
At most two timeframes for one instrument are supported. Higher-timeframe
candles are visible only when
`htf_open + htf_duration <= primary_open + primary_duration`.
History defaults to the engine's `DEFAULT_HISTORY_BARS` (1000).

V1/v2 events and fill timestamps use nearest-millisecond UTC conversion.
Legacy event epochs retain the old host-timezone-sensitive conversion for
replay. The engine also looks up prepared indicators by that time, so outside
UTC a legacy run longer than the history budget can
[trade differently](troubleshooting.md#the-same-backtest-gives-different-trades-on-another-computer).
Identical inputs and software give deterministic results and run-local
IDs. Caller archives, warmup adequacy and strategy selection bias remain
outside these structural checks.

## Reading a result honestly

Closed-trade statistics exclude an unfinished position. The default ending
marks it at the last close without an exit fee; an explicit runtime contract
can select terminal flattening with exit costs. Terminal policies must match
before comparing totals. Bar-high/low excursion
diagnostics may include prices before entry or after exit and are not lower
bounds on actual experienced MAE/MFE. Read raw fills, sample size and out-of-sample
results alongside aggregate statistics.

## See also

- [results.md](results.md) — result fields and reconciliation.
- [execution-validation.md](execution-validation.md) — tests, paired acceptance and historical findings.
- [execution-research.md](execution-research.md) — primary sources and decisions.

## 0.12.1 realism corrections

Carried partial-entry affordability marks existing exposure at the matching
price, not the later candle close. Protection delay begins with actual first
execution, including delayed limits and unavailable early volume; subsequent
partials keep the existing activation. Funding settlements must align with the
execution grid or the run fails before any decisions. Use finer candles rather
than inventing intrabar exposure.

With the paired engine, evidence uses its strict MIT JSON codec and results
include `realism_report`: supplied evidence, modeled proxies, unavailable effects
and explicitly unmeasured exchange accuracy. The original decoder remains for
older supported engines. No numerical accuracy or error ceiling is inferred.
Local candidate wheels must be rebuilt after edits; production release is a
separate human action.
