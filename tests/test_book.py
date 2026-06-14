import pytest

from microstructure.book import LimitOrderBook


def test_add_and_best_quotes():
    b = LimitOrderBook()
    b.add_limit("bid", 99, 10)
    b.add_limit("bid", 98, 5)
    b.add_limit("ask", 101, 8)
    b.add_limit("ask", 102, 4)
    assert b.best_bid() == 99
    assert b.best_ask() == 101
    assert b.best_bid_size() == 10
    assert b.best_ask_size() == 8
    assert b.mid() == 100.0
    assert b.spread() == 2


def test_imbalance_and_microprice():
    b = LimitOrderBook()
    b.add_limit("bid", 100, 30)
    b.add_limit("ask", 101, 10)
    assert b.imbalance() == pytest.approx((30 - 10) / 40)
    assert b.microprice() == pytest.approx((100 * 10 + 101 * 30) / 40)  # leans up


def test_cancel_removes_empty_level():
    b = LimitOrderBook()
    b.add_limit("bid", 100, 10)
    b.cancel("bid", 100, 10)
    assert b.best_bid() is None


def test_market_order_walks_the_book():
    b = LimitOrderBook()
    b.add_limit("ask", 101, 5)
    b.add_limit("ask", 102, 5)
    filled = b.market_order("buy", 7)
    assert filled == 7
    assert b.best_ask() == 102
    assert b.best_ask_size() == 3  # 5@101 fully taken, 2@102 taken


def test_market_order_partial_fill_when_thin():
    b = LimitOrderBook()
    b.add_limit("ask", 101, 3)
    filled = b.market_order("buy", 10)
    assert filled == 3
    assert b.best_ask() is None


def test_empty_book_quotes_are_none():
    b = LimitOrderBook()
    assert b.mid() is None
    assert b.spread() is None
    assert b.imbalance() == 0.0
