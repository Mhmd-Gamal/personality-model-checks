"""Builds the tables of REPORT.md from results/*.csv. Writes them to results/tables.md and prints them."""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

import predict

ROOT = Path(__file__).resolve().parent
FACTORS = ["O", "C", "E", "A", "ES"]
NAMES = {"O": "Openness", "C": "Conscientiousness", "E": "Extraversion", "A": "Agreeableness", "ES": "Emotional stability"}
MODELS = ["forest", "elastic net"]
PUBLISHED = {"O": 0.29, "C": 0.31, "E": 0.37, "A": 0.05}  # medians for the forest, Stachl et al. (2020), Results
DRAWS = 2000


def r(a, b):
    """Pearson correlation along the last axis. 0 if one side is constant: such a prediction doesn't rank anyone."""
    a = a - a.mean(axis=-1, keepdims=True)
    b = b - b.mean(axis=-1, keepdims=True)
    scale = np.sqrt((a**2).sum(axis=-1) * (b**2).sum(axis=-1))
    return (a * b).sum(axis=-1) / np.where(scale > 1e-3, scale, np.inf)


def interval(draws):
    low, high = np.nanpercentile(draws, [2.5, 97.5])
    return f"[{low:.2f}, {high:.2f}]"


def load(setup, people):
    """Predictions with the self-reports. Each prediction is moved by the mean of its training people.

    The training mean of a fold is a bit too high when its test people score low, and the other way round. If the folds
    are pooled, this pushes weak correlations below zero.
    """
    table = pd.read_csv(ROOT / "results" / f"{setup}.csv", dtype={"userId": str})
    folds = getattr(predict, setup)(people.study.to_numpy())
    means = pd.DataFrame([people.loc[train, FACTORS].mean() for _, train, _ in folds]).to_numpy()
    shift = means[table.fold, table.factor.map(FACTORS.index)]
    return table.assign(prediction=table.prediction - shift).merge(people, on="userId")


def markdown(rows, header):
    lines = ["| " + " | ".join(header) + " |", "|" + " --- |" * len(header)]
    return "\n".join(lines + ["| " + " | ".join(str(c) for c in row) + " |" for row in rows])


def reproduction(pool):
    rows = []
    for f in FACTORS:
        row = [NAMES[f], PUBLISHED.get(f, "not predicted")]
        for m in MODELS:
            part = pool[(pool.factor == f) & (pool.model == m)]
            folds = part.groupby("fold")[["prediction", f]].apply(lambda t: r(t.prediction.to_numpy(), t[f].to_numpy()))
            row.append(f"{folds.median():.2f}")
        rows.append(row)
    return markdown(rows, ["Factor", "Paper, forest", "Here, forest", "Here, elastic net"])


