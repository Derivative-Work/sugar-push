"""lace71.py: the recorded sugar push (chorus 1, the main couple, song frames 1452-1542) seen square on from the side of the slot, as two stick figures for the lace dancers of S10.4: joints as JSON and a strip to look at.
Closest at 1496 (count 4), put on 6087-6092; 20 frames a beat in both, so no change of speed"""
import json, cv2, numpy as np
z = np.load("renders/m3/dance/chorus1/joints.npz"); F = list(z["frames"]); A, B = 1452, 1542; OFF = 6090 - 1496
N = "head neck shoulderR elbowR handR shoulderL elbowL handL hipR kneeR ankleR hipL kneeL ankleL".split(); I = list(range(14)) + [21, 23, 18, 20, 54, 33]; N += ["toeR", "heelR", "toeL", "heelL", "knucklesR", "knucklesL"]
out = {"_doc": "x in metres along the slot, z up from the floor, y towards the camera (bigger is nearer). Song frame of the bridge -> joints. One line per limb: head-neck-hips, shoulder-elbow-hand-knuckles, hip-knee-ankle-toe.", "names": N, "frames": {}}
for f in range(A, B + 1):
    i = F.index(f); out["frames"][str(f + OFF)] = {w: [[round(float(z[k][i, j, 0]), 3), round(float(z[k][i, j, 2]), 3), round(float(z[k][i, j, 1]) + 2.38, 3)] for j in I] for w, k in (("lead", "kp_lead2"), ("follow", "kp_follow3"))}
json.dump(out, open("renders/m5/look71/dance/sugar_push.json", "w"))
C = {"lead": (120, 200, 255), "follow": (255, 230, 140)}; L = [(0, 1), (2, 3), (3, 4), (5, 6), (6, 7), (8, 9), (9, 10), (11, 12), (12, 13), (2, 5), (8, 11), (10, 14), (13, 16), (4, 18), (7, 19)]; t = []
for f in range(A, B + 1, 6):
    im = np.full((420, 480, 3), 30, np.uint8); P = lambda q: (int(240 + (q[0] + .3) * 190), int(395 - q[1] * 200))
    for w in ("lead", "follow"):
        q = out["frames"][str(f + OFF)][w]; hip = [(q[8][k] + q[11][k]) / 2 for k in range(3)]
        for a, b in L: cv2.line(im, P(q[a]), P(q[b]), C[w], 2, cv2.LINE_AA)
        cv2.line(im, P(q[1]), P(hip), C[w], 2, cv2.LINE_AA); cv2.circle(im, P(q[0]), 16, C[w], 2, cv2.LINE_AA)
    cv2.putText(im, str(f + OFF), (6, 18), 0, .5, (0, 255, 255), 1); t.append(im)
while len(t) % 4: t.append(np.zeros_like(t[0]))
cv2.imwrite("/tmp/claude-1000/s/302920549350/scratchpad/lace.jpg", np.vstack([np.hstack(t[i:i + 4]) for i in range(0, len(t), 4)]))
