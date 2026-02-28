import cv2
import numpy as np


def adjust_brightness(image: np.ndarray, factor: float) -> np.ndarray:
    """Adjust image brightness using HSV color space.

    Multiplies the V (value/brightness) channel by factor,
    preserving hue and saturation for natural results.

    Args:
        image: BGR image as numpy array.
        factor: brightness multiplier (0.2 ~ 3.0, 1.0 = no change).

    Returns:
        Brightness-adjusted BGR image.
    """
    factor = max(0.2, min(3.0, factor))
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] * factor, 0, 255)
    hsv = hsv.astype(np.uint8)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
