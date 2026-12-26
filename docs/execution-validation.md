# Execution validation and release review

## Patch 0.12.7 candidate

Prepared 2026-12-26. Long native Spot Grid/DCA backtests were slow because every
journal record was copied twice and the full report was built twice per candle.
The [release guide](release-0.12.7.md) describes the change and the measured CPU
time.

Before the code changed, `tests/test_spot_session.py` froze one Grid and one DCA
run of 120 candles as adapter 0.12.6 produced them: the number of records, the
last journal hash, and hashes of all events, the report, the equity curve and the
metrics without the software identity. The runs have costs, partial fills,
eleven DCA baskets and an end-of-data liquidation. Engines 0.12.7 and 0.12.8 gave
the same values; 0.12.13 has its own state format and its own values. All of them
stayed equal after the change. The last journal hash of the 160, 500 and 1000
candle Grid runs on engine 0.12.13 is also the same before and after.

The CPU bound was observed failing on the 0.12.6 wheel: 44.8 seconds against 8.3
for the paper session, 5.4 times, with a limit of 3.5. It is now about 2.4 times.
The callback guards were checked by breaking copies of the source: reading the
sequence or the header after the callback, sharing one state document between
records, and valuing the account at another price each failed the matching test.

Fresh environments installed each exact published engine wheel with the candidate
adapter wheel. All four passed `pip check`, plugin discovery, every installed
package byte check and the full `scripts/verify.sh` gate:

| Installed pair | Python | Full gate | Acceptance manifest |
| --- | --- | --- | --- |
| Engine 0.12.7 / adapter 0.12.7 | 3.13.5 | 1190 passed, 1 skipped | [0.12.7 pair](acceptance/2026-12-26/pair-engine-0.12.7-adapter-0.12.7-py313.json) |
| Engine 0.12.8 / adapter 0.12.7 | 3.13.5 | 1190 passed, 1 skipped | [0.12.8 pair](acceptance/2026-12-26/pair-engine-0.12.8-adapter-0.12.7-py313.json) |
| Engine 0.12.13 / adapter 0.12.7 | 3.13.5 | 1196 passed | [0.12.13 pair](acceptance/2026-12-26/pair-engine-0.12.13-adapter-0.12.7-py313.json) |
| Engine 0.12.13 / adapter 0.12.7 | 3.11.16 | 1192 passed, 4 skipped | [0.12.13 pair, Python 3.11](acceptance/2026-12-26/pair-engine-0.12.13-adapter-0.12.7-py311.json) |

The skipped test on engines 0.12.7 and 0.12.8 is the CPU bound: their own state
grows with the run. The four skips on Python 3.11 are time zone tests, because
that interpreter does not provide `tzset`. No tests failed.

The local candidate wheel has SHA-256
`51bb49fb0d3ee0d627a080f155d8d9bfdb5133e37365c92ff8320e8c06cb94f9`. Hosted CI, local
Python 3.12 execution, application adoption and publication are not claimed.

## Patch 0.12.6 candidate

Prepared 2026-12-25. An entry filled in parts was compared with its bracket at
the average entry price instead of the price of the latest part. The
[release guide](release-0.12.6.md) describes the behavior and affected runs.

Four regression cases were observed failing on the 0.12.5 source: a trailing
stop above the average entry, with expected fills taken from live paper; a part
below a moved target that the average exceeds; and later parts that gap beyond
the stop and the target before protection is active. No existing expected
number, tolerance or waiver changed.

Fresh Python 3.13.5 environments installed each exact published engine wheel
with the candidate adapter wheel. All three passed `pip check`, plugin
discovery, every installed package byte check and the full `scripts/verify.sh`
gate:

| Installed pair | Full gate | Acceptance manifest |
| --- | --- | --- |
| Engine 0.12.7 / adapter 0.12.6 | 1178 passed, 76.29 s; lint/format clean | [0.12.7 pair](acceptance/2026-12-25/pair-engine-0.12.7-adapter-0.12.6-py313.json) |
| Engine 0.12.8 / adapter 0.12.6 | 1178 passed, 74.06 s; lint/format clean | [0.12.8 pair](acceptance/2026-12-25/pair-engine-0.12.8-adapter-0.12.6-py313.json) |
| Engine 0.12.10 / adapter 0.12.6 | 1178 passed, 76.34 s; lint/format clean | [0.12.10 pair](acceptance/2026-12-25/pair-engine-0.12.10-adapter-0.12.6-py313.json) |

