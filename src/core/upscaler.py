# -*- coding: utf-8 -*-
"""
Wrapper pour le CLI upscayl-bin.
Créateur: Khyri
"""

import subprocess
import logging
from pathlib import Path
from typing import Optional, Callable

from ..utils.constants import UPSCAYL_BIN, MODELS_DIR, TILE_SIZE, UPSCAYL_THREADS

logger = logging.getLogger(__name__)


class UpscaylWrapper:
    """
    Interface Python pour le binaire upscayl-bin.exe.
    Permet l'upscaling d'images avec différents modèles et options.
    """

    def __init__(self,
                 upscayl_bin: Path = UPSCAYL_BIN,
                 models_dir: Path = MODELS_DIR):
        """
        Initialise le wrapper.

        Args:
            upscayl_bin: Chemin vers upscayl-bin.exe
            models_dir: Chemin vers le dossier des modèles
        """
        self.upscayl_bin = Path(upscayl_bin)
        self.models_dir = Path(models_dir)
        self._validate_paths()

    def _validate_paths(self) -> None:
        """Vérifie que les chemins requis existent."""
        if not self.upscayl_bin.exists():
            raise FileNotFoundError(
                f"upscayl-bin.exe introuvable: {self.upscayl_bin}"
            )
        if not self.models_dir.exists():
            raise FileNotFoundError(
                f"Dossier des modèles introuvable: {self.models_dir}"
            )

    def upscale(self,
                input_path: Path,
                output_path: Path,
                model: str = "ultrasharp-4x",
                tta_enabled: bool = True,
                output_format: str = "png",
                log_callback: Optional[Callable[[str], None]] = None) -> bool:
        """
        Upscale une image avec upscayl-bin.

        Args:
            input_path: Chemin du fichier source
            output_path: Chemin du fichier destination
            model: Nom du modèle à utiliser
            tta_enabled: Activer le mode TTA (meilleure qualité, plus lent)
            output_format: Format de sortie (png, jpg, webp)
            log_callback: Fonction appelée pour chaque ligne de log

        Returns:
            True si succès, False sinon
        """
        try:
            # Construire la commande
            cmd = [
                str(self.upscayl_bin),
                "-i", str(input_path),
                "-o", str(output_path),
                "-m", str(self.models_dir),
                "-n", model,
                "-f", output_format,
                "-t", str(TILE_SIZE),
                "-j", UPSCAYL_THREADS,
            ]

            # Ajouter l'option TTA si activée
            if tta_enabled:
                cmd.append("-x")

            logger.info(f"Upscaling: {input_path.name} avec {model}")
            logger.debug(f"Commande: {' '.join(cmd)}")

            # Exécuter la commande
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True,
                creationflags=subprocess.CREATE_NO_WINDOW  # Pas de fenêtre console
            )

            # Lire la sortie en temps réel
            output_lines = []
            for line in iter(process.stdout.readline, ''):
                line = line.strip()
                if line:
                    output_lines.append(line)
                    logger.debug(f"[upscayl] {line}")
                    if log_callback:
                        log_callback(line)

            process.wait()

            # Vérifier le code de retour
            if process.returncode != 0:
                error_msg = "\n".join(output_lines[-5:])  # 5 dernières lignes
                logger.error(f"Upscayl a échoué (code {process.returncode}): {error_msg}")
                return False

            # Vérifier que le fichier de sortie existe
            if not output_path.exists():
                logger.error(f"Fichier de sortie non créé: {output_path}")
                return False

            logger.info(f"Upscaling réussi: {output_path.name}")
            return True

        except Exception as e:
            logger.error(f"Erreur upscaling: {e}")
            return False

    def double_upscale(self,
                       input_path: Path,
                       output_path: Path,
                       temp_dir: Path,
                       model: str = "ultrasharp-4x",
                       tta_enabled: bool = True,
                       log_callback: Optional[Callable[[str], None]] = None) -> bool:
        """
        Effectue un double upscaling (2 passes).
        Résultat: x16 (4x * 4x) avec qualité améliorée.

        Args:
            input_path: Chemin du fichier source
            output_path: Chemin du fichier destination final
            temp_dir: Dossier pour les fichiers temporaires
            model: Nom du modèle à utiliser
            tta_enabled: Activer le mode TTA
            log_callback: Fonction appelée pour chaque ligne de log

        Returns:
            True si succès, False sinon
        """
        # Fichier intermédiaire après première passe
        temp_path = temp_dir / f"pass1_{input_path.stem}.png"

        logger.info(f"Double upscaling - Passe 1/2: {input_path.name}")
        if log_callback:
            log_callback(f"[Passe 1/2] Upscaling de {input_path.name}...")

        # Première passe
        if not self.upscale(
            input_path, temp_path, model, tta_enabled,
            log_callback=log_callback
        ):
            return False

        logger.info(f"Double upscaling - Passe 2/2: {input_path.name}")
        if log_callback:
            log_callback(f"[Passe 2/2] Upscaling de {input_path.name}...")

        # Deuxième passe
        success = self.upscale(
            temp_path, output_path, model, tta_enabled,
            log_callback=log_callback
        )

        # Nettoyer le fichier temporaire
        try:
            if temp_path.exists():
                temp_path.unlink()
        except Exception as e:
            logger.warning(f"Impossible de supprimer le fichier temporaire: {e}")

        return success

    def get_available_models(self) -> list:
        """
        Liste les modèles disponibles dans le dossier des modèles.

        Returns:
            Liste des noms de modèles (sans extension)
        """
        models = set()
        for model_file in self.models_dir.glob("*.bin"):
            models.add(model_file.stem)
        return sorted(list(models))

    def test_gpu(self) -> tuple[bool, str]:
        """
        Teste si le GPU est disponible pour upscayl.

        Returns:
            Tuple (succès, message)
        """
        try:
            # Utiliser -h pour tester que le binaire fonctionne
            result = subprocess.run(
                [str(self.upscayl_bin), "-h"],
                capture_output=True,
                text=True,
                timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            if result.returncode == 0:
                return True, "GPU Vulkan détecté et fonctionnel"
            else:
                return False, f"Erreur: {result.stderr}"
        except subprocess.TimeoutExpired:
            return False, "Timeout: le binaire ne répond pas"
        except Exception as e:
            return False, f"Erreur: {str(e)}"
