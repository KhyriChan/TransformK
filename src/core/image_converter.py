# -*- coding: utf-8 -*-
"""
Convertisseur d'images avec gestion de la transparence et détection automatique.
Créateur: Khyri
"""

from pathlib import Path
from collections import Counter
from PIL import Image
import logging

from ..utils.constants import MAGENTA_RGB, SUPPORTED_INPUT_FORMATS

logger = logging.getLogger(__name__)


def detect_background_color(image_path: Path, tolerance: int = 10) -> tuple:
    """
    Détecte automatiquement la couleur de fond d'un sprite.
    Analyse les coins et les bords pour trouver la couleur dominante.

    Args:
        image_path: Chemin de l'image à analyser
        tolerance: Tolérance pour regrouper les couleurs similaires (0-255)

    Returns:
        Tuple RGB de la couleur de fond détectée
    """
    try:
        img = Image.open(image_path)

        # Convertir en RGB si nécessaire
        if img.mode == "RGBA":
            # Créer un fond blanc pour les pixels transparents
            background = Image.new("RGB", img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[3])
            img = background
        elif img.mode != "RGB":
            img = img.convert("RGB")

        pixels = img.load()
        width, height = img.size

        # Collecter les couleurs des bords et coins
        border_colors = []

        # Coins (poids x3 car très fiables)
        corners = [
            (0, 0), (width - 1, 0),  # Haut gauche, haut droite
            (0, height - 1), (width - 1, height - 1)  # Bas gauche, bas droite
        ]
        for x, y in corners:
            color = pixels[x, y]
            border_colors.extend([color] * 3)  # Triple poids pour les coins

        # Bords (échantillonnage)
        sample_step = max(1, min(width, height) // 20)  # Échantillonner ~20 points par bord

        # Bord supérieur
        for x in range(0, width, sample_step):
            border_colors.append(pixels[x, 0])

        # Bord inférieur
        for x in range(0, width, sample_step):
            border_colors.append(pixels[x, height - 1])

        # Bord gauche
        for y in range(0, height, sample_step):
            border_colors.append(pixels[0, y])

        # Bord droit
        for y in range(0, height, sample_step):
            border_colors.append(pixels[width - 1, y])

        # Regrouper les couleurs similaires avec tolérance
        def normalize_color(color: tuple) -> tuple:
            """Normalise une couleur selon la tolérance."""
            return tuple((c // tolerance) * tolerance for c in color)

        normalized_colors = [normalize_color(c) for c in border_colors]

        # Trouver la couleur la plus fréquente
        counter = Counter(normalized_colors)
        most_common = counter.most_common(1)

        if most_common:
            dominant_normalized = most_common[0][0]
            # Trouver la couleur originale la plus proche de la normalisée
            for original, normalized in zip(border_colors, normalized_colors):
                if normalized == dominant_normalized:
                    logger.info(f"Couleur de fond détectée: RGB{original}")
                    return original

        # Fallback: retourner le coin supérieur gauche
        return pixels[0, 0]

    except Exception as e:
        logger.error(f"Erreur détection couleur de fond: {e}")
        return MAGENTA_RGB  # Fallback sur magenta


def is_solid_color_background(image_path: Path, tolerance: int = 15) -> tuple[bool, tuple]:
    """
    Vérifie si l'image a un fond de couleur unie et retourne cette couleur.

    Args:
        image_path: Chemin de l'image
        tolerance: Tolérance pour considérer les couleurs comme identiques

    Returns:
        Tuple (est_uni, couleur_rgb)
    """
    try:
        img = Image.open(image_path)
        if img.mode != "RGB":
            img = img.convert("RGB")

        pixels = img.load()
        width, height = img.size

        # Prendre la couleur de référence depuis le coin
        ref_color = pixels[0, 0]

        def colors_match(c1: tuple, c2: tuple) -> bool:
            """Vérifie si deux couleurs sont similaires."""
            return all(abs(a - b) <= tolerance for a, b in zip(c1, c2))

        # Vérifier les 4 coins
        corners = [
            pixels[0, 0], pixels[width - 1, 0],
            pixels[0, height - 1], pixels[width - 1, height - 1]
        ]

        if not all(colors_match(c, ref_color) for c in corners):
            return False, ref_color

        # Vérifier quelques points sur les bords
        for x in range(0, width, max(1, width // 10)):
            if not colors_match(pixels[x, 0], ref_color):
                return False, ref_color
            if not colors_match(pixels[x, height - 1], ref_color):
                return False, ref_color

        for y in range(0, height, max(1, height // 10)):
            if not colors_match(pixels[0, y], ref_color):
                return False, ref_color
            if not colors_match(pixels[width - 1, y], ref_color):
                return False, ref_color

        return True, ref_color

    except Exception as e:
        logger.error(f"Erreur vérification fond uni: {e}")
        return False, MAGENTA_RGB


def remove_color_fringe(image: Image.Image, background_color: tuple,
                        tolerance: int = 60, edge_radius: int = 2) -> Image.Image:
    """
    Supprime le halo/fringe de couleur autour des sprites.
    Élimine les pixels dont la couleur est proche du fond sur les bords de la zone opaque.

    Args:
        image: Image PIL en mode RGBA
        background_color: Couleur de fond RGB à supprimer
        tolerance: Tolérance de couleur (0-255) - plus élevé = plus agressif
        edge_radius: Rayon de détection des bords en pixels

    Returns:
        Image PIL nettoyée
    """
    if image.mode != "RGBA":
        image = image.convert("RGBA")

    # Copier l'image pour ne pas modifier l'original
    result = image.copy()
    pixels = result.load()
    width, height = result.size

    def color_distance(c1: tuple, c2: tuple) -> float:
        """Calcule la distance euclidienne entre deux couleurs RGB."""
        return ((c1[0] - c2[0]) ** 2 + (c1[1] - c2[1]) ** 2 + (c1[2] - c2[2]) ** 2) ** 0.5

    def has_transparent_neighbor(x: int, y: int, radius: int) -> bool:
        """Vérifie si un pixel a des voisins transparents dans un rayon donné."""
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < width and 0 <= ny < height:
                    if pixels[nx, ny][3] < 128:  # Voisin semi-transparent ou transparent
                        return True
        return False

    # Distance maximale pour considérer une couleur comme proche du fond
    max_distance = tolerance * 1.732  # sqrt(3) pour normaliser sur 3 canaux

    pixels_removed = 0

    # Parcourir tous les pixels
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]

            # Ignorer les pixels déjà transparents
            if a == 0:
                continue

            # Vérifier si le pixel est proche du bord transparent
            if has_transparent_neighbor(x, y, edge_radius):
                # Calculer la distance de couleur avec le fond
                dist = color_distance((r, g, b), background_color)

                if dist < max_distance:
                    # Pixel proche de la couleur de fond sur le bord -> rendre transparent
                    pixels[x, y] = (r, g, b, 0)
                    pixels_removed += 1
                elif a < 255 and dist < max_distance * 1.5:
                    # Pixel semi-transparent proche du fond -> rendre plus transparent
                    new_alpha = int(a * (dist / (max_distance * 1.5)))
                    pixels[x, y] = (r, g, b, new_alpha)
                    pixels_removed += 1

    logger.info(f"Defringe: {pixels_removed} pixels de halo supprimés")
    return result


def remove_color_fringe_from_file(input_path: Path, output_path: Path,
                                   background_color: tuple, tolerance: int = 60) -> bool:
    """
    Applique le defringe sur un fichier image.

    Args:
        input_path: Chemin du fichier source
        output_path: Chemin du fichier destination
        background_color: Couleur de fond à supprimer
        tolerance: Tolérance de couleur

    Returns:
        True si succès
    """
    try:
        img = Image.open(input_path)
        result = remove_color_fringe(img, background_color, tolerance)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        result.save(output_path, "PNG")
        return True
    except Exception as e:
        logger.error(f"Erreur defringe: {e}")
        return False


class ImageConverter:
    """
    Gère la conversion d'images BMP/PNG/JPG avec gestion de la transparence.
    Convertit la couleur magenta (#FF00FF) en canal alpha et vice-versa.
    """

    def __init__(self, transparency_color: tuple = MAGENTA_RGB):
        """
        Initialise le convertisseur.

        Args:
            transparency_color: Couleur RGB considérée comme transparente
        """
        self.transparency_color = transparency_color

    def bmp_to_png_with_alpha(self, input_path: Path, output_path: Path) -> bool:
        """
        Convertit un BMP en PNG avec canal alpha.
        Les pixels de la couleur de transparence deviennent transparents.

        Args:
            input_path: Chemin du fichier BMP source
            output_path: Chemin du fichier PNG destination

        Returns:
            True si succès, False sinon
        """
        try:
            logger.info(f"Conversion BMP -> PNG: {input_path.name}")

            # Ouvrir l'image source
            img = Image.open(input_path)

            # Convertir en RGBA si nécessaire
            if img.mode != "RGBA":
                img = img.convert("RGBA")

            # Récupérer les données pixels
            pixels = img.load()
            width, height = img.size

            # Remplacer la couleur de transparence par des pixels transparents
            for y in range(height):
                for x in range(width):
                    r, g, b, a = pixels[x, y]
                    if (r, g, b) == self.transparency_color:
                        pixels[x, y] = (r, g, b, 0)  # Alpha = 0 (transparent)

            # Sauvegarder en PNG
            output_path.parent.mkdir(parents=True, exist_ok=True)
            img.save(output_path, "PNG")

            logger.info(f"Conversion réussie: {output_path.name}")
            return True

        except Exception as e:
            logger.error(f"Erreur conversion BMP -> PNG: {e}")
            return False

    def png_to_bmp_with_magenta(self, input_path: Path, output_path: Path) -> bool:
        """
        Convertit un PNG avec alpha en BMP.
        Les pixels transparents sont remplacés par la couleur de transparence.

        Args:
            input_path: Chemin du fichier PNG source
            output_path: Chemin du fichier BMP destination

        Returns:
            True si succès, False sinon
        """
        try:
            logger.info(f"Conversion PNG -> BMP: {input_path.name}")

            # Ouvrir l'image source
            img = Image.open(input_path)

            # S'assurer qu'on a un canal alpha
            if img.mode != "RGBA":
                img = img.convert("RGBA")

            # Créer une nouvelle image RGB
            rgb_img = Image.new("RGB", img.size, self.transparency_color)

            # Récupérer les données pixels
            src_pixels = img.load()
            dst_pixels = rgb_img.load()
            width, height = img.size

            # Copier les pixels non-transparents
            for y in range(height):
                for x in range(width):
                    r, g, b, a = src_pixels[x, y]
                    if a > 128:  # Seuil de transparence à 50%
                        dst_pixels[x, y] = (r, g, b)
                    # Sinon, garde la couleur de transparence (déjà définie)

            # Sauvegarder en BMP
            output_path.parent.mkdir(parents=True, exist_ok=True)
            rgb_img.save(output_path, "BMP")

            logger.info(f"Conversion réussie: {output_path.name}")
            return True

        except Exception as e:
            logger.error(f"Erreur conversion PNG -> BMP: {e}")
            return False

    def convert_to_png(self, input_path: Path, output_path: Path) -> bool:
        """
        Convertit n'importe quel format supporté en PNG avec alpha.

        Args:
            input_path: Chemin du fichier source
            output_path: Chemin du fichier PNG destination

        Returns:
            True si succès, False sinon
        """
        suffix = input_path.suffix.lower()

        if suffix == ".bmp":
            return self.bmp_to_png_with_alpha(input_path, output_path)
        elif suffix == ".png":
            # Copier le PNG en gérant potentiellement la couleur magenta
            return self._process_png(input_path, output_path)
        elif suffix in (".jpg", ".jpeg"):
            return self._jpg_to_png(input_path, output_path)
        else:
            logger.warning(f"Format non supporté: {suffix}")
            return False

    def _process_png(self, input_path: Path, output_path: Path) -> bool:
        """
        Traite un PNG existant (convertit magenta en alpha si présent).

        Args:
            input_path: Chemin du fichier PNG source
            output_path: Chemin du fichier PNG destination

        Returns:
            True si succès, False sinon
        """
        try:
            img = Image.open(input_path)

            # Si déjà RGBA avec alpha, vérifier s'il y a du magenta à convertir
            if img.mode == "RGBA":
                pixels = img.load()
                width, height = img.size
                has_magenta = False

                for y in range(height):
                    for x in range(width):
                        r, g, b, a = pixels[x, y]
                        if (r, g, b) == self.transparency_color and a > 0:
                            pixels[x, y] = (r, g, b, 0)
                            has_magenta = True

                if has_magenta:
                    logger.info(f"Magenta converti en transparence: {input_path.name}")

            elif img.mode == "RGB":
                # Pas d'alpha, on convertit le magenta
                return self.bmp_to_png_with_alpha(input_path, output_path)

            output_path.parent.mkdir(parents=True, exist_ok=True)
            img.save(output_path, "PNG")
            return True

        except Exception as e:
            logger.error(f"Erreur traitement PNG: {e}")
            return False

    def _jpg_to_png(self, input_path: Path, output_path: Path) -> bool:
        """
        Convertit un JPG en PNG (pas de transparence, juste conversion format).

        Args:
            input_path: Chemin du fichier JPG source
            output_path: Chemin du fichier PNG destination

        Returns:
            True si succès, False sinon
        """
        try:
            logger.info(f"Conversion JPG -> PNG: {input_path.name}")

            img = Image.open(input_path)
            img = img.convert("RGBA")

            output_path.parent.mkdir(parents=True, exist_ok=True)
            img.save(output_path, "PNG")

            return True

        except Exception as e:
            logger.error(f"Erreur conversion JPG -> PNG: {e}")
            return False

    def resize_image(self, input_path: Path, output_path: Path,
                     target_scale: float) -> bool:
        """
        Redimensionne une image selon un facteur d'échelle.

        Args:
            input_path: Chemin du fichier source
            output_path: Chemin du fichier destination
            target_scale: Facteur d'échelle (ex: 3.0 pour x3)

        Returns:
            True si succès, False sinon
        """
        try:
            img = Image.open(input_path)
            original_width, original_height = img.size

            new_width = int(original_width * target_scale)
            new_height = int(original_height * target_scale)

            # Utiliser LANCZOS pour un redimensionnement de haute qualité
            resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

            output_path.parent.mkdir(parents=True, exist_ok=True)
            resized.save(output_path)

            logger.info(f"Redimensionnement {original_width}x{original_height} -> "
                       f"{new_width}x{new_height}: {output_path.name}")
            return True

        except Exception as e:
            logger.error(f"Erreur redimensionnement: {e}")
            return False

    @staticmethod
    def is_supported_format(file_path: Path) -> bool:
        """
        Vérifie si un fichier est dans un format supporté.

        Args:
            file_path: Chemin du fichier

        Returns:
            True si format supporté
        """
        return file_path.suffix.lower() in SUPPORTED_INPUT_FORMATS
