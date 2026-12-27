# ME7754 — Advanced CFD (2026/27): Question 2, Sections 2.3 & 2.4 Verification Summary

**Aerofoil:** NACA 2412 (closed TE, `-0.1036 * x^4`), $c = 1.0\text{ m}$, span $b = 0.2\text{ m}$  
**Flow Conditions:** $\alpha = 6.0^\circ$ ($U_x = 17.901394\text{ m/s}$, $U_y = 1.881512\text{ m/s}$, $U_\infty = 18.0\text{ m/s}$), $T_\infty = 297.15\text{ K}$, $p_\infty = 101{,}325\text{ Pa}$, $\rho = 1.187876\text{ kg/m}^3$, $\mu = 1.832400 \times 10^{-5}\text{ Pa}\cdot\text{s}$, $Re_c = 1.1669 \times 10^6$  
**Turbulence & Numerics:** SST $k\text{-}\omega$ (Automatic Wall Function), High Resolution advection & turbulence numerics, Isothermal $297.15\text{ K}$, Double Precision (`cfx5solve.exe -double -par-local -partition 4`), Inlet & Initialisation Turbulence: `Option = Medium Intensity and Eddy Viscosity Ratio` (CFX default `5%` turbulence intensity, $\mu_t/\mu = 10$).

---

