# microstructure-alpha — project guide

Order-flow-imbalance microstructure signals, evaluated with the
`signal-backtester` package.

## Commands
- Run tests: `pytest`
- Run the demo: `python examples/demo.py`
- Install: `python -m pip install -e ../signal-backtester` then
  `python -m pip install -e ".[dev]"`

`conftest.py` adds the sibling `signal-backtester/src` to `sys.path` if the
package is not installed, so tests run out of the box.

## Stack
- Python 3.10+, numpy, pandas. Evaluation via `signal-backtester`.

## Non-negotiable rules
- **OFI follows the Cont-Kukanov-Stoikov definition.** The hand-worked
  transition tests pin it down; keep them green.
- **Evaluation is leakage-free** (forward IC, lagged positions) via the
  backtester — never score OFI against the contemporaneous move.
- The simulator must keep a valid book: bid < ask, positive sizes.

## Conventions
- Snapshots are best-quote arrays: bid_px, bid_sz, ask_px, ask_sz, mid.
- `simulate_lob(pressure=0)` is the honest no-signal control used in tests.

## Style
- Type hints, concise docstrings, `from __future__ import annotations`.
