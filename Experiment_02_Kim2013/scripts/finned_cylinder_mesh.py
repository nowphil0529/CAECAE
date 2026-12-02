"""2D structured quad mesh of a horizontal cylinder with N longitudinal plate fins in open air,
written as a Fluent ASCII .msh file (conjugate: fluid air + solid fins).

Units: SI (m). Cylinder centre at the origin, gravity along -y, first fin centred at the top.
Layout: all nodes lie on concentric circles r_i. In the finned ring (R <= r <= R+H) the fin
side edges are the straight lines at distance t/2 from each fin centre line, i.e. at angular
offset asin(t/2 / r) on circle r, so fin thickness is exact at every radius. Beyond the fin
tips the angular node positions blend smoothly to a uniform distribution.

Zones
  fluid (air), solid (fins)
  base_wall     : cylinder surface between fins (fluid side)      -> fixed temperature
  fin_root      : fin root edges on the cylinder (solid side)     -> fixed temperature
  fin_interface : two-sided wall between fins and air              -> coupled
  far_field     : outer circle                                     -> pressure outlet
"""
import math

import numpy as np


def _cluster(n, beta):
    """n+1 points on [0, 1], tanh-clustered towards both ends (beta = 0 -> uniform)."""
    s = np.linspace(-1.0, 1.0, n + 1)
    return 0.5 * (1 + np.tanh(beta * s) / math.tanh(beta)) if beta > 0 else 0.5 * (s + 1)


def _radii(R, H, R_far, n_fin_rad, growth):
    inner = R + H * _cluster(n_fin_rad, 1.2)
    h = inner[-1] - inner[-2]
    outer, r = [], inner[-1]
    while r < R_far:
        h *= growth
        r += h
        outer.append(r)
    outer = np.array(outer)
    outer = inner[-1] + (outer - inner[-1]) * (R_far - inner[-1]) / (outer[-1] - inner[-1])
    return np.concatenate([inner, outer]), len(inner) - 1


def build(N, R=0.030, H=0.020, t=0.001, R_far=0.9, n_fin=2, gap_ds=0.4e-3, n_gap_min=10,
          n_fin_rad=None, growth=1.06, blend=None):
    """Return nodes (x, y), cells (4 node ids, CCW), cell is_solid flags, and info dict."""
    n_fin_rad = n_fin_rad or max(20, round(H / 0.5e-3))
    gap_mid = 2 * math.pi * (R + H / 2) / N - t
    n_gap = max(n_gap_min, math.ceil(gap_mid / gap_ds))
    M = N * (n_fin + n_gap)
    r, i_tip = _radii(R, H, R_far, n_fin_rad, growth)
    blend = blend or 2 * H

    phi = math.pi / 2 + 2 * math.pi * np.arange(N) / N
    s_fin = np.linspace(0, 1, n_fin + 1)[:-1]
    s_gap = _cluster(n_gap, 2.0)[:-1]

    def angles(rr):
        d = math.asin(t / 2 / rr)
        out = []
        for k in range(N):
            a0, a1 = phi[k] - d, phi[k] + d
            b1 = phi[(k + 1) % N] - d + (2 * math.pi if k == N - 1 else 0)
            out.extend(a0 + s_fin * (a1 - a0))
            out.extend(a1 + s_gap * (b1 - a1))
        return np.array(out)

    th_tip = angles(r[i_tip])
    th_uni = th_tip[0] + 2 * math.pi * np.arange(M) / M
    xy = []
    for i, rr in enumerate(r):
        if i <= i_tip:
            th = angles(rr)
        else:
            x = min(1.0, (rr - r[i_tip]) / blend)
            w = x * x * (3 - 2 * x)
            th = (1 - w) * th_tip + w * th_uni
        xy.append(np.column_stack([rr * np.cos(th), rr * np.sin(th)]))
    nodes = np.vstack(xy)

    def nid(i, m):
        return i * M + (m % M) + 1

    period = n_fin + n_gap
    cells, solid = [], []
    for i in range(len(r) - 1):
        for m in range(M):
            cells.append((nid(i, m), nid(i + 1, m), nid(i + 1, m + 1), nid(i, m + 1)))
            solid.append(i < i_tip and (m % period) < n_fin)
    info = dict(N=N, R=R, H=H, t=t, R_far=R_far, M=M, n_fin=n_fin, n_gap=n_gap,
                n_rad=len(r) - 1, n_fin_rad=i_tip, cells=len(cells), nodes=len(nodes),
                min_dr=float(np.diff(r).min()), max_dr=float(np.diff(r).max()))
    return nodes, cells, np.array(solid), r, info


