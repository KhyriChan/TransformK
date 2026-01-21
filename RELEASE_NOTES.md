# SpriteUpscaler v1.1.0

## First Release!

Batch sprite upscaling tool powered by Real-ESRGAN AI.

### Features

- **AI Upscaling** with Real-ESRGAN (via upscayl-ncnn)
- **Auto Background Detection** for each sprite individually
- **Color Fringe Removal** eliminates residual colored outline around sprites
- **Double Upscaling** (2 passes) for maximum quality
- **TTA Mode** (Test-Time Augmentation) for better results
- **Transparency Handling** automatic solid color ↔ alpha channel conversion
- **Modern UI** with dark theme (PyQt6)
- **Live Preview** before/after comparison

### Included AI Models

| Model | Description |
|-------|-------------|
| Ultrasharp 4x | Maximum sharpness (recommended for sprites) |
| High Fidelity 4x | High detail fidelity |

More models available at [upscayl/custom-models](https://github.com/upscayl/custom-models)

### Installation

1. Download the ZIP below
2. Extract to a folder
3. Install dependencies: `pip install -r requirements.txt`
4. Run: `python src/main.py` or double-click `run.bat`

### Requirements

- Windows 10/11
- Python 3.10+
- Vulkan-compatible GPU (recommended)

### Credits

- **Developer**: [Khyri](https://www.youtube.com/@Khyri_Chan)
- **AI Upscaling**: [Upscayl](https://github.com/upscayl/upscayl) / Real-ESRGAN
