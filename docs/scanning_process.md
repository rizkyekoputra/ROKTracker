# RokTracker Scanning Process Documentation

This document explains how the scanning process works in the RokTracker application, detailing the flow from initialization to data extraction and storage.

## Overview

RokTracker uses several specialized scanners to extract data from the Rise of Kingdoms game interface:

- **Alliance Scanner**: Extracts alliance ranking data
- **Honor Scanner**: Extracts personal honor ranking data
- **Seed Scanner**: Extracts kingdom seed data
- **Kingdom Scanner**: Extracts detailed governor information

All scanners follow a similar pattern but with specific UI adaptations for different game screens.

## Scanner Architecture

Each scanner follows this general architecture:

1. **Initialization**: Set up paths, ADB connection, and callbacks
2. **Screen Capture**: Take screenshots via ADB
3. **Image Processing**: Crop regions of interest and preprocess images
4. **OCR Processing**: Extract text using multiple OCR engines (Tesseract, EasyOCR, PaddleOCR) with fallback mechanisms
5. **Data Collection**: Organize extracted data into structured format
6. **Data Storage**: Save data to various output formats

## Detailed Process Flow

### 1. Scanner Initialization

When a scan is started:

```python
# Example from AllianceScanner
def __init__(self, port, config):
    self.run_id = generate_random_id(8)
    self.start_date = datetime.date.today()
    self.stop_scan = False
    self.scan_times = []

    # Set up paths for images and output
    self.root_dir = get_app_root()
    self.tesseract_path = Path(self.root_dir / "deps" / "tessdata")
    self.img_path = Path(self.root_dir / "temp_images")
    self.scan_path = Path(self.root_dir / "scans_alliance")
    
    # Initialize ADB client for communication with emulator
    self.adb_client = AdvancedAdbClient(
        str(self.root_dir / "deps" / "platform-tools" / "adb.exe"),
        port,
        config["general"]["emulator"],
        self.root_dir / "deps" / "inputs",
    )
```

### 2. Starting the Scan

The scan process begins with:

```python
def start_scan(self, kingdom: str, amount: int, formats: OutputFormats):
    self.state_callback("Initializing")
    self.adb_client.start_adb()
    self.screens_needed = int(math.ceil(amount / self.govs_per_screen))

    # Create filename with unique ID
    filename = f"Alliance{amount}-{self.start_date}-{kingdom}-[{self.run_id}]"
    data_handler = PandasHandler(self.scan_path, filename, formats)

    self.state_callback("Scanning")
    
    # Loop through screens
    for i in range(0, self.screens_needed):
        # Process each screen
        governors = self.scan_screen(i)
        # Save data and scroll to next screen
        # ...
```

### 3. Screen Processing

Each screen is processed to extract governor data:

```python
def scan_screen(self, screen_number: int) -> List[GovernorData]:
    # Take screenshot to process
    self.adb_client.secure_adb_screencap().save(self.img_path / "currentState.png")
    image = load_cv2_img(self.img_path / "currentState.png", cv2.IMREAD_UNCHANGED)

    # Process each governor position on screen
    govs = []
    with PyTessBaseAPI(...) as api:
        for gov_number in range(0, self.govs_per_screen):
            gov = self.process_alliance_screen(image, gov_number)
            gov_name = ocr_text(api, gov.name_img)
            gov_score = ocr_number(api, gov.score_img)
            
            # Save processed images
            gov_img_path = str(self.img_path / f"gov_name_{(6 * screen_number) + gov_number}.png")
            write_cv2_img(gov.name_img_small, gov_img_path, "png")
            
            # Create governor data object
            govs.append(GovernorData(gov_img_path, gov_name, gov_score))

    return govs
```

### 4. Image Processing

The application uses specific UI coordinates to crop regions of interest:

```python
def process_alliance_screen(self, image: MatLike, position: int) -> GovImageGroup:
    # Crop name and score regions based on UI coordinates
    gov_name_im = cropToRegion(image, AllianceUI.name_normal[position])
    gov_name_im_bw = preprocessImage(
        gov_name_im, 3, AllianceUI.misc.threshold,
        12, AllianceUI.misc.invert,
    )

    gov_score_im = cropToRegion(image, AllianceUI.score_normal[position])
    gov_score_im_bw = preprocessImage(
        gov_score_im, 3, AllianceUI.misc.threshold,
        12, AllianceUI.misc.invert,
    )
    
    return GovImageGroup(gov_name_im_bw, gov_name_im_bw_small, gov_score_im_bw)
```

