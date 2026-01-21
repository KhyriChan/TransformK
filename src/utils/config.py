# -*- coding: utf-8 -*-
"""
Gestionnaire de configuration persistante avec QSettings.
Créateur: Khyri
"""

from PyQt6.QtCore import QSettings
from .constants import (
    APP_NAME, APP_ORG, DEFAULT_MODEL, DEFAULT_SCALE,
    DEFAULT_TTA, DEFAULT_DOUBLE_UPSCAYL, MAGENTA_RGB
)


class ConfigManager:
    """
    Gère la sauvegarde et le chargement des paramètres utilisateur.
    Utilise QSettings pour la persistance (registre Windows).
    """

    def __init__(self):
        """Initialise le gestionnaire de configuration."""
        self.settings = QSettings(APP_ORG, APP_NAME)
        self.defaults = {
            "input_folder": "",
            "output_folder": "",
            "model": DEFAULT_MODEL,
            "scale": DEFAULT_SCALE,
            "tta_enabled": DEFAULT_TTA,
            "double_upscayl": DEFAULT_DOUBLE_UPSCAYL,
            "auto_detect_background": True,
            "remove_fringe": True,
            "fringe_tolerance": 60,
            "transparency_color_r": MAGENTA_RGB[0],
            "transparency_color_g": MAGENTA_RGB[1],
            "transparency_color_b": MAGENTA_RGB[2],
            "window_geometry": None,
        }

    def save(self, key: str, value) -> None:
        """
        Sauvegarde une valeur de configuration.

        Args:
            key: Clé de configuration
            value: Valeur à sauvegarder
        """
        self.settings.setValue(f"config/{key}", value)
        self.settings.sync()

    def load(self, key: str, default=None):
        """
        Charge une valeur de configuration.

        Args:
            key: Clé de configuration
            default: Valeur par défaut si la clé n'existe pas

        Returns:
            La valeur stockée ou la valeur par défaut
        """
        if default is None:
            default = self.defaults.get(key)

        value = self.settings.value(f"config/{key}", default)

        # Conversion de type pour les booléens
        if isinstance(default, bool):
            if isinstance(value, str):
                return value.lower() in ('true', '1', 'yes')
            return bool(value)

        # Conversion de type pour les entiers
        if isinstance(default, int) and not isinstance(default, bool):
            try:
                return int(value)
            except (ValueError, TypeError):
                return default

        return value

    def save_all(self, config_dict: dict) -> None:
        """
        Sauvegarde plusieurs valeurs de configuration.

        Args:
            config_dict: Dictionnaire clé -> valeur
        """
        for key, value in config_dict.items():
            self.settings.setValue(f"config/{key}", value)
        self.settings.sync()

    def load_all(self) -> dict:
        """
        Charge toutes les configurations avec valeurs par défaut.

        Returns:
            Dictionnaire avec toutes les configurations
        """
        result = {}
        for key, default in self.defaults.items():
            result[key] = self.load(key, default)
        return result

    def get_transparency_color(self) -> tuple:
        """
        Récupère la couleur de transparence configurée.

        Returns:
            Tuple RGB (r, g, b)
        """
        r = self.load("transparency_color_r", MAGENTA_RGB[0])
        g = self.load("transparency_color_g", MAGENTA_RGB[1])
        b = self.load("transparency_color_b", MAGENTA_RGB[2])
        return (r, g, b)

    def set_transparency_color(self, rgb: tuple) -> None:
        """
        Définit la couleur de transparence.

        Args:
            rgb: Tuple (r, g, b)
        """
        self.save("transparency_color_r", rgb[0])
        self.save("transparency_color_g", rgb[1])
        self.save("transparency_color_b", rgb[2])
