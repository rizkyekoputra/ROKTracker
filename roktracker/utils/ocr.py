import cv2
import re
import tesserocr
import numpy as np
import logging

from PIL import Image
from cv2.typing import MatLike
from typing import Tuple, Optional, Dict, Any
from tesserocr import PyTessBaseAPI, PSM, OEM  # type: ignore

# Import the OCR engines manager
from roktracker.utils.ocr_engines import ocr_manager

# Setup logging
logger = logging.getLogger(__name__)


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
    # First try with the OCR manager if initialized
    if ocr_manager.active_engine:
        number, engine = ocr_manager.extract_number(image)
        if number:
            logger.debug(f"Number extracted with {engine}: {number}")
            return number
    
    # Fallback to legacy method
    api.SetImage(Image.fromarray(image))
    score = api.GetUTF8Text()
    score = re.sub("[^0-9]", "", score)
    return score


def ocr_text(api, image: MatLike):
    # First try with the OCR manager if initialized
    if ocr_manager.active_engine:
        text, engine = ocr_manager.extract_text(image)
        if text:
            logger.debug(f"Text extracted with {engine}: {text}")
            return text
    
    # Fallback to legacy method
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


# New functions that use the OCR manager directly
def initialize_ocr_engines(tesseract_path=None, config=None):
    """Initialize OCR engines with configuration"""
    # Prepare configuration for each engine
    engine_config = {}
    
    # Tesseract configuration
    if tesseract_path:
        engine_config['tesseract'] = {
            'tesseract_path': tesseract_path
        }
    
    # EasyOCR configuration
    engine_config['easyocr'] = {
        'languages': ['en'],
        'gpu': False
    }
    
    # PaddleOCR configuration
    engine_config['paddleocr'] = {
        'lang': 'en',
        'use_gpu': False
    }
    
    # Override with user config if provided
    if config and 'ocr' in config:
        user_config = config['ocr']
        
        # Update Tesseract config
        if 'tesseract' in user_config:
            engine_config['tesseract'].update(user_config['tesseract'])
            
        # Update EasyOCR config
        if 'easyocr' in user_config:
            engine_config['easyocr'].update(user_config['easyocr'])
            
        # Update PaddleOCR config
        if 'paddleocr' in user_config:
            engine_config['paddleocr'].update(user_config['paddleocr'])
    
    # Initialize engines
    available_engines = ocr_manager.initialize_engines(**engine_config)
    
    # Set fallback order based on configuration or default
    fallback_order = []
    if config and 'ocr' in config and 'fallback_order' in config['ocr']:
        fallback_order = config['ocr']['fallback_order']
    else:
        # Default fallback order: Tesseract -> EasyOCR -> PaddleOCR
        fallback_order = ['Tesseract', 'EasyOCR', 'PaddleOCR']
    
    # Filter to only include available engines
    fallback_order = [engine for engine in fallback_order if engine in available_engines]
    
    if fallback_order:
        ocr_manager.set_fallback_order(fallback_order)
        ocr_manager.set_active_engine(fallback_order[0])
        logger.info(f"OCR engines initialized. Active: {ocr_manager.active_engine}, Fallback: {fallback_order}")
    else:
        logger.warning("No OCR engines available")
    
    return available_engines


def extract_text_direct(image: MatLike) -> str:
    """Extract text directly using the OCR manager without needing a PyTessBaseAPI instance"""
    if not ocr_manager.active_engine:
        logger.warning("No OCR engine available for text extraction")
        return ""
    
    text, engine = ocr_manager.extract_text(image)
    logger.debug(f"Text extracted with {engine}: {text}")
    return text


def extract_number_direct(image: MatLike) -> str:
    """Extract number directly using the OCR manager without needing a PyTessBaseAPI instance"""
    if not ocr_manager.active_engine:
        logger.warning("No OCR engine available for number extraction")
        return ""
    
    number, engine = ocr_manager.extract_number(image)
    logger.debug(f"Number extracted with {engine}: {number}")
    return number


def preprocess_and_extract_number_direct(
    image: MatLike, region: Tuple[int, int, int, int], invert: bool = False
) -> str:
    """Preprocess and extract number directly using the OCR manager"""
    cropped_image = cropToRegion(image, region)
    cropped_bw_image = preprocessImage(cropped_image, 3, 150, 12, invert)

    return extract_number_direct(cropped_bw_image)
