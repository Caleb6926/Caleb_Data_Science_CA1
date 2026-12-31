# Diseases Seen in Health Centres by Season (AFC / CA)

**Student:** Caleb Tabe Nchemty Nyenty — AICS SE3C (2026–2027), Assignment #26  
**Statistical Method:** Correspondence Analysis (*Analyse Factorielle des Correspondances*, AFC/CA)  
**Data Notice:** **The dataset (`data/dataset.csv`) is entirely simulated** (seed 26, author-chosen weights). It contains no real health-centre records, patient data, or epidemiological findings.

## Features
- Reproducible 600-row simulated dataset (5 diseases × 4 seasons, 150 observations per season, zero personal data).
- First-principles NumPy/pandas/SciPy Correspondence Analysis engine (`analysis/ca.py`): contingency table, expected frequencies, marginal masses, row/column profiles, chi-square distances, Pearson χ², degrees of freedom, exact *p*-value (`chi2.sf`), Cramér's *V*, SVD eigenvalues & inertia, symmetric principal coordinates, contributions, cos², Pearson standardized residuals, and passive supplementary projection.
- Stateless Django 6.1.4 + Django REST Framework 3.18.3 API (`GET /`, `GET /api/analysis/`, `POST /api/project/`).
- Zero-build responsive single-page web interface (`frontend/index.html`) with HTML tables, inline SVG charts, collision-free factor map SVG, Cohen `df*`-adjusted effect-size readout, accessibility labels, and inline error handling.
- 16 automated `pytest` tests verifying dataset rules, SciPy parity (`χ²`, `df`, `p_value`, expected counts, Cramér's *V*), matrix identities, barycentre/transition equations, seed-26 reproducibility, projection edge cases, cleaning, and REST endpoints.
- Complete academic report (`docs/Academic_Report_Assignment_26.pdf`) and fresh audit (`FINAL_PROJECT_AUDIT_REPORT.md`).

## Project Layout
```
Caleb_Data_Science_CA1/
├── analysis/ca.py                # Correspondence Analysis engine (NumPy, pandas, SciPy)
├── backend/
│   ├── settings.py               # Minimal DRF settings (env-based SECRET_KEY/DEBUG)
│   └── urls.py                   # Routes: /, /api/analysis/, /api/project/
├── data/
│   ├── generate.py               # Deterministic seed-26 simulator
│   ├── dataset.csv               # 600 simulated rows (no personal data)
│   └── README.md                 # Simulation disclosure & caveat
├── docs/
│   ├── Academic_Report_Assignment_26.pdf
│   └── Academic_Report_Assignment_26.html
├── frontend/index.html           # Zero-build responsive HTML/JS/SVG interface
├── tests/test_project.py         # 16 automated unit, statistical, and API tests
├── manage.py                     # Django CLI entry point
├── pytest.ini                    # pytest + pytest-django configuration
├── requirements.txt              # Pinned runtime & test dependencies
├── FINAL_PROJECT_AUDIT_REPORT.md # Fresh post-completion audit report
└── README.md
```

## Quick Start — Windows (PowerShell, Python 3.12+)
Tested on Windows 11 (NT 10.0.26300.0), PowerShell 5.1, Python 3.12.16.

```powershell
# 1. Open the project folder
Set-Location "C:\path\to\Caleb_Data_Science_CA1"

# 2. Create and activate a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1
# If script execution policy blocks Activate.ps1, use Command Prompt:
#   .venv\Scripts\activate.bat
# or call .\.venv\Scripts\python.exe directly.

# 3. Install pinned dependencies
python -m pip install -r requirements.txt

# 4. Run Django system check and test suite
python manage.py check
python -m pytest -v

# 5. Start the local development server
python manage.py runserver 127.0.0.1:8000
```

Open `http://127.0.0.1:8000` in your browser. Press `Ctrl+C` in PowerShell to stop the server.

### Quick Start — macOS / Linux
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py check && python -m pytest -v
python manage.py runserver 127.0.0.1:8000
```

### Optional Environment Variables
No `.env` file or database setup is required. By default `DEBUG` is `False` and `SECRET_KEY` is generated securely per process. To override locally in PowerShell:
```powershell
$env:DJANGO_SECRET_KEY = "your-local-random-string"
$env:DJANGO_DEBUG = "0"   # Set "1" only when debugging locally
```

### Regenerating the Dataset
To verify deterministic seed-26 reproduction:
```powershell
python data\generate.py
```

## REST API Reference
- **`GET /`** — Serves `frontend/index.html`.
- **`GET /api/analysis/`** — Returns full JSON analysis results (`rows`, `columns`, `n`, `dropped_rows`, `observed`, `expected`, `std_residuals`, profiles, chi-square distances, `chi2`, `dof`, `p_value`, `cramers_v`, `singular_values`, `eigenvalues`, `total_inertia`, `inertia_pct`, `cumulative_pct`, coordinates, contributions, `cos2`).
- **`POST /api/project/`** — Projects a supplementary row (new disease across seasons) or column (new period across diseases) without changing the active model:

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:8000/api/project/ -Method Post -ContentType "application/json" -Body '{"type":"row","counts":{"Long dry":12,"Long rainy":10,"Short dry":5,"Short rainy":3}}'
```

Invalid payloads return HTTP `400` with an error message; `GET /api/project/` returns HTTP `405`.

## Key Results Summary (Seed 26)
- **Dataset:** 600 valid observations, 0 dropped, 5 diseases × 4 seasons (min expected count = 23.50).
- **Independence test:** χ² = **35.16**, df = **12**, ***p* = 0.000442** (*p* < 0.001, rejects independence at α = 0.05).
- **Effect size:** Cramér's *V* = **0.140** (Cohen *df*\* = 3 benchmarks: 0.06 small / 0.17 medium / 0.29 large → weak/small-to-moderate practical association). Total inertia = **0.0586**.
- **Inertia:** Axis 1 = **89.21%**, Axis 2 = **9.58%** (plane = **98.79%**), Axis 3 = **1.21%**.
- **Caution:** *Typhoid fever* has low representation on plane (1+2) (cos² = **0.295**; 70.5% lies on Axis 3).

## Method Notes (For the Oral Defence)
- Correspondence matrix `P = N / n`; masses `r`, `c`; standardized residual matrix `S = Dr^(-1/2) (P - r c') Dc^(-1/2) = U Σ V'`.
- Eigenvalues `λ = Σ²`; total inertia `Φ² = Σλ = χ² / n`.
- Symmetric principal coordinates: `F = Dr^(-1/2) U Σ` (rows), `G = Dc^(-1/2) V Σ` (columns).
- Cramér's *V* = `sqrt(Φ² / (min(I, J) - 1))`; exact *p*-value via `scipy.stats.chi2.sf(chi2, dof)`.
- Supplementary row profile `h` projects passively to `h' G / σ` on each axis.
- Pearson standardized residual `(observed - expected) / sqrt(expected)`; `|z| > 2` is flagged as a descriptive visual guide, not a formal Bonferroni-adjusted test.

## Limitations & Security
- Simulated dataset with author-chosen weights and fixed equal season quotas (150 per season); findings are strictly methodological, not epidemiological.
- No personal data, no credentials, no hardcoded secrets, and no external CDN calls.
- Django's `runserver` is intended for local development and evaluation only.

## Deliverables
- Academic report: `docs/Academic_Report_Assignment_26.pdf` (source: `docs/Academic_Report_Assignment_26.html`)
- Final audit report: `FINAL_PROJECT_AUDIT_REPORT.md`
