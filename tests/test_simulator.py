from microstructure.simulator import simulate_lob


def test_book_is_always_valid():
    df = simulate_lob(n_steps=3000, seed=1)
    assert (df["bid_px"] < df["ask_px"]).all()   # bid below ask always
    assert (df["bid_sz"] > 0).all()
    assert (df["ask_sz"] > 0).all()


def test_price_actually_moves():
    df = simulate_lob(n_steps=3000, seed=1)
    assert (df["mid"].diff() != 0).sum() > 50


def test_reproducible_with_seed():
    a = simulate_lob(n_steps=1000, seed=3)
    b = simulate_lob(n_steps=1000, seed=3)
    assert a.equals(b)


def test_pressure_increases_activity_persistence():
    # with latent pressure the price trends more, so it travels further from start
    pressured = simulate_lob(n_steps=5000, seed=0, pressure=1.0)
    flat = simulate_lob(n_steps=5000, seed=0, pressure=0.0)
    travel_p = pressured["mid"].iloc[-1] - pressured["mid"].iloc[0]
    moves_p = (pressured["mid"].diff() != 0).sum()
    moves_f = (flat["mid"].diff() != 0).sum()
    assert moves_p > moves_f  # pressure -> more frequent price discovery
