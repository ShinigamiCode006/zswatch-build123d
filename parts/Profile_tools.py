"""Helpers: measure a reference STL cross-section and rebuild it with TRUE lines + arcs in build123d."""
import numpy as np, trimesh

def cross2(a, b):
    return a[0]*b[1] - a[1]*b[0]

from shapely.geometry import Polygon

def section_polygon(mesh, z):
    """Cross-section of an STL at height z -> shapely Polygon (world XY, holes kept)."""
    s = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    p2, T = s.to_2D()
    polys = []
    for poly in p2.polygons_full:
        W = lambda c: trimesh.transform_points(np.c_[np.array(c), np.zeros(len(c))], T)[:, :2]
        polys.append(Polygon(W(poly.exterior.coords), [W(h.coords) for h in poly.interiors]))
    return polys

def _clean(pts, tol=1e-4):
    """drop duplicate + collinear vertices of a closed ring (pts without repeated end)"""
    pts = [np.array(p) for p in pts]
    changed = True
    while changed and len(pts) > 3:
        changed = False
        out = []
        n = len(pts)
        for i in range(n):
            a, b, c = pts[i-1], pts[i], pts[(i+1) % n]
            if np.linalg.norm(b - a) < tol:
                changed = True; continue
            cr = cross2(b - a, c - b)
            if abs(cr) < tol * max(np.linalg.norm(b - a), np.linalg.norm(c - b)):
                changed = True; continue
            out.append(b)
        pts = out
    return pts

def _circle(p):
    p = np.array(p); A = np.c_[2*p, np.ones(len(p))]; b = (p**2).sum(1)
    sol = np.linalg.lstsq(A, b, rcond=None)[0]
    c = sol[:2]; r = np.sqrt(sol[2] + c @ c)
    return c, r, np.abs(np.linalg.norm(p - c, axis=1) - r).max()

def fit_ring(ring_coords, arc_tol=0.004, max_step_deg=20):
    """Return list of segments [('L', p0, p1) | ('A', p0, pmid, p1), ...] closed ring."""
    pts = _clean(list(ring_coords)[:-1])
    n = len(pts)
    # rotate so we start at a sharp corner
    def turn(i):
        a, b, c = pts[i-1], pts[i], pts[(i+1) % n]
        v1, v2 = b - a, c - b
        return np.degrees(np.arctan2(cross2(v1, v2), v1 @ v2))
    start = max(range(n), key=lambda i: abs(turn(i)))
    pts = pts[start:] + pts[:start]
    segs, i = [], 0
    while i < n:
        # try the longest arc run starting at i
        best = None
        j = i + 3
        while j <= n:
            run = pts[i:j+1] if j < n else pts[i:] + [pts[0]]
            run = [np.array(r) for r in run]
            if len(run) < 4: j += 1; continue
            # all turns inside the run same sign and small
            ts = []
            for k in range(1, len(run)-1):
                v1, v2 = run[k]-run[k-1], run[k+1]-run[k]
                ts.append(np.degrees(np.arctan2(cross2(v1, v2), v1 @ v2)))
            if not (all(t > 0 for t in ts) or all(t < 0 for t in ts)) or max(abs(t) for t in ts) > max_step_deg:
                break
            c, r, err = _circle(run)
            if err > arc_tol: break
            best = (j, run, c, r)
            j += 1
        if best:
            j, run, c, r = best
            mid = run[len(run)//2]
            segs.append(('A', tuple(run[0]), tuple(mid), tuple(run[-1])))
            i = j
        else:
            nxt = pts[(i+1) % n]
            segs.append(('L', tuple(pts[i]), tuple(nxt)))
            i += 1
    return segs

def round_segs(segs, nd=3):
    r = lambda p: (round(float(p[0]), nd) + 0.0, round(float(p[1]), nd) + 0.0)
    return [(s[0],) + tuple(r(p) for p in s[1:]) for s in segs]