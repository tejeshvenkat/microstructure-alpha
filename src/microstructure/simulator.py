"""A reduced-form best-quote order-flow simulator with a known ground truth.

A latent, persistent "pressure" process biases buy vs. sell order flow at the
best quotes. When a queue depletes, the price ticks in that direction. This
makes order-flow imbalance genuinely predictive of short-horizon price moves --
so a research pipeline *should* recover that, and (with ``pressure=0``) should
find nothing.

Returns a tidy DataFrame of best-quote snapshots so the signals in
:mod:`microstructure.signals` can be computed directly.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def simulate_lob(n_steps: int = 30000, seed: int = 0, pressure: float = 1.0,
                 base_size: float = 20.0, add_rate: float = 10.0,
                 trade_rate: float = 10.0, phi: float = 0.95) -> pd.DataFrame:
    """Simulate best-quote dynamics driven by latent order-flow pressure.

    Parameters
    ----------
    pressure:
        Strength of the latent signal. ``0`` gives pure noise (no predictability).
    add_rate, trade_rate:
        Baseline Poisson intensities for limit-order arrivals and market orders.
    phi:
        AR(1) persistence of the latent pressure (higher = more predictable).
    """
    rng = np.random.default_rng(seed)
    bid_px, ask_px = 10_000, 10_001  # one-tick spread
    bid_sz = ask_sz = base_size
    alpha = 0.0

    rows = np.empty((n_steps, 5))  # bid_px, bid_sz, ask_px, ask_sz, mid
    for t in range(n_steps):
        alpha = phi * alpha + np.sqrt(1 - phi * phi) * rng.standard_normal()
        tilt = np.tanh(pressure * alpha)  # in (-1, 1)

        # More buying when tilt > 0: market buys hit the ask, sells hit the bid.
        buy_mkt = rng.poisson(trade_rate * (1.0 + tilt))
        sell_mkt = rng.poisson(trade_rate * (1.0 - tilt))
        bid_add = rng.poisson(add_rate)
        ask_add = rng.poisson(add_rate)

        ask_sz += ask_add - buy_mkt
        bid_sz += bid_add - sell_mkt

        if ask_sz <= 0:               # ask consumed -> price ticks up
            bid_px += 1; ask_px += 1
            bid_sz = ask_sz = base_size
        elif bid_sz <= 0:             # bid consumed -> price ticks down
            bid_px -= 1; ask_px -= 1
            bid_sz = ask_sz = base_size

        rows[t] = (bid_px, bid_sz, ask_px, ask_sz, (bid_px + ask_px) / 2.0)

    return pd.DataFrame(rows, columns=["bid_px", "bid_sz", "ask_px", "ask_sz", "mid"])
