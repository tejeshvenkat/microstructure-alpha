"""Demo: order-flow imbalance predicts short-horizon price moves.

Run from the project root with:  python examples/demo.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from microstructure.research import evaluate  # noqa: E402
from microstructure.simulator import simulate_lob  # noqa: E402


def report(name: str, pressure: float) -> None:
    df = simulate_lob(seed=0, pressure=pressure)
    moves = int((df["mid"].diff() != 0).sum())
    ev = evaluate(df, horizon=10)
    print(f"=== {name} (pressure={pressure}) ===")
    print(f"  price moves           : {moves}")
    print(f"  OFI price-impact beta : {ev['beta']:.4f}  (R^2 {ev['r2']:.3f})")
    print(f"  OFI -> 10-tick rank IC: {ev['oos_ic']:+.3f}")
    print(f"  OFI strategy Sharpe   : {ev['sharpe']:+.2f}")
    print()


def main() -> None:
    report("Latent order-flow signal", pressure=1.0)
    report("No latent signal (control)", pressure=0.0)
    print("With latent pressure, OFI strongly predicts the next moves; without it,")
    print("only the weak mechanical floor remains. Same code, honest separation.")


if __name__ == "__main__":
    main()
