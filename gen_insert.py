import trimesh, numpy as np
m = trimesh.load("Watch-3D/stl/insert.stl")

def clean(P, tol=2e-4):   # drop points that lie on a straight line
    P = list(P[:-1] if np.allclose(P[0], P[-1]) else P)
    changed = True
    while changed:
        changed = False
        for i in range(len(P)):
            a, b, c = P[i-1], P[i], P[(i+1) % len(P)]
            d = c - a; L = np.linalg.norm(d)
            h = np.linalg.norm(b-a) if L < 1e-9 else abs(d[0]*(b-a)[1] - d[1]*(b-a)[0]) / L
            if h < tol or np.linalg.norm(b-a) < tol:
                del P[i]; changed = True; break
    return np.array(P)

def is_arc(Q):
    A = np.c_[2*Q, np.ones(len(Q))]
    s = np.linalg.lstsq(A, (Q**2).sum(1), rcond=None)[0]
    c = s[:2]; r = np.sqrt(s[2] + c @ c)
    if np.abs(np.linalg.norm(Q-c, axis=1) - r).max() > 0.0015 or r > 60:
        return False
    v = np.diff(Q, axis=0); L = np.linalg.norm(v, axis=1)
    cr = v[:-1,0]*v[1:,1] - v[:-1,1]*v[1:,0]
    ang = np.arctan2(cr, (v[:-1]*v[1:]).sum(1))
    return bool((np.all(ang > 0) or np.all(ang < 0)) and np.abs(ang).max() < 0.5 and L.max() < 1.6*L.min())

def segments(P):
    n = len(P)
    L = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
    P = np.roll(P, -((int(np.argmax(L))+1) % n), axis=0)
    Q = np.vstack([P, P[0]]); i = 0; out = []
    while i < n:
        j = i+1; k = i+4
        while k <= n and is_arc(Q[i:k+1]):
            j = k; k += 1
        out.append(("A", Q[i], Q[(i+j)//2], Q[j]) if j > i+1 else ("L", Q[i], Q[j]))
        i = j
    return out

f = lambda p: f"({p[0]:.4f}, {p[1]:.4f})"
levels = np.unique(m.vertices[:,2].round(3))
code = ['"""insert.stl (mm): stacked extrusions; outlines recovered from STL cross-sections."""',
        'from build123d import *', '',
        '# (z_bottom, z_top, [loops]); "L" = line, "A" = arc through 3 points', 'SLABS = [']
MID = {}
for z0, z1 in zip(levels[:-1], levels[1:]):
    s = m.section(plane_origin=[0,0,(z0+z1)/2], plane_normal=[0,0,1])
    code.append(f"    ({z0}, {z1}, [")
    for d in s.discrete:
        code.append("        [")
        for g in segments(clean(d[:,:2])):
            if g[0] == "A":   # same arc in two layers must be written identically
                g = (g[0], g[1], MID.setdefault(frozenset((f(g[1]), f(g[3]))), g[2]), g[3])
            code.append(f'            ("{g[0]}", ' + ", ".join(f(p) for p in g[1:]) + "),")
        code.append("        ],")
    code.append("    ]),")
code += [']', '', '''
def _wire(loop):
    return Wire([Line(s[1], s[2]) if s[0] == "L" else ThreePointArc(s[1], s[2], s[3]) for s in loop])

def make_insert() -> Part:
    part = None
    for z0, z1, loops in SLABS:
        wires = sorted((_wire(l) for l in loops), key=lambda w: Face(w).area, reverse=True)
        face = Face(wires[0], wires[1:])   # largest loop is the outline, the rest are holes
        s = extrude(face, amount=z1 - z0, dir=(0, 0, 1)).moved(Location((0, 0, z0)))
        part = s if part is None else part + s
    return part
''']
open("parts/insert.py", "w").write("\n".join(code))
