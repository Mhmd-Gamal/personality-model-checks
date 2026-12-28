"""Partial credit model and differential item functioning (DIF) between women and men, factor by factor.

The questionnaire has 60 items per factor, answered on four steps (0 to 3). The partial credit model
(Masters, 1982) gives each item three step difficulties and each person one latent score. An item shows DIF if
women and men with the same latent score answer it differently.
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import chi2

ROOT = Path(__file__).resolve().parent
FACTORS = ["O", "C", "E", "A", "ES"]
GRID = np.linspace(-6, 6, 61)
STEPS = 4
FLAG_R2 = 0.02


def step_probabilities(steps):
    """P(answer = k | latent score) on the grid, for one item: array (grid, 4)."""
    total = np.cumsum(np.concatenate([[0], steps]) * -1)
    logits = np.outer(GRID, np.arange(STEPS)) + total
    logits -= logits.max(axis=1, keepdims=True)
    p = np.exp(logits)
    return p / p.sum(axis=1, keepdims=True)


def posterior(answers, steps, mean, sd):
    """Weights of each grid point for each person, given their answers (NaN = not answered)."""
    log_like = np.zeros((len(answers), len(GRID)))
    for i in range(answers.shape[1]):
        log_p = np.log(step_probabilities(steps[i]))
        seen = ~np.isnan(answers[:, i])
        log_like[seen] += log_p[:, answers[seen, i].astype(int)].T
    log_post = log_like - 0.5 * ((GRID - mean[:, None]) / sd) ** 2
    log_post -= log_post.max(axis=1, keepdims=True)
    weights = np.exp(log_post)
    return weights / weights.sum(axis=1, keepdims=True)


def fit_pcm(answers, group=None, rounds=60, tol=1e-3):
    """Marginal maximum likelihood with an EM algorithm. Returns step difficulties, latent scores and their errors.

    With `group`, each group has its own mean of the latent score, so a real difference isn't pressed into the items.
    """
    n, k = answers.shape
    group = np.zeros(n, int) if group is None else group
    steps, means, sd = np.zeros((k, STEPS - 1)), np.zeros(group.max() + 1), 1.0
    for _ in range(rounds):
        weights = posterior(answers, steps, means[group], sd)
        old = steps.copy()
        for i in range(k):
            seen = ~np.isnan(answers[:, i])
            counts = np.stack([weights[seen & (answers[:, i] == c)].sum(axis=0) for c in range(STEPS)], axis=1)

            def loss(s):
                p = step_probabilities(s)
                expected = counts.sum(axis=1, keepdims=True) * p
                above = np.cumsum((counts - expected)[:, ::-1], axis=1)[:, ::-1][:, 1:]
                return -(counts * np.log(p)).sum(), above.sum(axis=0)

            steps[i] = minimize(loss, steps[i], jac=True, method="BFGS").x
        score = weights @ GRID
        for g in range(len(means)):
            means[g] = score[group == g].mean()
        shift = means[0]  # the first group's mean is the origin
        sd = np.sqrt((weights * (GRID - means[group][:, None]) ** 2).sum(axis=1).mean())
        means, steps = means - shift, steps - shift
        if np.abs(steps - old).max() < tol:
            break
    weights = posterior(answers, steps, means[group], sd)
    score = weights @ GRID
    error = np.sqrt(weights @ GRID**2 - score**2)
    return steps, score, error


def ordinal_fit(y, x):
    """Log-likelihood of a proportional-odds regression of the answer (0 to 3) on the columns of x."""
    levels = np.unique(y)
    y = np.searchsorted(levels, y)
    cuts = len(levels) - 1
    start_cuts = np.log(np.cumsum(np.bincount(y))[:-1] / (len(y) - np.cumsum(np.bincount(y))[:-1]))
    start = np.concatenate([[start_cuts[0]], np.log(np.maximum(np.diff(start_cuts), 1e-3)), np.zeros(x.shape[1])])

    def loss(b):
        c = np.cumsum(np.concatenate([[b[0]], np.exp(b[1:cuts])]))
        bounds = np.concatenate([[-np.inf], c, [np.inf]])
        eta = x @ b[cuts:]
        upper = 1 / (1 + np.exp(-(bounds[y + 1] - eta)))
        lower = 1 / (1 + np.exp(-(bounds[y] - eta)))
        return -np.log(np.maximum(upper - lower, 1e-12)).sum()

    return -minimize(loss, start, method="BFGS").fun


def dif(answers, score, female):
    """One row per item: likelihood-ratio test and rise of McFadden's R2 when gender is added."""
    rows = []
    z = (score - score.mean()) / score.std()
    for i in range(answers.shape[1]):
        seen = ~np.isnan(answers[:, i])
        y, s, f = answers[seen, i].astype(int), z[seen], female[seen].astype(float)
        share = np.bincount(y) / len(y)
        empty = (np.log(share[share > 0]) * np.bincount(y)[share > 0]).sum()
        base = ordinal_fit(y, s[:, None])
        full = ordinal_fit(y, np.column_stack([s, f, s * f]))
        rows.append((chi2.sf(2 * (full - base), 2), (base - full) / empty))
    return pd.DataFrame(rows, columns=["p", "r2_rise"])