The engine wheels match their PyPI hashes. The hosted pair matrix covers 0.12.7
and 0.12.8; 0.12.10 was checked locally. The local candidate wheel has SHA-256
`af8204ec2cebd67e9457643d95f0ca01e91a35fe7ce5f5679378e362053152e5`.

A separate randomized comparison with `LiveEngine` on engine 0.12.8 used 400
runs each for entries filled at once, a fixed bracket, a moved target and a
trailing stop, all without activation delay. Final equity and trade count
matched in all 1600 runs; the 0.12.5 source differed in 8. With delayed
activation, 390 of 400 further runs matched and the paper runtime refused the
other 10 with `invalid protective order`, so those are not compared. The script
is not part of the suite; the regression cases above are the maintained guard.
Hosted CI, local Python 3.11/3.12 execution, application adoption and
publication are not claimed.

## Patch 0.12.5 candidate

Prepared 2026-10-30 after the
[Founder Spot technical review](technical-review-2026-10-30.md). The patch's
behavior, manual publication steps and host identity migration are documented
in the [release guide](release-0.12.5.md).

Both exact installed-wheel pairs passed the full `scripts/verify.sh` gate in
fresh Python 3.13.5 environments: **1174 tests each**, no failures or skips,
Ruff lint/format clean, `pip check` clean, normal entry-point discovery and all
installed engine/plugin package bytes matching their wheels. The isolated
wheel/sdist build, artifact/source checker and strict Twine validation passed.

| Pair | Acceptance | Local gate time |
| --- | --- | --- |
| Engine 0.12.7 / adapter 0.12.5 | [Installed-pair manifest](acceptance/2026-10-30/pair-engine-0.12.7-adapter-0.12.5-py313.json) | 85.76 s |
| Engine 0.12.8 / adapter 0.12.5 | [Installed-pair manifest](acceptance/2026-10-30/pair-engine-0.12.8-adapter-0.12.5-py313.json) | 85.86 s |

Candidate wheel SHA-256:
`6c84af34d545c2ce2f2004d5abecae97f3cb6d465e95a7351e8862449d423c07`.
The engine wheels were freshly downloaded and checked against version-specific
PyPI metadata; their hashes match the older engine records below. A separate
candidate-wheel application lane passed 130 historical/paper/numeric/native
recipe checks. Current exact Testnet/production/lock refusals were separately
verified without venue requests. Application adoption, new acceptance locks,
hosted CI, local Python 3.11/3.12 execution and publication are not claimed.

## Published engine compatibility

The 2026-10-29 adapter 0.12.4 candidate requires the published
`koval-engine>=0.12.7,<0.13.0` contracts. Engine 0.12.7 is the first public wheel
with `spot_multi_order` and numeric graph values; 0.12.8 is the latest published
engine inspected for this acceptance. Engine 0.12.6 lacks both APIs, so the old
installed-pair matrix cannot collect the native Spot tests. Dependency and
workflow tests were observed failing before raising the floor and configuring
both published engines in normal/release CI.

The unchanged source baseline with the PyPI engine 0.12.8 wheel passed 1156
tests and failed one runtime fixture test: it treated every JSON in the engine's
runtime directory as a boundary/account scenario. That directory also contains
numeric/graph-state fixtures with different schemas. The boundary test now reads
the named `explicit_boundaries_v1.json` resource and retains every account
expectation. The public historical level graph also runs through the normal
plugin loader, checking next-open entry/exit, equal actual inventory, quote fees,
hand-derived final cash and the no-trade volume-veto variant. No execution
expectation, tolerance or waiver was relaxed.

