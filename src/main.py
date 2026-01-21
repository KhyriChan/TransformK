# -*- coding: utf-8 -*-
"""
SpriteUpscaler - Outil d'upscaling de sprites en batch.
Créateur: Khyri

Point d'entrée de l'application.
"""

import sys
import logging
from pathlib import Path

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

# Ajouter le répertoire parent au path pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ui.main_window import MainWindow
from src.utils.constants import APP_NAME, APP_VERSION


def setup_logging() -> None:
    """Configure le système de logging."""
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
        ]
    )


def main() -> int:
    """
    Point d'entrée principal de l'application.

    Returns:
        Code de sortie (0 = succès)
    """
    # Configuration du logging
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.info(f"Démarrage de {APP_NAME} v{APP_VERSION}")

    # Créer l'application Qt
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)

    # Activer le scaling high-DPI
    app.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    # Créer et afficher la fenêtre principale
    window = MainWindow()
    window.show()

    # Exécuter la boucle d'événements
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
