"""Correspondence Analysis (AFC) computed with NumPy."""
import numpy as np
import pandas as pd
from scipy.stats import chi2 as chi2_dist

def load(path):
    df = pd.read_csv(path, dtype=str)
    missing = {"observation_id", "season", "disease"} - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    total = len(df)
    df = df.apply(lambda s: s.str.strip()).replace("", np.nan).dropna().drop_duplicates("observation_id")
    if df.empty:
        raise ValueError("No valid observations")
    return df, total - len(df)

def contingency(df):
    return pd.crosstab(df["disease"], df["season"])

def analyse(table):
    N = table.to_numpy(float)
    if min(N.shape) < 2 or (N < 0).any() or (N.sum(0) == 0).any() or (N.sum(1) == 0).any():
        raise ValueError("Table needs 2+ rows and columns, no negative or empty lines")
    n = N.sum()
    P = N / n
    r, c = P.sum(1), P.sum(0)
    S = (P - np.outer(r, c)) / np.sqrt(np.outer(r, c))
    U, sv, Vt = np.linalg.svd(S, full_matrices=False)
    k = min(N.shape) - 1
    U, sv, V = U[:, :k], sv[:k], Vt[:k].T
    eig = sv ** 2
    F = U * sv / np.sqrt(r)[:, None]
    G = V * sv / np.sqrt(c)[:, None]
    E = np.outer(r, c) * n
    rows, cols = P / r[:, None], (P / c).T

    def quality(X, mass):
        sq = X ** 2
        d2 = sq.sum(1, keepdims=True)
        return mass[:, None] * sq / np.where(eig > 0, eig, 1), sq / np.where(d2 > 0, d2, 1)

    def distances(profiles, w):
        return np.sqrt((((profiles[:, None] - profiles[None]) ** 2) / w).sum(2))

    row_ctr, row_cos2 = quality(F, r)
    col_ctr, col_cos2 = quality(G, c)
    total = eig.sum()
    chi2_val = float(n * total)
    dof = int((N.shape[0] - 1) * (N.shape[1] - 1))
    p_value = float(chi2_dist.sf(chi2_val, dof))
    pct = 100 * eig / total if total > 0 else eig
    return {
        "rows": list(table.index), "columns": list(table.columns), "n": int(n),
        "observed": N, "expected": E, "std_residuals": (N - E) / np.sqrt(E),
        "row_totals": N.sum(1), "column_totals": N.sum(0),
        "row_masses": r, "column_masses": c,
        "row_profiles": rows, "column_profiles": cols.T,
        "row_distances": distances(rows, c), "column_distances": distances(cols, r),
        "chi2": chi2_val, "dof": dof, "p_value": p_value,
        "cramers_v": np.sqrt(total / k),
        "singular_values": sv, "eigenvalues": eig, "total_inertia": total,
        "inertia_pct": pct, "cumulative_pct": np.cumsum(pct),
        "row_coords": F, "column_coords": G,
        "row_contrib": row_ctr, "column_contrib": col_ctr,
        "row_cos2": row_cos2, "column_cos2": col_cos2,
    }

def project(res, kind, counts):
    """Project a supplementary row (new disease) or column (new period)."""
    if kind not in ("row", "column"):
        raise ValueError("type must be 'row' or 'column'")
    labels = res["columns" if kind == "row" else "rows"]
    if not isinstance(counts, dict) or set(counts) - set(labels):
        raise ValueError(f"counts must use these names: {labels}")
    values = [counts.get(x, 0) for x in labels]
    if any(type(v) is not int or not 0 <= v <= 10**9 for v in values) or sum(values) == 0:
        raise ValueError("counts must be whole numbers, zero or more, not all zero")
    h = np.array(values, float)
    base = res["column_coords" if kind == "row" else "row_coords"]
    mass = res["column_masses" if kind == "row" else "row_masses"]
    sv = res["singular_values"]
    coords = (h / h.sum()) @ base / np.where(sv > 1e-12, sv, np.inf)
    expected = h.sum() * mass
    z = (h - expected) / np.sqrt(expected)
    return {
        "coords": coords, "labels": labels, "std_residuals": z,
        "overrepresented": [l for l, v in zip(labels, z) if v > 2],
        "small_sample": bool((expected < 5).any()),
    }

def jsonable(x):
    if isinstance(x, dict):
        return {k: jsonable(v) for k, v in x.items()}
    return x.tolist() if isinstance(x, (np.ndarray, np.generic)) else x
