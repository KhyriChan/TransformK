# -*- coding: utf-8 -*-
"""
Processeur batch pour le traitement d'images en lot.
Créateur: Khyri
"""

import logging
import tempfile
from pathlib import Path
from typing import Optional
from PyQt6.QtCore import QObject, QRunnable, pyqtSignal, pyqtSlot

from .image_converter import ImageConverter, detect_background_color, remove_color_fringe
from .upscaler import UpscaylWrapper
from ..utils.constants import SUPPORTED_INPUT_FORMATS
from PIL import Image

logger = logging.getLogger(__name__)


class ProcessorSignals(QObject):
    """Signaux pour la communication avec le thread principal."""
    # Progression globale (0-100)
    progress = pyqtSignal(int)
    # Progression détaillée (fichier actuel, total)
    file_progress = pyqtSignal(str, int, int)
    # Message de log
    log = pyqtSignal(str)
    # Fichier terminé (chemin original, chemin png, chemin bmp)
    file_completed = pyqtSignal(str, str, str)
    # Traitement terminé
    finished = pyqtSignal()
    # Erreur
    error = pyqtSignal(str)
    # Annulation confirmée
    cancelled = pyqtSignal()


class BatchProcessor(QRunnable):
    """
    Worker pour le traitement batch d'images en arrière-plan.
    Gère la conversion, l'upscaling et la reconversion des sprites.
    """

    def __init__(self,
                 input_files: list[Path],
                 output_dir: Path,
                 model: str = "ultrasharp-4x",
                 target_scale: int = 3,
                 tta_enabled: bool = True,
                 double_upscayl: bool = True,
                 transparency_color: tuple = (255, 0, 255),
                 auto_detect_background: bool = False,
                 remove_fringe: bool = True,
                 fringe_tolerance: int = 60):
        """
        Initialise le processeur batch.

        Args:
            input_files: Liste des fichiers à traiter
            output_dir: Dossier de sortie
            model: Modèle upscayl à utiliser
            target_scale: Échelle finale souhaitée (2, 3, 4)
            tta_enabled: Activer le mode TTA
            double_upscayl: Effectuer 2 passes d'upscaling
            transparency_color: Couleur RGB de transparence (si auto_detect=False)
            auto_detect_background: Détecter automatiquement la couleur de fond
            remove_fringe: Supprimer le halo de couleur autour des sprites
            fringe_tolerance: Tolérance pour la suppression du halo (0-100)
        """
        super().__init__()
        self.input_files = input_files
        self.output_dir = Path(output_dir)
        self.model = model
        self.target_scale = target_scale
        self.tta_enabled = tta_enabled
        self.double_upscayl = double_upscayl
        self.transparency_color = transparency_color
        self.auto_detect_background = auto_detect_background
        self.remove_fringe = remove_fringe
        self.fringe_tolerance = fringe_tolerance

        self.signals = ProcessorSignals()
        self._cancelled = False

        # Composants de traitement (le converter sera recréé si auto-détection)
        self.converter = ImageConverter(transparency_color)
        self.upscaler = UpscaylWrapper()

    def cancel(self) -> None:
        """Demande l'annulation du traitement."""
        self._cancelled = True
        logger.info("Annulation demandée par l'utilisateur")

    def _log(self, message: str) -> None:
        """Envoie un message de log."""
        logger.info(message)
        self.signals.log.emit(message)

    @pyqtSlot()
    def run(self) -> None:
        """Exécute le traitement batch."""
        try:
            self._log(f"Démarrage du traitement de {len(self.input_files)} fichiers")

            # Créer le dossier de sortie
            self.output_dir.mkdir(parents=True, exist_ok=True)

            # Créer un dossier temporaire pour les fichiers intermédiaires
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)

                for index, input_file in enumerate(self.input_files):
                    if self._cancelled:
                        self._log("Traitement annulé")
                        self.signals.cancelled.emit()
                        return

                    # Mettre à jour la progression
                    progress = int((index / len(self.input_files)) * 100)
                    self.signals.progress.emit(progress)
                    self.signals.file_progress.emit(
                        input_file.name, index + 1, len(self.input_files)
                    )

                    # Traiter le fichier
                    success, png_path, bmp_path = self._process_file(
                        input_file, temp_path
                    )

                    if success:
                        self.signals.file_completed.emit(
                            str(input_file), str(png_path), str(bmp_path)
                        )
                    else:
                        self._log(f"Échec du traitement: {input_file.name}")

            # Traitement terminé
            self.signals.progress.emit(100)
            self._log(f"Traitement terminé: {len(self.input_files)} fichiers")
            self.signals.finished.emit()

        except Exception as e:
            logger.exception("Erreur lors du traitement batch")
            self.signals.error.emit(str(e))

    def _process_file(self, input_file: Path, temp_dir: Path) -> tuple[bool, Optional[Path], Optional[Path]]:
        """
        Traite un fichier unique.

        Args:
            input_file: Fichier d'entrée
            temp_dir: Dossier temporaire

        Returns:
            Tuple (succès, chemin_png, chemin_bmp)
        """
        try:
            self._log(f"Traitement: {input_file.name}")

            # Détection automatique de la couleur de fond si activée
            if self.auto_detect_background:
                detected_color = detect_background_color(input_file)
                self._log(f"Fond détecté: RGB{detected_color}")
                # Créer un nouveau converter avec la couleur détectée
                file_converter = ImageConverter(detected_color)
            else:
                file_converter = self.converter
                detected_color = self.transparency_color

            # Étape 1: Conversion en PNG avec alpha
            temp_png = temp_dir / f"{input_file.stem}_input.png"
            if not file_converter.convert_to_png(input_file, temp_png):
                return False, None, None

            # Étape 2: Upscaling
            upscaled_png = temp_dir / f"{input_file.stem}_upscaled.png"

            if self.double_upscayl:
                # Double upscaling (x16 au total avec modèle x4)
                success = self.upscaler.double_upscale(
                    temp_png, upscaled_png, temp_dir,
                    model=self.model,
                    tta_enabled=self.tta_enabled,
                    log_callback=self._log
                )
            else:
                # Simple upscaling (x4)
                success = self.upscaler.upscale(
                    temp_png, upscaled_png,
                    model=self.model,
                    tta_enabled=self.tta_enabled,
                    log_callback=self._log
                )

            if not success:
                return False, None, None

            # Étape 3: Redimensionner à l'échelle finale souhaitée
            # Double upscayl avec modèle x4 = x16, simple = x4
            # On veut target_scale (ex: x3)
            base_scale = 16 if self.double_upscayl else 4
            resize_factor = self.target_scale / base_scale

            final_png = temp_dir / f"{input_file.stem}_final.png"

            if abs(resize_factor - 1.0) > 0.01:  # Si redimensionnement nécessaire
                if not self.converter.resize_image(upscaled_png, final_png, resize_factor):
                    return False, None, None
            else:
                final_png = upscaled_png

            # Étape 4: Supprimer le halo de couleur si activé
            if self.remove_fringe:
                self._log(f"Suppression du halo (tolérance: {self.fringe_tolerance})...")
                img = Image.open(final_png)
                img = remove_color_fringe(img, detected_color, self.fringe_tolerance)
                defringed_png = temp_dir / f"{input_file.stem}_defringed.png"
                img.save(defringed_png, "PNG")
                final_png = defringed_png

            # Étape 5: Sauvegarder les fichiers de sortie
            output_png = self.output_dir / f"{input_file.stem}.png"
            output_bmp = self.output_dir / f"{input_file.stem}.bmp"

            # Copier le PNG final
            from shutil import copy2
            copy2(final_png, output_png)
            self._log(f"PNG créé: {output_png.name}")

            # Convertir en BMP avec la couleur de fond (détectée ou manuelle)
            if not file_converter.png_to_bmp_with_magenta(output_png, output_bmp):
                return False, output_png, None

            self._log(f"BMP créé: {output_bmp.name} (fond: RGB{detected_color})")

            return True, output_png, output_bmp

        except Exception as e:
            logger.exception(f"Erreur traitement fichier {input_file.name}")
            self._log(f"Erreur: {str(e)}")
            return False, None, None


def get_image_files(directory: Path) -> list[Path]:
    """
    Liste tous les fichiers images supportés dans un dossier.

    Args:
        directory: Dossier à scanner

    Returns:
        Liste des chemins de fichiers images
    """
    files = []
    for ext in SUPPORTED_INPUT_FORMATS:
        files.extend(directory.glob(f"*{ext}"))
        files.extend(directory.glob(f"*{ext.upper()}"))
    return sorted(files)
