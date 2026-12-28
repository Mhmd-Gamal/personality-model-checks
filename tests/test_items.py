import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from items import GRID, dif, fit_pcm, split, step_probabilities  # noqa: E402


def simulate(n=600, k=20, shift=0.0, gap=0.0, seed=0):
    """n people, k items; item 0 is harder for women by `shift`, women score higher by `gap`."""
    rng = np.random.default_rng(seed)
    female = np.arange(n) < n // 2
    theta = rng.normal(size=n) + gap * female
    steps = np.sort(rng.normal(size=(k, 3)), axis=1)
    answers = np.empty((n, k))
    for i in range(k):
        for g in (True, False):
            who = female == g
            s = steps[i] + (shift if i == 0 and g else 0)
            p = step_probabilities(s)[np.abs(GRID[:, None] - theta[who]).argmin(axis=0)]
            answers[who, i] = (p.cumsum(axis=1) < rng.random((who.sum(), 1))).sum(axis=1)
    return answers, female, theta, steps


def test_probabilities_sum_to_one():
    assert np.allclose(step_probabilities(np.array([-1.0, 0.0, 1.0])).sum(axis=1), 1)


def test_pcm_recovers_scores_steps_and_gap():
    answers, female, theta, steps = simulate(gap=0.5)
    found, score, _ = fit_pcm(answers, female.astype(int))
    assert np.corrcoef(score, theta)[0, 1] > 0.9
    assert np.corrcoef(found.ravel(), steps.ravel())[0, 1] > 0.97
    assert abs((score[female].mean() - score[~female].mean()) - 0.5) < 0.2


def test_dif_finds_the_shifted_item_only():
    answers, female, _, _ = simulate(shift=1.2)
    _, score, _ = fit_pcm(answers, female.astype(int))
    result = dif(answers, score, female)
    flagged = (result.p < 0.05 / 20) & (result.r2_rise >= 0.02)
    assert list(np.flatnonzero(flagged)) == [0]


def test_missing_answers_are_allowed():
    answers, female, theta, _ = simulate()
    answers[::7, 3] = np.nan
    _, score, _ = fit_pcm(answers, female.astype(int))
    assert np.corrcoef(score, theta)[0, 1] > 0.9


def test_split_keeps_every_answer_once():
    answers, female, _, _ = simulate(n=50, k=5)
    flagged = np.array([True, False, False, False, True])
    wide = split(answers, flagged, female)
    assert wide.shape == (50, 7)
    assert (~np.isnan(wide)).sum() == answers.size