The UI coordinates are defined in separate files for each scanner type:

```python
# Example from alliance/ui_settings.py
class AllianceUI:
    name_normal: List[Tuple[int, int, int, int]] = [
        (334, 260, 293, 33),  # (x, y, width, height)
        (334, 359, 293, 33),
        # ...
    ]
    score_normal: List[Tuple[int, int, int, int]] = [
        (1117, 265, 250, 33),
        # ...
    ]
```

### 5. OCR Processing

Text extraction is handled by Tesseract OCR:

```python
# From ocr.py
def ocr_number(api, image: MatLike):
    api.SetImage(Image.fromarray(image))
    score = api.GetUTF8Text()
    score = re.sub("[^0-9]", "", score)  # Keep only digits
    return score

def ocr_text(api, image: MatLike):
    api.SetImage(Image.fromarray(image))
    name = api.GetUTF8Text()
    return name.rstrip("\n")
```

### 6. Data Storage

Extracted data is saved using Pandas:

```python
# From alliance/pandas_handler.py
def write_governors(self, gov_data: List[GovernorData]) -> bool:
    reached_bottom = False

    for gov in gov_data:
        if not self.is_duplicate(gov):
            # Process and validate score
            int_score = to_int_or(gov.score, -1)
            # ...
            
            # Add to data list
            self.data_list.append({
                "Image": gov.img_path,
                "Name": gov.name,
                "Score": int_score,
            })

def save(self, trimm_to=0, sum_total=False):
    frame = pd.DataFrame(self.data_list)
    # ...
    
    # Save in requested formats
    if self.formats.csv:
        frame_stripped.to_csv(self.path / (self.name + ".csv"), index=False)
    if self.formats.xlsx:
        frame_stripped.to_excel(self.path / (self.name + ".xlsx"), index=False)
    # ...
```

### 7. Navigation Between Screens

After processing a screen, the application scrolls to the next screen using ADB input events:

```python
# Scroll to next screen
self.adb_client.adb_send_events("Touch", AllianceUI.misc.script)
wait_random_range(1, self.max_random_delay)
```

The script files contain touch event sequences that simulate scrolling in the game.

## Scanner Differences

### Alliance Scanner
- Processes 6 governors per screen
- Extracts name and score
- Uses specific UI coordinates for alliance ranking screen

### Honor Scanner
- Processes 5 governors per screen
- Extracts name and honor score
- Uses specific UI coordinates for honor ranking screen

### Seed Scanner
- Similar to Alliance Scanner but for seed data
- Uses Kingdom UI coordinates

### Kingdom Scanner
- Most complex scanner
- Extracts detailed governor information including:
  - ID, name, power
  - Alliance
  - Kill statistics (T1-T5)
  - Resources gathered/assisted
  - Helps
  - City hall level (optional)
- Requires multiple screens per governor

## OCR Engine System

RokTracker now uses a multi-engine OCR system to improve text recognition accuracy:

1. **Primary Engine**: Tesseract OCR (default)
2. **Alternative Engines**: 
   - EasyOCR: Deep learning-based OCR engine
   - PaddleOCR: High-performance OCR engine from Baidu

### Fallback Mechanism

When text extraction is uncertain or fails with the primary engine, the system automatically tries alternative engines in the configured order. This improves accuracy for:

- Stylized game fonts
- Small text sizes
- Non-standard characters
- Low contrast text

### Configuration

The OCR engines can be configured in the `config.json` file:

```json
"ocr": {
  "fallback_order": ["Tesseract", "EasyOCR", "PaddleOCR"],
  "tesseract": {
    "psm": 7,
    "oem": 1
  },
  "easyocr": {
    "languages": ["en"],
    "gpu": false
  },
  "paddleocr": {
    "lang": "en",
    "use_gpu": false,
    "use_angle_cls": true
  }
}
```

## Limitations

As noted in the README:

> Due to how the game works the names are very inaccurate, and it is not possible to track the governor ID

While the multi-engine OCR system significantly improves accuracy, some limitations remain when dealing with highly stylized game fonts and very small text sizes. The fallback mechanism helps mitigate these issues but cannot completely eliminate them.

## Conclusion

The scanning process in RokTracker demonstrates a sophisticated approach to game data extraction using:

1. ADB for device communication
2. OpenCV for image processing
3. Tesseract for OCR
4. Pandas for data management

This architecture allows for efficient extraction of game data without requiring direct access to the game's internal data structures.