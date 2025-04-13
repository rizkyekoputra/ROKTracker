import cv2
import re
import numpy as np
import logging
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any, Tuple
from PIL import Image
from cv2.typing import MatLike

# Setup logging
logger = logging.getLogger(__name__)

class OCREngine(ABC):
    """Abstract base class for OCR engines"""
    
    @abstractmethod
    def initialize(self, **kwargs) -> bool:
        """Initialize the OCR engine with optional parameters"""
        pass
    
    @abstractmethod
    def extract_text(self, image: MatLike) -> str:
        """Extract text from an image"""
        pass
    
    @abstractmethod
    def extract_number(self, image: MatLike) -> str:
        """Extract only numeric values from an image"""
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Return the name of the OCR engine"""
        pass
    
    @property
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the OCR engine is available"""
        pass


class TesseractEngine(OCREngine):
    """Tesseract OCR engine implementation"""
    
    def __init__(self):
        self._api = None
        self._is_available = False
        self._tesseract_path = None
    
    def initialize(self, **kwargs) -> bool:
        try:
            import tesserocr
            from tesserocr import PyTessBaseAPI, PSM, OEM # type: ignore
            
            self._tesseract_path = kwargs.get('tesseract_path')
            psm = kwargs.get('psm', PSM.SINGLE_LINE)
            oem = kwargs.get('oem', OEM.LSTM_ONLY)
            
            self._api = PyTessBaseAPI(
                path=str(self._tesseract_path) if self._tesseract_path else None,
                psm=psm,
                oem=oem
            )
            self._is_available = True
            return True
        except ImportError:
            logger.warning("Tesseract OCR engine not available: tesserocr not installed")
            self._is_available = False
            return False
        except Exception as e:
            logger.error(f"Failed to initialize Tesseract OCR engine: {str(e)}")
            self._is_available = False
            return False
    
    def extract_text(self, image: MatLike) -> str:
        if not self._is_available or self._api is None:
            return ""
        
        try:
            self._api.SetImage(Image.fromarray(image))
            text = self._api.GetUTF8Text()
            return text.rstrip("\n")
        except Exception as e:
            logger.error(f"Tesseract text extraction error: {str(e)}")
            return ""
    
    def extract_number(self, image: MatLike) -> str:
        if not self._is_available or self._api is None:
            return ""
        
        try:
            self._api.SetImage(Image.fromarray(image))
            text = self._api.GetUTF8Text()
            # Keep only digits
            number = re.sub("[^0-9]", "", text)
            return number
        except Exception as e:
            logger.error(f"Tesseract number extraction error: {str(e)}")
            return ""
    
    @property
    def name(self) -> str:
        return "Tesseract"
    
    @property
    def is_available(self) -> bool:
        return self._is_available
    
    def set_page_seg_mode(self, mode):
        """Set the page segmentation mode"""
        if self._api is not None:
            self._api.SetPageSegMode(mode)
    
    def __del__(self):
        if self._api is not None:
            self._api.End()


class EasyOCREngine(OCREngine):
    """EasyOCR engine implementation"""
    
    def __init__(self):
        self._reader = None
        self._is_available = False
    
    def initialize(self, **kwargs) -> bool:
        try:
            import easyocr
            
            languages = kwargs.get('languages', ['en'])
            gpu = kwargs.get('gpu', False)
            
            self._reader = easyocr.Reader(languages, gpu=gpu)
            self._is_available = True
            return True
        except ImportError:
            logger.warning("EasyOCR engine not available: easyocr not installed")
            self._is_available = False
            return False
        except Exception as e:
            logger.error(f"Failed to initialize EasyOCR engine: {str(e)}")
            self._is_available = False
            return False
    
    def extract_text(self, image: MatLike) -> str:
        if not self._is_available or self._reader is None:
            return ""
        
        try:
            # EasyOCR returns a list of (bbox, text, prob) tuples
            results = self._reader.readtext(image)
            # Combine all detected text, safely accessing tuple indices
            text_parts = []
            for result in results:
                if isinstance(result, (list, tuple)) and len(result) > 1:
                    text_parts.append(str(result[1]))
            return " ".join(text_parts).strip()
        except Exception as e:
            logger.error(f"EasyOCR text extraction error: {str(e)}")
            return ""
    
    def extract_number(self, image: MatLike) -> str:
        if not self._is_available or self._reader is None:
            return ""
        
        try:
            results = self._reader.readtext(image)
            # Combine all detected text and filter for numbers
            text_parts = []
            for result in results:
                if isinstance(result, (list, tuple)) and len(result) > 1:
                    text_parts.append(str(result[1]))
            text = " ".join(text_parts)
            # Keep only digits
            number = re.sub("[^0-9]", "", text)
            return number
        except Exception as e:
            logger.error(f"EasyOCR number extraction error: {str(e)}")
            return ""
    
    @property
    def name(self) -> str:
        return "EasyOCR"
    
    @property
    def is_available(self) -> bool:
        return self._is_available


