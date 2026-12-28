import cv2, numpy as np, sys
for n in sys.argv[1:]:
    g = cv2.imread(f'/tmp/bd/{n}.png', 0)
    bg = cv2.GaussianBlur(cv2.resize(g, None, fx=.25, fy=.25), (0, 0), 12)
    bg = cv2.resize(bg, (g.shape[1], g.shape[0]))
    norm = cv2.divide(g, bg, scale=255)
    bw = np.where(norm < 150, 0, 255).astype('uint8')
    # drop tiny specks
    n_, lab, st, _ = cv2.connectedComponentsWithStats(255 - bw, 8)
    keep = np.zeros(n_, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 6
    out = np.where(keep[lab], 0, 255).astype('uint8')
    cv2.imwrite(f'/tmp/bd/{n}-bw.png', out)
