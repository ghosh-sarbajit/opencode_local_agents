"""Differentially private mean of a set of vectors."""

import math

import numpy as np
from numpy.typing import NDArray


def private_mean(
    X: NDArray[np.float64],
    clip_norm: float,
    epsilon: float,
    delta: float,
    rng: np.random.Generator,
) -> NDArray[np.float64]:
    r"""Return the mean of clipped rows with Gaussian noise added.

    Parameters
    ----------
    X : ndarray of shape (n_records, n_features)
        Data, with one person per row.
    clip_norm : float
        Largest L2 norm a row may keep, written :math:`C` below.
    epsilon : float
        Privacy budget, in the open interval (0, 1).
    delta : float
        Failure probability, in the open interval (0, 1).
    rng : numpy.random.Generator
        Source of the noise.

    Returns
    -------
    ndarray of shape (n_features,)
        The noisy mean.

    Raises
    ------
    ValueError
        If `X` is not a non-empty matrix or a parameter is out of range.

    Warnings
    --------
    The noise uses ordinary floating-point sampling, which is known to
    weaken the guarantee. Do not use this for a real data release.

    Notes
    -----
    Neighbouring datasets differ by replacing one row, and
    :math:`n` = `n_records` is public. The mean then has L2 sensitivity
    :math:`\Delta = 2C / n`, and the Gaussian mechanism [1]_ adds noise
    with standard deviation

    .. math:: \sigma = \Delta \sqrt{2 \ln(1.25 / \delta)} / \epsilon.

    This bound is proved only for :math:`\epsilon < 1`. Clipping biases
    the mean when rows have a norm above `clip_norm`.

    References
    ----------
    .. [1] C. Dwork and A. Roth, "The Algorithmic Foundations of
       Differential Privacy," 2014, Theorem A.1.

    Examples
    --------
    >>> rng = np.random.default_rng(0)
    >>> private_mean(np.ones((100, 4)), 1.0, 0.5, 1e-5, rng).shape
    (4,)
    """
    if X.ndim != 2 or X.shape[0] == 0:
        raise ValueError("X must be a non-empty matrix")
    if clip_norm <= 0 or not 0 < epsilon < 1 or not 0 < delta < 1:
        raise ValueError("clip_norm, epsilon or delta is out of range")

    norms = np.linalg.norm(X, axis=1, keepdims=True)  # (n_records, 1)
    # Dividing by max(norm, C) avoids 0/0 for all-zero rows.
    clipped = X * (clip_norm / np.maximum(norms, clip_norm))

    sensitivity = 2 * clip_norm / X.shape[0]
    sigma = sensitivity * math.sqrt(2 * math.log(1.25 / delta)) / epsilon
    noise = rng.normal(0.0, sigma, size=X.shape[1])
    return np.asarray(clipped.mean(axis=0) + noise, dtype=np.float64)