On Python 3.13.5 / macOS x86_64, both exact installed-wheel pairs passed the
complete `scripts/verify.sh` gate: **1161 tests each**, with lint and formatting
clean, no failed or skipped tests, `pip check` clean, normal entry-point
discovery, and every installed package byte matching its wheel. The plugin
wheel and sdist matched current package sources and version metadata; strict
Twine validation passed. A source-distribution sentinel test reproduced a
maintainer-local planning leak before the manifest exclusion; the rebuilt
archive excludes those files while retaining all public tests and documents.

| Artifact | Verified wheel SHA256 |
| --- | --- |
| Engine 0.12.7 | `28ff60cee7be00cb8a8d5ff84d8b198efd93702e838e6e3a7c17c83a6234b8b6` |
| Engine 0.12.8 | `d37968eefe25e97837728e1ccfe3e2fa05e6ffade85b48e8d54b7c4ded1517df` |
| Adapter 0.12.4 candidate | `2753d5d3b23d2a985bf4cf778eb8a742cfe51c24eabd08e5061e3738b737abce` |

Both engine hashes were checked against PyPI's version-specific JSON metadata.
The adapter wheel is a local candidate, not a published PyPI artifact. Local
Python 3.11/3.12 verification and a successful hosted CI run are not claimed.
The acceptance scope is historical offline simulation, not broker resume,
venue execution, application adoption or publication. The configured Python
3.11/3.12/3.13 CI matrix is distinct from the local runtimes actually measured.

## Spot chronology correction

The 2026-10-21 correction supersedes the older acceptance records below for
opening protection, entry-bar target pricing and UTC-midnight daily risk.
An unchanged adapter reproduced all twelve existing generated parity failures
against the corrected local engine 0.12.6 wheel: ten fixed-profile cases and
two realistic cases. The new chronology tests also reproduced opening targets
losing to later stops and intrabar limits receiving a pre-entry open. Ten
daily-rollover cases failed with the old engine 0.12.5, including blocked
re-entry; the correction belongs to the shared MIT account state.

The correction is prepared as adapter 0.12.3, requiring
`koval-engine>=0.12.6,<0.13.0`. These changed bytes are **not the published 0.12.2
distribution**. Acceptance uses the exact local engine 0.12.6 artifact and freshly
built adapter artifact; local versions alone do not prove publication or app
adoption. The engine must be published and independently verified first.

Before the release metadata update, on Python 3.13.5 / macOS x86_64, the complete
`scripts/verify.sh` gate passed
**1029 tests**, including all **317 existing paper-parity cases** and **55 new
regression cases**, with lint and formatting clean. The gate also passed all
1029 tests with both exact wheels installed normally in a separate environment,
without a source override. `pip check`, entry-point discovery, installed wheel
payload checks, wheel/sdist source checks and strict Twine validation passed.
The engine wheel's 133 package files matched the audited engine source, and its
SHA256 matched the audit manifest. The adapter wheel contains 22 package files.

For comparison, the corrected adapter with old installed engine 0.12.5 produced
**22 failures and 305 passes** in the focused parity/rollover run: twelve
chronology differences and ten daily-accounting regressions. This check used a
process-local adapter override without changing the application's packages.

The regression scope covers both profiles, mirrored directions, exact opening
touches/gaps, adverse costs, partial and exhausted liquidity, OCO cancellation,
activation timing and signal-exit invariance. Spot comparisons check actual
prices, quantities, fees, cash, inventory cost and equity. Midnight integration
compares all shared account fields with actual LiveEngine replay and verifies
that the daily-loss filter refuses another entry. Signal exits are tested only
historically, since the live engine refuses that capability.

Older engines retain known matching/accounting limitations and are outside
adapter 0.12.3's declared range. CI and release CI require the engine 0.12.6
installed pair on Python 3.11/3.13; the normal suite also covers Python 3.12.
The compatibility assertions now reject engines below 0.12.6. All parity
expectations, tolerances and execution regressions remain enforced without new
waivers or skips. Verify exact public hashes/provenance and install the corrected
published pair before updating the app. The configured Python-version CI matrix
and app archive replay remain separate acceptance work.

Quote-asset fees, market-on-touch targets, unknown intrabar paths and OHLCV
liquidity proxies remain simulation limits. This evidence does not validate
base/third-asset venue fees, actual order-list fills, a Spot gateway, authenticated
Testnet execution, real-money trading or profitability.

