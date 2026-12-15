"""Survey statistics for NHANES: estimates, standard errors, intervals and tests.

NHANES is not a simple random sample. It picks areas first (PSUs, inside strata) and
then people inside those areas, and it gives every person a weight. Three columns
describe that design, and every function here uses all three:

    WTPH2YR   weight: how many US adults one person stands for (blood-sample weight)
    SDMVSTRA  stratum: 15 groups of similar areas
    SDMVPSU   PSU: the 2 areas picked inside each stratum (30 areas in total)

Point estimates use the weights. Standard errors use Taylor linearization, the method
the CDC recommends for NHANES: each person's contribution to an estimate is added up
inside their PSU, and the variance comes from how much the 2 PSU totals of each stratum
differ from each other. People in the same area are alike, so 30 areas carry much less
information than 4,776 independent people would; this is why these standard errors are
larger than the textbook formula s / sqrt(n).

Subgroups are handled as "domains": every function receives the whole design frame and
a True/False mask for the people to analyse. Nobody is dropped before the variance is
computed, so the number of PSUs and strata never changes (CDC analytic guidance).
"""

import numpy as np
import pandas as pd
import scipy.stats as st

WEIGHT, STRATUM, PSU = "WTPH2YR", "SDMVSTRA", "SDMVPSU"


def design_df(frame):
    """Degrees of freedom of the design: number of PSUs minus number of strata (30 - 15 = 15)."""
    n_psu = frame.groupby([STRATUM, PSU]).ngroups
    return n_psu - frame[STRATUM].nunique()


def _variance(frame, z):
    """Design-based covariance matrix of the totals of z (one column per estimate).

    z holds each person's linearized contribution (zero outside the domain).
    1. Add z up inside each PSU.
    2. Inside each stratum, take how far each PSU total is from the stratum's average.
    3. Variance = sum over strata of n_h / (n_h - 1) * (sum of squared deviations),
       with n_h = number of PSUs in the stratum (PSUs treated as drawn with replacement).
    """
    z = np.asarray(z, dtype=float)
    if z.ndim == 1:
        z = z[:, None]
    keys = [frame[STRATUM].to_numpy(), frame[PSU].to_numpy()]
    totals = (pd.DataFrame(z).groupby(keys).sum())           # one row per PSU
    strata = totals.index.get_level_values(0)
    dev = totals - totals.groupby(strata).transform("mean")  # PSU total - stratum mean
    n_h = pd.Series(strata).map(pd.Series(strata).value_counts()).to_numpy()
    d = dev.to_numpy() * np.sqrt(n_h / (n_h - 1))[:, None]
    return d.T @ d


def _domain_means(frame, y, masks):
    """Weighted means of y in several domains and their covariance matrix."""
    w = frame[WEIGHT].to_numpy(dtype=float)
    yv = frame[y].to_numpy(dtype=float) if isinstance(y, str) else np.asarray(y, dtype=float)
    est, cols = [], []
    for m in masks:
        m = np.asarray(m, dtype=bool) & ~np.isnan(yv)
        wsum = w[m].sum()
        mean = (w[m] * yv[m]).sum() / wsum
        z = np.where(m, w * (np.nan_to_num(yv) - mean) / wsum, 0.0)  # linearized values
        est.append(mean)
        cols.append(z)
    cov = _variance(frame, np.column_stack(cols))
    return np.array(est), cov


def _row(estimate, se, df, level=0.95, n=None):
    t = st.t.ppf(0.5 + level / 2, df)
    out = {"estimate": estimate, "se": se, "ci_low": estimate - t * se,
           "ci_high": estimate + t * se, "df": df}
    if n is not None:
        out["n"] = n
    return out


def mean(frame, y, domain, level=0.95):
    """Weighted mean (or proportion, for a 0/1 column) in one domain, with its CI."""
    est, cov = _domain_means(frame, y, [domain])
    n = int((np.asarray(domain, bool) & frame[y].notna().to_numpy()).sum())
    return _row(est[0], np.sqrt(cov[0, 0]), design_df(frame), level, n)


def group_means(frame, y, groups, domain, level=0.95):
    """Weighted mean of y in every level of `groups` (inside `domain`).

    Returns (table, means, cov): a table with one row per group, plus the vector of
    means and their covariance matrix, which diff() and wald_test() use.
    """
    levels = list(pd.Series(frame.loc[np.asarray(domain, bool), groups]).dropna().unique())
    if hasattr(frame[groups], "cat"):
        levels = [c for c in frame[groups].cat.categories if c in levels]
    masks = [np.asarray(domain, bool) & (frame[groups] == g).to_numpy() for g in levels]
    means, cov = _domain_means(frame, y, masks)
    df = design_df(frame)
    rows = [_row(means[i], np.sqrt(cov[i, i]), df, level, int(masks[i].sum()))
            for i in range(len(levels))]
    table = pd.DataFrame(rows, index=pd.Index(levels, name=groups))
    return table, means, cov


