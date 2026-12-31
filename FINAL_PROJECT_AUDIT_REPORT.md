# Final Project Audit Report — Assignment #26

**Project:** Diseases Seen in Health Centres by Season (Correspondence Analysis / AFC)  
**Student:** Caleb Tabe Nchemty Nyenty (AICS SE3C, 2026–2027)  
**Audit Date:** 31 December 2026  
**Environment Verified:** Windows 11 (`Microsoft Windows NT 10.0.26300.0`), PowerShell `5.1.26100.10248`, Python `3.12.16` (`.venv`), Chromium `154.0.8037.57` (headless CDP)  
**Previous Verdict:** PARTIALLY COMPLETE — NOT READY FOR SUBMISSION  

## Overall Verdict
**SUBSTANTIALLY COMPLETE — Technical, Statistical, Browser QA, Windows, Report, and Packaging Deliverables Ready; Final Submission Pending Student-Only Actions.**

Every deliverable executable within this environment is implemented, freshly verified, and passes. This report deliberately does **not** mark the project unconditionally "submitted" or hide remaining items that strictly require the student's confirmation, GitHub credentials, Google Classroom upload, or oral defence.

> **Disclosure:** This audit was performed immediately after completing the remaining implementation work in the same workflow. It is backed by objective, reproducible command output and cross-checks against independent libraries (`scipy`, `numpy.linalg.eigh`, `prince.CA`, headless Chromium CDP), but it is not an external instructor review. The teacher's original PDF prompt was not present in the archive; requirements were checked against the previous audit report and the user's completion brief.

---

## Reassessment Against Previous Audit & Completion Requirements

