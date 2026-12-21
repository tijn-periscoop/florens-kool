#!/usr/bin/env python3
"""Find, for each photo, a 4:5 crop that lies fully inside the painting
(no wall visible). Used for the Work overview, which zooms out to the full
photo on hover.

Usage: python3 tools/crop.py img/a.jpg img/b.jpg ...
Updates data/crops.json with {file: [x, y, w, h]} as fractions of the photo.
Edit a value there by hand if a crop is off.
"""
import sys, os, json
import cv2
import numpy as np

ASPECT = 4 / 5  # width / height of the overview tiles
OUT = 'data/crops.json'


def painting_rect(im):
    h, w = im.shape[:2]
    b = max(4, int(min(h, w) * 0.03))
    border = np.concatenate([im[:b].reshape(-1, 3), im[-b:].reshape(-1, 3), im[:, :b].reshape(-1, 3), im[:, -b:].reshape(-1, 3)])
    wall = np.median(border, axis=0)
    if wall.mean() < 170 or (np.abs(border.astype(int) - wall).max(axis=1) < 30).mean() < 0.6:
        return 0, 0, w, h  # no wall: the photo is the painting
    diff = np.abs(im.astype(int) - wall).max(axis=2)
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(int)
    wl = cv2.cvtColor(np.uint8([[wall]]), cv2.COLOR_BGR2LAB)[0, 0].astype(int)
    chroma = np.abs(lab[..., 1:] - wl[1:]).max(axis=2)
    m = ((diff > 62) | (chroma > 12)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lbl, st, cen = cv2.connectedComponentsWithStats(m)
    parts = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 0.01 * h * w]
    if not parts:
        return 0, 0, w, h
    # Several panels (a triptych): take the one nearest the centre
    i = min(parts, key=lambda k: abs(cen[k][0] - w / 2) + abs(cen[k][1] - h / 2))
    ys, xs = np.where(lbl == i)
    # Inner rectangle: rows/columns that are mostly painting
    comp = (lbl == i)
    rows = np.where(comp.mean(axis=1) > 0.9 * comp.mean(axis=1).max())[0]
    cols = np.where(comp.mean(axis=0) > 0.9 * comp.mean(axis=0).max())[0]
    x0, x1, y0, y1 = cols.min(), cols.max(), rows.min(), rows.max()
    sx, sy = int((x1 - x0) * .04), int((y1 - y0) * .04)  # stay clear of edges and frames
    return x0 + sx, y0 + sy, (x1 - x0) - 2 * sx, (y1 - y0) - 2 * sy


def fit(x, y, w, h):
    """Largest ASPECT rectangle centred in (x, y, w, h)."""
    if w / h > ASPECT:
        nw = h * ASPECT
        return x + (w - nw) / 2, y, nw, h
    nh = w / ASPECT
    return x, y + (h - nh) / 2, w, nh


if __name__ == '__main__':
    crops = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for p in sys.argv[1:]:
        im = cv2.imread(p)
        H, W = im.shape[:2]
        x, y, w, h = fit(*painting_rect(im))
        crops[os.path.basename(p)] = [round(x / W, 4), round(y / H, 4), round(w / W, 4), round(h / H, 4)]
        print(os.path.basename(p), crops[os.path.basename(p)])
    json.dump(crops, open(OUT, 'w'), indent=1, sort_keys=True)
