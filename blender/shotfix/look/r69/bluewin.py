"""bluewin.py: where the lit pane of the window across the street is in the ending's wide (the generator had made its blue light amber; the brief: lit blue to the end): outlines for look.py's boards, from the installed pictures"""
import cv2, json, numpy as np
Q, n, last = {}, 0, None
for f in range(7261, 7422):
    a = cv2.imread(f"renders/m5/look69/light/S12.2w/{f}.png")[:, :, :3]; k = a.shape[1] / 1280; a = cv2.resize(a, (1280, 720), interpolation=cv2.INTER_AREA).astype(int)[340:430, 0:150]
    m = ((a[..., 0] > 190) & (a[..., 0] > a[..., 2] + 12)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); c, l, s, _ = cv2.connectedComponentsWithStats(m); Q[f] = []
    if c > 1:
        i = 1 + int(np.argmax(s[1:, 4])); x, y, w, h, z = (int(v) for v in s[i])
        if z > 60: Q[f] = [[[x - 3, y + 337], [x + w, y + 337], [x + w, y + h + 343], [x - 3, y + h + 343]]]; n += 1; last = f
json.dump(Q, open("scratch/m5_review/r69/boards_S12.2w.json", "w")); print("BLUE", n, "frames, last", last, Q[7262], Q[7300])
