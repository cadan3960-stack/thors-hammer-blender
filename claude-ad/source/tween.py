"""Odd frames: optical-flow in-between where motion is tiny and both neighbours agree; otherwise list for a true render."""
import cv2, numpy as np, os, sys
from multiprocessing import Pool
cv2.setNumThreads(1); D = '../out/full/'; gx, gy = np.meshgrid(np.arange(1152, dtype=np.float32), np.arange(648, dtype=np.float32))
def do(f):
    if os.path.exists(f'{D}{f:05d}.png'): return None
    a, b = (cv2.imread(f'{D}{g:05d}.png') for g in (f - 1, f + 1))
    if a is None or b is None: return f
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); ga, gb = cv2.cvtColor(a, 6), cv2.cvtColor(b, 6); F = dis.calc(ga, gb, None); G = dis.calc(gb, ga, None)
    if np.percentile(np.hypot(F[..., 0], F[..., 1]), 99.8) > 9: return f
    A = cv2.remap(a, gx - F[..., 0] / 2, gy - F[..., 1] / 2, 1, borderMode=cv2.BORDER_REPLICATE); B = cv2.remap(b, gx - G[..., 0] / 2, gy - G[..., 1] / 2, 1, borderMode=cv2.BORDER_REPLICATE)
    r = cv2.blur(np.abs(A.astype(np.float32) - B).max(2), (7, 7))
    if r.max() > 26: return f
    cv2.imwrite(f'{D}{f:05d}.png', cv2.addWeighted(A, .5, B, .5, 0), [cv2.IMWRITE_PNG_COMPRESSION, 2]); return None
if __name__ == '__main__':
    lo, hi = float(sys.argv[1]), float(sys.argv[2]); fs = [f for f in range(round(lo * 24), round(hi * 24)) if f % 2]
    with Pool(int(sys.argv[3])) as p: need = [f for f in p.map(do, fs, 8) if f]
    json = open(sys.argv[4], 'w'); json.write(' '.join(map(str, need))); print(len(fs), 'odd,', len(need), 'need true render')
