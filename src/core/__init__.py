# -*- coding: utf-8 -*-
"""Module core pour SpriteUpscaler."""

from .image_converter import ImageConverter, detect_background_color, is_solid_color_background
from .upscaler import UpscaylWrapper
from .batch_processor import BatchProcessor, ProcessorSignals, get_image_files