def write_msh(path, nodes, cells, solid, r):
    """Write Fluent ASCII mesh: fluid cells first, then solid; faces derived from cell edges."""
    order = np.concatenate([np.where(~solid)[0], np.where(solid)[0]])
    new_id = np.empty(len(cells), dtype=int)
    new_id[order] = np.arange(1, len(cells) + 1)
    n_fluid = int((~solid).sum())

    R_in, R_out = r[0], r[-1]
    edges = {}
    for c, quad in enumerate(cells):
        for a, b in zip(quad, quad[1:] + quad[:1]):
            edges.setdefault((min(a, b), max(a, b)), []).append((new_id[c], a, b, solid[c]))

    radius = np.hypot(nodes[:, 0], nodes[:, 1])
    zones = {"interior-fluid": [], "interior-solid": [], "fin_interface": [],
             "base_wall": [], "fin_root": [], "far_field": []}
    for owners in edges.values():
        c0, a, b, s0 = owners[0]  # CCW cell edge: c0 lies to the left of a -> b
        if len(owners) == 2:
            c1, _, _, s1 = owners[1]
            key = ("interior-solid" if s0 else "interior-fluid") if s0 == s1 else "fin_interface"
            zones[key].append((a, b, c0, c1))
        else:
            rr = 0.5 * (radius[a - 1] + radius[b - 1])
            if abs(rr - R_out) < 1e-6 * R_out:
                zones["far_field"].append((a, b, c0, 0))
            elif abs(rr - R_in) < 1e-3 * R_in:
                zones["fin_root" if s0 else "base_wall"].append((a, b, c0, 0))
            else:
                raise ValueError(f"unclassified boundary face at r = {rr}")

    spec = [("interior-fluid", 4, 0x2, "interior"), ("interior-solid", 5, 0x2, "interior"),
            ("fin_interface", 6, 0x3, "wall"), ("base_wall", 7, 0x3, "wall"),
            ("fin_root", 8, 0x3, "wall"), ("far_field", 9, 0x5, "pressure-outlet")]
    spec = [s for s in spec if zones[s[0]]]
    n_faces = sum(len(zones[s[0]]) for s in spec)
    out = ['(0 "finned horizontal cylinder 2D")', "(2 2)",
           f"(10 (0 1 {len(nodes):x} 0 2))", f"(10 (1 1 {len(nodes):x} 1 2)("]
    out += [f"{x:.12e} {y:.12e}" for x, y in nodes]
    out += ["))", f"(12 (0 1 {len(cells):x} 0))",
            f"(12 (2 1 {n_fluid:x} 1 3))"]
    if n_fluid < len(cells):
        out.append(f"(12 (3 {n_fluid + 1:x} {len(cells):x} 1 3))")
    out.append(f"(13 (0 1 {n_faces:x} 0))")
    first = 1
    for name, zid, bc, _ in spec:
        faces = zones[name]
        last = first + len(faces) - 1
        out.append(f"(13 ({zid:x} {first:x} {last:x} {bc:x} 2)(")
        out += [f"{a:x} {b:x} {c0:x} {c1:x}" for a, b, c0, c1 in faces]
        out.append("))")
        first = last + 1
    out.append("(45 (2 fluid air)())")
    if n_fluid < len(cells):
        out.append("(45 (3 solid fins)())")
    for name, zid, _, ztype in spec:
        out.append(f"(45 ({zid} {ztype} {name})())")
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")
    return {k: len(v) for k, v in zones.items()}
