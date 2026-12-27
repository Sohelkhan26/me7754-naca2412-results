import os
import sys
import json
import traceback
import System
import Ansys.Mechanical.DataModel.Enums as Enums

with open(r"C:\ME7754_tmp\current_mesh_cfg.json", "r") as fp:
    cfg = json.load(fp)

level = cfg["level"]
global_sz = cfg["global_size"]
boi_sz = cfg["boi_size"]
airfoil_ndiv = cfg["airfoil_ndiv"]
bias_factor = cfg.get("bias_factor", 4.0)
curv_ang = cfg["curv_angle"]
n_span = cfg.get("n_span", 4)

log_lines = []
def log(s):
    log_lines.append(str(s))

def qval(v):
    return float(v.Value) if hasattr(v, "Value") else float(v)

try:
    m = Model.Mesh
    m.PhysicsPreference = Enums.MeshPhysicsPreferenceType.CFD
    m.SolverPreference = Enums.MeshSolverPreferenceType.CFX

    for ch in list(m.Children):
        ch.Delete()
    if Model.NamedSelections is not None:
        for child in list(Model.NamedSelections.Children):
            child.Delete()

    gd = ExtAPI.DataModel.GeoData
    fluid_body = None
    boi_body = None
    for asm in gd.Assemblies:
        for part in asm.Parts:
            for b in part.Bodies:
                if b.Volume > 50.0:
                    fluid_body = b
                else:
                    boi_body = b

    face_ids = {"AIRFOIL": [], "INLET": [], "OUTLET": [], "SYMMETRY_SIDES": []}
    sym_z0 = None
    sym_z02 = None
    airfoil_edges_z0 = []
    for f in fluid_body.Faces:
        c = f.Centroid
        a = f.Area
        if abs(c[2] - 0.0) < 1e-4:
            face_ids["SYMMETRY_SIDES"].append(f.Id)
            sym_z0 = f.Id
            for e in f.Edges:
                ec = e.Centroid
                if -0.1 < ec[0] < 1.1 and abs(ec[1]) < 0.2 and e.Length < 1.5:
                    airfoil_edges_z0.append(e.Id)
        elif abs(c[2] - 0.2) < 1e-4:
            face_ids["SYMMETRY_SIDES"].append(f.Id)
            sym_z02 = f.Id
        elif abs(c[0] - 21.0) < 1e-3:
            face_ids["OUTLET"].append(f.Id)
        elif -0.1 < c[0] < 1.1 and abs(c[1]) < 0.2 and a < 1.0:
            face_ids["AIRFOIL"].append(f.Id)
        else:
            face_ids["INLET"].append(f.Id)

    def make_ns(name, ids):
        ns = Model.AddNamedSelection()
        ns.Name = name
        sel = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
        sel.Ids = ids
        ns.Location = sel
        return ns

    make_ns("SOLID_FLUID", [fluid_body.Id])
    make_ns("AIRFOIL", face_ids["AIRFOIL"])
    make_ns("INLET", face_ids["INLET"])
    make_ns("OUTLET", face_ids["OUTLET"])
    make_ns("SYMMETRY_SIDES", face_ids["SYMMETRY_SIDES"])

    sel_fl = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    sel_fl.Ids = [fluid_body.Id]
    sel_src = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    sel_src.Ids = [sym_z0]
    sel_trg = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    sel_trg.Ids = [sym_z02]

    # Sweep Method (constant N_SPAN = 4)
    sw = m.AddAutomaticMethod()
    sw.Method = Enums.MethodType.Sweep
    sw.Location = sel_fl
    sw.SourceTargetSelection = 2
    sw.SourceLocation = sel_src
    sw.TargetLocation = sel_trg
    sw.SweepNumberDivisions = int(n_span)

    # BOI Wake Box Sizing
    sz_boi = m.AddSizing()
    sz_boi.Type = Enums.SizingType.BodyOfInfluence
    sz_boi.Location = sel_fl
    sel_boi = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    sel_boi.Ids = [boi_body.Id]
    sz_boi.BodyOfInfluence = sel_boi
    sz_boi.ElementSize = Quantity("%.6f [m]" % boi_sz)

    # Airfoil Edge Sizing with Two-Way Ends Bias (clusters at LE and TE!)
    sz_e = m.AddSizing()
    sel_e = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    sel_e.Ids = airfoil_edges_z0
    sz_e.Location = sel_e
    sz_e.Type = Enums.SizingType.NumberOfDivisions
    sz_e.NumberOfDivisions = int(airfoil_ndiv)
    sz_e.BiasType = Enums.BiasType.o_ooo_ooooo_ooo_o
    sz_e.BiasFactor = float(bias_factor)
    sz_e.Behavior = System.Enum.Parse(sz_e.Behavior.GetType(), "Hard")

    # 2D Sweep Inflation on Source Face (z=0) & Airfoil Edges
    # InflationOption = 1 -> First Layer Thickness (GrowthRate=1.2, MaxLayers=32)
    inf = m.AddInflation()
    inf.Location = sel_src
    sel_edges = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    sel_edges.Ids = airfoil_edges_z0
    inf.BoundaryLocation = sel_edges
    inf.InflationOption = 1
    inf.FirstLayerHeight = Quantity("2.000637e-5 [m]")
    inf.MaximumLayers = 32
    inf.GrowthRate = 1.2

    # Global sizing & quality controls
    m.UseAdaptiveSizing = False
    m.ElementSize = Quantity("%.6f [m]" % global_sz)
    m.GrowthRate = 1.15
    m.CaptureCurvature = True
    m.CurvatureNormalAngle = Quantity("%.2f [deg]" % curv_ang)
    m.CollisionAvoidance = 1
    m.UsePostSmoothing = 1
    m.SmoothingIterations = 5

    m.GenerateMesh()

    stats = {
        "level": level,
        "global_size": global_sz,
        "boi_size": boi_sz,
        "airfoil_ndiv": airfoil_ndiv,
        "bias_factor": bias_factor,
        "curv_angle": curv_ang,
        "n_span": n_span,
        "nodes": int(m.Nodes),
        "elements": int(m.Elements),
        "hex8": int(m.Hex8),
        "wedge6": int(m.Wedge6),
        "tet4": int(m.Tet4),
        "metrics": {}
    }

    for key, mt in [
        ("OrthogonalQuality", Enums.MeshMetricType.OrthogonalAngle),
        ("Skewness", Enums.MeshMetricType.Skewness),
        ("AspectRatio", Enums.MeshMetricType.AspectRatio),
        ("ElementQuality", Enums.MeshMetricType.ElementQuality),
    ]:
        m.MeshMetric = mt
        stats["metrics"][key] = {
            "min": qval(m.Minimum),
            "max": qval(m.Maximum),
            "avg": qval(m.Average),
            "std": qval(m.StandardDeviation),
        }

    md = ExtAPI.DataModel.MeshDataByName("Global")
    mr_fl = md.MeshRegionById(fluid_body.Id)
    mr_boi = md.MeshRegionById(boi_body.Id)
    stats["fluid_nodes"] = int(mr_fl.NodeCount)
    stats["fluid_elems"] = int(mr_fl.ElementCount)
    stats["boi_nodes"] = int(mr_boi.NodeCount)
    stats["boi_elems"] = int(mr_boi.ElementCount)

    with open(r"C:\ME7754_tmp\mesh_stats_%s.json" % level, "w") as jf:
        json.dump(stats, jf, indent=2)
    log("SUCCESS %s: Nodes=%d Elements=%d" % (level, stats["nodes"], stats["elements"]))

except Exception:
    log("ERROR:\n" + traceback.format_exc())

with open(r"C:\ME7754_tmp\mesh_log_%s.txt" % level, "w") as fp:
    fp.write("\n".join(log_lines))
