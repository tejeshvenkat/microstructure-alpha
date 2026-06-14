"""Order-book signals: order-flow imbalance and friends.

The headline feature is **Order Flow Imbalance (OFI)** as defined by Cont,
Kukanov & Stoikov (2014), which is known to explain a large share of
short-horizon price moves.
"""
from __future__ import annotations

import numpy as np


def order_flow_imbalance(bid_px, bid_sz, ask_px, ask_sz) -> np.ndarray:
    """Per-step order-flow imbalance from best-quote snapshots.

    ``e_n = dW_bid - dW_ask`` where, comparing snapshot ``n`` to ``n-1``:

    * bid up   -> +q^b_n ; bid same -> q^b_n - q^b_{n-1} ; bid down -> -q^b_{n-1}
    * ask down -> +q^a_n ; ask same -> q^a_n - q^a_{n-1} ; ask up   -> -q^a_{n-1}

    A positive value reflects net buying pressure. Element 0 is 0 (no prior).
    """
    bid_px = np.asarray(bid_px, dtype=float)
    bid_sz = np.asarray(bid_sz, dtype=float)
    ask_px = np.asarray(ask_px, dtype=float)
    ask_sz = np.asarray(ask_sz, dtype=float)
    n = len(bid_px)
    e = np.zeros(n)
    for k in range(1, n):
        if bid_px[k] > bid_px[k - 1]:
            w_bid = bid_sz[k]
        elif bid_px[k] == bid_px[k - 1]:
            w_bid = bid_sz[k] - bid_sz[k - 1]
        else:
            w_bid = -bid_sz[k - 1]

        if ask_px[k] < ask_px[k - 1]:
            w_ask = ask_sz[k]
        elif ask_px[k] == ask_px[k - 1]:
            w_ask = ask_sz[k] - ask_sz[k - 1]
        else:
            w_ask = -ask_sz[k - 1]

        e[k] = w_bid - w_ask
    return e


def queue_imbalance(bid_sz, ask_sz) -> np.ndarray:
    """Best-level volume imbalance in [-1, 1]."""
    bid_sz = np.asarray(bid_sz, dtype=float)
    ask_sz = np.asarray(ask_sz, dtype=float)
    total = bid_sz + ask_sz
    out = np.zeros_like(total)
    nz = total > 0
    out[nz] = (bid_sz[nz] - ask_sz[nz]) / total[nz]
    return out


def microprice(bid_px, bid_sz, ask_px, ask_sz) -> np.ndarray:
    """Size-weighted micro-price series."""
    bid_px = np.asarray(bid_px, dtype=float)
    bid_sz = np.asarray(bid_sz, dtype=float)
    ask_px = np.asarray(ask_px, dtype=float)
    ask_sz = np.asarray(ask_sz, dtype=float)
    total = bid_sz + ask_sz
    out = (bid_px + ask_px) / 2.0  # fall back to mid where the book is empty
    nz = total > 0
    out[nz] = (bid_px[nz] * ask_sz[nz] + ask_px[nz] * bid_sz[nz]) / total[nz]
    return out
