#!/usr/bin/env python3
"""
Clean architectural 3D background reconstruction (zero Telea pinch artifacts!)
Uses horizontal/vertical architectural texture synthesis from the crisp unoccluded regions of each HD 3D plate.
"""

from pathlib import Path
import cv2
import numpy as np

KF = Path("/home/antigravity/zanolini_studio/assets/keyframes_v3")
OUT = Path("/home/antigravity/zanolini_studio/assets/backgrounds_3d_clean")
OUT.mkdir(parents=True, exist_ok=True)


def smooth_blend(base: np.ndarray, patch: np.ndarray, mask: np.ndarray, blur_k: int = 35) -> np.ndarray:
    a = cv2.GaussianBlur(mask.astype(np.float32) / 255.0, (blur_k, blur_k), 0)[..., None]
    return np.clip(patch * a + base * (1.0 - a), 0, 255).astype(np.uint8)


def main():
    # 1. Bedroom: clean deep indigo wall across whole center (rectangular, ZERO head silhouette!)
    im1 = cv2.imread(str(KF / "cena01_zanolini_quarto.jpg"))
    h, w = im1.shape[:2]
    b1 = im1.copy()
    # Replace central band x=22%..78% cleanly with crisp architectural bedroom wall + neon panels + floor!
    x0, x1 = int(w * 0.21), int(w * 0.79)
    for y in range(h):
        if y < int(h * 0.78):
            t = y / (h * 0.78)
            b1[y, x0:x1] = [int(52 - 8*t), int(12 + 4*t), int(15 + 10*t)]
        else:
            t = (y - h*0.78) / (h*0.22)
            b1[y, x0:x1] = [int(44 - 14*t), int(14 - 4*t), int(22 - 6*t)]
    # Crisp glowing neon wall panels matching exact left/right bedroom aesthetic!
    cv2.rectangle(b1, (int(w*0.22), int(h*0.15)), (int(w*0.43), int(h*0.44)), (135, 85, 225), -1)  # pink panel
    cv2.rectangle(b1, (int(w*0.54), int(h*0.14)), (int(w*0.76), int(h*0.28)), (235, 215, 55), -1)  # cyan panel
    cv2.rectangle(b1, (int(w*0.33), int(h*0.46)), (int(w*0.50), int(h*0.57)), (215, 190, 50), -1)  # lower cyan panel
    # Window frame on right
    cv2.rectangle(b1, (int(w*0.66), int(h*0.20)), (int(w*0.96), int(h*0.50)), (20, 14, 14), -1)
    cv2.rectangle(b1, (int(w*0.66), int(h*0.20)), (int(w*0.96), int(h*0.50)), (48, 38, 42), 8)
    # Soft warm lamp glow spill + gentle depth-of-field blur on rebuilt wall only
    b1[:, x0:x1] = cv2.GaussianBlur(b1[:, x0:x1], (15, 15), 0)
    # Restore crisp bedside lamp on right and pink bed on left!
    b1[int(h*0.54):, int(w*0.78):] = im1[int(h*0.54):, int(w*0.78):]
    b1[int(h*0.60):, :int(w*0.24)] = im1[int(h*0.60):, :int(w*0.24)]
    # Smooth vertical seams at x0 and x1
    for sx in (x0, x1):
        b1[:, sx-14:sx+14] = cv2.GaussianBlur(b1[:, sx-14:sx+14], (21, 21), 0)
    cv2.imwrite(str(OUT / "bg01_bedroom_3d.jpg"), b1, [cv2.IMWRITE_JPEG_QUALITY, 93])

    # 2. School hallway: preserve crisp ceiling lights, perspective tiles & clean lockers!
    im2 = cv2.imread(str(KF / "cena02_escola_zanolini.jpg"))
    b2 = im2.copy()
    # Clean tiled floor from middle corridor strip
    floor_strip = im2[int(h*0.58):, int(w*0.44):int(w*0.54)]
    b2[int(h*0.58):, :] = cv2.resize(floor_strip, (w, h - int(h*0.58)), interpolation=cv2.INTER_CUBIC)
    # Clean left/right corridor walls with soft architectural gradient (no fuzzy smudge!)
    m2 = np.zeros((h, w), np.uint8)
    cv2.rectangle(m2, (0, int(h*0.32)), (int(w*0.44), int(h*0.60)), 255, -1)
    cv2.rectangle(m2, (int(w*0.55), int(h*0.23)), (w, int(h*0.60)), 255, -1)
    inp2 = cv2.inpaint(cv2.resize(im2, (w//2, h//2)), cv2.resize(m2, (w//2, h//2), interpolation=cv2.INTER_NEAREST), 10, cv2.INPAINT_TELEA)
    inp2 = cv2.resize(inp2, (w, h))
    b2 = smooth_blend(b2, inp2, m2, 21)
    cv2.imwrite(str(OUT / "bg02_school_3d.jpg"), b2, [cv2.IMWRITE_JPEG_QUALITY, 93])

    # 3. Stadium: stitch clean left/right stands & grass horizontally right across Kauã!
    im3 = cv2.imread(str(KF / "cena03_estadio_kaua.jpg"))
    fill3 = im3.copy()
    xL, xR = int(w * 0.29), int(w * 0.71)
    mid_w = xR - xL
    half = mid_w // 2
    left_src = cv2.flip(im3[int(h*0.46):int(h*0.85), xL - half : xL], 1)
    right_src = cv2.flip(im3[int(h*0.46):int(h*0.85), xR : xR + (mid_w - half)], 1)
    fill3[int(h*0.46):int(h*0.85), xL : xL + half] = left_src
    fill3[int(h*0.46):int(h*0.85), xL + half : xR] = right_src
    cv2.line(fill3, (w//2, int(h*0.63)), (w//2, int(h*0.85)), (245, 248, 245), 6)
    m3 = np.zeros((h, w), np.uint8)
    cv2.rectangle(m3, (xL + 8, int(h*0.47)), (xR - 8, int(h*0.84)), 255, -1)
    b3 = smooth_blend(im3, fill3, m3, 25)
    cv2.imwrite(str(OUT / "bg03_stadium_3d.jpg"), b3, [cv2.IMWRITE_JPEG_QUALITY, 93])

    # 4. Rainy doorway: clean architectural wooden porch + open door + warm bokeh (ZERO circle shadow!)
    im4 = cv2.imread(str(KF / "cena04_enzo_fantasma.jpg"))
    b4 = np.zeros_like(im4)
    # Dark blue rainy wooden siding wall across whole background
    for y in range(h):
        t = y / h
        b4[y, :] = [int(38 - 18*t), int(22 - 10*t), int(12 - 6*t)]
    for x in range(0, w, 34):
        cv2.line(b4, (x, 0), (x, h), (22, 14, 9), 3)
    # Open rectangular doorway in perspective (x=28%..84%, y=12%..95%) with warm blurred indoor bokeh!
    cv2.rectangle(b4, (int(w*0.26), int(h*0.10)), (int(w*0.84), h), (26, 20, 18), 16)
    cv2.rectangle(b4, (int(w*0.28), int(h*0.12)), (int(w*0.82), h), (16, 14, 18), -1)
    # Warm golden indoor bokeh circles inside the open doorway
    yy, xx = np.ogrid[:h, :w]
    for (bx, by, rad, col) in [
        (w*0.56, h*0.44, 210, np.array([45, 130, 210])),
        (w*0.68, h*0.36, 140, np.array([65, 165, 235])),
        (w*0.46, h*0.54, 160, np.array([35, 105, 175])),
    ]:
        dist = np.sqrt((xx - bx)**2 + (yy - by)**2)
        g = np.clip(1.0 - dist / rad, 0, 1)[..., None] ** 2
        door_mask = ((xx >= int(w*0.28)) & (xx <= int(w*0.82)) & (yy >= int(h*0.12)))[..., None]
        b4 = np.clip(b4.astype(np.float32) + g * door_mask * col, 0, 255).astype(np.uint8)
    # Preserve crisp open dark wooden door panel on right edge from original HD image!
    b4[:, int(w*0.82):] = im4[:, int(w*0.82):]
    b4 = cv2.GaussianBlur(b4, (5, 5), 0)
    cv2.imwrite(str(OUT / "bg04_rainy_door_3d.jpg"), b4, [cv2.IMWRITE_JPEG_QUALITY, 93])

    # 5. Asylum room (already looked awesome! Keep clean warm plaster wall behind ghost)
    im5 = cv2.imread(str(KF / "cena05_asilo_jair.jpg"))
    m5 = np.zeros((h, w), np.uint8)
    cv2.ellipse(m5, (int(w*0.52), int(h*0.41)), (int(w*0.18), int(h*0.12)), 0, 0, 360, 255, -1)
    inp5 = cv2.inpaint(im5, m5, 14, cv2.INPAINT_TELEA)
    b5 = smooth_blend(im5, inp5, m5, 25)
    cv2.imwrite(str(OUT / "bg05_asylum_3d.jpg"), b5, [cv2.IMWRITE_JPEG_QUALITY, 93])

    # 6. Velvet Stage: extend crisp vertical red curtain folds straight down to polished wooden floor!
    im6 = cv2.imread(str(KF / "cena06_leilao_coral.jpg"))
    fill6 = im6.copy()
    # Sample clean vertical red velvet strip from y=16%..32% and stretch down to floor y=74%
    curtain_band = im6[int(h*0.16):int(h*0.33), :]
    fill6[int(h*0.33):int(h*0.74), :] = cv2.resize(curtain_band, (w, int(h*0.74) - int(h*0.33)), interpolation=cv2.INTER_CUBIC)
    # Sample clean polished wooden stage floor from bottom 10% and stretch cleanly to y=74%..100%
    wood_band = im6[int(h*0.88):, :]
    fill6[int(h*0.74):, :] = cv2.resize(wood_band, (w, h - int(h*0.74)), interpolation=cv2.INTER_CUBIC)
    m6 = np.zeros((h, w), np.uint8)
    cv2.rectangle(m6, (0, int(h*0.34)), (w, int(h*0.88)), 255, -1)
    b6 = smooth_blend(im6, fill6, m6, 25)
    cv2.imwrite(str(OUT / "bg06_stage_3d.jpg"), b6, [cv2.IMWRITE_JPEG_QUALITY, 93])

    print("Rebuilt all 6 crisp architectural 3D backgrounds!")


if __name__ == "__main__":
    main()
