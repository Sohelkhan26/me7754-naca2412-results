import os, csv, json, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.size": 11,
    "axes.titlesize": 12,
    "axes.labelsize": 11,
    "legend.fontsize": 9.5,
    "figure.dpi": 200,
    "axes.grid": True,
    "grid.alpha": 0.3,
})

def load_cfdpost_csv(path):
    lines = open(path, "r").read().splitlines()
    idx = lines.index("[Data]")
    headers = [h.strip() for h in lines[idx + 1].split(",")]
    rows = []
    for ln in lines[idx + 2:]:
        if not ln.strip():
            continue
        vals = [float(x) if x.strip() != "null" else float("nan") for x in ln.split(",")]
        rows.append(vals)
    arr = np.array(rows)
    return headers, arr

def load_mon_csv(path):
    with open(path, "r") as f:
        r = csv.reader(f)
        hdr = next(r)
        rows = []
        for row in r:
            rows.append([float(x) if x.strip() != "" else float("nan") for x in row])
    return hdr, np.array(rows)

summary = {}

# 1. Cp distribution
h_cp, d_cp = load_cfdpost_csv(r"D:\ME7754\post\cp_upper_lower.csv")
x_cp, y_cp, p_cp, cp = d_cp[:, 0], d_cp[:, 1], d_cp[:, 2], d_cp[:, 3]
# Sort upper & lower cleanly using NACA 2412 camber line
def camber(x):
    return np.where(x < 0.4, 0.02 / 0.16 * (0.8 * x - x**2), 0.02 / 0.36 * (0.2 + 0.8 * x - x**2))
yc = camber(np.clip(x_cp, 0.0, 1.0))
upper_mask = y_cp >= yc - 1e-6
lower_mask = y_cp < yc - 1e-6
xu, cpu = x_cp[upper_mask], cp[upper_mask]
xl, cpl = x_cp[lower_mask], cp[lower_mask]
iu, il = np.argsort(xu), np.argsort(xl)
xu, cpu = xu[iu], cpu[iu]
xl, cpl = xl[il], cpl[il]

idx_min = int(np.argmin(cp))
idx_max = int(np.argmax(cp))
summary["cp_midplane"] = {
    "cp_min": float(cp[idx_min]), "x_min": float(x_cp[idx_min]), "y_min": float(y_cp[idx_min]),
    "cp_max": float(cp[idx_max]), "x_max": float(x_cp[idx_max]), "y_max": float(y_cp[idx_max]),
    "n_points": int(len(cp)),
}

fig, ax = plt.subplots(figsize=(8.2, 5.2))
ax.plot(xu, cpu, "b-", lw=2.0, label="Upper (suction) surface")
ax.plot(xl, cpl, "r--", lw=2.0, label="Lower (pressure) surface")
ax.axhline(-2.498, color="gray", ls=":", lw=1.4, label=r"Hess-Smith inviscid $C_{p,\min} = -2.498$")
ax.scatter([x_cp[idx_min]], [cp[idx_min]], color="navy", zorder=5, s=40)
ax.annotate(f"$C_{{p,\\min}} = {cp[idx_min]:.3f}$ at $x/c = {x_cp[idx_min]:.3f}$",
            xy=(x_cp[idx_min], cp[idx_min]), xytext=(0.15, cp[idx_min] + 0.25),
            arrowprops=dict(arrowstyle="->", color="navy"), fontsize=9.5, color="navy")
ax.invert_yaxis()
ax.set_xlabel("Chordwise position $x/c$")
ax.set_ylabel("Pressure coefficient $C_p$")
ax.set_title(r"NACA 2412 Surface $C_p$ Distribution ($\alpha = 6^\circ$, $Re_c = 1.167 \times 10^6$, Fine Mesh)")
ax.set_xlim(-0.02, 1.02)
ax.legend(loc="lower right")
fig.tight_layout()
fig.savefig(r"D:\ME7754\figures\fig_cp_distribution.png")
plt.close(fig)

# 2. y+ distribution
h_yp, d_yp = load_cfdpost_csv(r"D:\ME7754\post\yplus_airfoil.csv")
x_yp, y_yp, yp, tau_w = d_yp[:, 0], d_yp[:, 1], d_yp[:, 2], d_yp[:, 3]
yc_y = camber(np.clip(x_yp, 0.0, 1.0))
um_y = y_yp >= yc_y - 1e-6
lm_y = y_yp < yc_y - 1e-6
xuy, ypu = x_yp[um_y], yp[um_y]
xly, ypl = x_yp[lm_y], yp[lm_y]
xuy, ypu = xuy[np.argsort(xuy)], ypu[np.argsort(xuy)]
xly, ypl = xly[np.argsort(xly)], ypl[np.argsort(xly)]

