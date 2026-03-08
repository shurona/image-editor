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

    # Sample available strips (None if at image edge)
    t_y1, t_y2 = max(0, y - margin), y
    top_region = image[t_y1:t_y2, x:x2] if t_y2 > t_y1 else None
    top_strip = np.mean(top_region.astype(np.float32), axis=0) if top_region is not None else None

    b_y1, b_y2 = y2, min(h, y2 + margin)
    bottom_region = image[b_y1:b_y2, x:x2] if b_y2 > b_y1 else None
    bottom_strip = np.mean(bottom_region.astype(np.float32), axis=0) if bottom_region is not None else None

    l_x1, l_x2 = max(0, x - margin), x
    left_region = image[y:y2, l_x1:l_x2] if l_x2 > l_x1 else None
    left_strip = np.mean(left_region.astype(np.float32), axis=1) if left_region is not None else None

    r_x1, r_x2 = x2, min(w, x2 + margin)
    right_region = image[y:y2, r_x1:r_x2] if r_x2 > r_x1 else None
    right_strip = np.mean(right_region.astype(np.float32), axis=1) if right_region is not None else None

    # Fill missing strips with opposite side; fallback to gray if both missing
    if top_strip is None:
        top_strip = bottom_strip if bottom_strip is not None else np.full((x2 - x, 3), 128, dtype=np.float32)
    if bottom_strip is None:
        bottom_strip = top_strip

    if left_strip is None:
        left_strip = right_strip if right_strip is not None else np.full((y2 - y, 3), 128, dtype=np.float32)
    if right_strip is None:
        right_strip = left_strip

    # Estimate noise from border area
    border_pixels = []
    if top_region is not None:
        border_pixels.append(cv2.cvtColor(top_region, cv2.COLOR_BGR2GRAY).flatten())
    if bottom_region is not None:
        border_pixels.append(cv2.cvtColor(bottom_region, cv2.COLOR_BGR2GRAY).flatten())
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
