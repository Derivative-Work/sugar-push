"""repack.py <folder>...: my own PNGs written again with more compression, the same pixels (each one read back and compared before it takes the old one's place), date kept; links and files with a second name are left alone. Room on the disk without deleting anything."""
import os, sys, glob, cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
def one(p):
    cv2.setNumThreads(1); st = os.lstat(p)
    if os.path.islink(p) or st.st_nlink != 1: return 0, 0
    if any(k in open(p, "rb").read() for k in (b"tEXt", b"iTXt", b"zTXt")): return 0, 0          # (a note inside the file: kept as it is)
    x = cv2.imread(p, -1)
    if x is None: return 0, 0
    ok, b = cv2.imencode(".png", x, [cv2.IMWRITE_PNG_COMPRESSION, 6]); y = cv2.imdecode(b, -1)
    if not ok or len(b) >= st.st_size * .97 or y.dtype != x.dtype or not np.array_equal(x, y): return st.st_size, st.st_size
    t = p + ".repack"; open(t, "wb").write(b.tobytes()); os.chmod(t, st.st_mode & 0o777); os.utime(t, ns=(st.st_atime_ns, st.st_mtime_ns)); os.replace(t, p); return st.st_size, len(b)
if __name__ == "__main__":
    F = [p for d in sys.argv[1:] for p in glob.glob(f"{d}/**/*.png", recursive=True)]
    with ProcessPoolExecutor(12) as ex: R = list(ex.map(one, F, chunksize=16))
    print("REPACK", len(F), "files", round(sum(a for a, _ in R) / 1e9, 2), "->", round(sum(b for _, b in R) / 1e9, 2), "GB")
