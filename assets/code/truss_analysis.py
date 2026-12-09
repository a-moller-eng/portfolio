"""ENGRD 2020 portfolio problem: pedestrian truss bridge analysis.
Method of joints, unit-load deflection, member sizing, self-weight iteration.
Run: python3 truss_analysis.py"""
import json
import numpy as np

G = 9.81
IN = 0.0254

MATERIALS = {
    # textbook (Beer & Johnston appendix) values, converted from US customary
    "Al 6061-T6": dict(E=10.1e6 * 6894.76, Sy=35e3 * 6894.76, rho=0.098 * 27679.9),
    "Steel 50 ksi": dict(E=29e6 * 6894.76, Sy=50e3 * 6894.76, rho=0.284 * 27679.9),
}

# Round tube catalogs, (OD in, wall in)
CATALOG = {
    "Al 6061-T6": [
        (1.000, 0.065), (1.000, 0.125), (1.250, 0.065), (1.250, 0.125),
        (1.500, 0.065), (1.500, 0.125), (1.750, 0.125), (2.000, 0.065),
        (2.000, 0.125), (2.000, 0.250), (2.500, 0.125), (2.500, 0.250),
        (3.000, 0.125), (3.000, 0.250), (3.500, 0.125), (3.500, 0.250),
        (4.000, 0.125), (4.000, 0.250),
    ],
    "Steel 50 ksi": [
        (1.660, 0.140), (1.900, 0.120), (1.900, 0.145), (2.375, 0.154),
        (2.875, 0.203), (3.000, 0.120), (3.500, 0.216), (4.000, 0.226),
        (4.500, 0.237),
    ],
}


def tube(od_in, t_in):
    D = od_in * IN
    d = D - 2 * t_in * IN
    A = np.pi / 4 * (D**2 - d**2)
    I = np.pi / 64 * (D**4 - d**4)
    return dict(name=f'{od_in:.3f}" OD x {t_in:.3f}" wall', A=A, I=I, r=np.sqrt(I / A), D=D)


def build(kind, n, h, span=12.0):
    """Return nodes (list of (x,y)), node names, members [(i,j,group)], support info."""
    p = span / n
    nodes, names = [], []
    B = []
    for i in range(n + 1):
        B.append(len(nodes)); nodes.append((i * p, 0.0)); names.append(f"B{i}")
    mem = []
    for i in range(n):
        mem.append((B[i], B[i + 1], "Bottom chord"))
    if kind == "Warren":
        T = []
        for i in range(n):
            T.append(len(nodes)); nodes.append(((i + 0.5) * p, h)); names.append(f"T{i}")
        for i in range(n - 1):
            mem.append((T[i], T[i + 1], "Top chord"))
        for i in range(n):
            g = "End posts" if i in (0, n - 1) else "Diagonals"
            mem.append((B[i], T[i], "End posts" if i == 0 else "Diagonals"))
            mem.append((T[i], B[i + 1], "End posts" if i == n - 1 else "Diagonals"))
    else:
        T = {}
        for i in range(1, n):
            T[i] = len(nodes); nodes.append((i * p, h)); names.append(f"T{i}")
        for i in range(1, n - 1):
            mem.append((T[i], T[i + 1], "Top chord"))
        mem.append((B[0], T[1], "End posts"))
        mem.append((B[n], T[n - 1], "End posts"))
        for i in range(1, n):
            mem.append((B[i], T[i], "Verticals"))
        for i in range(1, n - 1):
            left = (i + 0.5) * p < span / 2
            # Pratt: diagonals slope down toward midspan (tension under gravity)
            pratt = (T[i], B[i + 1]) if left else (B[i], T[i + 1])
            howe = (B[i], T[i + 1]) if left else (T[i], B[i + 1])
            a, b = pratt if kind == "Pratt" else howe
            mem.append((a, b, "Diagonals"))
    return dict(nodes=np.array(nodes), names=names, mem=mem, B=B, n=n, h=h, p=p,
                span=span, kind=kind)


def geom(tr):
    X = tr["nodes"]
    L, c, s = [], [], []
    for i, j, _ in tr["mem"]:
        dx, dy = X[j] - X[i]
        l = np.hypot(dx, dy)
        L.append(l); c.append(dx / l); s.append(dy / l)
    return np.array(L), np.array(c), np.array(s)


