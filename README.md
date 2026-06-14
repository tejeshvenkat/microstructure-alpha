# microstructure-alpha

![python](https://img.shields.io/badge/python-3.10%2B-blue)
![tests](https://img.shields.io/badge/tests-19%20passing-brightgreen)
![deps](https://img.shields.io/badge/deps-numpy%20%C2%B7%20pandas-orange)
![evaluated-with](https://img.shields.io/badge/evaluated%20with-signal--backtester-blueviolet)

**Short-horizon price prediction from the order book, driven by Order Flow Imbalance.**

When one side of the book is drained faster than it refills, the price is about
to move. **Order Flow Imbalance (OFI)** (Cont, Kukanov & Stoikov, 2014) captures
that pressure and is known to explain a large share of next-tick price changes.
This project builds a limit order book with a *known* ground truth, computes OFI,
and shows it predicts short-horizon returns — scored with the leakage-free
[`signal-backtester`](https://github.com/tejeshvenkat/signal-backtester).

---

## Highlights

- **A working order book** — aggregated price levels, market-order matching that
  walks the book, best quotes, micro-price and volume imbalance.
- **Order Flow Imbalance** — the exact Cont-Kukanov-Stoikov definition, pinned
  down by hand-worked unit tests.
- **A controllable simulator** — best-quote dynamics driven by a latent,
  persistent order-flow pressure; the price ticks when a queue depletes.
- **Honest evaluation** — OFI's price impact and an OFI strategy are scored
  out-of-sample, including a pressure-off control that *should* show nothing.

## Quickstart

```bash
python -m pip install -e ../signal-backtester   # dependency (sibling repo)
python -m pip install -e ".[dev]"
pytest                              # 19 tests
python examples/demo.py            # OFI predicts moves with signal, not without
```

```python
from microstructure import simulate_lob, evaluate, order_flow_imbalance

df = simulate_lob(pressure=1.0)
print(evaluate(df, horizon=10))     # oos_ic, sharpe, price-impact beta & R^2
```

## Results (`python examples/demo.py`)

With a latent order-flow signal, OFI is strongly predictive; switch the signal
off and only a weak mechanical floor remains:

| | Latent signal | No-signal control |
|---|---|---|
| OFI price-impact β (R²) | 0.011 (**0.159**) | ≈ 0 (0.002) |
| OFI → 10-tick rank IC | **+0.728** | +0.066 |
| OFI strategy Sharpe | +7.40 | +0.65 |

An R² of ~0.16 for next-tick moves is in line with the empirical OFI literature.

## Architecture

| Module | Responsibility |
|---|---|
| `book.py` | `LimitOrderBook`: levels, matching, best quotes, micro-price, imbalance |
| `signals.py` | `order_flow_imbalance` (CKS), `queue_imbalance`, `microprice` |
| `simulator.py` | best-quote LOB driven by latent AR(1) order-flow pressure |
| `research.py` | OFI price-impact regression + backtested OFI strategy |

## What the tests prove

- **The book is correct** — order entry, cancels, market orders walking the book,
  best quotes, imbalance and micro-price (`test_book.py`).
- **OFI matches the definition** — hand-worked price-up / down / unchanged
  transitions give the expected OFI (`test_signals.py`).
- **The simulator is valid** — bid < ask and positive sizes always, prices move,
  runs are reproducible (`test_simulator.py`).
- **OFI predicts** — with latent pressure, IC > 0.5, positive price-impact β and
  R² > 5%; far weaker without it (`test_research.py`).

## Caveat

The simulator is a controllable reduced-form model, not a replay of real exchange
data — it exists to demonstrate the signal machinery against a known ground
truth. The OFI definition and the evaluation transfer directly to real L1/L2 feeds.

## Part of a four-project quant-research suite

1. [signal-backtester](https://github.com/tejeshvenkat/signal-backtester) — leakage-free backtesting & evaluation core.
2. [ml-alpha-pipeline](https://github.com/tejeshvenkat/ml-alpha-pipeline) — ML signal research on top of it.
3. [numerics-from-scratch](https://github.com/tejeshvenkat/numerics-from-scratch) — linear algebra / optimisation / ODE-SDE by hand.
4. [microstructure-alpha](https://github.com/tejeshvenkat/microstructure-alpha) — this repo: order-flow-imbalance prediction.

## References

- Cont, Kukanov & Stoikov, *The Price Impact of Order Book Events* (2014).
