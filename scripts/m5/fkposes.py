"""fkposes.py (from the rig's stage 6 step 16, decisions 232; used by backstep.py and pushgrip.py): the saved poses (span15.py's rec15.pkl) in numpy: forward kinematics from the recorded quaternions
on the rigs' own skeletons (dump16.py), the 66 keypoints' arm and hand points as dance_body.keypoints makes them (bone heads, the finger
tips the third bones' tails), local quaternions back from armature-space matrices, and the skin posed rigidly by each vertex's heaviest bone."""
import pickle, json, math, numpy as np
P = "mixamorig:"
ARM = {"Right": (2, 3, 4), "Left": (5, 6, 7)}; HS = {"Left": slice(24, 45), "Right": slice(45, 66)}
FING = ("Thumb", "Index", "Middle", "Ring", "Pinky")
def q2m(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def m2q(m):
    m = np.asarray(m, float)[:3, :3]; t = np.trace(m)
    if t > 0:
        s = 0.5 / math.sqrt(t + 1.0); q = [0.25 / s, (m[2, 1] - m[1, 2]) * s, (m[0, 2] - m[2, 0]) * s, (m[1, 0] - m[0, 1]) * s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = 2.0 * math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]); q = [(m[2, 1] - m[1, 2]) / s, 0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s]
    elif m[1, 1] > m[2, 2]:
        s = 2.0 * math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]); q = [(m[0, 2] - m[2, 0]) / s, (m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s]
    else:
        s = 2.0 * math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]); q = [(m[1, 0] - m[0, 1]) / s, (m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s]
    q = np.array(q); return q / np.linalg.norm(q)
def rot(a, deg):
    a = np.asarray(a, float); a = a / (np.linalg.norm(a) + 1e-15); t = math.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
def twist(q):
    a = 2.0 * np.degrees(np.arctan2(np.asarray(q)[..., 2], np.asarray(q)[..., 0])); return (a + 180.0) % 360.0 - 180.0
class Skel:
    """one dancer's skeleton from dump16: names, parents, rest (armature), lengths; Off = rest_parent^-1 rest"""
    def __init__(self, Dz, meta, name):
        self.names = meta["dancers"][name]["bones"]; self.i = {b: k for k, b in enumerate(self.names)}
        self.rest = Dz[f"{name}|rest"]; self.length = Dz[f"{name}|length"]; self.parent = Dz[f"{name}|parent"]
        self.off = np.array([self.rest[k] if p < 0 else np.linalg.inv(self.rest[p]) @ self.rest[k] for k, p in enumerate(self.parent)])
        self.order = []; seen = set()
        def add(k):
            if k in seen: return
            if self.parent[k] >= 0: add(self.parent[k])
            seen.add(k); self.order.append(k)
        for k in range(len(self.names)): add(k)
        # (the arms' static pose scale along Y (dance_body.scale_arms) and the bones that don't inherit scale (forearms and hands): Body.M)
        self.noinh = {P + s + b for s in ("Left", "Right") for b in ("ForeArm", "Hand")}
        self.scale = {}
        self.meshes = []
        for k, m in enumerate(meta["dancers"][name]["meshes"]):
            co = Dz[f"{name}|mesh{k}|co"].astype(float); bo = Dz[f"{name}|mesh{k}|bone"]
            self.meshes.append((m, co, bo))
class Span:
    def __init__(self, rec_path, dump_npz):
        self.Z = pickle.load(open(rec_path, "rb")); self.frames = [int(f) for f in self.Z["frames"]]; self.fi = {f: i for i, f in enumerate(self.frames)}
        Dz = np.load(dump_npz); Dz = {k: Dz[k] for k in Dz.files}; meta = json.load(open(dump_npz[:-4] + ".json"))
        self.sk = {n: Skel(Dz, meta, n) for n in self.Z["dancers"]}
        f0 = sorted(self.Z["check"])[0]
        for n, e in self.Z["dancers"].items():
            assert meta["dancers"][n]["person"] == e["person"], (n, e["person"], meta["dancers"][n]["person"])
            assert np.allclose(np.array(e["mw"]), np.eye(4)), n
            for s in ("Left", "Right"):
                for b in ("Arm", "ForeArm"):
                    self.sk[n].scale[P + s + b] = float(np.linalg.norm(np.array(self.Z["check"][f0][n][P + s + b])[:3, 1]))
    def basis(self, n, i, b):
        e = self.Z["dancers"][n]; j = e["bones"].index(b); M = np.eye(4); M[:3, :3] = q2m(np.asarray(e["q"][i, j], float))
        if b in e["loc"]: M[:3, 3] = e["l"][i, e["loc"].index(b)]
        return M
    def fk(self, n, i, over=None):
        """armature-space matrices of every bone at frame index i; over: {bone: 4x4 basis} replacing the recorded ones"""
        S = self.sk[n]; e = self.Z["dancers"][n]; Ms = [None] * len(S.names)
        for k in S.order:
            b = S.names[k]; B = (over or {}).get(b)
            if B is None:
                B = self.basis(n, i, b) if b in e["bones"] else np.array(e["static"][b][1], float)
            Ms[k] = self._m(S, k, Ms, B)
        return {b: Ms[k] for k, b in enumerate(S.names)}
    @staticmethod
    def ncol(A): return A / np.linalg.norm(A, axis=0, keepdims=True)
    def _par(self, S, k, Ms):
        b, p = S.names[k], S.parent[k]
        if p < 0: return S.rest[k]
        Mp = Ms[p]; offs = S.off[k]
        if b in S.noinh:
            m = np.eye(4); m[:3, :3] = self.ncol(Mp[:3, :3]) @ offs[:3, :3]; m[:3, 3] = (Mp @ offs)[:3, 3]; return m
        return Mp @ offs
    def _m(self, S, k, Ms, B):
        b = S.names[k]; par = self._par(S, k, Ms)
        if b in S.noinh:
            m = np.eye(4); m[:3, :3] = par[:3, :3] @ B[:3, :3]; m[:3, 3] = par[:3, 3]
        else:
            m = par @ B
        if b in S.scale: m = m @ np.diag([1.0, S.scale[b], 1.0, 1.0])
        return m
    def head(self, M, b): return M[P + b][:3, 3]
    def tail(self, n, M, b): k = self.sk[n].i[P + b]; return (M[P + b] @ np.array([0.0, self.sk[n].length[k], 0.0, 1.0]))[:3]     # (M carries the arms' scale)
    def arm_hand_kp(self, n, M, kp):
        """kp (66 x 3) with the arm and hand points re-made from M (dance_body.keypoints)"""
        k = np.array(kp, float).copy()
        for s, (a, b, c) in ARM.items():
            k[a], k[b], k[c] = self.head(M, f"{s}Arm"), self.head(M, f"{s}ForeArm"), self.head(M, f"{s}Hand")
        for s, o in (("Left", 24), ("Right", 45)):
            pts = [self.head(M, f"{s}Hand")]
            for f in FING:
                pts += [self.head(M, f"{s}Hand{f}1"), self.head(M, f"{s}Hand{f}2"), self.head(M, f"{s}Hand{f}3"), self.tail(n, M, f"{s}Hand{f}3")]
            k[o:o + 21] = np.array(pts)
        return k
    def local_q(self, n, M, b):
        """the basis quaternion that puts bone b at M[b] under its parent's M"""
        S = self.sk[n]; k = S.i[b]; Ms = [M.get(x) for x in S.names]; par = self._par(S, k, Ms); Mb = M[b].copy()
        if b in S.scale: Mb = Mb @ np.diag([1.0, 1.0 / S.scale[b], 1.0, 1.0])
        if b in S.noinh:
            L = np.eye(4); L[:3, :3] = par[:3, :3].T @ Mb[:3, :3]
        else:
            L = np.linalg.inv(par) @ Mb
        return m2q(L), L
    def skin(self, n, M, bones=None, skin_only=False):
        """posed vertices (rigid by heaviest bone), optionally only those whose heaviest bone is in `bones`"""
        S = self.sk[n]; out = []
        sel = None if bones is None else {S.i[P + b] for b in bones}
        for m, co, bo in S.meshes:
            if skin_only and not m["skin"]: continue
            for k in np.unique(bo):
                if k < 0 or (sel is not None and k not in sel): continue
                T = M[S.names[k]] @ np.linalg.inv(S.rest[k]); v = co[bo == k]
                out.append(v @ T[:3, :3].T + T[:3, 3])
        return np.concatenate(out) if out else np.zeros((0, 3))