# Arc-length weighted average on midplane
def arc_avg(xs, ys_geom, vals):
    ds = np.sqrt(np.diff(xs)**2 + np.diff(ys_geom)**2)
    vm = 0.5 * (vals[:-1] + vals[1:])
    return float(np.sum(ds * vm) / np.sum(ds)), float(np.sum(ds))

avg_u, len_u = arc_avg(xuy, y_yp[um_y][np.argsort(x_yp[um_y])], ypu)
avg_l, len_l = arc_avg(xly, y_yp[lm_y][np.argsort(x_yp[lm_y])], ypl)
summary["yplus_midplane"] = {
    "min": float(np.min(yp)),
    "max": float(np.max(yp)),
    "arith_mean": float(np.mean(yp)),
    "arc_weighted_mean": float((avg_u * len_u + avg_l * len_l) / (len_u + len_l)),
}

fig, ax = plt.subplots(figsize=(8.2, 4.8))
ax.plot(xuy, ypu, "b-", lw=1.8, label="Upper surface")
ax.plot(xly, ypl, "r--", lw=1.8, label="Lower surface")
ax.axhline(1.0, color="k", ls=":", lw=1.3, label=r"Target $y^+ = 1.0$")
ax.set_xlabel("Chordwise position $x/c$")
ax.set_ylabel("Wall $y^+$")
ax.set_title(r"Airfoil Midplane Wall $y^+$ Distribution ($\Delta y_1 = 2.001 \times 10^{-5}\ \mathrm{m}$, Fine Mesh)")
ax.set_xlim(-0.02, 1.02)
ax.legend(loc="upper right")
fig.tight_layout()
fig.savefig(r"D:\ME7754\figures\fig_yplus_distribution.png")
plt.close(fig)

# 3. Boundary Layer profiles at x/c = 0.25, 0.50, 0.75
fig, ax = plt.subplots(figsize=(7.6, 5.2))
summary["bl_profiles"] = {}
for tag, label, col, ls in [
    ("025", "$x/c = 0.25$", "tab:blue", "-"),
    ("050", "$x/c = 0.50$", "tab:orange", "--"),
    ("075", "$x/c = 0.75$", "tab:green", "-."),
]:
    _, d_bl = load_cfdpost_csv(r"D:\ME7754\post\bl_profiles_x%s.csv" % tag)
    valid = ~np.isnan(d_bl[:, 3])
    dist = d_bl[valid, 0]
    vel = d_bl[valid, 3]
    # Trim negative wall distance if any
    mask = dist >= -1e-9
    dist, vel = dist[mask], vel[mask]
    vmax = float(np.max(vel))
    # Find delta_99 (first d where vel >= 0.99 * vmax, after near wall)
    idx99 = np.where(vel >= 0.99 * vmax)[0]
    d99 = float(dist[idx99[0]]) if len(idx99) > 0 else float("nan")
    summary["bl_profiles"]["x" + tag] = {"u_edge": vmax, "delta99_mm": d99 * 1000.0, "n_valid": int(len(dist))}
    ax.plot(vel / 18.0, dist * 1000.0, color=col, ls=ls, lw=2.0, label=f"{label} ($\\delta_{{99}} = {d99*1000:.2f}$ mm)")

ax.set_xlabel(r"Normalized speed $|\mathbf{u}| / U_\infty$")
ax.set_ylabel("Wall-normal distance $d$ [mm]")
ax.set_title(r"Upper-Surface Boundary-Layer Velocity Profiles (Fine Mesh, $\alpha = 6^\circ$)")
ax.set_ylim(0, 35)
ax.legend(loc="lower right")
fig.tight_layout()
fig.savefig(r"D:\ME7754\figures\fig_bl_profiles.png")
plt.close(fig)

# 4. Residuals plot (Fine mesh)
h_mf, d_mf = load_mon_csv(r"C:\ME7754_tmp\mon_fine.csv")
it_f = d_mf[:, h_mf.index("ACCUMULATED TIMESTEP")]
fig, ax = plt.subplots(figsize=(8.2, 5.0))
res_cols = [
    ("COMBINED,RESIDUAL,RMS,U-Mom,Momentum and Mass", "U-Mom (RMS)", "tab:blue", "-"),
    ("COMBINED,RESIDUAL,RMS,V-Mom,Momentum and Mass", "V-Mom (RMS)", "tab:orange", "-"),
    ("COMBINED,RESIDUAL,RMS,W-Mom,Momentum and Mass", "W-Mom (RMS)", "tab:green", "--"),
    ("COMBINED,RESIDUAL,RMS,P-Mass,Momentum and Mass", "P-Mass (RMS)", "tab:red", "-"),
    ("COMBINED,RESIDUAL,RMS,K-TurbKE,TurbKE and TurbFreq", "k-TurbKE (RMS)", "tab:purple", "-."),
    ("COMBINED,RESIDUAL,RMS,O-TurbFreq,TurbKE and TurbFreq", "omega-TurbFreq (RMS)", "tab:brown", ":"),
]
for col_name, lbl, col, ls in res_cols:
    vals = d_mf[:, h_mf.index(col_name)]
    ax.semilogy(it_f, vals, color=col, ls=ls, lw=1.8, label=lbl)
