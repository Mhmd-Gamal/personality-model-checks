"""Fits the models and saves one prediction per person, factor and model.

    python predict.py pool      ten-fold cross-validation in the pooled sample, twice
    python predict.py unseen    train on two studies, predict the third
    python predict.py mixed     the same people and training size, but trained on people from all three studies
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import KFold

from models import MODELS

ROOT = Path(__file__).resolve().parent
FACTORS = ["O", "C", "E", "A", "ES"]


def load():
    data = np.load(ROOT / "data" / "x.npz")
    return data["x"].astype(float), pd.read_csv(ROOT / "data" / "people.csv")


def pool(study):
    """(repetition, training people, test people)"""
    for rep in range(2):
        for train, test in KFold(10, shuffle=True, random_state=rep).split(study):
            yield rep, train, test


def unseen(study):
    for name in np.unique(study):
        yield 0, np.flatnonzero(study != name), np.flatnonzero(study == name)


def mixed(study):
    everyone = np.arange(len(study))
    for name in np.unique(study):
        inside = np.flatnonzero(study == name)
        size = len(study) - len(inside)  # as many people as the unseen model had
        for rep in range(2):
            rng = np.random.default_rng(rep)
            for _, part in KFold(5, shuffle=True, random_state=rep).split(inside):
                test = inside[part]
                yield rep, rng.choice(np.setdiff1d(everyone, test), size, replace=False), test


def main(setup):
    x, people = load()
    study = people.study.to_numpy()
    rows = []
    for number, (rep, train, test) in enumerate({"pool": pool, "unseen": unseen, "mixed": mixed}[setup](study)):
        for factor in FACTORS:
            y = people[factor].to_numpy()
            for name, model in MODELS.items():
                rows.append(pd.DataFrame({
                    "setup": setup, "model": name, "factor": factor, "rep": rep, "fold": number,
                    "userId": people.userId.iloc[test].to_numpy(), "prediction": model(x[train], y[train], x[test], number),
                }))
        print(setup, number, flush=True)
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    pd.concat(rows).round(5).to_csv(out / f"{setup}.csv", index=False)


if __name__ == "__main__":
    main(sys.argv[1])
