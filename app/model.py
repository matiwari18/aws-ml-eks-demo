from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import List, Tuple

import numpy as np
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression


@dataclass(frozen=True)
class Prediction:
    class_name: str
    class_index: int
    probabilities: List[float]
    classes: List[str]


@lru_cache(maxsize=1)
def _load_model_and_metadata() -> Tuple[LogisticRegression, List[str]]:
    iris = load_iris()
    X = iris.data
    y = iris.target
    classes = [str(c) for c in iris.target_names]

    # Small, deterministic demo model; trains quickly at startup.
    clf = LogisticRegression(max_iter=200, solver="lbfgs", multi_class="auto")
    clf.fit(X, y)
    return clf, classes


def predict(features: List[float]) -> Prediction:
    if len(features) != 4:
        raise ValueError("features must be a list of 4 floats (iris dataset)")

    clf, classes = _load_model_and_metadata()
    x = np.array([features], dtype=float)
    probs = clf.predict_proba(x)[0].tolist()
    idx = int(np.argmax(probs))
    return Prediction(
        class_name=classes[idx],
        class_index=idx,
        probabilities=[float(p) for p in probs],
        classes=classes,
    )