def diff(frame, y, domain_a, domain_b, level=0.95):
    """Difference of weighted means, A minus B, with CI and a two-sided t test of 'no difference'.

    The two groups come from the same PSUs, so their estimates are correlated;
    the covariance term below accounts for that.
    """
    est, cov = _domain_means(frame, y, [domain_a, domain_b])
    d = est[0] - est[1]
    se = np.sqrt(cov[0, 0] + cov[1, 1] - 2 * cov[0, 1])
    df = design_df(frame)
    out = _row(d, se, df, level)
    out["t"] = d / se
    out["p"] = 2 * st.t.sf(abs(out["t"]), df)
    return out


def wald_test(means, cov, df):
    """Test that all group means are equal (design-based version of one-way ANOVA).

    Compares every group with the first one (k - 1 differences), then uses the
    adjusted Wald F statistic: F = (df - q + 1) / (df * q) * W, with q = k - 1,
    on (q, df - q + 1) degrees of freedom.
    """
    k = len(means)
    q = k - 1
    C = np.hstack([-np.ones((q, 1)), np.eye(q)])   # each group minus group 1
    c = C @ means
    W = float(c @ np.linalg.solve(C @ cov @ C.T, c))
    F = (df - q + 1) / (df * q) * W
    return {"F": F, "df1": q, "df2": df - q + 1, "p": st.f.sf(F, q, df - q + 1)}


def pairwise(means, cov, labels, df, level=0.95):
    """Every pair of groups: difference, CI, raw p and Holm-adjusted p."""
    rows = []
    for i in range(len(means)):
        for j in range(i + 1, len(means)):
            d = means[j] - means[i]
            se = np.sqrt(cov[i, i] + cov[j, j] - 2 * cov[i, j])
            r = _row(d, se, df, level)
            r["p"] = 2 * st.t.sf(abs(d / se), df)
            rows.append({"comparison": f"{labels[j]} − {labels[i]}", **r})
    out = pd.DataFrame(rows)
    out["p_holm"] = holm(out["p"].to_numpy())
    return out


def holm(p):
    """Holm adjustment: the smallest p is multiplied by m, the next by m - 1, ...,
    keeping the order (an adjusted p can never be smaller than the one before it)."""
    p = np.asarray(p, float)
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m)
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, (m - rank) * p[idx])
        adj[idx] = min(1.0, running)
    return adj


def weighted_sd(frame, y, domain):
    """Weighted standard deviation of y among the people in `domain` (spread between people)."""
    m = np.asarray(domain, bool) & frame[y].notna().to_numpy()
    w = frame.loc[m, WEIGHT].to_numpy(float)
    v = frame.loc[m, y].to_numpy(float)
    mu = np.average(v, weights=w)
    return np.sqrt(np.average((v - mu) ** 2, weights=w))


def weighted_quantile(values, weights, q):
    """The q-quantile of values when each value counts `weight` times.

    weights may be a matrix (one row per bootstrap replicate); then one
    quantile per row is returned.
    """
    v = np.asarray(values, float)
    order = np.argsort(v)
    v = v[order]
    w = np.atleast_2d(np.asarray(weights, float))[:, order]
    cum = np.cumsum(w, axis=1)
    idx = np.argmax(cum >= q * cum[:, -1:], axis=1)     # first value past the q share
    out = v[idx]
    return out if out.size > 1 else out[0]


def bootstrap_weights(frame, reps=2000, seed=1405):
    """Replicate weights for a design-respecting bootstrap (Rao–Wu rescaling).

    In each replicate, every stratum draws n_h - 1 of its n_h PSUs with
    replacement (with 2 PSUs: one of the two), and the people in a drawn PSU get
    their weight multiplied by n_h / (n_h - 1) times the number of times it was
    drawn. Whole PSUs move together, so the clustering is kept. People are never
    resampled on their own.
    Returns a matrix with one row per replicate and one column per person.
    """
    rng = np.random.default_rng(seed)
    psu_id = frame.groupby([STRATUM, PSU]).ngroup().to_numpy()
    psus = frame[[STRATUM, PSU]].drop_duplicates().sort_values([STRATUM, PSU])
    psus = psus.reset_index(drop=True)
    mult = np.zeros((reps, len(psus)))
    for s, idx in psus.groupby(STRATUM).groups.items():
        idx = np.asarray(idx)
        n_h = len(idx)
        draws = rng.integers(0, n_h, size=(reps, n_h - 1))
        for k in range(n_h):
            mult[:, idx[k]] = (draws == k).sum(axis=1) * n_h / (n_h - 1)
    # ngroup() numbers the PSUs in the same sorted order as `psus`
    return mult[:, psu_id] * frame[WEIGHT].to_numpy(float)[None, :]
