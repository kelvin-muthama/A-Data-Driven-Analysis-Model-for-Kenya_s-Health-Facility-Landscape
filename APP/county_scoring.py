"""County access scores for the performance page.

Three dimensions, each measuring something different:

* Access          - facilities per 10,000 people
* Referral        - KEPH level 4+ facilities (hospitals) per 100,000 people
* Geographic reach - facilities per 1,000 km2 of land area

Each metric is converted to a 0-100 percentile rank across counties (lowest
county = 0, highest = 100), so no arbitrary caps are needed and one outlier
(e.g. Nairobi's density) cannot flatten everyone else. The composite is the
weighted mean of the three scores. Scores are therefore *relative*: they rank
counties against each other and do not say whether any county meets a standard.
"""
import pandas as pd

from county_utils import keph_number, normalize_county

DIMENSIONS = {
    "Access Score": "Facilities per 10k",
    "Referral Score": "KEPH 4+ per 100k",
    "Reach Score": "Facilities per 1,000 km²",
}
DEFAULT_WEIGHTS = {"Access Score": 40, "Referral Score": 40, "Reach Score": 20}


def percentile_score(series: pd.Series) -> pd.Series:
    """Rank a metric to 0-100 (ties share their average rank)."""
    if len(series) < 2:
        return pd.Series(50.0, index=series.index)
    ranks = series.rank(method="average")
    return (ranks - 1) / (len(series) - 1) * 100


def compute_county_scores(facilities, population, county_col="County",
                          level_col="Keph Level", weights=None) -> pd.DataFrame:
    """Return one row per county with metrics, dimension scores and composite.

    Counties with no matching population row are dropped (they cannot be
    scored); the dropped names are available as ``result.attrs['unmatched']``.
    """
    weights = weights or DEFAULT_WEIGHTS
    total_weight = sum(weights.values())
    if total_weight <= 0:
        raise ValueError("At least one weight must be above zero.")

    fac = facilities.copy()
    fac["_key"] = fac[county_col].map(normalize_county)
    fac["_level"] = fac[level_col].map(keph_number)
    fac = fac[fac["_key"] != ""]

    grouped = fac.groupby("_key").agg(
        County=(county_col, "first"),
        Facilities=("_key", "size"),
        **{"KEPH 4+ facilities": ("_level", lambda s: int((s >= 4).sum()))},
    )

    pop = population.copy()
    pop["_key"] = pop["County"].map(normalize_county)
    pop = pop.drop_duplicates("_key").set_index("_key")[["Total", "LandArea"]]
    pop.columns = ["Population", "Land area km²"]

    table = grouped.join(pop, how="left")
    unmatched = sorted(table.loc[table["Population"].isna(), "County"])
    table = table.dropna(subset=["Population", "Land area km²"])
    table = table[(table["Population"] > 0) & (table["Land area km²"] > 0)]

    table["Facilities per 10k"] = table["Facilities"] / table["Population"] * 1e4
    table["KEPH 4+ per 100k"] = table["KEPH 4+ facilities"] / table["Population"] * 1e5
    table["Facilities per 1,000 km²"] = table["Facilities"] / table["Land area km²"] * 1e3

    for score, metric in DIMENSIONS.items():
        table[score] = percentile_score(table[metric])

    table["Composite Score"] = sum(
        table[score] * weights.get(score, 0) for score in DIMENSIONS
    ) / total_weight

    table = table.reset_index(drop=True)
    table.attrs["unmatched"] = unmatched
    return table
