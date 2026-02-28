import cv2
import numpy as np


def create_mask(
    image_shape: tuple[int, int],
    selections: list[dict],
) -> np.ndarray:
    """Create binary mask from rectangle selections.

    Args:
        image_shape: (height, width) of the original image.
        selections: list of {x, y, width, height} in original image coordinates.

    Returns:
        Binary mask (uint8) where 255 = region to inpaint.
    """
    h, w = image_shape
    mask = np.zeros((h, w), dtype=np.uint8)
    for sel in selections:
        x = max(0, int(sel["x"]))
        y = max(0, int(sel["y"]))
        x2 = min(w, x + int(sel["width"]))
        y2 = min(h, y + int(sel["height"]))
        mask[y:y2, x:x2] = 255
    return mask


def inpaint_image(
    image: np.ndarray,
    selections: list[dict],
    inpaint_radius: int = 5,
    algorithm: str = "telea",
) -> np.ndarray:
    """Remove text/objects from selected regions using inpainting.

    Args:
        image: BGR image as numpy array.
        selections: list of {x, y, width, height} rectangles.
        inpaint_radius: radius for inpainting algorithm.
        algorithm: 'telea' or 'ns' (Navier-Stokes).

    Returns:
        Inpainted BGR image.
    """
    h, w = image.shape[:2]
    mask = create_mask((h, w), selections)

    # Dilate mask slightly to catch text edges
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    mask = cv2.dilate(mask, kernel, iterations=1)

    flag = cv2.INPAINT_TELEA if algorithm == "telea" else cv2.INPAINT_NS
    result = cv2.inpaint(image, mask, inpaint_radius, flag)
    return result
