# SpriteUpscaler

Batch sprite upscaling tool with AI-powered background detection and color fringe removal.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![PyQt6](https://img.shields.io/badge/PyQt6-6.4+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## Features

- **AI Upscaling** with Real-ESRGAN (via upscayl-ncnn)
- **Batch Processing** of entire folders
- **Auto Background Detection** for each sprite individually
- **Color Fringe Removal** eliminates residual colored outline around sprites
- **Double Upscaling** (2 passes) for maximum quality
- **TTA Mode** (Test-Time Augmentation) for better results
- **Transparency Handling** automatic solid color ↔ alpha channel conversion
- **Modern UI** with dark theme (PyQt6)
- **Live Preview** before/after comparison

## Screenshots

*Coming soon*

## Installation

### Requirements

- Python 3.10 or higher
- Vulkan-compatible GPU (recommended for performance)

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run

```bash
python src/main.py
```

Or double-click `run.bat` (Windows).

## Usage

1. **Select** the input folder containing your sprites
2. **Select** the output folder
3. **Configure** settings:
   - AI Model (Ultrasharp recommended)
   - Final scale (2x, 3x, 4x)
   - TTA Mode (better quality)
   - Double Upscaling (2 passes)
   - Auto background detection (recommended)
   - Color fringe removal
4. **Load** files
5. **Start** processing

## Supported Formats

### Input
- BMP, PNG, JPG, JPEG

### Output
- PNG (with alpha channel for transparency)
- BMP (with background color restored)

## Processing Workflow

```
1. Original sprite (e.g., red background)
       ↓
2. Auto-detect background color
       ↓
3. Convert to PNG with transparency (red → alpha)
       ↓
4. Upscale x4 (pass 1) + TTA
       ↓
5. Upscale x4 (pass 2) = x16 total
       ↓
6. Resize to final scale (e.g., x3)
       ↓
7. Remove color fringe (defringe)
       ↓
8. Export PNG (with alpha) + BMP (background restored)
```

## Project Structure

```
SpriteUpscaler/
├── src/
│   ├── main.py              # Entry point
│   ├── ui/
│   │   ├── main_window.py   # Main window
│   │   └── widgets.py       # Custom widgets
│   ├── core/
│   │   ├── upscaler.py      # Upscayl CLI wrapper
│   │   ├── image_converter.py  # Conversion + background detection
│   │   └── batch_processor.py  # Batch processing
│   └── utils/
│       ├── config.py        # Settings management
│       └── constants.py     # Constants
├── bin/
│   ├── upscayl-bin.exe      # Upscayl binary
│   └── models/              # AI models
├── requirements.txt
├── run.bat
└── README.md
```

## Included AI Models

| Model | Description |
|-------|-------------|
| Ultrasharp 4x | Maximum sharpness (recommended for sprites) |
| High Fidelity 4x | High detail fidelity |

### Download More Models

More models available at [upscayl/custom-models](https://github.com/upscayl/custom-models):

- **Remacri 4x** - Good balance of quality/sharpness
- **Digital Art 4x** - Optimized for digital art
- **Ultramix Balanced 4x** - Balanced
- **4xNomos8kSC** - Very high quality
- And many more...

**Installation:** Download the `.bin` and `.param` files and place them in the `bin/models/` folder.

## Credits

- **Developer**: [Khyri](https://www.youtube.com/@Khyri_Chan)
- **AI Upscaling**: [Upscayl](https://github.com/upscayl/upscayl) / Real-ESRGAN
- **UI Framework**: PyQt6
- **Image Processing**: Pillow

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Feel free to open an issue or pull request.
