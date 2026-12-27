# -*- coding: utf-8 -*-
# ME7754 Q2 - NACA 2412 C-domain, 3D slice (SpaceClaim / Discovery, API V23x-V26x)
# RUN: new empty design > File > New > Script > open this file > Run.
# NOTES
#  - Do NOT add an "API Version = V###" header: the current API is then used.
#  - Raw API calls are in metres. All dimensions below are metres.
#  - Body.ExtrudeProfile takes (Profile, distance) in current releases and
#    (Plane, curves, distance) in old ones: both are tried.
#  - Aerofoil stays at 0 deg. The 6 deg AoA is applied as inlet velocity in CFX.
#  - WARNING: the script clears the active design first.
import math
import os
import tempfile

# ------------------------------ locked parameters ---------------------------
C, M_, P_, T_ = 1.0, 0.02, 0.4, 0.12
DEPTH = 0.2
N_SIDE = 120                    # points per side, LE and TE included
R_FAR = 12.0 * C
X_ARC = 0.0                     # arc centre at LE; use 0.25 for quarter-chord
X_OUT = C + 20.0 * C            # 21.0 m
BOI_X = (-0.5, 6.0)
BOI_Y = (-1.5, 2.0)
MAKE_BOI = True
OUT_DIR = r"D:\ME7754\geom"


# ------------------------------ NACA 2412 -----------------------------------
def naca_point(x, upper):
    yt = 5.0 * T_ * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2
                     + 0.2843 * x ** 3 - 0.1036 * x ** 4)
    if x < P_:
        yc = M_ / P_ ** 2 * (2.0 * P_ * x - x * x)
        dy = 2.0 * M_ / P_ ** 2 * (P_ - x)
    else:
        yc = M_ / (1.0 - P_) ** 2 * ((1.0 - 2.0 * P_) + 2.0 * P_ * x - x * x)
        dy = 2.0 * M_ / (1.0 - P_) ** 2 * (P_ - x)
    th = math.atan(dy)
    s = 1.0 if upper else -1.0
    return (C * (x - s * yt * math.sin(th)), C * (yc + s * yt * math.cos(th)))


def naca_sides():
    xs = [0.5 * (1.0 - math.cos(math.pi * i / (N_SIDE - 1)))
          for i in range(N_SIDE)]
    up = [naca_point(x, True) for x in xs]        # LE -> TE
    lo = [naca_point(x, False) for x in xs]       # LE -> TE
    up[0] = lo[0] = (0.0, 0.0)
    up[-1] = lo[-1] = (C, 0.0)                    # exact closed TE
    return up, lo


def write_dm_file(up, lo):
    home = os.path.expanduser("~")
    for d in (OUT_DIR, os.path.join(home, "Documents"), home,
              tempfile.gettempdir()):
        if not d or not os.path.isdir(d):
            continue
        path = os.path.join(d, "naca2412_dm_coords.txt")
        try:
            f = open(path, "w")
            try:
                f.write("# NACA 2412 closed TE, metres: group point x y z\n")
                for g, pts in ((1, up[::-1]), (2, lo)):
                    for i, (x, y) in enumerate(pts):
                        f.write("%d %d %.9f %.9f %.9f\n" % (g, i + 1, x, y, 0.0))
            finally:
                f.close()
            return path
        except (IOError, OSError):
            continue
    return "NOT WRITTEN (no writable folder)"


# ------------------------------ API lookup ----------------------------------
def api(name, sub):
    """Script-scope name if preloaded, else the type from the loaded assembly."""
    try:
        return eval(name)
    except NameError:
        import clr
        t = clr.GetClrType(type(GetRootPart()))
        full = t.Namespace + "." + (sub + "." if sub else "") + name
        return clr.GetPythonType(t.Assembly.GetType(full, True))


try:
    from System.Collections.Generic import List as NetList
except ImportError:
    NetList = List

Body_ = api("Body", "Modeler")
Profile_ = api("Profile", "Geometry")
Plane_ = api("Plane", "Geometry")
Frame_ = api("Frame", "Geometry")
Direction_ = api("Direction", "Geometry")
Point_ = api("Point", "Geometry")
Circle_ = api("Circle", "Geometry")
Interval_ = api("Interval", "Geometry")
Segment_ = api("CurveSegment", "Geometry")
Nurbs_ = api("NurbsCurve", "Geometry")
ICurve_ = api("ITrimmedCurve", "Geometry")
DesignBody_ = api("DesignBody", "")
Part_ = api("Part", "")
Component_ = api("Component", "")


def pt(x, y, z):
    return Point_.Create(x, y, z)


def frame_z(x, y, z):
    return Frame_.Create(pt(x, y, z), Direction_.DirX, Direction_.DirY)


def curve_list(items):
    out = NetList[ICurve_]()
    for c in items:
        out.Add(c)
    return out


def extrude(curves, z0, dist):
    plane = Plane_.Create(frame_z(0.0, 0.0, z0))
    try:
        return Body_.ExtrudeProfile(Profile_(plane, curves), dist)
    except Exception:
        return Body_.ExtrudeProfile(plane, curves, dist)


def spline(points, z):
    lst = NetList[Point_]()
    for x, y in points:
        lst.Add(pt(x, y, z))
    try:
        return Nurbs_.CreateThroughPoints(False, lst, 1.0e-7)
    except Exception:
        return Nurbs_.CreateThroughPoints(False, lst, 1.0e-6)


