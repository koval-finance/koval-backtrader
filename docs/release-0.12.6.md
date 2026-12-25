# Release 0.12.6

Published 2026-12-25 on [PyPI](https://pypi.org/project/koval-backtrader/0.12.6/)
and [GitHub](https://github.com/koval-finance/koval-backtrader/releases/tag/v0.12.6).
The validation and publication sections below record how the release was prepared.

## Contents and compatibility

An entry larger than the volume limit is filled in parts over several candles.
After each part the broker checks whether the fill already lies beyond the
bracket. It used the average price of all parts; it now uses the price of the
part that was just filled, as the paper broker does.

- A trailing stop above the average entry price no longer sells at the market
  reference on a candle that never reached the stop.
- A part below a moved target no longer takes profit because the average is
  above that target.
- A later part that itself fills beyond the stop or target is closed at once,
  as a first part already was.

Results change only for `ohlcv_realistic_v2` runs with an entry filled in parts.
The main case is a trailing stop. Without one, a result can change when the
target was moved, when protection activation is delayed, or when an earlier part
filled beyond the bracket and no volume was left to close it. Entries filled at
once, `ohlcv_fixed_v1`, `legacy_v1` and native Spot Grid/DCA are unaffected.

The engine range remains `>=0.12.7,<0.13.0`. Runtime dependencies, result
fields, events and the engine protocol are unchanged.

### Known limit, unchanged

The risk budget for later parts treats the distance between the average entry
and the stop as risk even when a trailing stop has locked in a profit. Later
parts can therefore be smaller than requested. The paper broker sizes them the
same way, so a change would have to be made in both packages.

## Candidate validation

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

No tests failed or skipped. The isolated build, strict Twine validation and
distribution/source checks passed. Only Python 3.13 was executed locally; hosted
Python 3.11/3.12/3.13 CI and tag-triggered publication remain owner steps. See
the [validation record](execution-validation.md#patch-0126-candidate).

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

1. Review the diff and confirm that `main` has not moved and `v0.12.6` is free.

```bash
git status --short --branch
git fetch origin
git log --left-right --oneline origin/main...HEAD
git ls-remote --tags origin refs/tags/v0.12.6
git diff
```

2. Commit with DCO sign-off and push `main`.

```bash
git add CHANGELOG.md README.md pyproject.toml agents_docs docs \
  src/koval_backtrader/realistic_broker.py \
  tests/test_partial_entry_trailing_stop.py
git diff --cached --check
git diff --cached --stat
git commit -s -m "Release koval-backtrader 0.12.6"
git push origin main
```

3. Wait until every CI job on that commit is green. If a repair is needed,
   commit and push it, then wait again.
4. With a clean tree and `HEAD` at the green commit, push only this tag:

```bash
git tag -a v0.12.6 -m "koval-backtrader 0.12.6"
git push origin v0.12.6
```

5. Watch the Release workflow: verification, build, four installed-pair jobs,
   PyPI Trusted Publishing and GitHub release creation. Do not upload the local
   candidate by hand. If the upload succeeded but the GitHub release failed,
   inspect that job before retrying: PyPI filenames cannot be reused.
6. Check the published version, files and hashes on PyPI.

## Application adoption

Adopt the published artifacts, not the local candidate. Publication alone does
not update an application: its dependency pin, artifact locks and accepted
software identities must name adapter 0.12.6 together with the exact engine it
runs. Create new locks and acceptance from the published bytes and keep the old
ones intact. Archived runs, checkpoints and candidates retain their original
identity; do not relabel them. Rerun affected backtests to get new results.
