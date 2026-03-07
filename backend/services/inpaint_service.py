import cv2
import numpy as np


def _sample_edge_strips(
    image: np.ndarray, x: int, y: int, x2: int, y2: int, margin: int = 5
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, float]:
    """Sample average color strips from each edge outside the selection.

    Returns (top_strip, bottom_strip, left_strip, right_strip, noise_std).
    Each strip is a 1D array of average BGR colors along that edge.
    """
    h, w = image.shape[:2]
    roi_h = y2 - y
    roi_w = x2 - x

    # Top strip: horizontal band above selection
    t_y1 = max(0, y - margin)
    t_y2 = y
    if t_y2 > t_y1:
        top_strip = np.mean(image[t_y1:t_y2, x:x2].astype(np.float32), axis=0)
    else:
        top_strip = np.mean(image[y:y + 1, x:x2].astype(np.float32), axis=0)

    # Bottom strip: horizontal band below selection
    b_y1 = y2
    b_y2 = min(h, y2 + margin)
    if b_y2 > b_y1:
        bottom_strip = np.mean(image[b_y1:b_y2, x:x2].astype(np.float32), axis=0)
    else:
        bottom_strip = np.mean(image[y2 - 1:y2, x:x2].astype(np.float32), axis=0)

    # Left strip: vertical band left of selection
    l_x1 = max(0, x - margin)
    l_x2 = x
    if l_x2 > l_x1:
        left_strip = np.mean(image[y:y2, l_x1:l_x2].astype(np.float32), axis=1)
    else:
        left_strip = np.mean(image[y:y2, x:x + 1].astype(np.float32), axis=1)

    # Right strip: vertical band right of selection
    r_x1 = x2
    r_x2 = min(w, x2 + margin)
    if r_x2 > r_x1:
        right_strip = np.mean(image[y:y2, r_x1:r_x2].astype(np.float32), axis=1)
    else:
        right_strip = np.mean(image[y:y2, x2 - 1:x2].astype(np.float32), axis=1)

    # Estimate noise from border area
    border_pixels = []
    if t_y2 > t_y1:
        border_pixels.append(cv2.cvtColor(image[t_y1:t_y2, x:x2], cv2.COLOR_BGR2GRAY).flatten())
    if b_y2 > b_y1:
        border_pixels.append(cv2.cvtColor(image[b_y1:b_y2, x:x2], cv2.COLOR_BGR2GRAY).flatten())
    if border_pixels:
        noise_std = float(np.std(np.concatenate(border_pixels)))
    else:
        noise_std = 2.0
    noise_std = max(0.5, min(noise_std, 5.0))

    return top_strip, bottom_strip, left_strip, right_strip, noise_std


def _bilinear_fill(
    roi_h: int,
    roi_w: int,
    top: np.ndarray,
    bottom: np.ndarray,
    left: np.ndarray,
    right: np.ndarray,
) -> np.ndarray:
    """Create a gradient fill by bilinear interpolation from 4 edge strips.

    Blends top↔bottom vertically and left↔right horizontally,
    then averages the two for a smooth 2D gradient.
    """
    # Vertical blend: top row → bottom row
    # top/bottom shape: (roi_w, 3)
    vert_weight = np.linspace(0, 1, roi_h).reshape(roi_h, 1, 1)
    top_2d = top[np.newaxis, :, :]  # (1, roi_w, 3)
    bottom_2d = bottom[np.newaxis, :, :]
    vert_fill = top_2d * (1 - vert_weight) + bottom_2d * vert_weight  # (roi_h, roi_w, 3)

    # Horizontal blend: left col → right col
    # left/right shape: (roi_h, 3)
    horiz_weight = np.linspace(0, 1, roi_w).reshape(1, roi_w, 1)
    left_2d = left[:, np.newaxis, :]  # (roi_h, 1, 3)
    right_2d = right[:, np.newaxis, :]
    horiz_fill = left_2d * (1 - horiz_weight) + right_2d * horiz_weight  # (roi_h, roi_w, 3)

    # Average both directions
    fill = (vert_fill + horiz_fill) / 2.0
    return fill


def inpaint_image(
    image: np.ndarray,
    selections: list[dict],
    inpaint_radius: int = 5,
    algorithm: str = "telea",
) -> np.ndarray:
    """Remove content from selected regions using gradient interpolation fill.

    For each selection:
    1. Sample color strips from all 4 edges outside the selection
    2. Bilinear interpolation creates a smooth gradient matching surroundings
    3. Add noise to match paper texture
    4. Feather edges for seamless transition

    Optimized for document/form images.
    """
    result = image.copy()
    h, w = image.shape[:2]

    for sel in selections:
        x = max(0, int(sel["x"]))
        y = max(0, int(sel["y"]))
        x2 = min(w, x + int(sel["width"]))
        y2 = min(h, y + int(sel["height"]))
        if x2 <= x or y2 <= y:
            continue

        roi_h = y2 - y
        roi_w = x2 - x

        top, bottom, left, right, noise_std = _sample_edge_strips(
            image, x, y, x2, y2
        )

        # Bilinear gradient fill from 4 edges
        fill = _bilinear_fill(roi_h, roi_w, top, bottom, left, right)

        # Add gaussian noise to match paper texture
        noise = np.random.normal(0, noise_std, fill.shape)
        fill = np.clip(fill + noise, 0, 255).astype(np.uint8)

        # Feathered edge blending
        feather = min(6, roi_h // 4, roi_w // 4)
        feather = max(2, feather)
        blend_mask = np.ones((roi_h, roi_w), dtype=np.float32)

        for i in range(feather):
            alpha = (i + 1) / feather
            if i < roi_h:
                blend_mask[i, :] = np.minimum(blend_mask[i, :], alpha)
            if roi_h - 1 - i >= 0:
                blend_mask[roi_h - 1 - i, :] = np.minimum(
                    blend_mask[roi_h - 1 - i, :], alpha
                )
            if i < roi_w:
                blend_mask[:, i] = np.minimum(blend_mask[:, i], alpha)
            if roi_w - 1 - i >= 0:
                blend_mask[:, roi_w - 1 - i] = np.minimum(
                    blend_mask[:, roi_w - 1 - i], alpha
                )

        blend_3ch = blend_mask[:, :, np.newaxis]
        original_roi = result[y:y2, x:x2].astype(np.float32)
        blended = fill.astype(np.float32) * blend_3ch + original_roi * (1 - blend_3ch)
        result[y:y2, x:x2] = np.clip(blended, 0, 255).astype(np.uint8)

    return result
