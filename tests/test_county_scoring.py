"""Run with: python tests/test_county_scoring.py (from the repo root)."""
import glob
import os
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "APP"))

from county_scoring import compute_county_scores, percentile_score  # noqa: E402
from county_utils import keph_label, keph_number, normalize_county  # noqa: E402


def test_percentile_score():
    s = percentile_score(pd.Series([5, 1, 3]))
    assert s.tolist() == [100.0, 0.0, 50.0]
    assert percentile_score(pd.Series([2, 2, 2])).nunique() == 1  # ties are equal


def test_keph_parsing():
    assert [keph_number(v) for v in ("LEVEL 3A", "LEVEL 6B", "Level 2", None, "x")] == [3, 6, 2, None, None]
    assert keph_label("LEVEL 4B") == "Level 4" and keph_label("n/a") == "Unknown"


def test_toy_scoring():
    fac = pd.DataFrame({
        "County": ["A", "A", "A", "B", "C", "C"],
        "Keph Level": ["LEVEL 2", "LEVEL 4", "LEVEL 5", "LEVEL 2", "LEVEL 3A", "LEVEL 2"],
    })
    pop = pd.DataFrame({"County": ["A", "B", "C", "D"], "Total": [10000, 20000, 10000, 5000],
                        "LandArea": [10, 100, 1000, 10]})
    out = compute_county_scores(fac, pop).set_index("County")
    assert out.loc["A", "KEPH 4+ facilities"] == 2
    assert abs(out.loc["A", "Facilities per 10k"] - 3) < 1e-9
    assert out["Composite Score"].between(0, 100).all()
    assert out["Composite Score"].idxmax() == "A" and "D" not in out.index  # D has no facilities


def test_real_data():
    files = glob.glob(os.path.join(ROOT, "APP", "CLEANED DATA (CSV)", "GEOCODED", "*.csv"))
    fac = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    pop = pd.read_csv(os.path.join(ROOT, "APP", "CLEANED DATA (CSV)", "POPULATION DATA.csv"))
    out = compute_county_scores(fac, pop)
    assert len(out) == 47 and out.attrs["unmatched"] == []
    assert out["Composite Score"].between(0, 100).all()
    assert out["Facilities"].sum() == 6280
    for score in ("Access Score", "Referral Score", "Reach Score"):
        assert out[score].min() == 0 and out[score].max() == 100
    murang = out[out["County"].map(normalize_county) == "MURANGA"]
    assert len(murang) == 1 and murang["Facilities per 10k"].iloc[0] > 0


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
