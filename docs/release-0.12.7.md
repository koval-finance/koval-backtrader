# Release 0.12.7

Release candidate prepared 2026-12-26. It is not published yet; the publication
steps for the owner are below.

## Contents and compatibility

A long native Spot Grid or DCA backtest takes about half the CPU time on engine
0.12.13 and about a third less on engine 0.12.7. This is a speed change only:

- Each journal record was copied twice on its way to `on_event`. The engine
  already exports a new document for every record, so the record is now passed on
  as it is. It belongs to the callback, which may keep it or change it. The
  sequence, the digest and the compact audit header are taken before the callback
  runs.
- The full adapter report, with rows for every order of the run, was built twice
  for every candle. Inside a candle the adapter now uses the engine's own report
  and builds the full one once, for the final result.

**Results are unchanged.** Every metric, event, journal record and hash of a run
is the same as with 0.12.6 on the same engine. Only the software identity
differs, because it contains the digests of the source files. A checkpoint made
by 0.12.6 is therefore refused by 0.12.7, as between any two versions.

Graph nodes now see the engine's report in `ctx.spot_runtime`. The adapter's
additional `phase`, `order_states`, `fills` and `intents` rows are no longer there
during a candle. No engine node reads them and a paper session never had them; the
final result still has them.

`ohlcv_fixed_v1`, `ohlcv_realistic_v2` and `legacy_v1` runs do not use this code.
The engine range remains `>=0.12.7,<0.13.0`. Runtime dependencies, result fields,
events, the journal format and the engine protocol are unchanged.

## Measured CPU time

CPU seconds (`time.process_time`) on one development machine, with an `on_event`
callback that discards its input. The first three rows are a Grid of 20 slots with
executions in 903 of 1000 candles; the last two are the frozen test cases with
costs and partial fills.

| Engine | Run | 0.12.6 | 0.12.7 | Paper session |
| --- | --- | --- | --- | --- |
| 0.12.13 | Grid, 160 candles | 10.7 | 4.3 | 2.1 |
| 0.12.13 | Grid, 500 candles | 45.9 | 19.9 | 8.2 |
| 0.12.13 | Grid, 1000 candles | 123.8 | 57.8 | 18.4 |
| 0.12.7 | Grid with 8 slots, 120 candles | 49.6 | 34.0 | not measured |
| 0.12.7 | DCA, 120 candles | 90.6 | 63.1 | not measured |

The time still grows faster than the number of candles, because every record holds
the full state. Engines before 0.12.13 are much slower for the same reason, and
this release does not change that. These numbers are not a guarantee.

## Candidate validation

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
`51bb49fb0d3ee0d627a080f155d8d9bfdb5133e37365c92ff8320e8c06cb94f9`. The isolated
build, strict Twine validation and distribution/source checks passed. Hosted CI
and tag-triggered publication remain owner steps. See the
[validation record](execution-validation.md#patch-0127-candidate).

Reproduce candidate validation from this checkout:

```bash
.venv/bin/python -m pip install -e '.[dev]'
.venv/bin/python -m build
.venv/bin/python scripts/check_dist.py --require-artifacts
.venv/bin/python -m twine check --strict dist/*
./scripts/verify.sh
```

Keep only the current version in `dist/`. The hosted workflow rebuilds from the
tagged commit, so its artifact hashes can differ from the local candidate.

## Owner publication steps

1. Review the diff and confirm that `main` has not moved and `v0.12.7` is free.
   If the release happens on another day, change the date in `CHANGELOG.md` and
   `README.md`.

```bash
git status --short --branch
git fetch origin
git log --left-right --oneline origin/main...HEAD
git ls-remote --tags origin refs/tags/v0.12.7
git diff
```

2. Commit with DCO sign-off and push `main`.

```bash
git add AGENTS.md CHANGELOG.md README.md pyproject.toml agents_docs docs \
  src/koval_backtrader/spot_candles.py \
  src/koval_backtrader/spot_runner.py \
  src/koval_backtrader/spot_session.py \
  tests/test_spot_session.py
git diff --cached --check
git diff --cached --stat
git commit -s -m "Release koval-backtrader 0.12.7"
git push origin main
```

3. Wait until every CI job on that commit is green. If a repair is needed,
   commit and push it, then wait again. The run appears a few seconds after the
   push.

```bash
gh run watch --exit-status "$(gh run list --workflow CI --branch main --limit 10 \
  --json databaseId,headSha \
  --jq "map(select(.headSha==\"$(git rev-parse HEAD)\"))[0].databaseId")"
```

4. With a clean tree and `HEAD` at the green commit, push only this tag:

```bash
git tag -a v0.12.7 -m "koval-backtrader 0.12.7"
git push origin v0.12.7
```

5. Watch the Release workflow: verification, build, six installed-pair jobs,
   PyPI Trusted Publishing and GitHub release creation. Do not upload the local
   candidate by hand. If the upload succeeded but the GitHub release failed,
   inspect that job before retrying: PyPI filenames cannot be reused.

```bash
gh run watch --exit-status "$(gh run list --workflow Release --branch v0.12.7 \
  --limit 1 --json databaseId --jq '.[0].databaseId')"
```

6. Check the published version, files and hashes on PyPI.

```bash
python3 -m pip index versions koval-backtrader
gh release view v0.12.7
```

7. Change the opening of this guide to "Published", with the date and both links.

## Application adoption

Adopt the published artifacts, not the local candidate. Publication alone does
not update an application: its dependency pin, artifact locks and accepted
software identities must name adapter 0.12.7 together with the exact engine it
runs. Create new locks and acceptance from the published bytes and keep the old
ones intact. Archived runs, checkpoints and candidates retain their original
identity; do not relabel them. There is no need to rerun a backtest for its
numbers.