| Requirement | Previous Status | Final Status | Fresh Evidence |
|---|---|---|---|
| 200+ observations, 4+ diseases & seasons, min cell ≥ 5 | PASS | **PASS** | `data/dataset.csv`: 600 rows, 5 × 4 table, min observed = 17, min expected = 23.50 (0 cells < 5). Verified by `test_dataset_rules` & SHA-256 `09c6d3b7a6bd3b3b5d81285ad1901b44adb3130659f4b5554b876565853fb4b6`. |
| Dataset source justified, reproducible, no personal data | PARTIAL | **PARTIAL** | Simulated via `data/generate.py` (seed 26), bit-for-bit reproducible (`test_reproducibility_seed_26`), zero PII, clearly disclosed in `data/README.md`, `README.md`, UI header, and report cover/declaration. **Open:** student must confirm the instructor accepts simulated data. |
| Descriptive & Correspondence Analysis calculations | PASS | **PASS** | `analysis/ca.py` preserved and extended with exact `p_value` (`scipy.stats.chi2.sf`). Independently verified against SciPy, `np.linalg.eigh`, and `prince.CA` (all diffs ≤ `3.55e-14`; details below). |
| P-value, dof, significance vs. practical association | *(Missing)* | **PASS** | Exact `p = 0.000442` (`df = 12`, `chi2 = 35.1584`) computed in backend, returned by `/api/analysis/`, tested in `test_against_scipy` and `test_api`, displayed in UI with Cohen `df* = 3` Cramér's *V* cutoffs (`0.06 / 0.17 / 0.29`) and explicit significance-vs-effect note. |
| Django REST Framework backend & API | PASS | **PASS** | `backend/settings.py`, `backend/urls.py` preserved; `manage.py check` returned `0 issues`; `test_api` passed (200 `/`, 200 `/api/analysis/`, 200 valid POST, 400 bad type/list/malformed JSON, 405 GET). |
| New observation projection & standardized residuals | PASS | **PASS** | Supplementary row/column projection recovers active coordinates (`≤ 1.16e-15`), rejects invalid counts (6 parametrized tests), flags `small_sample` (`expected < 5`), and verified live in Chromium (valid row, small sample, valid column, reset). |
| Charts, factor map, interpretation (browser-verified) | PARTIAL | **PASS** | Live app verified in headless Chromium 154 CDP at `http://127.0.0.1:8000`. Caught & fixed factor-map SVG label collisions (`Malaria`/`Long rainy`, `Respiratory infection`/`Skin infection`, `Axis 1`), favicon 404 risk, and DRF `detail` error fallback. Post-fix: **0 console errors, 0 JS exceptions, 0 broken assets, 0 SVG overlaps/clipping across all 4 SVGs.** |
| Responsive design & error handling (desktop/tablet/mobile) | PARTIAL | **PASS** | Verified in Chromium CDP at **1280×800**, **768×1024**, and **375×812**. Caught & fixed mobile nav link split (`New observation`) and detached mobile `<label>`/`<input>`. Post-fix: **`docOverflow = false` at all 3 viewports**, wide tables scroll inside `.scroll`, error states tested for all-zero/negative/decimal (HTTP 400) and simulated `/api/analysis/` HTTP 500 outage. *(Not tested on physical iOS/Android hardware.)* |
| Automated Pytest suite | PASS (Linux, 14) | **PASS** | **16 passed, 0 failed, 0 skipped in 3.23 s** on **Windows 11 (`win32`, Python 3.12.16)** with exact pinned `requirements.txt`. |
| Windows environment run & PowerShell instructions | PARTIAL | **PASS** | Created fresh `.venv` using Python 3.12.16, installed all 7 exact pinned packages from `requirements.txt` (all Windows `cp312-win_amd64` or universal wheels), ran `manage.py check`, `pytest -v`, and live `runserver 127.0.0.1:8000`. PowerShell setup/env/API commands verified and documented in `README.md` and Report Appendix A. |
| Academic report of 20+ pages | FAIL | **PASS** | `docs/Academic_Report_Assignment_26.pdf` — **39 A4 pages** (`4,022,444 bytes`), plus source `docs/Academic_Report_Assignment_26.html`. Covers all 23 required sections, front matter (declaration, abstract, notation, TOC with page numbers, lists of figures/tables), 16 figures/real screenshots, 25 data/verification tables, worked calculations, references, and 2 appendices. Visually inspected in rendered PDF pages. |
| Public GitHub repository (8+ commits) | FAIL | **PARTIAL** | `.gitignore` hardened, secrets/caches/venv excluded, `README.md` complete, local Git repo initialized with honest real commits covering the actual project work (no fabricated history). **Open:** remote push to a public GitHub URL requires student's GitHub authentication and cannot be done from this session. Exact `git remote add` / `git push` commands are provided. |
| Google Classroom submission & oral defence | FAIL | **FAIL** *(Student action)* | Deadline: 10 January 2027. Inherently student-authenticated submission and live oral defence; not complete until performed by Caleb Tabe Nchemty Nyenty. |
| Clean verified ZIP archive | *(Pending)* | **PASS** | `Caleb_Data_Science_CA1_Final.zip` created excluding `.venv/`, `__pycache__/`, `.pytest_cache/`, temp files, and secrets; integrity and contents verified programmatically. |

*`NOT APPLICABLE`:* Database migrations / user auth / production deployment TLS (project is a stateless local CSV read + projection demonstration with zero PII).

---

## 1. Fresh Pytest Results (Windows 11)
Command: `.venv\Scripts\python.exe -m pytest -v` and `.venv\Scripts\python.exe manage.py check`
- Platform: `win32 -- Python 3.12.16, pytest-9.2.0, pytest-django-4.14.0, Django-6.1.4`
- Result: **`16 passed in 3.23s`** (0 failed, 0 skipped, 0 warnings)
- `manage.py check`: **`System check identified no issues (0 silenced).`**

Tests passing: `test_dataset_rules`, `test_against_scipy`, `test_inertia_and_quality`, `test_distances_match_coordinates`, `test_barycentre_and_transition`, `test_reproducibility_seed_26`, `test_projecting_existing_line_gives_its_coordinates[row]`, `test_projecting_existing_line_gives_its_coordinates[column]`, 6 × `test_bad_counts[...]`, `test_load_cleans_and_rejects`, `test_api`.