## 0.12.2 candidate acceptance

Prepared 2026-10-04 with the published `koval-engine 0.12.4` wheel and the
local `koval-backtrader 0.12.2` wheel. PyPI hashes matched both engine artifacts;
PEP 740 wheel and sdist attestations verified cryptographically against
`koval-finance/koval-engine`, its `release.yml` workflow and `v0.12.4` tag.
The engine's tag, certificate and successful release workflow identify commit
`f570fa8bf0c562627dbedeabdc4819ae21f02f70`. The public engine's 130 package files
match the earlier development payload; the public wheel archive has its own
hash and was freshly downloaded rather than substituted by version number.

Exact-wheel environments outside the checkout passed `pip check`, entry-point
discovery, installed package-byte verification, lint, formatting and the full
suite on **Python 3.13.5, macOS x86_64**:

| Published engine | Local adapter | Full gate | Pair manifest |
|---|---|---|---|
| 0.11.1 | 0.12.2 | 971 passed, 3 existing skips | [0.11.1 pair](acceptance/2026-10-04/pair-engine-0.11.1-adapter-0.12.2-py313.json) |
| 0.12.0 | 0.12.2 | 971 passed, 3 existing skips | [0.12.0 pair](acceptance/2026-10-04/pair-engine-0.12.0-adapter-0.12.2-py313.json) |
| 0.12.1 | 0.12.2 | 974 passed | [0.12.1 pair](acceptance/2026-10-04/pair-engine-0.12.1-adapter-0.12.2-py313.json) |
| 0.12.2 | 0.12.2 | 974 passed | [0.12.2 pair](acceptance/2026-10-04/pair-engine-0.12.2-adapter-0.12.2-py313.json) |
| 0.12.4 | 0.12.2 | 974 passed | [0.12.4 capable pair](acceptance/2026-10-04/pair-engine-0.12.4-adapter-0.12.2-py313.json) |

The existing three skips on engine 0.11.1/0.12.0 concern the unavailable engine
preparation hook and realism report. New position-feature tests instead verify
explicit capability refusal on older engines; they do not skip that contract.
The dependency range remains `koval-engine>=0.11.0,<0.13.0`. A separate installed
0.11.0 fallback smoke passed discovery, bytes, `pip check`, 12 selected tests
and the deterministic entry-only A0 probes in all three fill profiles. This is
limited fallback evidence, not a full 0.11.0 suite or general paper parity claim.

A0 retained inputs reproduced two trades per legacy/fixed/realistic profile,
every retained trade financial field, equity timestamp/value and final capital
with **0 USDT** maximum absolute financial difference (tolerance 1e-8).
Repeated runs were deterministic. Six output examples reproduced signal,
stop-only, mixed, pending, partial-terminal and actual EMA-graph evidence. Entry
and exit contexts, order/fill links, fees, inventory, mixed reasons and terminal
intent matched retained outputs. The session-start adapter version changed
from 0.12.1 to 0.12.2, and the implementation SHA256 changed after the review
fix; these two explicit identity differences were validated separately. Each example's reconciliation error was zero. These are
synthetic engineering checks, not market research or proof of exchange fills.

The exact installed capable pair also rejects unsupported legacy/fixed,
missing-market, derivatives and other-venue hosts before Cerebro or events;
the installed 0.11.0 floor explicitly rejects new graphs in Spot v2. Historical
features require Binance Spot v2, leverage one and the actual engine contracts.
MIT paper and live remain unsupported for these features.

Fresh review reproduced a mixed partial-close rounding failure in both target
modes. Two observed failing regressions passed after the bounded allocation
fix. Six focused cases cover completion, genuine small residuals, zero budget,
costs and latency; independent re-review passed 81 focused tests and 80
deterministic lifecycle probes. No actionable review finding remains deferred.

The package checks verify matching wheel/sdist bytes, strict Twine metadata,
public surface, licensing and parsed workflows. A fresh read-only release review
and local gates are candidate evidence. The configured Linux Python
3.11/3.12/3.13 and exact-pair 3.11/3.13 CI matrices have not run for this
uncommitted tree. The owner must commit with DCO sign-off, push, wait for CI,
and tag; publication and independent verification of both public wheels remain
separate. The tag workflow gates publication on the exact downloaded adapter
build and all five published engine versions.