def split(answers, flagged, female):
    """Flagged items become two columns, one answered by women only and one by men only."""
    plain = answers[:, ~flagged]
    women = np.where(female[:, None], answers[:, flagged], np.nan)
    men = np.where(female[:, None], np.nan, answers[:, flagged])
    return np.column_stack([plain, women, men])


def alpha(answers):
    full = answers[~np.isnan(answers).any(axis=1)]
    k = full.shape[1]
    return k / (k - 1) * (1 - full.var(axis=0, ddof=1).sum() / full.sum(axis=1).var(ddof=1))


def load_items():
    people = pd.read_csv(ROOT / "data" / "people.csv")
    items = pd.read_csv(ROOT / "data" / "Items.csv", sep=";").drop(columns="study")
    items = items.dropna(how="all", subset=items.columns[1:]).drop_duplicates("userId")
    return people.merge(items, on="userId", how="left")


def main():
    table = load_items()
    table = table[table.gender.isin(["f", "m"])]
    item_rows, person_rows = [], []
    for factor in FACTORS:
        columns = [c for c in table.columns if re.fullmatch(factor + r"\d\.\d+", c)]  # ES1.10 is item 10 of facet ES1
        answers = table[columns].to_numpy(float)
        known = (~np.isnan(answers)).any(axis=1)
        answers, female = answers[known], (table.gender[known] == "f").to_numpy()
        group = female.astype(int)
        _, score, error = fit_pcm(answers, group)
        result = dif(answers, score, female).assign(factor=factor, item=columns)
        flagged = ((result.p < 0.05 / len(columns)) & (result.r2_rise >= FLAG_R2)).to_numpy()
        _, fair_score, _ = fit_pcm(split(answers, flagged, female), group) if flagged.any() else (None, score, None)
        item_rows.append(result.assign(flagged=flagged))
        person_rows.append(pd.DataFrame({
            "factor": factor, "userId": table.userId[known], "gender": table.gender[known], "published": table[factor][known],
            "latent": score, "error": error, "latent_split": fair_score,
        }))
        r = np.corrcoef(score, table[factor][known])[0, 1]
        print(f"{factor}: {len(columns)} items, {known.sum()} people, alpha {alpha(answers):.2f}, r with published score {r:.2f}, "
              f"flagged {flagged.sum()}", flush=True)
    pd.concat(item_rows).round(6).to_csv(ROOT / "results" / "items.csv", index=False)
    pd.concat(person_rows).round(4).to_csv(ROOT / "results" / "latent.csv", index=False)


if __name__ == "__main__":
    main()