---

## 2. Independent Statistical Validation Results (Seed 26)
Dataset SHA-256: `09c6d3b7a6bd3b3b5d81285ad1901b44adb3130659f4b5554b876565853fb4b6` (`17,299 bytes`, 600 valid rows, 0 dropped, 0 missing, 0 duplicate IDs, exact match to `generate.py` seed 26).

| Metric | `analysis/ca.py` | Reference Check | Max \|Diff\| |
|---|---|---|---|
| Pearson χ² | `35.158359` | `scipy.stats.chi2_contingency(correction=False)` | `3.55e-14` |
| Degrees of freedom | `12` | `scipy.stats.chi2_contingency` | `0` |
| Exact *p*-value | `0.00044187` | `scipy.stats.chi2_contingency` / `chi2.sf` | `5.26e-18` |
| Log-likelihood *G*-test *(cross-check)* | *(report only)* | `G = 35.0521`, `p = 0.000459` | Confirms χ² |
| Expected frequencies *E* | min `23.50`, max `43.25` | `scipy.stats.chi2_contingency` | `7.11e-15` |
| Cramér's *V* | `0.139758` | `scipy.stats.contingency.association` | `8.33e-17` |
| Eigenvalues (Axes 1, 2, 3) | `[0.052276, 0.005613, 0.000708]` | `np.linalg.eigh` / `prince.CA 0.24.0` | `5.55e-17` / `3.47e-17` |
| Total inertia & shares | `0.058597` (`89.21% / 9.58% / 1.21%`) | Frobenius norm `sum(S²)` | `4.86e-17` |
| Row / col coords (sign-aligned) | Symmetric principal | `np.linalg.eigh` / `prince.CA` | `≤ 2.22e-16` / `≤ 1.42e-15` |
| Transition equations (`F ↔ G`) | Manual matrix check | Exact recovery | `≤ 1.19e-15` |
| Active line projection (`Malaria`, `Long rainy`) | `ca.project()` | Active coordinates | `≤ 1.16e-15` |

- **Interpretation safeguard:** *p* = `0.000442` rejects independence at α = 0.05, 0.01, and 0.001, yet Cramér's *V* = `0.140` (Cohen's *w* = `0.242`) falls in the **small / weak-to-moderate** tier for `df* = 3` (Cohen 1988 cutoffs: `0.058 / 0.173 / 0.289`).
- **Residual nuance documented:** Pearson standardized residuals flag 3 cells (`|z| > 2`): *Malaria × Long rainy* (`+3.00`), *Malaria × Long dry* (`-2.47`), and *Respiratory infection × Long dry* (`+2.30`). Haberman adjusted residuals additionally flag *Respiratory infection × Long rainy* (`-2.53` vs. `-1.94` Pearson).
- **Quality caution:** *Typhoid fever* has Plane `(1+2)` cos² = `0.2950` (`70.50%` on Axis 3).
- **Simulation check:** Noise-free generating weights yield `χ² = 34.46`, `p = 0.000570`, `V = 0.1384`, inertia `92.0% / 4.8% / 3.1%`.

---

## 3. Browser Verification Results (Live Server, Headless Chromium 154 CDP)
Note: The `chrome_devtools` MCP subagent could not attach to a pre-existing user Chrome session because Chrome remote debugging was disabled (`DevToolsActivePort` missing). Live interactive verification was therefore executed directly against `http://127.0.0.1:8000` using locally cached Puppeteer Chromium `154.0.8037.57` over Chrome DevTools Protocol (`verify_browser.mjs`).

**Issues found during first pass and fixed minimally:**
1. Factor map SVG label overlaps (`Malaria`/`Long rainy`, `Respiratory infection`/`Skin infection`, `Axis 1 (89.2%)`). Fixed with a 14-candidate bounding-box collision avoider, leader lines, white text halos, and reserved axis-label boxes.
2. Mobile (`375×812`) navigation link `New observation` wrapped mid-phrase. Fixed with `flex-wrap` + `white-space: nowrap`.
3. Mobile (`375×812`) form labels detached from numeric inputs. Fixed with `inline-flex` label groups.
4. DRF malformed-JSON `{"detail": "..."}` fallback & inline SVG favicon (prevents `/favicon.ico` 404).

