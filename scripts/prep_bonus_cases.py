import os, shutil, subprocess

BASE_DEF = r"D:\ME7754\results\medium\naca2412_medium.def"
BASE_CCL = open(r"C:\ME7754_tmp\medium_base.ccl", "r").read()
CFX5CMDS = r"D:\ansys_inst\ANSYS Inc\ANSYS Student\v261\CFX\bin\cfx5cmds.exe"

def make_def(folder, name, ccl_text):
    os.makedirs(folder, exist_ok=True)
    def_path = os.path.join(folder, name + ".def")
    ccl_path = os.path.join(r"C:\ME7754_tmp", name + ".ccl")
    shutil.copy2(BASE_DEF, def_path)
    with open(ccl_path, "w") as f:
        f.write(ccl_text)
    res = subprocess.run([CFX5CMDS, "-write", "-def", def_path, "-text", ccl_path],
                         capture_output=True, text=True)
    print(name, "cfx5cmds exit=", res.returncode, res.stdout.strip(), res.stderr.strip())
    if res.returncode != 0:
        raise RuntimeError("cfx5cmds failed for " + name)

# 1. AoA = 4 deg
ccl_4 = (BASE_CCL
    .replace("AoA = 6.0 [deg]", "AoA = 4.0 [deg]")
    .replace("UxInf = 17.901394 [m s^-1]", "UxInf = 17.956153 [m s^-1]")
    .replace("UyInf = 1.881512 [m s^-1]", "UyInf = 1.255617 [m s^-1]")
    .replace("U = 17.901394 [m s^-1]", "U = 17.956153 [m s^-1]")
    .replace("V = 1.881512 [m s^-1]", "V = 1.255617 [m s^-1]")
)
make_def(r"D:\ME7754\results\bonus_aoa4", "naca2412_medium_aoa4", ccl_4)

# 2. AoA = 8 deg
ccl_8 = (BASE_CCL
    .replace("AoA = 6.0 [deg]", "AoA = 8.0 [deg]")
    .replace("UxInf = 17.901394 [m s^-1]", "UxInf = 17.824826 [m s^-1]")
    .replace("UyInf = 1.881512 [m s^-1]", "UyInf = 2.505116 [m s^-1]")
    .replace("U = 17.901394 [m s^-1]", "U = 17.824826 [m s^-1]")
    .replace("V = 1.881512 [m s^-1]", "V = 2.505116 [m s^-1]")
)
make_def(r"D:\ME7754\results\bonus_aoa8", "naca2412_medium_aoa8", ccl_8)

# 3. Gamma-Theta Transition SST at AoA = 6 deg, low inlet turbulence (1% / EVR 1)
ccl_gt = BASE_CCL.replace(
"""      TURBULENCE MODEL:
        Option = SST
      END""",
"""      TURBULENCE MODEL:
        Option = SST
        TRANSITIONAL TURBULENCE:
          Option = Gamma Theta Model
          TRANSITION ONSET CORRELATION:
            Option = Langtry Menter
          END
        END
      END"""
).replace(
"""        TURBULENCE:
          Option = Medium Intensity and Eddy Viscosity Ratio
        END""",
"""        TURBULENCE:
          Option = Intensity and Eddy Viscosity Ratio
          Fractional Intensity = 0.01
          Eddy Viscosity Ratio = 1
        END"""
).replace(
"""      TURBULENCE INITIAL CONDITIONS:
        Option = Medium Intensity and Eddy Viscosity Ratio
      END""",
"""      TURBULENCE INITIAL CONDITIONS:
        Option = Low Intensity and Eddy Viscosity Ratio
      END"""
)
assert "Gamma Theta Model" in ccl_gt
assert "Fractional Intensity = 0.01" in ccl_gt
assert "Low Intensity and Eddy Viscosity Ratio" in ccl_gt
make_def(r"D:\ME7754\results\bonus_gamma_theta", "naca2412_medium_gamma_theta", ccl_gt)