## 0.12.1 candidate acceptance

Prepared 2026-09-20 from the exact local `koval-engine 0.12.1` and
`koval-backtrader 0.12.1` candidate wheels. A clean Python 3.13.5 environment
passed `pip check`, entry-point discovery, installed package-byte verification,
lint, formatting and the complete **906-test** plugin suite. A second clean run
against each published older engine wheel (`0.11.1` and `0.12.0`) passed **903
tests with 3 feature-gated skips**: the engine-side preparation hook and realism
report do not exist on those versions. The retained manifests identify both
wheel hashes, the verifier source and every installed dependency:

- [0.12.1 candidate pair](acceptance/2026-09-20/pair-candidate-py313.json)
- [Published engine 0.11.1 with plugin candidate 0.12.1](acceptance/2026-09-20/pair-engine-0111-plugin-0121-py313.json)
- [Published engine 0.12.0 with plugin candidate 0.12.1](acceptance/2026-09-20/pair-engine-0120-plugin-0121-py313.json)

This is offline simulation conformance, not exchange-fill certification. It is
also local candidate evidence: the configured Linux CI matrix on Python 3.11
and 3.13, and acceptance against the published `koval-engine 0.12.1` wheel,
remain release gates after that engine reaches PyPI.

## 0.12 runtime assurance

The 0.12.0 record below was prepared on 2026-09-12 from exact candidate wheels
before both packages were published. The optional runtime contract requires
engine 0.12.0; ordinary runs retain engine 0.11 compatibility. See
[runtime-assurance.md](runtime-assurance.md) for the public contract, audit
fields, assumptions and exact-wheel verification command.

| Plan item | Plugin implementation and evidence |
|---|---|
| BT-01 | Explicit preroll/evaluation boundaries, initial account baselines, both terminal policies; real graph callbacks, every AccountSnapshot field, daily rollover and open exposure in `test_runtime_boundaries.py` |
| BT-02 | Actual GraphStrategy/LiveEngine comparisons including HTF, partial execution, instruments and nonzero submission latency; public installed-engine fixtures and a separate Decimal cash/equity oracle |
| BT-03 | Public EngineRunSpec typed/JSON/pickle transport, capability refusals, market context and evaluation coverage in `test_evidence_transport.py`; applied evidence hashes and rules on fills/ledger |
| BT-04 | Persisted decisions, intents, order/fill IDs, cashflow sequences and residual exposure in `test_execution_trace.py`; accounting remains in the broker ledger |
| BT-05 | Future candle/funding/mark mutation and session-clock regressions in `test_execution_causality.py`; HTF offset/window regressions and completed-volume approximation disclosure |
| BT-06 | Exact-wheel discovery/byte checks and the full verification gate through a clean interpreter in `scripts/verify_pair.py`; existing wheel/sdist guards retained |

The HTF regressions exposed an existing forward buffer-offset error after a
forming row was skipped. The corrected offset applies to all profiles. Explicit
boundaries additionally align the HTF history window and first eligible entry
with paper. Nonzero submission-delay tests also exposed an opening-time versus
decision-close clock mismatch; the explicit runtime path now uses decision close.
These regressions were observed failing before their implementation fixes.

The evidence transport tests exercise the public spec used by application
workers. They do not claim end-to-end application request/UI/archive integration;
those APP tasks belong to koval-app. No sibling application imports or engine
source edits are part of this implementation. Hosted CI and publication remain
separate from local candidate acceptance.

### Exact installed-pair results

All four clean installations passed `pip check`, entry-point discovery,
installed package-byte checks, lint, formatting and the full test suite:

