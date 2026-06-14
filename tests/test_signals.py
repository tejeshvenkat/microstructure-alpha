import pytest

from microstructure.signals import microprice, order_flow_imbalance, queue_imbalance


def test_ofi_zero_for_first_element():
    e = order_flow_imbalance([100], [10], [101], [10])
    assert e[0] == 0.0


def test_ofi_constant_prices():
    # prices unchanged: OFI = d(bid_size) - d(ask_size) = (+5) - (-3) = 8
    e = order_flow_imbalance([100, 100], [10, 15], [101, 101], [10, 7])
    assert e[1] == pytest.approx(8.0)


def test_ofi_price_up_uses_correct_terms():
    # bid up -> +q^b_n (=12); ask up -> -q^a_{n-1} (=-10); e = 12 - (-10) = 22
    e = order_flow_imbalance([100, 101], [10, 12], [101, 102], [10, 8])
    assert e[1] == pytest.approx(22.0)


def test_ofi_price_down_uses_correct_terms():
    # bid down -> -q^b_{n-1} (=-10); ask down -> +q^a_n (=7); e = -10 - 7 = -17
    e = order_flow_imbalance([100, 99], [10, 6], [101, 100], [10, 7])
    assert e[1] == pytest.approx(-17.0)


def test_queue_imbalance():
    qi = queue_imbalance([30, 0], [10, 0])
    assert qi[0] == pytest.approx(0.5)
    assert qi[1] == 0.0  # empty -> defined as 0


def test_microprice_leans_to_thin_side():
    mp = microprice([100], [30], [101], [10])
    # heavy bid -> price pulled toward the ask
    assert mp[0] == pytest.approx((100 * 10 + 101 * 30) / 40)
    assert mp[0] > 100.5