class PaddleOCREngine(OCREngine):
    """PaddleOCR engine implementation"""
    
    def __init__(self):
        self._ocr = None
        self._is_available = False
    
    def initialize(self, **kwargs) -> bool:
        try:
            from paddleocr import PaddleOCR
            
            use_angle_cls = kwargs.get('use_angle_cls', True)
            lang = kwargs.get('lang', 'en')
            use_gpu = kwargs.get('use_gpu', False)
            
            self._ocr = PaddleOCR(use_angle_cls=use_angle_cls, lang=lang, use_gpu=use_gpu, show_log=False)
            self._is_available = True
            return True
        except ImportError:
            logger.warning("PaddleOCR engine not available: paddleocr not installed")
            self._is_available = False
            return False
        except Exception as e:
            logger.error(f"Failed to initialize PaddleOCR engine: {str(e)}")
            self._is_available = False
            return False
    
    def extract_text(self, image: MatLike) -> str:
        if not self._is_available or self._ocr is None:
            return ""
        
        try:
            # PaddleOCR returns a list of [[[x1,y1],[x2,y2],...], (text, confidence)]
            results = self._ocr.ocr(image, cls=False)
            if not results or not isinstance(results, list) or len(results) == 0:
                return ""
            
            # PaddleOCR returns a list where first element contains the actual results
            page_results = results[0] if isinstance(results[0], list) else []
            
            # Combine all detected text
            text_parts = []
            for line in page_results:
                if line and isinstance(line, (list, tuple)) and len(line) > 1:
                    text_result = line[1]  # Get the (text, confidence) tuple
                    if isinstance(text_result, (list, tuple)) and len(text_result) > 0:
                        text_parts.append(str(text_result[0]))  # Get the text part
            
            return " ".join(text_parts).strip()
        except Exception as e:
            logger.error(f"PaddleOCR text extraction error: {str(e)}")
            return ""
    
    def extract_number(self, image: MatLike) -> str:
        if not self._is_available or self._ocr is None:
            return ""
        
        try:
            results = self._ocr.ocr(image, cls=False)
            if not results or not isinstance(results, list) or len(results) == 0:
                return ""
            
            # PaddleOCR returns a list where first element contains the actual results
            page_results = results[0] if isinstance(results[0], list) else []
            
            # Combine all detected text and filter for numbers
            text_parts = []
            for line in page_results:
                if line and isinstance(line, (list, tuple)) and len(line) > 1:
                    text_result = line[1]  # Get the (text, confidence) tuple
                    if isinstance(text_result, (list, tuple)) and len(text_result) > 0:
                        text_parts.append(str(text_result[0]))  # Get the text part
            
            text = " ".join(text_parts)
            # Keep only digits
            number = re.sub("[^0-9]", "", text)
            return number
        except Exception as e:
            logger.error(f"PaddleOCR number extraction error: {str(e)}")
            return ""
    
    @property
    def name(self) -> str:
        return "PaddleOCR"
    
    @property
    def is_available(self) -> bool:
        return self._is_available


