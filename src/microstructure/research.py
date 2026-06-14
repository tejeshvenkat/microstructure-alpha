"""Turn order-book snapshots into a tested short-horizon prediction.

Computes order-flow imbalance, measures its price impact (a parameter-free
linear regression of next-tick mid change on OFI), and evaluates a simple
OFI-driven strategy with the leakage-free ``signal-backtester``.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from backtester import metrics, stats
from backtester.engine import run_backtest

from .signals import order_flow_imbalance, queue_imbalance


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """OFI and queue-imbalance features aligned to the snapshot index."""
    ofi = order_flow_imbalance(df["bid_px"], df["bid_sz"], df["ask_px"], df["ask_sz"])
    qi = queue_imbalance(df["bid_sz"], df["ask_sz"])
    return pd.DataFrame({"ofi": ofi, "queue_imbalance": qi})


def price_impact(df: pd.DataFrame) -> dict:
    """Linear price impact of OFI: regress next-tick mid change on OFI.

    Returns the slope ``beta`` (price move per unit OFI) and the R^2. OFI has no
    fitted parameters as a signal, so this is a clean, leakage-free diagnostic.
    """
    ofi = order_flow_imbalance(df["bid_px"], df["bid_sz"], df["ask_px"], df["ask_sz"])
    d_mid_next = df["mid"].diff().shift(-1).to_numpy()
    mask = ~np.isnan(d_mid_next)
    x, y = ofi[mask], d_mid_next[mask]
    denom = float(x @ x)
    beta = float(x @ y) / denom if denom > 0 else 0.0
    resid = y - beta * x
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    return {"beta": beta, "r2": r2, "n": int(mask.sum())}


def evaluate(df: pd.DataFrame, horizon: int = 10, cost_bps: float = 0.0,
             n_trials: int = 1) -> dict:
    """Score OFI as a predictor of short-horizon mid returns."""
    ofi = pd.Series(order_flow_imbalance(df["bid_px"], df["bid_sz"],
                                         df["ask_px"], df["ask_sz"]))
    returns = df["mid"].pct_change().fillna(0.0).reset_index(drop=True)

    oos_ic = metrics.forward_ic(ofi, returns, horizon=horizon)
    res = run_backtest(ofi, returns, cost_bps=cost_bps, position="sign")
    summary = res.summary()
    return {
        "oos_ic": oos_ic,
        "sharpe": summary["sharpe"],
        "max_drawdown": summary["max_drawdown"],
        "dsr": stats.deflated_sharpe_ratio(res.returns, sr_variance=0.5 / 252,
                                           n_trials=n_trials),
        **price_impact(df),
    }
