"""Turns the open files of Stachl et al. (2020) into data/x.npz (features) and data/people.csv (targets, gender, study)."""
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr

DATA = Path(__file__).resolve().parent / "data"
FACTORS = ["O", "C", "E", "A", "ES"]
N_SELF_REPORT = 38  # age, gender, education, 5 factors and 30 facets are the last columns


def main():
    table = pyreadr.read_r(str(DATA / "clusterdata.RDS"))[None]
    x = table.iloc[:, :-N_SELF_REPORT].apply(pd.to_numeric, errors="coerce")
    reports = pd.read_csv(DATA / "OCEAN.csv", sep=";", decimal=",").drop_duplicates()

    # the modelling table has no user id, but its five factor scores identify the person
    key = FACTORS + ["age"]
    left = table[key].astype(float).round(4)
    right = reports[key].astype(float).round(4).assign(userId=reports.userId.astype(str), study=reports.study)
    people = left.merge(right.drop_duplicates(key), on=key, how="left")
    people["gender"] = table["gender"].to_numpy()
    print("people", len(people), "matched", int(people.userId.notna().sum()), "features", x.shape[1])
    print(pd.crosstab(people.study, people.gender.astype(str)))

    np.savez_compressed(DATA / "x.npz", x=x.to_numpy(np.float32), names=x.columns.to_numpy(str))
    people.to_csv(DATA / "people.csv", index=False)


if __name__ == "__main__":
    main()