class OCRManager:
    """Manager class for handling multiple OCR engines"""
    
    def __init__(self):
        self.engines: Dict[str, OCREngine] = {}
        self.active_engine: Optional[str] = None
        self.fallback_order: List[str] = []
    
    def register_engine(self, engine: OCREngine) -> bool:
        """Register an OCR engine"""
        if engine.name in self.engines:
            logger.warning(f"OCR engine '{engine.name}' already registered")
            return False
        
        self.engines[engine.name] = engine
        return True
    
    def initialize_engines(self, **kwargs) -> List[str]:
        """Initialize all registered engines"""
        available_engines = []
        
        for name, engine in self.engines.items():
            engine_kwargs = kwargs.get(name.lower(), {})
            if engine.initialize(**engine_kwargs):
                available_engines.append(name)
                logger.info(f"Initialized OCR engine: {name}")
            else:
                logger.warning(f"Failed to initialize OCR engine: {name}")
        
        # Set fallback order based on available engines
        self.fallback_order = available_engines
        
        # Set active engine to the first available one
        if available_engines:
            self.active_engine = available_engines[0]
            logger.info(f"Active OCR engine set to: {self.active_engine}")
        
        return available_engines
    
    def set_active_engine(self, engine_name: str) -> bool:
        """Set the active OCR engine"""
        if engine_name not in self.engines:
            logger.error(f"OCR engine '{engine_name}' not registered")
            return False
        
        if not self.engines[engine_name].is_available:
            logger.error(f"OCR engine '{engine_name}' is not available")
            return False
        
        self.active_engine = engine_name
        logger.info(f"Active OCR engine set to: {self.active_engine}")
        return True
    
    def set_fallback_order(self, engine_names: List[str]) -> bool:
        """Set the fallback order for OCR engines"""
        # Validate all engines exist and are available
        for name in engine_names:
            if name not in self.engines:
                logger.error(f"OCR engine '{name}' not registered")
                return False
            
            if not self.engines[name].is_available:
                logger.error(f"OCR engine '{name}' is not available")
                return False
        
        self.fallback_order = engine_names
        return True
    
    def extract_text(self, image: MatLike, confidence_threshold: float = 0.0) -> Tuple[str, str]:
        """Extract text using the active engine with fallback"""
        if not self.active_engine or not self.fallback_order:
            return "", ""
        
        # Try active engine first
        result = self.engines[self.active_engine].extract_text(image)
        engine_used = self.active_engine
        
        # If result is empty or uncertain, try fallback engines
        if not result or (confidence_threshold > 0.0 and self._is_uncertain(result)):
            for engine_name in self.fallback_order:
                if engine_name != self.active_engine:
                    fallback_result = self.engines[engine_name].extract_text(image)
                    if fallback_result and (not self._is_uncertain(fallback_result)):
                        result = fallback_result
                        engine_used = engine_name
                        break
        
        return result, engine_used
    
    def extract_number(self, image: MatLike) -> Tuple[str, str]:
        """Extract number using the active engine with fallback"""
        if not self.active_engine or not self.fallback_order:
            return "", ""
        
        # Try active engine first
        result = self.engines[self.active_engine].extract_number(image)
        engine_used = self.active_engine
        
        # If result is empty, try fallback engines
        if not result:
            for engine_name in self.fallback_order:
                if engine_name != self.active_engine:
                    fallback_result = self.engines[engine_name].extract_number(image)
                    if fallback_result:
                        result = fallback_result
                        engine_used = engine_name
                        break
        
        return result, engine_used
    
    def _is_uncertain(self, text: str) -> bool:
        """Check if the OCR result is uncertain (contains many special characters)"""
        # Count non-alphanumeric characters (excluding spaces)
        special_chars = sum(1 for c in text if not c.isalnum() and not c.isspace())
        total_chars = len(text.strip())
        
        # If more than 30% of characters are special, consider it uncertain
        return total_chars > 0 and (special_chars / total_chars) > 0.3


# Create a singleton instance
ocr_manager = OCRManager()

# Register default engines
ocr_manager.register_engine(TesseractEngine())
ocr_manager.register_engine(EasyOCREngine())
ocr_manager.register_engine(PaddleOCREngine())