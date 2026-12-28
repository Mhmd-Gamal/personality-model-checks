import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analyze import r  # noqa: E402
from predict import mixed, pool, unseen  # noqa: E402

STUDY = np.repeat(["study1", "study2", "study3"], [40, 70, 90])


def test_nobody_is_predicted_by_a_model_that_saw_them():
    for setup in (pool, unseen, mixed):
        for _, train, test in setup(STUDY):
            assert not set(train) & set(test)
            assert len(set(train)) == len(train)


def test_everyone_is_predicted_once_per_repetition():
    for setup, repetitions in ((pool, 2), (unseen, 1), (mixed, 2)):
        seen = np.concatenate([test for _, _, test in setup(STUDY)])
        assert (np.bincount(seen, minlength=len(STUDY)) == repetitions).all()


def test_unseen_and_mixed_have_the_same_training_size():
    size = {STUDY[test][0]: len(train) for _, train, test in unseen(STUDY)}
    for _, train, test in mixed(STUDY):
        assert len(train) == size[STUDY[test][0]]
        assert (STUDY[train] == STUDY[test][0]).any()


def test_a_constant_prediction_counts_as_zero():
    y = np.random.default_rng(0).normal(size=50)
    assert r(np.full(50, 0.123456), y) == 0
    assert np.isclose(r(2 * y + 1, y), 1)