## 1. Environment, `.wbpz` Contents & Schematic Note (Step 0)
- **Installed ANSYS Version:** ANSYS Academic Student **2026 R1** (`26.1.0.0`, `R261RC2P01`) installed at `D:\ansys_inst\ANSYS Inc\ANSYS Student\v261`.
- **Available Tools Verified:**
  - `RunWB2.exe` (Workbench 2026 R1)
  - **DesignModeler** (used for C-domain + NACA 2412 + BOI wake geometry via [naca2412_dm_coords.txt](file:///D:/ME7754/geom/naca2412_dm_coords.txt); this 2026 R1 Student media omits SpaceClaim/Discovery CAD)
  - **ANSYS Meshing** (with `Fluid Flow (CFX)` physics/solver preference)
  - **CFX-Pre / CFX-Solver / CFX Monitor Exporter / CFD-Post** (`cfx5pre.exe`, `cfx5solve.exe`, `cfx5mondata.exe`, `cfdpost.exe`)
- **Workspace & Disk Allocation:** Working deliverables stored under `D:\ME7754\`, with ANSYS/CFX `TEMP`/`TMP` pointed to `C:\ME7754_tmp` due to limited free space on `D:`.
- **Student License Cap Verification:** All three meshes stay strictly below the **512,000** node/element Academic Student cap on both **nodes** and **elements** (`421,000` nodes and `336,056` elements on the Fine mesh).
- **`.wbpz` Archive Verification (`ME7754_NACA2412_CFX.wbpz`, `63,546,657` B / `63.55 MB`):** Direct ZIP inspection confirms the archive contains `naca2412_fine.wbpj`, Geometry (`CFX.agdb`), Fine Mesh (`CFX.cmdb` / `CFX.mshdb`), and CFX Setup (`Fluid Flow CFX.cfx` / `Fluid Flow CFX.def`), and does **not** embed the converged `178.48 MB` `naca2412_fine_001.res` solution file (all `.def`/`.res`/`.out` solver files were executed via `cfx5solve.exe` CLI and reside in `D:\ME7754\results\`). Headless GUI schematic screenshot `fig_wb_schematic.png` was skipped cleanly since runs were executed in batch/CLI mode outside an interactive Workbench GUI session.

---

## 2. Three-Level Mesh Quality & Grid Convergence Index (GCI)

All three grids share identical topology (`SOLID_FLUID`, `AIRFOIL`, `INLET`, `OUTLET`, `SYMMETRY_SIDES`), `Sweep` extrusion with constant spanwise divisions `N_SPAN = 4` (`Z = 0.2 m`), `BOI_WAKE` wake refinement (`0` elements meshed inside BOI body), two-way LE/TE airfoil edge clustering (`BiasFactor = 4.0`), and 2D Sweep `Inflation` (`FirstLayerHeight = 2.000637e-5 m`, `MaximumLayers = 32`, `GrowthRate = 1.2`).

### 2.1 Mesh Quality Table (ANSYS Meshing & CFX Solver)

| Parameter / Metric | Coarse | Medium | Fine |
| :--- | :---: | :---: | :---: |
| Global Element Size [m] | `0.65` | `0.43` | `0.29` |
| BOI Wake Box Element Size [m] | `0.055` | `0.033` | `0.022` |
| Airfoil Edge Divisions (per side, `Bias=4.0`) | `96` | `150` | `225` |
| Curvature Normal Angle [deg] | `8.0` | `6.0` | `4.0` |
| Spanwise Divisions (`N_SPAN`) | `4` | `4` | `4` |
| **Nodes** | **101,210** | **216,375** | **421,000** |
| **Elements (Total)** | **80,452** | **172,444** | **336,056** |
| Hex8 / Wedge6 / Tet4 | `80,080` / `372` / `0` | `171,588` / `856` / `0` | `334,316` / `1,740` / `0` |
| Orthogonal Quality (Min / Avg / Max) | `0.000681` / `0.944476` / `1.000000` | `0.001123` / `0.964406` / `1.000000` | `0.001707` / `0.974896` / `1.000000` |
| Skewness (Min / Avg / Max) | `0.000204` / `0.179238` / `0.999319` | `0.000075` / `0.151647` / `0.998877` | `0.000046` / `0.132270` / `0.998293` |
| Aspect Ratio (Min / Avg / Max) | `1.0169` / `138.59` / `4,365.0` | `1.0458` / `103.41` / `4,012.3` | `1.0567` / `81.71` / `4,018.9` |
| Element Quality (Min / Avg / Max) | `4.028e-5` / `0.540844` / `0.999607` | `2.754e-5` / `0.554052` / `0.996743` | `1.885e-5` / `0.436629` / `0.997617` |
| CFX `.out` Min Orthog. Angle [deg] (`%OK`) | `3.6` (`100%`) | `3.7` (`100%`) | `4.0` (`100%`) |
| CFX `.out` Max Exp. Factor / Max AR | `11 ok` / `14,225 ok` | `10 ok` / `13,466 ok` | `9 ok` / `13,230 ok` |

*(Note: Minimum orthogonal quality `< 0.01` occurs in `< 1%` of cells right at the sharp `14.2°` closed trailing-edge wedge; `100%` of cells pass CFX solver quality checks.)*

### 2.2 Grid Convergence Index (Celik et al., 2008) — Verbatim [gci_output.txt](file:///D:/ME7754/results/gci_output.txt)

Self-test (`python D:\ME7754\gci_postprocess.py --selftest`) passed prior to production evaluation.

```text
h fine/medium/coarse [m]: 0.093222 0.130137 0.190527

CL
  r21                    1.395988
  r32                    1.464049
  eps32/eps21            1.726000
  p                      1.148704
  phi_ext_21             0.842269
  e_a_21 [%]             0.578382
  e_ext_21 [%]           1.254071
  GCI_fine_21 [%]        1.548174
  GCI_32 [%]             2.258091
  asymptotic ratio       0.994249

CD
  r21                    1.395988
  r32                    1.464049
  eps32/eps21            2.483162
  p                      2.153397
  phi_ext_21             0.014377
  e_a_21 [%]             1.950013
  e_ext_21 [%]           1.890271
  GCI_fine_21 [%]        2.319003
  GCI_32 [%]             4.665541
  asymptotic ratio       0.980873
```

Both refinement ratios exceed `1.3` ($r_{21} = 1.396$, $r_{32} = 1.464$), convergence is strictly monotonic across all three levels, asymptotic ratios are `0.994` ($C_L$) and `0.981` ($C_D$, near `1.0`), and fine-grid discretization uncertainty is **`1.55%`** in $C_L$ and **`2.32%`** in $C_D$.

---

## 3. Solver Convergence Table (CFX Double Precision)

| Metric | Coarse | Medium | Fine |
| :--- | :---: | :---: | :---: |
| Outer Loop Iterations | `122` | `73` | `77` |
| Solver Wall Clock Time [s] | `100.23` | `142.61` | `302.74` |
| Total CPU Seconds [s] | `411.3` | `577.6` | `1,212.0` |
| Termination Status | `All target criteria reached` | `All target criteria reached` | `All target criteria reached` |
| Final RMS `U-Mom` | `4.7E-07` | `9.8E-07` | `9.6E-07` |
| Final RMS `V-Mom` | `9.7E-07` | `4.5E-07` | `4.6E-07` |
| Final RMS `W-Mom` | `1.5E-09` | `1.1E-08` | `1.6E-09` |
| Final RMS `P-Mass` | `6.3E-08` | `3.1E-07` | `9.2E-08` |
| Final RMS `K-TurbKE` | `6.4E-06` | `1.2E-05` | `1.3E-05` |
| Final RMS `O-TurbFreq` | `7.4E-08` | `4.0E-07` | `1.7E-07` |
| Normalised `P-Mass` Imbalance [%] | `-0.0000` | `-0.0000` | `-0.0000` |
| Normalised `U-Mom` / `V-Mom` Imbalance [%] | `-0.0000` / `0.0000` | `-0.0000` / `-0.0001` | `-0.0000` / `-0.0000` |
| CEL `Mon MassImbalance` [%] | `3.43e-09` | `4.03e-09` | `1.22e-08` |

---

## 4. Aerodynamic Results & Near-Wall Diagnostics

### 4.1 Exact `.out` Wall Force Tables vs. CEL Monitors

Dynamic force denominator: $q_\infty S_{\text{ref}} = 0.5 \times 1.187876 \times 18.0^2 \times (1.0 \times 0.2) = 38.487182\text{ N}$.

| Quantity | Coarse | Medium | Fine |
| :--- | :---: | :---: | :---: |
| `.out` Pressure Force $(F_{x,p}, F_{y,p})$ [N] | `(-3.1995, 33.184)` | `(-3.1977, 32.855)` | `(-3.1914, 32.665)` |
| `.out` Viscous Force $(F_{x,v}, F_{y,v})$ [N] | `(0.31326, 0.036877)` | `(0.31856, 0.037150)` | `(0.32117, 0.037198)` |
| **$C_L$ (from `.out` force tables)** | **0.866278** | **0.857764** | **0.852831** |
| **$C_L$ (CEL `Mon CL`)** | `0.866288` | `0.857768` | `0.852823` |
| **$C_D$ (from `.out` force tables)** | **0.015644** | **0.014935** | **0.014649** |
| **$C_D$ (CEL `Mon CD`)** | `0.015645` | `0.014936` | `0.014648` |
| **$C_{D,p}$ (pressure drag, `.out`)** | `0.007449` | `0.006602` | **0.006249** (`42.7%`) |
| **$C_{D,v}$ (viscous drag, `.out`)** | `0.008195` | `0.008333` | **0.008400** (`57.3%`) |
| **$L/D$ ratio (`.out`)** | `55.37` | `57.43` | **58.22** |
| CEL `Mon YplusMax` (Solver $y^+$) | `2.6488` | `2.6600` | `2.6554` |

### 4.2 Fine-Mesh CFD-Post Surface & Boundary-Layer Diagnostics
- **Midplane Surface Pressure Coefficient** ([cp_upper_lower.csv](file:///D:/ME7754/post/cp_upper_lower.csv), 450 points):
  - $C_{p,\min} = \mathbf{-2.0903}$ at $x/c = 0.00802$, $y = +0.01763\text{ m}$ (upper LE suction peak)
  - $C_{p,\max} = \mathbf{+1.0066}$ at $x/c = 0.00744$, $y = -0.01279\text{ m}$ (lower LE stagnation point)
- **Wall $y^+$** ([yplus_airfoil.csv](file:///D:/ME7754/post/yplus_airfoil.csv) & [fig_cfx_yplus_contour.png](file:///D:/ME7754/post/fig_cfx_yplus_contour.png)):
  - Midplane ($Z = 0.1\text{ m}$): $y^+_{\min} = \mathbf{0.2099}$, $y^+_{\text{avg}} = \mathbf{1.0500}$ (arc-weighted; `1.0524` arithmetic mean, meeting the $\le 1.5$ viscous-sublayer target), $y^+_{\max} = \mathbf{2.6600}$ (localized at LE suction peak).
  - Full 3D `AirfoilWall` contour range: `0.2072` to `2.599`.
- **Upper-Surface Boundary-Layer Thickness $\delta_{99}$** (from `bl_profiles_x*.csv` edge speeds):
  - $x/c = 0.25$: $\delta_{99} = \mathbf{5.92\text{ mm}}$ ($u_{\text{edge}} = 25.50\text{ m/s}$)
  - $x/c = 0.50$: $\delta_{99} = \mathbf{12.00\text{ mm}}$ ($u_{\text{edge}} = 22.65\text{ m/s}$)
  - $x/c = 0.75$: $\delta_{99} = \mathbf{19.45\text{ mm}}$ ($u_{\text{edge}} = 20.13\text{ m/s}$)
  - Smooth monotonic growth approaching the Section 2.2 turbulent trailing-edge estimate $\delta(c) = 22.636\text{ mm}$ inside the `34.093 mm` inflation envelope.

---

## 5. Validation Against Analytical & Experimental Benchmarks

| Method / Source | $Re_c$ | $C_L$ ($\alpha = 6^\circ$) | $C_D$ ($\alpha = 6^\circ$) | $C_{p,\min}$ | Physical Interpretation |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Present CFX SST (Fine, `336K`)** | **$1.17 \times 10^6$** | **0.8528** | **0.01465** | **-2.090** | Full-chord turbulent RANS with 32-layer viscous BL resolution |
| Richardson Extrap. ($\phi_{\text{ext}}^{21}$) | $1.17 \times 10^6$ | `0.8423` | `0.01438` | — | Continuum limit (`GCI_21 = 1.55%` / `2.32%`) |
| Abbott & von Doenhoff (1959) NASA | $\sim 3 \times 10^6$ | `0.85–0.90` | `0.008–0.012` | — | Higher $Re_c$ + natural laminar-turbulent transition lowers $C_D$ |
| Thin-Airfoil Theory | Inviscid | `0.8861` | `0` | — | Linear inviscid slope ($2\pi(\alpha - \alpha_0)$); neglects thickness & BL |
| Hess–Smith Panel Method | Inviscid | `0.9778` | `0` | `-2.498` | Overpredicts $C_L$ (`+14.7%`) and suction peak (`-2.498` vs `-2.090`) due to zero BL decambering |

**Sanity-Check Gates:** All Fine-mesh gates pass cleanly — $C_L = 0.8528 \in [0.78, 0.95]$, $C_D = 0.01465 \in [0.009, 0.022]$, $y^+_{\text{avg}} = 1.05 \le 1.5$, mass imbalance $= 0.0000\% < 0.1\%$, and $C_{p,\min} = -2.09 \in [-2.7, -2.0]$.

---

## 6. Bonus Sensitivity Studies (Medium Mesh, `172,444` Elements, Double Precision)

Both bonus studies reuse the exact Medium-mesh `.def` topology (`172,444` elements, `216,375` nodes, zero remeshing) with physics edited cleanly via `cfx5cmds.exe -write` and solved via `cfx5solve.exe -double -par-local -partition 4`.

### 6.1 Angle-of-Attack Polar ($\alpha = 4^\circ, 6^\circ, 8^\circ$, Fully Turbulent SST)

| $\alpha$ [deg] | $(U_x, U_y)$ [m/s] | Iterations | Wall Time [s] | `P-Mass` Imbal. [%] | `.out` Pressure Force [N] | `.out` Viscous Force [N] | **$C_L$** | **$C_D$** | **$C_{D,p}$** | **$C_{D,v}$** | **$L/D$** |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`4°`** | `(17.956153, 1.255617)` | `79` | `153.66` | `0.0000` | `(-1.5669, 24.899)` | `(0.32827, 0.025969)` | **0.648285** | **0.013071** | `0.004515` | `0.008556` | `49.60` |
| **`6°`** | `(17.901394, 1.881512)` | `73` | `142.61` | `-0.0000` | `(-3.1977, 32.855)` | `(0.31856, 0.037150)` | **0.857764** | **0.014935** | `0.006602` | `0.008333` | `57.43` |
| **`8°`** | `(17.824826, 2.505116)` | `79` | `162.37` | `-0.0000` | `(-5.2972, 40.349)` | `(0.30463, 0.048567)` | **1.057475** | **0.017623** | `0.009610` | `0.008014` | `60.00` |

- **Linear Lift Slope:** $\mathrm{d}C_L/\mathrm{d}\alpha = 0.1023\text{ deg}^{-1}$ ($5.86\text{ rad}^{-1}$) across $4^\circ\text{--}8^\circ$, matching Abbott & von Doenhoff smooth $C_L \approx 0.65, 0.87, 1.08$ within `~0.3–2.1%`.
- **Drag Physics:** Pressure drag $C_{D,p}$ more than doubles (`0.00452 -> 0.00961`, rising from `34.5%` to `54.5%` of total $C_D$) as adverse upper-surface pressure gradients grow with incidence, while skin friction $C_{D,v}$ declines slightly (`0.00856 -> 0.00801`). See [fig_aoa_polar.png](file:///D:/ME7754/figures/fig_aoa_polar.png).

### 6.2 Transition Model Sensitivity ($\gamma\text{-}\text{Re}_\theta$ SST vs. Fully Turbulent SST at $\alpha = 6^\circ$)

Configured on the Medium mesh using `TRANSITIONAL TURBULENCE: Option = Gamma Theta Model` (`TRANSITION ONSET CORRELATION: Option = Langtry Menter`) with low freestream turbulence (`Fractional Intensity = 0.01`, `Eddy Viscosity Ratio = 1`). After `429` iterations (`Timescale Factor = 1.0`, `naca2412_medium_gamma_theta_002.out`), a mild laminar-separation-bubble oscillation settled around `CL ≈ 0.872–0.878`, `CD ≈ 0.0099–0.0102`; a damped continuation to `580` iterations (`Timescale Factor = 0.2`, `naca2412_medium_gamma_theta_003.out`) reduced `P-Mass` imbalance to `-0.0000%` (`U-Mom` RMS `7.7E-05`, `P-Mass` RMS `9.3E-07`).

| Turbulence Model ($\alpha = 6^\circ$, Medium) | Inlet TI / $\mu_t/\mu$ | Iterations | `P-Mass` Imbal. [%] | `.out` Pressure Force [N] | `.out` Viscous Force [N] | **$C_L$** | **$C_D$** | **$C_{D,p}$** | **$C_{D,v}$** | **$L/D$** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Fully Turbulent SST $k\text{-}\omega$** (`_001`) | `5%` / `10` (Medium) | `73` | `-0.0000` | `(-3.1977, 32.855)` | `(0.31856, 0.037150)` | `0.857764` | `0.014935` | `0.006602` | `0.008333` | `57.43` |
| **$\gamma\text{-}\text{Re}_\theta$ Transition SST** (`_002`) | `1%` / `1` | `429` | `0.0000` | `(-3.2938, 33.418)` | `(0.17411, 0.014248)` | `0.872374` | `0.010186` | `0.005648` | `0.004538` | `85.65` |
| **$\gamma\text{-}\text{Re}_\theta$ Transition SST** (`_003`, damped) | `1%` / `1` | `580` | `-0.0000` | `(-3.3007, 33.512)` | `(0.16601, 0.014004)` | **0.874837** | **0.010053** | **0.005725** | **0.004328** | **87.02** |
| **Change vs. Fully Turbulent (`_003`)** | — | — | — | — | — | **`+2.0%`** | **`-32.7%`** | **`-13.3%`** | **`-48.1%`** | **`+51.5%`** |

- **Physical & Engineering Insight (AHEP4 M2/M3):** Enabling the $\gamma\text{-}\text{Re}_\theta$ transition transport equations allows an extended laminar boundary layer over the forward favourable-pressure-gradient region before transition, cutting viscous skin-friction drag $C_{D,v}$ by **`48.1%`** (`0.008333 -> 0.004328`) and total drag $C_D$ by **`32.7%`** (`0.014935 -> 0.010053`), bringing CFX (`0.01005`) right in line with Abbott & von Doenhoff smooth wind-tunnel data (`0.008–0.012`), whereas fully turbulent SST (`0.01494`) intentionally represents conservative/tripped leading-edge roughness behaviour (`0.0165–0.0175`).

---

## 7. Deliverable File Checklist

### Workbench Archive & Scripts
- [ME7754_NACA2412_CFX.wbpz](file:///D:/ME7754/ME7754_NACA2412_CFX.wbpz) (`63,546,657` bytes) — Workbench archive (`IncludeUserFiles=True`: Geometry + Fine Mesh `336,056` cells + CFX Setup `.cfx`/`.def`)
- [naca2412_geom.wbpj](file:///D:/ME7754/geom/naca2412_geom.wbpj) (`27,124` bytes) — Base DesignModeler geometry project
- [naca2412_dm_coords.txt](file:///D:/ME7754/geom/naca2412_dm_coords.txt) (`10,273` bytes) — Closed-TE NACA 2412 coordinates (`120` pts/side)
- [spaceclaim_naca2412_v2.py](file:///D:/ME7754/geom/spaceclaim_naca2412_v2.py) (`9,115` bytes)
- [cfx_naca2412_setup_v2.ccl](file:///D:/ME7754/cfx_naca2412_setup_v2.ccl) (`7,916` bytes)
- [cfdpost_export_me7754.cse](file:///D:/ME7754/post/cfdpost_export_me7754.cse) (`6,115` bytes)
- [gci_postprocess.py](file:///D:/ME7754/gci_postprocess.py) (`3,292` bytes)

### CFX Solver Outputs (`D:\ME7754\results\`)
- [gci_output.txt](file:///D:/ME7754/results/gci_output.txt) (`1,534` bytes)
- Coarse: [naca2412_coarse.def](file:///D:/ME7754/results/coarse/naca2412_coarse.def) (`2,844,468` B), [naca2412_coarse_001.out](file:///D:/ME7754/results/coarse/naca2412_coarse_001.out) (`184,413` B), [naca2412_coarse_001.res](file:///D:/ME7754/results/coarse/naca2412_coarse_001.res) (`45,533,018` B)
- Medium: [naca2412_medium.def](file:///D:/ME7754/results/medium/naca2412_medium.def) (`6,157,277` B), [naca2412_medium_001.out](file:///D:/ME7754/results/medium/naca2412_medium_001.out) (`129,085` B), [naca2412_medium_001.res](file:///D:/ME7754/results/medium/naca2412_medium_001.res) (`93,875,071` B)
- Bonus AoA Polar (`4°` & `8°`, Medium): [naca2412_medium_aoa4_001.out](file:///D:/ME7754/results/bonus_aoa4/naca2412_medium_aoa4_001.out), [naca2412_medium_aoa8_001.out](file:///D:/ME7754/results/bonus_aoa8/naca2412_medium_aoa8_001.out)
- Bonus Transition (`gamma-theta`, Medium): [naca2412_medium_gamma_theta_002.out](file:///D:/ME7754/results/bonus_gamma_theta/naca2412_medium_gamma_theta_002.out), [naca2412_medium_gamma_theta_003.out](file:///D:/ME7754/results/bonus_gamma_theta/naca2412_medium_gamma_theta_003.out)
- Fine: [naca2412_fine.def](file:///D:/ME7754/results/fine/naca2412_fine.def) (`12,154,877` B), [naca2412_fine_001.out](file:///D:/ME7754/results/fine/naca2412_fine_001.out) (`133,897` B), [naca2412_fine_001.res](file:///D:/ME7754/results/fine/naca2412_fine_001.res) (`178,476,647` B)

### CFD-Post CSVs & Flow Figures (`D:\ME7754\post\`)
- [cp_upper_lower.csv](file:///D:/ME7754/post/cp_upper_lower.csv) (`29,504` B)
- [yplus_airfoil.csv](file:///D:/ME7754/post/yplus_airfoil.csv) (`29,105` B)
- [bl_profiles_x025.csv](file:///D:/ME7754/post/bl_profiles_x025.csv) (`128,184` B)
- [bl_profiles_x050.csv](file:///D:/ME7754/post/bl_profiles_x050.csv) (`130,185` B)
- [bl_profiles_x075.csv](file:///D:/ME7754/post/bl_profiles_x075.csv) (`130,185` B)
- [fig_cfx_pressure_contour.png](file:///D:/ME7754/post/fig_cfx_pressure_contour.png) (`126,318` B)
- [fig_cfx_velocity_contour.png](file:///D:/ME7754/post/fig_cfx_velocity_contour.png) (`124,871` B)
- [fig_cfx_streamlines.png](file:///D:/ME7754/post/fig_cfx_streamlines.png) (`152,779` B)
- [fig_cfx_tke_contour.png](file:///D:/ME7754/post/fig_cfx_tke_contour.png) (`109,677` B)
- [fig_cfx_le_closeup_velocity.png](file:///D:/ME7754/post/fig_cfx_le_closeup_velocity.png) (`137,566` B)
- [fig_cfx_yplus_contour.png](file:///D:/ME7754/post/fig_cfx_yplus_contour.png) (`103,538` B)

### Mesh, Convergence & Post-Processing Plots (`D:\ME7754\figures\`)
- [fig_mesh_full_domain.png](file:///D:/ME7754/figures/fig_mesh_full_domain.png) (`232,629` B)
- [fig_mesh_airfoil_closeup.png](file:///D:/ME7754/figures/fig_mesh_airfoil_closeup.png) (`267,479` B)
- [fig_mesh_le_inflation.png](file:///D:/ME7754/figures/fig_mesh_le_inflation.png) (`123,277` B)
- [fig_mesh_te_wake.png](file:///D:/ME7754/figures/fig_mesh_te_wake.png) (`129,708` B)
- [fig_cfx_residuals.png](file:///D:/ME7754/figures/fig_cfx_residuals.png) (`175,232` B)
- [fig_cfx_monitors_cl_cd.png](file:///D:/ME7754/figures/fig_cfx_monitors_cl_cd.png) (`180,503` B)
- [fig_cp_distribution.png](file:///D:/ME7754/figures/fig_cp_distribution.png) (`106,743` B)
- [fig_bl_profiles.png](file:///D:/ME7754/figures/fig_bl_profiles.png) (`101,939` B)
- [fig_yplus_distribution.png](file:///D:/ME7754/figures/fig_yplus_distribution.png) (`83,605` B)
- [fig_gci_convergence.png](file:///D:/ME7754/figures/fig_gci_convergence.png) (`105,017` B)
- [fig_aoa_polar.png](file:///D:/ME7754/figures/fig_aoa_polar.png) (Bonus AoA Polar vs. Abbott & von Doenhoff 1959)
