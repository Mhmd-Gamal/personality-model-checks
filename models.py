"""The two model families of the paper, with their imputation fitted on the training people only."""
import warnings

import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import ElasticNetCV

TREES = 300


def impute(train, test, rule):
    """Fills missing values with 2 * maximum (forest) or the median (elastic net) of the training people."""
    seen = ~np.isnan(train).all(axis=0)
    train, test = train[:, seen], test[:, seen]
    fill = 2 * np.nanmax(train, axis=0) if rule == "max" else np.nanmedian(train, axis=0)
    train = np.where(np.isnan(train), fill, train)
    test = np.where(np.isnan(test), fill, test)
    varies = train.std(axis=0) > 0
    return train[:, varies], test[:, varies]


def forest(x_train, y_train, x_test, seed):
    x_train, x_test = impute(x_train, x_test, "max")
    model = RandomForestRegressor(TREES, max_features=0.1, min_samples_leaf=5, n_jobs=1, random_state=seed)
    return model.fit(x_train, y_train).predict(x_test)


def elastic_net(x_train, y_train, x_test, seed):
    x_train, x_test = impute(x_train, x_test, "median")
    mean, sd = x_train.mean(axis=0), x_train.std(axis=0)
    x_train, x_test = (x_train - mean) / sd, (x_test - mean) / sd
    model = ElasticNetCV(l1_ratio=0.5, alphas=20, eps=0.05, cv=5, random_state=seed, selection="random", tol=1e-3)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        return model.fit(x_train, y_train).predict(x_test)


MODELS = {"forest": forest, "elastic net": elastic_net}
