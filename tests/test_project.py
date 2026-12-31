import numpy as np
import pytest
from django.conf import settings
from rest_framework.test import APIClient
from scipy.stats import chi2_contingency
from scipy.stats.contingency import association
from analysis import ca

df, _ = ca.load(settings.DATASET)
T = ca.contingency(df)
R = ca.analyse(T)

def test_dataset_rules():
    assert len(df) >= 200 and min(T.shape) >= 4 and T.to_numpy().min() >= 5

def test_against_scipy():
    s = chi2_contingency(T, correction=False)
    assert R["chi2"] == pytest.approx(s.statistic) and R["dof"] == s.dof
    assert R["p_value"] == pytest.approx(s.pvalue)
    assert 0.0 <= R["p_value"] <= 1.0
    assert np.allclose(R["expected"], s.expected_freq)
    assert R["cramers_v"] == pytest.approx(association(T.to_numpy(dtype=int), method="cramer"))

def test_inertia_and_quality():
    assert R["inertia_pct"].sum() == pytest.approx(100)
    for k in ("row", "column"):
        assert np.allclose(R[k + "_contrib"].sum(0), 1)
        assert np.allclose(R[k + "_cos2"].sum(1), 1)
        assert np.allclose(R[k + "_masses"] @ R[k + "_coords"] ** 2, R["eigenvalues"])

def test_distances_match_coordinates():
    F, G = R["row_coords"], R["column_coords"]
    assert np.allclose(R["row_distances"], np.linalg.norm(F[:, None] - F[None], axis=2))
    assert np.allclose(R["column_distances"], np.linalg.norm(G[:, None] - G[None], axis=2))

def test_barycentre_and_transition():
    assert np.allclose(R["row_masses"] @ R["row_coords"], 0)
    assert np.allclose(R["column_masses"] @ R["column_coords"], 0)
    assert np.allclose(R["row_coords"], (R["row_profiles"] @ R["column_coords"]) / R["singular_values"])
    assert np.allclose(R["column_coords"], (R["column_profiles"].T @ R["row_coords"]) / R["singular_values"])

def test_reproducibility_seed_26():
    import csv
    from pathlib import Path
    from data import generate
    rng = np.random.default_rng(26)
    expected = []
    i = 0
    for season, w in zip(generate.SEASONS, generate.WEIGHTS):
        for d in rng.choice(generate.DISEASES, 150, p=np.array(w) / sum(w)):
            i += 1
            expected.append([str(i), season, str(d)])
    with Path(settings.DATASET).open(newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))[1:]
    assert rows == expected

@pytest.mark.parametrize("kind", ["row", "column"])
def test_projecting_existing_line_gives_its_coordinates(kind):
    line = T.iloc[0] if kind == "row" else T.iloc[:, 0]
    out = ca.project(R, kind, {k: int(v) for k, v in line.items()})
    assert np.allclose(out["coords"], R[kind + "_coords"][0])

@pytest.mark.parametrize("counts", [None, {}, {"Unknown": 3}, {"Long dry": -1}, {"Long dry": 1.5}, {"Long dry": 0}])
def test_bad_counts(counts):
    with pytest.raises(ValueError):
        ca.project(R, "row", counts)

def test_load_cleans_and_rejects(tmp_path):
    p = tmp_path / "d.csv"
    p.write_text("observation_id,season,disease\n1,A,X\n1,A,X\n2,,Y\n")
    assert ca.load(p)[1] == 2
    p.write_text("season\nA\n")
    with pytest.raises(ValueError):
        ca.load(p)

def test_api():
    c = APIClient()
    assert c.get("/").status_code == 200
    data = c.get("/api/analysis/").json()
    assert data["n"] == len(df) and data["p_value"] == pytest.approx(R["p_value"])
    ok = c.post("/api/project/", {"type": "row", "counts": {"Long dry": 30}}, format="json")
    assert ok.status_code == 200 and len(ok.json()["coords"]) == 3
    assert c.post("/api/project/", {"type": "x"}, format="json").status_code == 400
    assert c.post("/api/project/", [1], format="json").status_code == 400
    assert c.post("/api/project/", "{bad json", content_type="application/json").status_code == 400
    assert c.get("/api/project/").status_code == 405
