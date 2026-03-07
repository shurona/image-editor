import cv2
import numpy as np


def _sample_border_background(image: np.ndarray, x: int, y: int, x2: int, y2: int, margin: int = 10) -> tuple[np.ndarray, float]:
    """Sample background color and noise from a border strip around the selection."""
    h, w = image.shape[:2]
    # Expand selection outward to get border strip
    bx = max(0, x - margin)
    by = max(0, y - margin)
    bx2 = min(w, x2 + margin)
    by2 = min(h, y2 + margin)

    # Collect pixels from border strip (outside selection, inside expanded)
    border_mask = np.zeros((by2 - by, bx2 - bx), dtype=bool)
    border_mask[:, :] = True
    # Cut out the inner selection area
    inner_y = y - by
    inner_x = x - bx
    inner_y2 = inner_y + (y2 - y)
    inner_x2 = inner_x + (x2 - x)
    border_mask[inner_y:inner_y2, inner_x:inner_x2] = False

    border_region = image[by:by2, bx:bx2]
    border_pixels = border_region[border_mask]

    if len(border_pixels) == 0:
        return np.array([200, 200, 200], dtype=np.uint8), 3.0

    bg_color = np.median(border_pixels.reshape(-1, 3), axis=0).astype(np.uint8)

    gray_border = cv2.cvtColor(border_region, cv2.COLOR_BGR2GRAY)
    gray_pixels = gray_border[border_mask]
    noise_std = float(np.std(gray_pixels))
    noise_std = max(1.0, min(noise_std, 6.0))

    return bg_color, noise_std


def inpaint_image(
    image: np.ndarray,
    selections: list[dict],
    inpaint_radius: int = 5,
    algorithm: str = "telea",
) -> np.ndarray:
    """Remove content from selected regions by filling with surrounding background.

    For each selection:
    1. Sample background color and texture from border around selection
    2. Fill entire selection with that background color + noise
    3. Feather edges for smooth transition

    Optimized for document/form images where background is relatively uniform.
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

        bg_color, noise_std = _sample_border_background(image, x, y, x2, y2)

        # Fill with background color + gaussian noise matching paper texture
        fill = np.full((roi_h, roi_w, 3), bg_color, dtype=np.float32)
        noise = np.random.normal(0, noise_std, fill.shape)
        fill = np.clip(fill + noise, 0, 255).astype(np.uint8)

        # Create feathered edge mask for smooth blending
        # Inner area = 1.0 (fully replaced), edges fade to 0.0 (original)
        feather = min(8, roi_h // 4, roi_w // 4)
        feather = max(2, feather)
        blend_mask = np.zeros((roi_h, roi_w), dtype=np.float32)
        blend_mask[:, :] = 1.0

        for i in range(feather):
            alpha = (i + 1) / feather
            # Top edge
            if i < roi_h:
                blend_mask[i, :] = min(blend_mask[i, :].min(), alpha)
            # Bottom edge
            if roi_h - 1 - i >= 0:
                blend_mask[roi_h - 1 - i, :] = min(blend_mask[roi_h - 1 - i, :].min(), alpha)
            # Left edge
            if i < roi_w:
                blend_mask[:, i] = np.minimum(blend_mask[:, i], alpha)
            # Right edge
            if roi_w - 1 - i >= 0:
                blend_mask[:, roi_w - 1 - i] = np.minimum(blend_mask[:, roi_w - 1 - i], alpha)

        blend_3ch = blend_mask[:, :, np.newaxis]
        original_roi = result[y:y2, x:x2].astype(np.float32)
        blended = fill.astype(np.float32) * blend_3ch + original_roi * (1.0 - blend_3ch)
        result[y:y2, x:x2] = np.clip(blended, 0, 255).astype(np.uint8)

    return result
