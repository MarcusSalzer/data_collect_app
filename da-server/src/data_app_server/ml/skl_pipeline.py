"""Scikit-learn pipelines."""

from typing import Any, Literal

import numpy as np
from sklearn.decomposition import PCA
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.manifold import TSNE, Isomap, LocallyLinearEmbedding
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler


def make_dim_red_pipe(
    input_transfrom: Literal["std", "tfidf", "tfidf+std"],
    reduction: Literal["pca", "isomap", "tsne", "lle"] | None,
    *,
    transp_between: bool = False,
    norm_out: Literal["std"] | None = None,
    ncomp: int = 3,
) -> Pipeline:
    """Build a pipeline for dimensionality reduction."""
    steps: list[tuple[str, Any]] = []

    if input_transfrom == "std":
        steps.append(("normalize", StandardScaler()))
    elif input_transfrom.startswith("tfidf"):
        steps.append(("tfidf", TfidfTransformer()))
        steps.append(
            (
                "todense",
                FunctionTransformer(lambda x: np.array(x.todense())),
            ),
        )
        if input_transfrom == "tfidf+std":
            steps.append(("normalize", StandardScaler()))
    else:
        msg = "unknown input transform"
        raise ValueError(msg)

    # --- optionally transpose ---
    if transp_between:
        steps.append(("transpose", FunctionTransformer(lambda x: x.T)))

    # --- dimensionality reduction ---

    if reduction == "pca":
        steps.append(("pca", PCA(ncomp)))
    elif reduction == "isomap":
        steps.append(("isomap", Isomap(n_components=ncomp)))
    elif reduction == "tsne":
        steps.append(("tsne", TSNE(n_components=ncomp)))
    elif reduction == "lle":
        steps.append(("tsne", LocallyLinearEmbedding(n_components=ncomp)))
    elif reduction is not None:
        raise ValueError("unknown reduction")

    # --- optionally normalize output ---
    if norm_out == "std":
        steps.append(("norm_out", StandardScaler()))

    return Pipeline(steps)