def aerofoil_curves(up, lo, z):
    """One TE-LE-TE spline split at the LE: smooth nose, separate upper/lower."""
    try:
        crv = spline(up[::-1] + lo[1:], z)
        whole = Segment_.Create(crv).Bounds
        t_le = crv.ProjectPoint(pt(0.0, 0.0, z)).Param
        return curve_list([
            Segment_.Create(crv, Interval_.Create(whole.Start, t_le)),
            Segment_.Create(crv, Interval_.Create(t_le, whole.End))])
    except Exception:
        print("Note: LE split unavailable, using two separate splines.")
        return curve_list([Segment_.Create(spline(up[::-1], z)),
                           Segment_.Create(spline(lo, z))])


def box(x0, x1, y0, y1, z0, dist):
    p = [pt(x0, y0, z0), pt(x1, y0, z0), pt(x1, y1, z0), pt(x0, y1, z0)]
    return extrude(curve_list([Segment_.Create(p[i], p[(i + 1) % 4])
                               for i in range(4)]), z0, dist)


# ------------------------------ build ---------------------------------------
upper, lower = naca_sides()
print("DesignModeler file: " + write_dm_file(upper, lower))

try:
    ClearAll()
except Exception:
    print("Note: ClearAll unavailable. Start from an empty design.")

root = GetRootPart()
circle = Circle_.Create(frame_z(X_ARC, 0.0, 0.0), R_FAR)
arc = Segment_.Create(circle, Interval_.Create(0.5 * math.pi, 1.5 * math.pi))
c_shape = curve_list([
    arc,
    Segment_.Create(pt(X_ARC, -R_FAR, 0.0), pt(X_OUT, -R_FAR, 0.0)),
    Segment_.Create(pt(X_OUT, -R_FAR, 0.0), pt(X_OUT, R_FAR, 0.0)),
    Segment_.Create(pt(X_OUT, R_FAR, 0.0), pt(X_ARC, R_FAR, 0.0))])
fluid = extrude(c_shape, 0.0, DEPTH)

# The cutter overshoots both sides so the boolean has no coincident faces.
cutter = extrude(aerofoil_curves(upper, lower, -0.05), -0.05, DEPTH + 0.10)
tools = NetList[Body_]()
tools.Add(cutter)
fluid.Subtract(tools)
fluid_db = DesignBody_.Create(root, "FLUID", fluid)


# ------------------------------ face sorting --------------------------------
def face_points(face):
    pts = []
    for e in face.Edges:
        s = e.Shape
        mid = 0.5 * (s.Bounds.Start + s.Bounds.End)
        for p in (s.StartPoint, s.EndPoint, s.Geometry.Evaluate(mid).Point):
            pts.append((p.X, p.Y, p.Z))
    return pts


def classify(face):
    pts, tol = face_points(face), 1.0e-5
    if all(abs(p[2]) < tol for p in pts) or \
       all(abs(p[2] - DEPTH) < tol for p in pts):
        return "SYMMETRY_SIDES"
    if all(abs(p[0] - X_OUT) < tol for p in pts):
        return "OUTLET"
    if all(-0.1 < p[0] < C + 0.1 and abs(p[1]) < 0.2 for p in pts):
        return "AIRFOIL"
    return "INLET"


groups = {"AIRFOIL": [], "INLET": [], "OUTLET": [], "SYMMETRY_SIDES": []}
for fc in fluid_db.Faces:
    groups[classify(fc)].append(fc)
counts = dict((k, len(v)) for k, v in groups.items())
print("Face counts: " + str(counts))
expected = {"AIRFOIL": 2, "INLET": 3, "OUTLET": 1, "SYMMETRY_SIDES": 2}
if counts != expected:
    raise Exception("Unexpected faces. Expected " + str(expected))


# ------------------------------ named selections ----------------------------
def named_selection(name, items, is_body):
    try:
        NamedSelection.Delete(name)
    except Exception:
        pass
    try:
        sel = BodySelection.Create(items) if is_body \
            else FaceSelection.Create(items)
        NamedSelection.Create(sel, Selection.Empty())
        NamedSelection.Rename("Group1", name)
    except Exception:
        objs = NetList[api("IDocObject", "")]()
        for it in items:
            objs.Add(it)
        api("Group", "").Create(root, name, objs)


named_selection("SOLID_FLUID", [fluid_db], True)
for key in ("AIRFOIL", "INLET", "OUTLET", "SYMMETRY_SIDES"):
    named_selection(key, groups[key], False)

# ------------------------------ BOI (own component, never merged) -----------
if MAKE_BOI:
    try:
        boi_part = Part_.Create(root.Document, "BOI_WAKE")
        Component_.Create(root, boi_part)
        DesignBody_.Create(boi_part, "BOI_WAKE",
                           box(BOI_X[0], BOI_X[1], BOI_Y[0], BOI_Y[1],
                               -0.05, DEPTH + 0.10))
        try:
            st = boi_part.ShareTopology
            boi_part.ShareTopology = getattr(st, "None")
        except Exception:
            print("Check: BOI_WAKE > Properties > Share Topology = None.")
    except Exception as err:
        print("BOI not created (" + str(err) + "). Use edge sizing instead.")

print("DONE. Check the Groups tab, then save as .scdocx.")
