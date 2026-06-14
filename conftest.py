"""Test bootstrap: fall back to a sibling signal-backtester checkout if needed."""
import sys
from pathlib import Path

try:
    import backtester  # noqa: F401
except ImportError:
    sibling = Path(__file__).resolve().parent.parent / "signal-backtester" / "src"
    if sibling.exists():
        sys.path.insert(0, str(sibling))
