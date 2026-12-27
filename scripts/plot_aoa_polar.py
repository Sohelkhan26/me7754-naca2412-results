import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.size": 11,
    "axes.titlesize": 12,
    "axes.labelsize": 11,
    "legend.fontsize": 9.0,
    "figure.dpi": 200,
    "axes.grid": True,
    "grid.alpha": 0.3,
})

alphas = np.array([4.0, 6.0, 8.0])
cl_cfx = np.array([0.648285, 0.857764, 1.057476])
cd_cfx = np.array([0.013071, 0.014935, 0.017623])
cdp_cfx = np.array([0.004416, 0.006602, 0.009611])
cdv_cfx = np.array([0.008655, 0.008333, 0.008012])

# Abbott & von Doenhoff (1959) / NACA TR 824 at Re = 3.1e6 (smooth & standard roughness)
cl_exp_smooth = np.array([0.65, 0.87, 1.08])
cd_exp_smooth = np.array([0.0088, 0.0095, 0.0112])
cd_exp_rough_lo = np.array([0.0135, 0.0165, 0.0205])
cd_exp_rough_hi = np.array([0.0145, 0.0175, 0.0220])
cd_exp_rough_mid = 0.5 * (cd_exp_rough_lo + cd_exp_rough_hi)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.6))

# Left: CL(alpha)
ax1.plot(alphas, cl_cfx, "bo-", lw=2.2, ms=7, label=r"CFX SST ($Re_c = 1.17\times 10^6$, Medium)")
ax1.plot(alphas, cl_exp_smooth, "ks--", lw=1.8, ms=6, label=r"Abbott & von Doenhoff ($Re = 3.1\times 10^6$, smooth)")
# Thin-airfoil reference line: 2*pi*(alpha - alpha0) with alpha0 = -2.08 deg (matching CL=0.8861 at 6 deg)
a_line = np.linspace(3.5, 8.5, 50)
cl_tat = 2.0 * np.pi * np.radians(a_line - (6.0 - np.degrees(0.8861 / (2.0 * np.pi))))
ax1.plot(a_line, cl_tat, "r:", lw=1.5, label="Thin-Airfoil Theory (inviscid)")
for a, cl in zip(alphas, cl_cfx):
    ax1.annotate(f"{cl:.3f}", (a, cl), textcoords="offset points", xytext=(6, -12), fontsize=9, color="navy")
ax1.set_xlabel(r"Angle of Attack $\alpha$ [deg]")
ax1.set_ylabel(r"Lift Coefficient $C_L$")
ax1.set_title(r"Lift Polar $C_L(\alpha)$ vs. Benchmark Data")
ax1.set_xticks([4, 6, 8])
ax1.set_xlim(3.4, 8.6)
ax1.set_ylim(0.55, 1.22)
ax1.legend(loc="upper left")

# Right: CD(alpha) + decomposition
ax2.plot(alphas, cd_cfx, "go-", lw=2.2, ms=7, label=r"CFX SST Total $C_D$ ($Re_c = 1.17\times 10^6$)")
ax2.plot(alphas, cdp_cfx, "c^--", lw=1.6, ms=5.5, label=r"CFX Pressure Drag $C_{D,p}$")
ax2.plot(alphas, cdv_cfx, "mv:", lw=1.6, ms=5.5, label=r"CFX Viscous Drag $C_{D,v}$")
ax2.plot(alphas, cd_exp_smooth, "ks--", lw=1.8, ms=6, label=r"Abbott & von Doenhoff ($Re = 3.1\times 10^6$, smooth)")
ax2.fill_between(alphas, cd_exp_rough_lo, cd_exp_rough_hi, color="gray", alpha=0.22,
                 label=r"Abbott & von Doenhoff ($Re = 3.1\times 10^6$, std. roughness)")
ax2.set_xlabel(r"Angle of Attack $\alpha$ [deg]")
ax2.set_ylabel(r"Drag Coefficient $C_D$")
ax2.set_title(r"Drag Polar $C_D(\alpha)$ & Pressure/Viscous Split")
ax2.set_xticks([4, 6, 8])
ax2.set_xlim(3.4, 8.6)
ax2.set_ylim(0.003, 0.029)
ax2.legend(loc="upper left", fontsize=8.3)

fig.tight_layout()
fig.savefig(r"D:\ME7754\figures\fig_aoa_polar.png")
plt.close(fig)
print("Saved D:\\ME7754\\figures\\fig_aoa_polar.png")