def solve(tr, P):
    """Method of joints for every joint at once. P: (nnode,2) external loads.
    Returns member forces (tension +) and reactions [Ax, Ay, By]."""
    X = tr["nodes"]; nn = len(X); m = len(tr["mem"])
    L, c, s = geom(tr)
    A = np.zeros((2 * nn, m + 3))
    for k, (i, j, _) in enumerate(tr["mem"]):
        # force at node i pulls toward j when in tension
        A[2 * i, k] += c[k]; A[2 * i + 1, k] += s[k]
        A[2 * j, k] -= c[k]; A[2 * j + 1, k] -= s[k]
    b0, bn = tr["B"][0], tr["B"][-1]
    A[2 * b0, m] = 1; A[2 * b0 + 1, m + 1] = 1; A[2 * bn + 1, m + 2] = 1
    assert A.shape[0] == A.shape[1], "not statically determinate"
    rhs = -P.reshape(-1)
    x = np.linalg.solve(A, rhs)
    return x[:m], x[m:]


def live_loads(tr, W_total=15e3, case="full"):
    """Deck load lumped at bottom chord joints by tributary length.
    case: 'full' (whole span), 'left' or 'right' (same intensity on half the span)."""
    P = np.zeros((len(tr["nodes"]), 2))
    w = W_total / tr["span"]
    half = tr["span"] / 2
    for k, b in enumerate(tr["B"]):
        x = tr["nodes"][b, 0]
        lo, hi = max(x - tr["p"] / 2, 0), min(x + tr["p"] / 2, tr["span"])
        if case == "left":
            hi = min(hi, half)
        elif case == "right":
            lo = max(lo, half)
        P[b, 1] -= w * max(hi - lo, 0)
    return P

CASES = ("full", "left", "right")


def self_weight_loads(tr, secs, mat):
    L, _, _ = geom(tr)
    P = np.zeros((len(tr["nodes"]), 2))
    for k, (i, j, g) in enumerate(tr["mem"]):
        Wm = secs[g]["A"] * L[k] * MATERIALS[mat]["rho"] * G
        P[i, 1] -= Wm / 2; P[j, 1] -= Wm / 2
    return P


def capacity(sec, L, mat, F):
    """Return (capacity N, mode, slenderness)."""
    E, Sy = MATERIALS[mat]["E"], MATERIALS[mat]["Sy"]
    lam = L / sec["r"]  # K = 1 for pinned ends
    if F >= 0:
        return Sy * sec["A"], "yield (tension)", lam
    Pcr = np.pi**2 * E * sec["I"] / L**2
    Py = Sy * sec["A"]
    if Pcr < Py:
        return Pcr, "Euler buckling", lam
    return Py, "yield (compression)", lam


def member_ok(sec, L, mat, F, eta):
    capv, mode, lam = capacity(sec, L, mat, F)
    lam_max = 300 if F >= 0 else 200
    return capv >= eta * abs(F) - 1e-9 and lam <= lam_max