| Engine artifact | Plugin | Python | Suite | Acceptance manifest |
|---|---|---|---|---|
| 0.12.0 candidate wheel | 0.12.0 | 3.11.16 | 892 passed, 1 skipped | [Candidate / 3.11](acceptance/2026-09-12/pair-candidate-py311.json) |
| 0.12.0 candidate wheel | 0.12.0 | 3.13.5 | 893 passed | [Candidate / 3.13](acceptance/2026-09-12/pair-candidate-py313.json) |
| Published PyPI 0.11.1 wheel | 0.12.0 | 3.11.16 | 892 passed, 1 skipped | [Published / 3.11](acceptance/2026-09-12/pair-published-py311.json) |
| Published PyPI 0.11.1 wheel | 0.12.0 | 3.13.5 | 893 passed | [Published / 3.13](acceptance/2026-09-12/pair-published-py313.json) |

The existing host-timezone test skips when `time.tzset` is absent, as in this
standalone Python 3.11 build. No conformance waiver or new skip was introduced.
On engine 0.11.1, explicit-runtime tests verify refusal of the unavailable
contract; they do not establish new-contract parity on that version.

Plugin wheel SHA-256:
`ad1fe62ae0e3c68a3d407d7ba923e12e62d77282575e4314948b17d767016ba7`.
The manifests also identify both engine wheels, the verification sources and
every installed dependency. Wheel/sdist source and version gates and strict
Twine checks passed. The sdist additionally carries this acceptance record;
the tested wheel remains unchanged. These local macOS results are separate
from the configured Linux CI matrix and any future published artifact.

## Historical 0.11 acceptance

