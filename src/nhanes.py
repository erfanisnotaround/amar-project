"""NHANES 2021-2023 data rules: loading, merging, cleaning, analysis population.

Every notebook (all 5 phases) imports from here, so each rule lives in one place.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pyreadstat

# Project root = the folder above src/. Built from this file's location,
# so it works from the root, from notebooks/, or anywhere else.
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

# Codes that mean "refused" (7, 77, 777) or "don't know" (9, 99, 999).
SPECIAL_CODES = {
    "DMDEDUC2": [7, 9],
    "DMDMARTZ": [77, 99],
    "ALQ111": [7, 9],
    "ALQ121": [77, 99],
    "ALQ130": [777, 999],
    "ALQ142": [77, 99],
}

# Extra alcohol questions we do not use (decided in Step 1).
DROP_COLS = ["ALQ170", "ALQ280", "ALQ151", "ALQ270"]

# ALQ121 code -> drinking days per year (mid-point of each answer).
DAYS_PER_YEAR = {0: 0, 1: 365, 2: 286, 3: 182, 4: 104, 5: 52,
                 6: 30, 7: 12, 8: 9, 9: 4.5, 10: 1.5}

DRINK_BINS = [-1, 0, 12, 52, 366]
# Not "None": pd.read_csv reads the text "None" as missing.
DRINK_LABELS = ["Non-drinker", "≤1 per month", "≤1 per week", "2+ per week"]

# Code -> label, from the DEMO_L codebook (CDC).
EDUC_LABELS = {1: "Less than 9th grade", 2: "9-11th grade",
               3: "High school / GED", 4: "Some college / AA",
               5: "College graduate+"}
MARITAL_LABELS = {1: "Married / with partner",
                  2: "Widowed / divorced / separated", 3: "Never married"}

# --- Phase 2: thresholds that define our events -------------------
HIGH_HDL = 60                  # mg/dL: the level doctors call "protective"
LOW_HDL_MALE = 40              # mg/dL: "low" for men
LOW_HDL_FEMALE = 50            # mg/dL: "low" for women (the bar is higher)
HEAVY_WEEKLY_CODES = range(1, 6)   # ALQ142 runs backwards: 1 = every day ... 10 = 1-2/yr


def load_raw():
    """Read the 3 raw NHANES files. Returns (demo, alq, hdl).

    pyreadstat, not pd.read_sas: read_sas turns 0 into 5.4e-79.
    encoding="latin1": DEMO_L labels have byte 0x92, which crashes UTF-8.
    """
    demo, _ = pyreadstat.read_xport(RAW / "DEMO_L.xpt", encoding="latin1")
    alq, _ = pyreadstat.read_xport(RAW / "ALQ_L.xpt", encoding="latin1")
    hdl, _ = pyreadstat.read_xport(RAW / "HDL_L.xpt", encoding="latin1")
    return demo, alq, hdl


def merge_files(demo, alq, hdl):
    """Left-merge DEMO <- ALQ <- HDL on SEQN. One row per person (11,933).

    Left, so nobody is dropped here. Every drop happens in analysis_population().
    """
    df = (demo
          .merge(alq, on="SEQN", how="left", validate="one_to_one")
          .merge(hdl, on="SEQN", how="left", validate="one_to_one"))
    assert df["SEQN"].is_unique, "duplicate SEQN after merge"
    return df


def clean(df):
    """Special codes -> NaN, fill the skip pattern, drop unused alcohol columns."""
    df = df.copy()
    for col, codes in SPECIAL_CODES.items():
        df[col] = df[col].replace(codes, np.nan)

    # Skip pattern: these questions were not asked, but we know the answer is 0.
    df.loc[df["ALQ111"] == 2, ["ALQ121", "ALQ130"]] = 0  # never drank
    df.loc[df["ALQ121"] == 0, ["ALQ130", "ALQ142"]] = 0  # no drink in the past year

    return df.drop(columns=DROP_COLS)


def add_variables(df):
    """Add days_per_year, drinks_per_year, drink_group, sex, educ and marital.
    Run after clean()."""
    df = df.copy()
    df["days_per_year"] = df["ALQ121"].map(DAYS_PER_YEAR)
    df["drinks_per_year"] = df["days_per_year"] * df["ALQ130"]
    df["drink_group"] = pd.cut(df["days_per_year"], DRINK_BINS, labels=DRINK_LABELS)
    df["sex"] = df["RIAGENDR"].map({1: "Male", 2: "Female"})
    df["educ"] = pd.Categorical(df["DMDEDUC2"].map(EDUC_LABELS),
                                categories=list(EDUC_LABELS.values()), ordered=True)
    df["marital"] = pd.Categorical(df["DMDMARTZ"].map(MARITAL_LABELS),
                                   categories=list(MARITAL_LABELS.values()))
    return df


def add_events(df):
    """Phase 2 events: yes/no columns built from the Phase 1 variables.

    One rule per event, in one place. Notebook 03 and every later phase
    import this, so the definition can never drift.
    """
    df = df.copy()
    df["high_hdl"] = df["LBDHDD"] >= HIGH_HDL
    df["low_hdl"] = np.where(df["sex"] == "Male",
                             df["LBDHDD"] < LOW_HDL_MALE,
                             df["LBDHDD"] < LOW_HDL_FEMALE)
    df["heavy_weekly"] = df["ALQ142"].isin(HEAVY_WEEKLY_CODES)
    df["regular_drinker"] = df["drink_group"] == "2+ per week"
    return df


def analysis_population(df):
    """Apply the inclusion rules one by one. Returns (pop, flow).

    Run on the cleaned data: the skip pattern sets ALQ121 = 0 for never-drinkers.
    On raw data they would be dropped at the last rule (4,367 instead of 4,776).
    """
    rules = [
        ("Age 20+", lambda d: d["RIDAGEYR"] >= 20),
        ("Had the MEC exam", lambda d: d["RIDSTATR"] == 2),
        ("Has HDL", lambda d: d["LBDHDD"].notna()),
        ("Has an alcohol answer", lambda d: d["ALQ121"].notna()),
    ]
    rows = [("All people (merged)", len(df))]
    for name, keep in rules:
        df = df[keep(df)]
        rows.append((name, len(df)))

    flow = pd.DataFrame(rows, columns=["step", "n"])
    flow["dropped"] = -flow["n"].diff()
    return df, flow


def load_clean():
    """Read the Phase 1 analysis population (saved by notebook 01).

    A CSV stores only text, so the ordered categories are restored here.
    """
    df = pd.read_csv(PROCESSED / "phase1_clean.csv")
    df["drink_group"] = pd.Categorical(df["drink_group"],
                                       categories=DRINK_LABELS, ordered=True)
    df["educ"] = pd.Categorical(df["educ"],
                                categories=list(EDUC_LABELS.values()), ordered=True)
    df["marital"] = pd.Categorical(df["marital"],
                                   categories=list(MARITAL_LABELS.values()))
    return df
