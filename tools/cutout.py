#!/usr/bin/env python3
"""Cut paintings out of photos taken against a (white) wall.

Usage: python3 tools/cutout.py img/photo.jpg [more.jpg ...]
Writes img/cut/<name>.webp with a transparent background, cropped tight.
Photos without a wall around them (the painting fills the frame) are
kept rectangular.
"""
import sys, os, json
import cv2
import numpy as np

MAX = 1600
# Hand-placed corners for photos the automatic cut gets wrong (white on white)
QUADS = {'overhemd-front-view-standard-c1g8r0.jpg': [(153, 347), (640, 355), (633, 820), (153, 823)]}


def cut(path):
    im = cv2.imread(path)
    h, w = im.shape[:2]
    q = QUADS.get(os.path.basename(path))
    if q:
        m = np.zeros((h, w), np.uint8)
        cv2.fillPoly(m, [np.int32(q)], 1)
        return finish(im, m)
    b = max(4, int(min(h, w) * 0.03))
    border = np.concatenate([im[:b].reshape(-1, 3), im[-b:].reshape(-1, 3), im[:, :b].reshape(-1, 3), im[:, -b:].reshape(-1, 3)])
    wall = np.median(border, axis=0)
    wall_like = (np.abs(border.astype(int) - wall).max(axis=1) < 30).mean()
    if wall.mean() < 170 or wall_like < 0.6:
        # No wall around it: the photo is the painting
        return cv2.cvtColor(im, cv2.COLOR_BGR2BGRA)

    # Rough foreground: clearly different from the wall (soft shadows stay out)
    diff = np.abs(im.astype(int) - wall).max(axis=2)
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(int)
    wl = cv2.cvtColor(np.uint8([[wall]]), cv2.COLOR_BGR2LAB)[0, 0].astype(int)
    chroma = np.abs(lab[..., 1:] - wl[1:]).max(axis=2)
    rough = ((diff > 55) | (chroma > 10)).astype(np.uint8)
    rough = cv2.morphologyEx(rough, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lbl, st, _ = cv2.connectedComponentsWithStats(rough)
    keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 0.01 * h * w]
    if not keep:
        return cv2.cvtColor(im, cv2.COLOR_BGR2BGRA)
    x0 = min(st[i, 0] for i in keep); y0 = min(st[i, 1] for i in keep)
    x1 = max(st[i, 0] + st[i, 2] for i in keep); y1 = max(st[i, 1] + st[i, 3] for i in keep)

    # Each part becomes the tightest four-cornered shape around it (panels are
    # rectangles seen at a slight angle), which also leaves the soft wall shadow out.
    strict = ((diff > 62) | (chroma > 12)).astype(np.uint8)
    strict = cv2.morphologyEx(strict, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    strict = cv2.morphologyEx(strict, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lbl, st, _ = cv2.connectedComponentsWithStats(strict)
    m = np.zeros((h, w), np.uint8)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 0.01 * h * w:
            continue
        hull = cv2.convexHull(cv2.findNonZero((lbl == i).astype(np.uint8)))
        peri = cv2.arcLength(hull, True)
        quad = hull
        for k in np.linspace(0.005, 0.1, 40):
            ap = cv2.approxPolyDP(hull, k * peri, True)
            if len(ap) <= 4:
                quad = ap
                break
        cv2.fillPoly(m, [quad], 1)
    return finish(im, m)


def finish(im, m):
    alpha = cv2.GaussianBlur(m.astype(np.float32) * 255, (0, 0), 1.2)
    alpha = cv2.erode(alpha, np.ones((3, 3), np.uint8))
    out = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA)
    out[..., 3] = alpha.astype(np.uint8)
    ys, xs = np.where(alpha > 8)
    return out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


if __name__ == '__main__':
    os.makedirs('img/cut', exist_ok=True)
    SIZES = 'img/cut/sizes.json'
    sizes = json.load(open(SIZES)) if os.path.exists(SIZES) else {}
    for p in sys.argv[1:]:
        o = cut(p)
        s = MAX / max(o.shape[:2])
        if s < 1:
            o = cv2.resize(o, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        name = os.path.splitext(os.path.basename(p))[0] + '.webp'
        cv2.imwrite(os.path.join('img/cut', name), o, [cv2.IMWRITE_WEBP_QUALITY, 88])
        sizes[name] = [o.shape[1], o.shape[0]]
        print(name, o.shape[1], 'x', o.shape[0])
    json.dump(sizes, open(SIZES, 'w'), indent=1, sort_keys=True)
