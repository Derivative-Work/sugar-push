"""Read the baked guide tips and the rear edge of the coat in body coordinates."""
from shared import *

tips = np.load(tmp/'long.npy')[:, :, -1].mean(1)
spine = np.load(tmp/'motion0.npz')['M'][:, 3]
local = np.einsum('ni,nij->nj', tips-spine[:, :3, 3], spine[:, :3, :3])
p = np.load(tmp/'rest1.npz')['p']
coat = np.load(tmp/'pattern1.npy')[:, 0] == 0
hem = coat & (p[:, 1] > .02) & (p[:, 2] < .875)
def edge(file):
    a = np.memmap(tmp/file, mode='r', dtype='f').reshape(len(frames), -1, 3)
    return a[:, hem].mean(1)
hips = np.load(tmp/'motion1.npz')['M'][:, 0]
sway = np.einsum('ni,nij->nj', edge('baked1')-edge('raw1'), hips[:, :3, :3])
for lo, hi in [(F0, F1), (max(521, F0), min(619, F1))]:
    if lo <= hi:
        print(lo, hi, 'peak to peak mm (lateral, aft, vertical)')
        for name, seq in [('mean tip relative to spine', local),
                          ('mean coat back hem offset from refined cut', sway)]:
            print(name, np.ptp(seq[lo-F0:hi-F0+1], 0)*1000)