def transfer(unseen, mixed, rng):
    """Correlation inside each study, for models that have or haven't seen people from it."""
    rows, summary = [], []
    for m in MODELS:
        gaps, all_draws = [], []
        for f in FACTORS:
            cells = []
            for study in ["study1", "study2", "study3"]:
                pick = lambda t: t[(t.model == m) & (t.factor == f) & (t.study == study)]  # noqa: E731
                u = pick(unseen).set_index("userId").sort_index()
                x = pick(mixed).pivot(index="userId", columns="rep", values="prediction").sort_index()
                assert (u.index == x.index).all()
                y, pu, px = u[f].to_numpy(), u.prediction.to_numpy(), x.to_numpy().T
                ru, rx = r(pu, y), r(px, y).mean()
                boot = rng.integers(0, len(y), (DRAWS, len(y)))
                all_draws.append(r(px[:, boot], y[boot]).mean(axis=0) - r(pu[boot], y[boot]))
                gaps.append(rx - ru)
                cells.append(f"{rx:.2f} / {ru:.2f}")
            rows.append([m, NAMES[f], *cells])
        keep = [i for i in range(15) if i // 3 != FACTORS.index("A")]
        for label, index in (("all five factors", range(15)), ("without agreeableness", keep)):
            draws = np.mean([all_draws[i] for i in index], axis=0)
            part = np.array(gaps)[list(index)]
            summary.append([m, label, f"{part.mean():.2f} {interval(draws)}", f"{(part > 0).sum()} of {len(part)}"])
    return (markdown(rows, ["Model", "Factor", "Study 1", "Study 2", "Study 3"]),
            markdown(summary, ["Model", "Average over", "Loss in r on an unseen study", "Cells with a loss"]))


def person_level(pool, model):
    """One out-of-fold prediction per person and factor: the mean of the two repetitions."""
    part = pool[(pool.model == model) & pool.gender.isin(["f", "m"])]
    return part.pivot_table(index="userId", columns="factor", values="prediction")


def bias(pool, people, rng):
    rows = []
    known = people[people.gender.isin(["f", "m"])].set_index("userId")
    for m in MODELS:
        pred = person_level(pool, m).loc[known.index]
        for f in FACTORS:
            y, p = known[f].to_numpy(), pred[f].to_numpy()
            p, y, w = p / y.std(), y / y.std(), (known.gender == "f").to_numpy()
            fi, mi = np.flatnonzero(w), np.flatnonzero(~w)
            bf, bm = rng.choice(fi, (DRAWS, len(fi))), rng.choice(mi, (DRAWS, len(mi)))
            error = p - y
            gap = error[fi].mean() - error[mi].mean()
            gap_draws = error[bf].mean(axis=1) - error[bm].mean(axis=1)
            r_draws = r(p[bf], y[bf]) - r(p[bm], y[bm])
            fit = smf.ols("y ~ p * w", pd.DataFrame({"y": y, "p": p, "w": w.astype(int)}))
            both = fit.fit().compare_f_test(smf.ols("y ~ p", pd.DataFrame({"y": y, "p": p})).fit())
            rows.append([m, NAMES[f], f"{r(p[fi], y[fi]):.2f} / {r(p[mi], y[mi]):.2f}", interval(r_draws),
                         f"{y[fi].mean() - y[mi].mean():+.2f}", f"{p[fi].mean() - p[mi].mean():+.2f}",
                         f"{gap:+.2f} {interval(gap_draws)}", f"{both[1]:.4f}"])
    return markdown(rows, ["Model", "Factor", "r women / men", "Difference", "Women minus men, self-report", "Same, prediction",
                           "Gap in the error", "Cleary test, p"])


def source(pool, people, rng):
    latent = pd.read_csv(ROOT / "results" / "latent.csv", dtype={"userId": str})
    items = pd.read_csv(ROOT / "results" / "items.csv")
    rows = []
    for m in MODELS:
        pred = person_level(pool, m)
        for f in FACTORS:
            t = latent[latent.factor == f].set_index("userId")
            p = pred.loc[t.index, f].to_numpy() / people[f].std()
            w = (t.gender == "f").to_numpy()
            fi, mi = np.flatnonzero(w), np.flatnonzero(~w)
            bf, bm = rng.choice(fi, (DRAWS, len(fi))), rng.choice(mi, (DRAWS, len(mi)))
            cells = []
            for column in ("latent", "latent_split"):
                y = t[column].to_numpy() / t["latent"].std()
                e = p - y
                cells.append(f"{e[fi].mean() - e[mi].mean():+.2f} {interval(e[bf].mean(axis=1) - e[bm].mean(axis=1))}")
            rows.append([m, NAMES[f], int(items[items.factor == f].flagged.sum()), *cells])
    return markdown(rows, ["Model", "Factor", "Flagged items of 60", "Gap in the error, all items alike", "Gap, flagged items separate"])


def main():
    rng = np.random.default_rng(1)
    people = pd.read_csv(ROOT / "data" / "people.csv", dtype={"userId": str})
    pool, unseen, mixed = (load(s, people) for s in ("pool", "unseen", "mixed"))
    cells, summary = transfer(unseen, mixed, rng)
    text = "\n\n".join([
        "## Reproduction (median r over folds)", reproduction(pool),
        "## Transfer (r inside the study: mixed / unseen)", cells, summary,
        "## Bias by gender (SD units of the self-report)", bias(pool, people, rng),
        "## Source of the bias", source(pool, people, rng),
    ])
    (ROOT / "results" / "tables.md").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