ax.axhline(1e-6, color="k", ls="--", lw=1.2, label="RMS Residual Target ($10^{-6}$)")
ax.set_xlabel("Outer Loop Iteration")
ax.set_ylabel("RMS Normalized Residual")
ax.set_title("CFX-Solver Convergence History: Fine Mesh (336,056 Elements, Double Precision)")
ax.legend(loc="upper right", ncol=2)
fig.tight_layout()
fig.savefig(r"D:\ME7754\figures\fig_cfx_residuals.png")
plt.close(fig)

# 5. Monitor convergence plot (CL & CD for Coarse, Medium, Fine)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.2, 6.8), sharex=True)
for lvl, lbl, col, ls in [
    ("coarse", "Coarse (80,452 elems)", "tab:blue", ":"),
    ("medium", "Medium (172,444 elems)", "tab:orange", "--"),
    ("fine", "Fine (336,056 elems)", "tab:green", "-"),
]:
    hm, dm = load_mon_csv(r"C:\ME7754_tmp\mon_%s.csv" % lvl)
    it = dm[:, hm.index("ACCUMULATED TIMESTEP")]
    cl = dm[:, hm.index("USER POINT,Mon CL")]
    cd = dm[:, hm.index("USER POINT,Mon CD")]
    ax1.plot(it, cl, color=col, ls=ls, lw=2.0, label=f"{lbl}: $C_L={cl[-1]:.4f}$")
    ax2.plot(it, cd, color=col, ls=ls, lw=2.0, label=f"{lbl}: $C_D={cd[-1]:.5f}$")
ax1.set_ylabel(r"Lift Coefficient $C_L$")
ax1.set_title(r"CFX Force Monitor Convergence Across Grid Levels ($\alpha = 6^\circ$)")
ax1.set_ylim(0.75, 0.92)
ax1.legend(loc="lower right")
ax2.set_xlabel("Outer Loop Iteration")
ax2.set_ylabel(r"Drag Coefficient $C_D$")
ax2.set_ylim(0.012, 0.025)
ax2.legend(loc="upper right")
fig.tight_layout()
fig.savefig(r"D:\ME7754\figures\fig_cfx_monitors_cl_cd.png")
plt.close(fig)

# 6. GCI convergence plot
h_ratios = np.array([1.0, 1.395988, 1.395988 * 1.464049])
cls = np.array([0.85283127, 0.85776389, 0.86627759])
cds = np.array([0.01464913, 0.01493479, 0.01564413])
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.4))
ax1.plot(h_ratios, cls, "bo-", lw=2.0, ms=6, label="CFX SST")
ax1.errorbar([1.0], [cls[0]], yerr=[0.01548174 * cls[0]], fmt="none", ecolor="navy", capsize=5, lw=1.8, label=r"$\mathrm{GCI}_{21} = 1.55\%$")
ax1.scatter([0.0], [0.842269], color="red", marker="D", s=45, zorder=5, label=r"$\phi_{\mathrm{ext}}^{21} = 0.8423$")
ax1.plot([0.0, 1.0], [0.842269, cls[0]], "r--", lw=1.2)
ax1.set_xlabel(r"Normalized Grid Spacing $h / h_1$")
ax1.set_ylabel(r"$C_L$")
ax1.set_title(r"$C_L$ Grid Convergence ($p = 1.15$, Asymp. $= 0.994$)")
ax1.set_xlim(-0.1, 2.2)
ax1.legend(loc="upper left")

ax2.plot(h_ratios, cds, "go-", lw=2.0, ms=6, label="CFX SST")
ax2.errorbar([1.0], [cds[0]], yerr=[0.02319003 * cds[0]], fmt="none", ecolor="darkgreen", capsize=5, lw=1.8, label=r"$\mathrm{GCI}_{21} = 2.32\%$")
ax2.scatter([0.0], [0.014377], color="red", marker="D", s=45, zorder=5, label=r"$\phi_{\mathrm{ext}}^{21} = 0.01438$")
ax2.plot([0.0, 1.0], [0.014377, cds[0]], "r--", lw=1.2)
ax2.set_xlabel(r"Normalized Grid Spacing $h / h_1$")
ax2.set_ylabel(r"$C_D$")
ax2.set_title(r"$C_D$ Grid Convergence ($p = 2.15$, Asymp. $= 0.981$)")
ax2.set_xlim(-0.1, 2.2)
ax2.legend(loc="upper left")
fig.tight_layout()
fig.savefig(r"D:\ME7754\figures\fig_gci_convergence.png")
plt.close(fig)

with open(r"C:\ME7754_tmp\post_csv_summary.json", "w") as f:
    json.dump(summary, f, indent=2)
print(json.dumps(summary, indent=2))
