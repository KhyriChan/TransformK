# -*- coding: utf-8 -*-
"""
Constantes globales pour SpriteUpscaler.
Créateur: Khyri
"""

import os
from pathlib import Path

# Chemin de base du projet
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Chemins vers les ressources Upscayl
BIN_DIR = BASE_DIR / "bin"
UPSCAYL_BIN = BIN_DIR / "upscayl-bin.exe"
MODELS_DIR = BIN_DIR / "models"

# Couleur de transparence par défaut (magenta)
MAGENTA_RGB = (255, 0, 255)
MAGENTA_HEX = "#FF00FF"

# Formats d'image supportés
SUPPORTED_INPUT_FORMATS = (".bmp", ".png", ".jpg", ".jpeg")
SUPPORTED_OUTPUT_FORMATS = (".png", ".bmp")

# Modèles disponibles (nom affiché -> nom fichier)
AVAILABLE_MODELS = {
    "Ultrasharp 4x": "ultrasharp-4x",
    "High Fidelity 4x": "high-fidelity-4x",
}

# Lien pour télécharger des modèles supplémentaires
MODELS_DOWNLOAD_URL = "https://github.com/upscayl/custom-models"

# Échelles disponibles
AVAILABLE_SCALES = [2, 3, 4]

# Paramètres par défaut
DEFAULT_MODEL = "ultrasharp-4x"
DEFAULT_SCALE = 3
DEFAULT_TTA = True
DEFAULT_DOUBLE_UPSCAYL = True
DEFAULT_TRANSPARENCY_COLOR = MAGENTA_RGB

# Informations application
APP_NAME = "SpriteUpscaler"
APP_VERSION = "1.1.0"
APP_AUTHOR = "Khyri"
APP_ORG = "Khyri"

# Taille des tuiles pour upscayl (0 = auto)
TILE_SIZE = 0

# Threads pour upscayl
UPSCAYL_THREADS = "1:2:2"