The original 0.11.0 review below was prepared 2026-09-11 against **published PyPI koval-engine 0.11.0** and
Backtrader 1.9.78.123. The engine's
[Runtime and identity contract — 0.11](https://github.com/koval-finance/koval-engine/blob/v0.11.0/agents_docs/runtime_contract.md)
was read before implementing the plugin changes. The source of truth for
observable rules is [execution-model.md](execution-model.md).

Earlier notes attributing 694-line versus 1656-line paper brokers to the
published 0.10.0 release confused a local artifact with the release. Those
claims and the associated stale exemptions are superseded by this record.

## 0.11.1 paired acceptance

Prepared 2026-09-12. Engine and plugin candidates are both 0.11.1; the plugin
accepts engine `>=0.11.0,<0.12.0`, but the corrected parity matrix requires
engine 0.11.1. The 0.11.0 fallback preserves prior integration behavior without
claiming the new engine fixes. The old five-gap table is retained below as
historical evidence, not as the current acceptance status.

| Previous gap | 0.11.1 behavior and evidence |
|---|---|
| Partial-exit residual mark | Paper uses bar close; lagged-impact differential test passes without its now-stale waiver |
| Risk/volume quantity steps | Final capped entries and protective exits obey lot steps; instrument cases compare both runtimes |
| Reserved unfilled liquidity | Only actual entry fills consume the shared budget; protection can use the remainder that bar |
| Graph account ownership | Public `bind_account` / `account_snapshot` hook; legacy fallback used only on 0.11.0; graph tests retained |
| Terminal policy | Explicit paper `mark_at_last_close` matches backtest; default paper flattening remains available |
| Full-runtime gap and partial exit | Paper acknowledges already-matched protection without rejecting a gap or restoring exited quantity |

`test_runtime_conformance.py` runs 12 long/short full-runtime combinations with
nonzero fees, spread and slippage. They exercise real GraphStrategy contexts
with controlled entry decisions and compare every AccountSnapshot field,
closed-trade arithmetic, terminal equity, market/candle/evidence identity and
run parameters. Existing automatic-signal, public fixture and generated baseline
comparisons remain. No active parity waiver remains in this candidate pair.
Funding stays a separate account cashflow. Live trade `pnl` and plugin
`net_pnl_before_funding` are compared explicitly; field names are not assumed
interchangeable. The partial-funding and instrument cases include ambiguous
bars and conservative stop-first exits.

### Candidate verification

The plugin's full `./scripts/verify.sh` passed **801 tests**, lint and formatting
against the installed engine 0.11.1 candidate wheel. Both packages' wheel and
sdist source/version gates and strict Twine checks passed. A fresh environment
outside both checkouts imported the installed wheels, passed `pip check` and
plugin discovery, and passed **95 selected conformance/account tests**.
A separate normal installation of published engine 0.11.0 plus this plugin wheel
passed **81 tests from the original 0.11.0 test snapshot**, preserving the older
behavior and its documented limits. This does not claim corrected parity on
engine 0.11.0. Remote release CI and authenticated sandbox checks remain separate.

## Verification matrix

| Area | Evidence |
|---|---|
| Discovery and GPL boundary | `test_entry_point.py`, `test_package_metadata.py`, `test_license_headers.py`, `test_public_surface.py` |
| Every published fixture, dispatched by version | `test_parity_fixtures.py`; includes v2 ambiguity and spot rejection, no fixture skipped |
| Independent v1/v2 matching and account state | `test_paper_parity.py`; hand-written cases and 120 deterministic generated cases per profile, including market/limit/stop entries |
| Actual LiveEngine integration | `test_engine_signal_parity.py`; real replay, spot rejection followed by a long, dynamic target, identical primary stream hashes |
| Graph account and constant-time totals | `test_execution_account.py`; real GraphExecutor context uses actual prices/fees, complete AccountSnapshot fields, no historical ledger iteration during snapshots |
| Funding and evidence fees | `test_realistic_evidence.py`; both sides/rate signs, boundary order, coverage failures, maker/taker assumptions, evidence-driven affordability |
| Instruments and liquidation | Same file; tick/step normalization, replacement, risk caps, mark coverage, liquidation before protection, event/ledger reconciliation |
| Partial lifecycle, impact and latency | Same file; carry/cancel, cumulative quantities and fees, partial OCO, one volume budget, lagged calibration, stable IDs, submission delay |
| Exact inputs and replay | `test_run_identity.py`, JSON evidence round-trip in `test_realistic_evidence.py` |
| Metrics and open positions | `test_research_metrics.py`, weighted closed-trade attribution and two independent reconciliation equations |
| Artifact identity and release | `test_dist_artifacts.py`, `test_release_workflow.py`, `test_sdist_contents.py` |

The release gate is `./scripts/verify.sh`: lint, formatting and the complete
suite. Build wheel and sdist, run `scripts/check_dist.py --require-artifacts`,
then `twine check --strict dist/*`. The default suite checks any local dist
artifacts too; rebuild them after changing package source. Do not install a
stale local artifact into another repository to measure parity.

## Release verification

Validated locally on Python 3.13.5 with koval-engine 0.11.0,
Backtrader 1.9.78.123, NumPy 2.5.3 and pandas 3.0.5:

- `./scripts/verify.sh`: **787 passed**, lint and formatting passed.
- Wheel and sdist built successfully; package-byte and version-metadata checks
  passed for both; strict Twine validation passed.
- Fresh virtual environment outside the checkout: installed the wheel and
  published engine through pip, verified the `site-packages` import path and
  `load_backtest_engine()` discovery, and passed `pip check`.
- **59 tests passed through the installed wheel**: all public parity fixtures,
  entry-point checks, advanced evidence cases and actual LiveEngine integration.
- `git diff --check` passed. Commit, push, tag and publication are human-owned.

The release workflow additionally runs its Python 3.11/3.12/3.13 matrix after
the owner pushes a tag. That remote run is not claimed as completed here.

## Review findings corrected in this repository

The implementation was reviewed after the initial changes and exercised with
additional failing regressions. Corrections include:

- Actual broker ledger binding, including the graph executor's account, instead
  of a backtest-only attribute the graph did not read. Fees no longer create an
  artificial pre-fee equity peak in costed account snapshots.
- Atomic protective validation and instrument normalization, preserving targets
  during stop replacement and protecting partial entry remainders.
- Weighted partial entry/exit accounting, distinct deterministic order IDs,
  liquidation fees in closed events, and an auditable session account ledger.
- Funding settlement before orders, quote-fee validation, evidence fee precedence
  in affordability and explicit refusal of missing mark coverage even when flat.
- Re-quantizing entry quantity after risk/volume caps and charging liquidity only
  for actual fills. Favorable tick rounding no longer breaks reconciliation.
- Floating-point residuals in stepped partial exits no longer strand rounding
  dust; non-quote collateral is refused by linear accounting.
- Primary-clock deduplication and trimming of trailing HTF data. Three feeds are
  rejected because only one primary and one HTF can reach the strategy.
- Separate all-fill totals from closed-trade cost ratios; do not call OHLC
  excursion diagnostics lower bounds or caller-provided identities certification.
- Distribution byte/metadata checks before upload. The newly added guard was
  observed rejecting the pre-existing stale local 0.11.0 artifacts.

## Remaining engine 0.11 integration gaps

Historical 0.11.0 findings, resolved for the 0.11.1 candidate pair described
above. Keep this record for reproducibility of older runs.

These are limits on cross-runtime conformance, not instructions to change
engine source from this repository. Keep the plugin's financially consistent
behavior and use the following cases when preparing the next engine patch.

| Reason code | Reproduction and required engine behavior |
|---|---|
| `paper_partial_exit_marks_residual_at_fill` | `test_lagged_impact_is_disclosed_per_fill`: entry quantities 1 and 0.9880551136809625 around 100.0315; first target exit 1 at 119.96205266807799 on a bar closing 120. Plugin marks remaining exposure at 120 (equity 10039.660474288836); paper marks it at the exit price (10039.622980233482). Fills and final flat equity match. Mark residual exposure at bar close before the next decision. |
| `paper_risk_quantity_not_requantized` | `test_risk_capped_entries_remain_on_the_venue_quantity_step`: requested 2 units, entry 100, stop 90, step 0.1, commission 4 bps, slippage 10 bps. Engine risk sizing produces 1.9481776940667475 after normalizing the order; plugin floors the final quantity to 1.9. Reapply the venue step/minima after every sizing cap. |
| `paper_reserves_unfilled_liquidity` | `test_risk_clipping_consumes_only_actual_liquidity`: 2-unit shared bar budget, requested entry 2, commission 4 bps and a stop-touch entry bar. Risk sizing reduces the entry. Plugin makes the remaining budget available to the protective exit that bar; engine consumes the requested allocation first and withholds that liquidity. Debit only actual fills. |
| `graph_account_not_bound_to_runtime` | Engine `GraphStrategy._ctx()` reads its private PlatformAccountState, while LiveEngine maintains another broker-backed account. `_on_open()` still forwards the requested setup to the graph hook. Plugin's `strategy_account.py` binds graph reads to actual fills. Engine needs a public authoritative account binding hook, with graph-context tests for fees, funding, partial quantities and gaps. |
| `terminal_policy_differs` | Backtest retains and marks final exposure; LiveEngine finalization closes it and charges applicable exit costs. Compare pre-finalization snapshots, or choose an explicitly agreed terminal policy before comparing totals. |

Only the specific partial-exit bar equity path has a used, reason-coded waiver
in the advanced differential harness. That waiver fails when it becomes stale;
fill prices, quantities, fees, balance and terminal flat equity still match.
The quantity and liquidity regressions assert the plugin's corrected behavior;
they are not evidence that those combinations currently agree with engine.
Baseline `test_paper_parity.py` has no active waivers.

Graph-dependent account decisions, instrument-plus-risk sizing and costed
partial execution must not be advertised as generally interchangeable with
engine 0.11.0 paper results. Also verify LiveEngine's gap-containment checks when
expanding full-runtime tests beyond the PaperBroker fixtures.

## Evidence and model limits

The fee liquidity role is a bar-model assumption: a resting entry limit is
classified maker, with other fills taker. Current venue snapshots do not become
historical evidence by assigning them a backtest date. Cross-currency fee
conversion and complete historical venue filters are not implemented.

The instrument contract represents a subset of exchange rules. Liquidation is
single-position linear cross-margin using archived marks and maintenance tiers,
not portfolio, isolated, inverse or delivery margin. Cancellation/replacement
latency is refused when nonzero. Funding coverage on an empty normalized series
remains an upstream caller assertion; the archive must be retained separately.

A calibrated volume/impact proxy cannot establish queue priority or observed
bid/ask. No venue credentials, orders, application changes or release publication
are part of this work. A successful offline gate is not a promotion approval
for an application's live or sandbox trading tier.