**Post-fix verified pass:**
- Console errors: **0** | JS runtime exceptions: **0** | Failed/404 assets: **0** | Broken images: **0**
- Document horizontal overflow: Desktop (`1280×800`) **false**, Tablet (`768×1024`) **false**, Mobile (`375×812`) **false**
- SVG overlaps & clipping: Disease bars `0/0`, Season bars `0/0`, Explained inertia bars `0/0`, Factor map **`0/0`**
- Interactive flows: All-zero/negative/decimal inputs → HTTP `400` + `#msg` alert; valid row (`[12,10,5,3]`) → HTTP `200` + red marker + coords `(0.114, -0.385, -0.273)`; tiny sample (`[2,1,0,1]`) → `small_sample` warning; valid column (`[20,40,12,10,18]`) → HTTP `200` + *Malaria* over-represented; type toggle resets cleanly; simulated HTTP `500` on `/api/analysis/` shows clear recovery message.
- Minor cosmetic note: When rescaled far downward by a projected supplementary point (e.g., `y = -0.385`), the automated placement for `Typhoid fever` can sit tightly adjacent to `Short rainy`; white text halos preserve legibility.

---

## 4. Windows Environment Verification
- **OS:** Windows 11 (`Microsoft Windows NT 10.0.26300.0`), PowerShell `5.1.26100.10248`
- **Python:** `3.12.16` in isolated `.venv`
- **Dependencies:** All 7 pinned packages in `requirements.txt` installed cleanly from Windows wheels (`Django 6.1.4`, `djangorestframework 3.18.3`, `numpy 2.6.0`, `pandas 3.1.2`, `scipy 1.18.1`, `pytest 9.2.0`, `pytest-django 4.14.0`).
- **Paths & startup:** `pathlib.Path` used throughout; `index.html` read explicitly with `encoding="utf-8"`; `manage.py runserver 127.0.0.1:8000 --noreload` served requests cleanly with zero errors.

---

## 5. Academic Report Verification
- **File:** `docs/Academic_Report_Assignment_26.pdf` (plus editable source `docs/Academic_Report_Assignment_26.html`)
- **Size:** `4,022,444 bytes`
- **Page count:** **39 A4 pages** (exceeds 20-page minimum with dense substantive content, zero filler)
- **Sections:** All 23 required numbered sections + Cover, Declaration & Abstract, Notation & Acronyms, TOC (with exact verified page numbers), Lists of Figures (16) and Tables (25), References (14 canonical, real sources), Appendix A (Windows PowerShell setup), Appendix B (API & SHA-256 inventory).
- **Visual inspection:** Rendered PDF pages inspected directly (`page_image`), confirming readable typography, running headers/footers, equations, vector diagrams, charts, and real Chromium screenshots.

---

## 6. GitHub Readiness & Outstanding Limitations
- **Ready locally:** Complete `.gitignore` (excludes `.venv/`, `__pycache__/`, `.pytest_cache/`, `.env`, `*.zip`, IDE/OS artifacts), complete `README.md`, zero secrets or credentials, clean local Git repository with honest commits based strictly on actual changes.
- **Limitations remaining:**
  1. Dataset is **simulated** with author-chosen weights and fixed equal season quotas (150/season) — findings are methodological, not epidemiological.
  2. Remote GitHub creation/push requires the student's authentication (instructions included in `README.md` and Report Appendix A).
  3. Web client displays only the primary `(Axis 1, Axis 2)` plane; `(Axis 1, Axis 3)` is presented in Report Figure 15.
  4. Physical mobile/tablet hardware was not tested (verified via Chromium 154 responsive emulation).
  5. Teacher confirmation of simulated data, Google Classroom upload (deadline 10 January 2027), and oral defence remain student actions.