def midspan_node(tr):
    return tr["B"][tr["n"] // 2]


def deflection(tr, N, secs, mat):
    """Unit-load method. Returns downward midspan deflection (positive = down)."""
    L, _, _ = geom(tr)
    Pu = np.zeros((len(tr["nodes"]), 2)); Pu[midspan_node(tr), 1] = -1.0
    nU, _ = solve(tr, Pu)
    E = MATERIALS[mat]["E"]
    A = np.array([secs[g]["A"] for _, _, g in tr["mem"]])
    terms = N * nU * L / (A * E)
    return terms.sum(), nU, terms


def total_mass(tr, secs, mat):
    L, _, _ = geom(tr)
    return sum(secs[g]["A"] * L[k] * MATERIALS[mat]["rho"] for k, (_, _, g) in enumerate(tr["mem"]))


def design(kind, n, h, mat, eta=2.0, dmax=0.025, W_total=15e3, cases=("full",)):
    tr = build(kind, n, h)
    cat = sorted([tube(*c) for c in CATALOG[mat]], key=lambda s: s["A"])
    groups = sorted(set(g for *_, g in tr["mem"]))
    L, _, _ = geom(tr)
    idx = {g: 0 for g in groups}
    history = []

    def forces(secs):
        sw = self_weight_loads(tr, secs, mat)
        return {c: solve(tr, live_loads(tr, W_total, c) + sw)[0] for c in cases}

    def max_defl(Nc, secs):
        return max(deflection(tr, Nc[c], secs, mat)[0] for c in cases)

    for it in range(50):
        secs = {g: cat[idx[g]] for g in groups}
        Nc = forces(secs)
        changed = False
        for g in groups:
            ks = [k for k, (*_, gg) in enumerate(tr["mem"]) if gg == g]
            while not all(member_ok(cat[idx[g]], L[k], mat, Nc[c][k], eta) for k in ks for c in cases):
                idx[g] += 1; changed = True
                if idx[g] >= len(cat):
                    return None
        secs = {g: cat[idx[g]] for g in groups}
        d = max_defl(Nc, secs)
        while d > dmax:
            best = None
            for g in groups:
                if idx[g] + 1 >= len(cat):
                    continue
                trial = dict(secs); trial[g] = cat[idx[g] + 1]
                dm = total_mass(tr, trial, mat) - total_mass(tr, secs, mat)
                gain = (d - max_defl(Nc, trial)) / max(dm, 1e-9)
                if best is None or gain > best[0]:
                    best = (gain, g)
            if best is None:
                return None
            idx[best[1]] += 1; changed = True
            secs = {g: cat[idx[g]] for g in groups}
            d = max_defl(Nc, secs)
        history.append((it, total_mass(tr, secs, mat), d))
        if not changed:
            break
    secs = {g: cat[idx[g]] for g in groups}
    sw = self_weight_loads(tr, secs, mat)
    P = live_loads(tr, W_total, "full") + sw
    N, R = solve(tr, P)
    Nc = forces(secs)
    d, nU, terms = deflection(tr, N, secs, mat)
    m1 = total_mass(tr, secs, mat)
    etas = []
    for k in range(len(N)):
        e = np.inf
        for c in cases:
            F = Nc[c][k]
            if abs(F) > 1e-6:
                e = min(e, capacity(secs[tr["mem"][k][2]], L[k], mat, F)[0] / abs(F))
        etas.append(e)
    return dict(tr=tr, secs=secs, N=N, Nc=Nc, R=R, P=P, sw=sw, delta=d, delta_env=max_defl(Nc, secs),
                nU=nU, terms=terms, mass_one=m1, mass_bridge=2 * m1, eta_min=min(etas),
                etas=np.array(etas), L=L, mat=mat, history=history)


def stiffness_check(tr, secs, mat, P):
    """Independent check: direct stiffness method displacements."""
    X = tr["nodes"]; nn = len(X)
    L, c, s = geom(tr)
    E = MATERIALS[mat]["E"]
    K = np.zeros((2 * nn, 2 * nn))
    for k, (i, j, g) in enumerate(tr["mem"]):
        A = secs[g]["A"]
        v = np.array([-c[k], -s[k], c[k], s[k]])
        ke = E * A / L[k] * np.outer(v, v)
        dof = [2 * i, 2 * i + 1, 2 * j, 2 * j + 1]
        K[np.ix_(dof, dof)] += ke
    fixed = [2 * tr["B"][0], 2 * tr["B"][0] + 1, 2 * tr["B"][-1] + 1]
    free = [d for d in range(2 * nn) if d not in fixed]
    u = np.zeros(2 * nn)
    u[free] = np.linalg.solve(K[np.ix_(free, free)], P.reshape(-1)[free])
    N = []
    for k, (i, j, g) in enumerate(tr["mem"]):
        du = u[2 * j:2 * j + 2] - u[2 * i:2 * i + 2]
        N.append(E * secs[g]["A"] / L[k] * (du[0] * c[k] + du[1] * s[k]))
    return u.reshape(-1, 2), np.array(N)


if __name__ == "__main__":
    spec=[("1. Pratt, 6 panels, h 2.5 m, steel tube","Pratt",6,2.5,"Steel 50 ksi"),
          ("2. Same geometry, 6061-T6 aluminum","Pratt",6,2.5,"Al 6061-T6"),
          ("3a. Aluminum Pratt, h 3.0 m","Pratt",6,3.0,"Al 6061-T6"),
          ("3b. Aluminum Pratt, h 2.0 m","Pratt",6,2.0,"Al 6061-T6"),
          ("4a. Howe, 6 panels, h 2.0 m","Howe",6,2.0,"Al 6061-T6"),
          ("4b. Warren, 6 panels, h 2.0 m","Warren",6,2.0,"Al 6061-T6"),
          ("5a. Pratt, 4 panels, h 2.0 m","Pratt",4,2.0,"Al 6061-T6"),
          ("5b. Pratt, 8 panels, h 2.0 m","Pratt",8,2.0,"Al 6061-T6")]
    out=[]
    for lab,k,n,h,mat in spec:
        r=design(k,n,h,mat)
        out.append(dict(label=lab,mass=float(r['mass_bridge']),delta=float(r['delta']*1e3),eta=float(r['eta_min']),
            members=len(r['tr']['mem']),joints=len(r['tr']['nodes']),final=lab.startswith("3b"),**{"pass":True},why="",
            secs={g:s['name'] for g,s in r['secs'].items()}))
        print(f"{lab:42s} {r['mass_bridge']:6.1f} kg d={r['delta']*1e3:5.1f} eta={r['eta_min']:.2f} m={len(r['tr']['mem'])}")
    json.dump(out,open('iterations.json','w'),indent=1)
