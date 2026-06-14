from microstructure.research import evaluate, price_impact
from microstructure.simulator import simulate_lob


def test_ofi_predicts_short_horizon_returns():
    ev = evaluate(simulate_lob(seed=0, pressure=1.0), horizon=10)
    assert ev["oos_ic"] > 0.5
    assert ev["sharpe"] > 2.0


def test_ofi_price_impact_is_positive_and_meaningful():
    pi = price_impact(simulate_lob(seed=0, pressure=1.0))
    assert pi["beta"] > 0.0     # net buying pushes the price up
    assert pi["r2"] > 0.05      # OFI explains a real share of next-tick moves


def test_no_latent_signal_is_much_weaker():
    sig = evaluate(simulate_lob(seed=0, pressure=1.0), horizon=10)["oos_ic"]
    noise = evaluate(simulate_lob(seed=0, pressure=0.0), horizon=10)["oos_ic"]
    assert noise < 0.2
    assert sig > 3.0 * noise
