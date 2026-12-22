from pathlib import Path

import numpy as np
import pandas as pd
import pyreadstat

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

SPECIAL_CODES = {
    "DMDEDUC2": [7, 9],
    "DMDMARTZ": [77, 99],
    "ALQ111": [7, 9],
    "ALQ121": [77, 99],
    "ALQ130": [777, 999],
    "ALQ142": [77, 99],
}

DROP_COLS = ["ALQ170", "ALQ280", "ALQ151", "ALQ270"]

DAYS_PER_YEAR = {0: 0, 1: 365, 2: 286, 3: 182, 4: 104, 5: 52,
                 6: 30, 7: 12, 8: 9, 9: 4.5, 10: 1.5}

DRINK_BINS = [-1, 0, 12, 52, 366]
DRINK_LABELS = ["Non-drinker", "≤1 per month", "≤1 per week", "2+ per week"]

EDUC_LABELS = {1: "Less than 9th grade", 2: "9-11th grade",
               3: "High school / GED", 4: "Some college / AA",
               5: "College graduate+"}
MARITAL_LABELS = {1: "Married / with partner",
                  2: "Widowed / divorced / separated", 3: "Never married"}

HIGH_HDL = 60
LOW_HDL_MALE = 40
LOW_HDL_FEMALE = 50
HEAVY_WEEKLY_CODES = range(1, 6)


def load_raw():
    demo, _ = pyreadstat.read_xport(RAW / "DEMO_L.xpt", encoding="latin1")
    alq, _ = pyreadstat.read_xport(RAW / "ALQ_L.xpt", encoding="latin1")
    hdl, _ = pyreadstat.read_xport(RAW / "HDL_L.xpt", encoding="latin1")
    return demo, alq, hdl


def merge_files(demo, alq, hdl):
    df = (demo
          .merge(alq, on="SEQN", how="left", validate="one_to_one")
          .merge(hdl, on="SEQN", how="left", validate="one_to_one"))
    assert df["SEQN"].is_unique, "duplicate SEQN after merge"
    return df


def clean(df):
    df = df.copy()
    for col, codes in SPECIAL_CODES.items():
        df[col] = df[col].replace(codes, np.nan)

    df.loc[df["ALQ111"] == 2, ["ALQ121", "ALQ130"]] = 0
    df.loc[df["ALQ121"] == 0, ["ALQ130", "ALQ142"]] = 0

    return df.drop(columns=DROP_COLS)


def add_variables(df):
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
    df = df.copy()
    df["high_hdl"] = df["LBDHDD"] >= HIGH_HDL
    df["low_hdl"] = np.where(df["sex"] == "Male",
                             df["LBDHDD"] < LOW_HDL_MALE,
                             df["LBDHDD"] < LOW_HDL_FEMALE)
    df["heavy_weekly"] = df["ALQ142"].isin(HEAVY_WEEKLY_CODES)
    df["regular_drinker"] = df["drink_group"] == "2+ per week"
    return df


def analysis_population(df):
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
    df = pd.read_csv(PROCESSED / "phase1_clean.csv")
    df["drink_group"] = pd.Categorical(df["drink_group"],
                                       categories=DRINK_LABELS, ordered=True)
    df["educ"] = pd.Categorical(df["educ"],
                                categories=list(EDUC_LABELS.values()), ordered=True)
    df["marital"] = pd.Categorical(df["marital"],
                                   categories=list(MARITAL_LABELS.values()))
    return df
