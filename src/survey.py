import numpy as np
import pandas as pd
import scipy.stats as st

WEIGHT, STRATUM, PSU = "WTPH2YR", "SDMVSTRA", "SDMVPSU"


def design_df(frame):
    n_psu = frame.groupby([STRATUM, PSU]).ngroups
    return n_psu - frame[STRATUM].nunique()


def _variance(frame, z):
    z = np.asarray(z, dtype=float)
    if z.ndim == 1:
        z = z[:, None]
    keys = [frame[STRATUM].to_numpy(), frame[PSU].to_numpy()]
    totals = (pd.DataFrame(z).groupby(keys).sum())
    strata = totals.index.get_level_values(0)
    dev = totals - totals.groupby(strata).transform("mean")
    n_h = pd.Series(strata).map(pd.Series(strata).value_counts()).to_numpy()
    d = dev.to_numpy() * np.sqrt(n_h / (n_h - 1))[:, None]
    return d.T @ d


def _domain_means(frame, y, masks):
    w = frame[WEIGHT].to_numpy(dtype=float)
    yv = frame[y].to_numpy(dtype=float) if isinstance(y, str) else np.asarray(y, dtype=float)
    est, cols = [], []
    for m in masks:
        m = np.asarray(m, dtype=bool) & ~np.isnan(yv)
        wsum = w[m].sum()
        mean = (w[m] * yv[m]).sum() / wsum
        z = np.where(m, w * (np.nan_to_num(yv) - mean) / wsum, 0.0)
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
    est, cov = _domain_means(frame, y, [domain])
    n = int((np.asarray(domain, bool) & frame[y].notna().to_numpy()).sum())
    return _row(est[0], np.sqrt(cov[0, 0]), design_df(frame), level, n)


def group_means(frame, y, groups, domain, level=0.95):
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
    est, cov = _domain_means(frame, y, [domain_a, domain_b])
    d = est[0] - est[1]
    se = np.sqrt(cov[0, 0] + cov[1, 1] - 2 * cov[0, 1])
    df = design_df(frame)
    out = _row(d, se, df, level)
    out["t"] = d / se
    out["p"] = 2 * st.t.sf(abs(out["t"]), df)
    return out


def wald_test(means, cov, df):
    k = len(means)
    q = k - 1
    C = np.hstack([-np.ones((q, 1)), np.eye(q)])
    c = C @ means
    W = float(c @ np.linalg.solve(C @ cov @ C.T, c))
    F = (df - q + 1) / (df * q) * W
    return {"F": F, "df1": q, "df2": df - q + 1, "p": st.f.sf(F, q, df - q + 1)}


def pairwise(means, cov, labels, df, level=0.95):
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
    m = np.asarray(domain, bool) & frame[y].notna().to_numpy()
    w = frame.loc[m, WEIGHT].to_numpy(float)
    v = frame.loc[m, y].to_numpy(float)
    mu = np.average(v, weights=w)
    return np.sqrt(np.average((v - mu) ** 2, weights=w))


def weighted_quantile(values, weights, q):
    v = np.asarray(values, float)
    order = np.argsort(v)
    v = v[order]
    w = np.atleast_2d(np.asarray(weights, float))[:, order]
    cum = np.cumsum(w, axis=1)
    idx = np.argmax(cum >= q * cum[:, -1:], axis=1)
    out = v[idx]
    return out if out.size > 1 else out[0]


def bootstrap_weights(frame, reps=2000, seed=1405):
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
    return mult[:, psu_id] * frame[WEIGHT].to_numpy(float)[None, :]
