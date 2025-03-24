import cv2
import re
import tesserocr
import numpy as np

from PIL import Image
from cv2.typing import MatLike
from typing import Tuple


def cropToRegion(image: MatLike, roi: Tuple[int, int, int, int]) -> MatLike:
    return image[int(roi[1]) : int(roi[1] + roi[3]), int(roi[0]) : int(roi[0] + roi[2])]


def cropToTextWithBorder(img: MatLike, border_size) -> MatLike:
    coords = cv2.findNonZero(cv2.bitwise_not(img))
    x, y, w, h = cv2.boundingRect(coords)

    roi = img[y : y + h, x : x + w]
    bordered = cv2.copyMakeBorder(
        roi,
        top=border_size,
        bottom=border_size,
        left=border_size,
        right=border_size,
        borderType=cv2.BORDER_CONSTANT,
        value=[255],
    )

    return bordered


def preprocessImage(
    image: MatLike,
    scale_factor: int,
    threshold: int,
    border_size: int,
    invert: bool = False,
) -> MatLike:
    im_big = cv2.resize(image, (0, 0), fx=scale_factor, fy=scale_factor)
    im_gray = cv2.cvtColor(im_big, cv2.COLOR_BGR2GRAY)
    if invert:
        im_gray = cv2.bitwise_not(im_gray)
    (thresh, im_bw) = cv2.threshold(im_gray, threshold, 255, cv2.THRESH_BINARY)
    im_bw = cropToTextWithBorder(im_bw, border_size)
    return im_bw


def preprocess_ch_image(image: MatLike, scale: float = 8.0, threshold: int = 150, padding: int = 20) -> MatLike:
    """Special preprocessing for city hall level OCR"""
    # Scale up image for better OCR
    width = int(image.shape[1] * scale)
    height = int(image.shape[0] * scale)
    scaled = cv2.resize(image, (width, height), interpolation=cv2.INTER_CUBIC)
    
    # Convert to grayscale if needed
    if len(scaled.shape) == 3:
        scaled = cv2.cvtColor(scaled, cv2.COLOR_BGR2GRAY)
    
    # Enhance contrast
    scaled = cv2.equalizeHist(scaled)
    
    # Apply bilateral filter to reduce noise while preserving edges
    scaled = cv2.bilateralFilter(scaled, 9, 75, 75)
    
    # Sharpen the image to enhance digit edges
    kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
    scaled = cv2.filter2D(scaled, -1, kernel)
    
    # Invert colors for better contrast on light backgrounds
    scaled = cv2.bitwise_not(scaled)
    
    # Apply adaptive thresholding with optimized parameters for numbers
    scaled = cv2.adaptiveThreshold(
        scaled,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        21,  # Increased block size for better digit separation
        4    # Adjusted constant for clearer thresholding
    )
    
    # Add padding for better separation
    if padding > 0:
        scaled = cv2.copyMakeBorder(
            scaled,
            padding,
            padding,
            padding * 2,  # Extra horizontal padding
            padding * 2,
            cv2.BORDER_CONSTANT,
            value=[255]
        )
    
    # Additional denoising with stronger parameters
    scaled = cv2.fastNlMeansDenoising(scaled, None, 10, 7, 21)
    
    return scaled


def ocr_number(api, image: MatLike):
    api.SetImage(Image.fromarray(image))
    score = api.GetUTF8Text()
    score = re.sub("[^0-9]", "", score)
    return score


def ocr_text(api, image: MatLike):
    api.SetImage(Image.fromarray(image))
    name = api.GetUTF8Text()
    return name.rstrip("\n")


def preprocess_and_ocr_number(
    api, image: MatLike, region: Tuple[int, int, int, int], invert: bool = False
):
    cropped_image = cropToRegion(image, region)
    cropped_bw_image = preprocessImage(cropped_image, 3, 150, 12, invert)

    return ocr_number(api, cropped_bw_image)


def get_supported_langs(path: str) -> str:
    return str(tesserocr.get_languages(path))  # type: ignore
