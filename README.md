# microstructure-alpha

Short-horizon price prediction from the order book. The headline feature is
**Order Flow Imbalance (OFI)** (Cont, Kukanov & Stoikov, 2014), which is known to
explain a large share of next-tick price moves. This project simulates a limit
order book with a *known* ground truth, computes OFI, and shows it predicts
short-horizon returns — evaluated with the leakage-free
[`signal-backtester`](../signal-backtester).

## What's inside

| Module | Contents |
|---|---|
| `book.py` | `LimitOrderBook`: aggregated price-level book with market-order matching, best quotes, micro-price, imbalance |
| `signals.py` | `order_flow_imbalance` (CKS), `queue_imbalance`, `microprice` |
| `simulator.py` | `simulate_lob`: best-quote dynamics driven by a latent, persistent order-flow pressure (price ticks when a queue depletes) |
| `research.py` | OFI price-impact regression and a backtested OFI strategy |

## Headline result (`python examples/demo.py`)

On simulated data with a latent order-flow signal, OFI is strongly predictive;
turn the signal off and only a weak mechanical floor remains:

```
=== Latent order-flow signal (pressure=1.0) ===
  OFI price-impact beta : 0.0110  (R^2 0.159)
  OFI -> 10-tick rank IC: +0.728
  OFI strategy Sharpe   : +7.40
=== No latent signal (control) (pressure=0.0) ===
  OFI -> 10-tick rank IC: +0.066
```

The R² of ~0.16 for next-tick moves is in line with the empirical OFI literature.

## Install / run

```bash
python -m pip install -e ../signal-backtester   # dependency (sibling repo)
python -m pip install -e ".[dev]"
pytest
python examples/demo.py
```

`conftest.py` adds the sibling `signal-backtester/src` to the path if the package
is not installed, so tests run out of the box.

## What the tests prove

- `test_book.py` — order entry, cancels, market orders walking the book, best
  quotes, imbalance and micro-price.
- `test_signals.py` — OFI matches the CKS definition on hand-worked transitions
  (price up/down/unchanged).
- `test_simulator.py` — the book is always valid (bid < ask, positive sizes),
  prices actually move, runs are reproducible.
- `test_research.py` — OFI predicts short-horizon returns with latent pressure
  (IC > 0.5, positive price-impact β, R² > 5%) and is far weaker without it.

## Caveat

The simulator is a controllable reduced-form model, not a replay of real
exchange data — it exists to demonstrate the signal machinery against a known
ground truth. The OFI definition and evaluation transfer directly to real L1/L2
feeds.
