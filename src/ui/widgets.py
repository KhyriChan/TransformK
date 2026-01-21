# -*- coding: utf-8 -*-
"""
Widgets personnalisés pour SpriteUpscaler.
Créateur: Khyri
"""

from pathlib import Path
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPlainTextEdit,
    QSplitter, QListWidget, QListWidgetItem, QFrame, QScrollArea
)
from PyQt6.QtGui import QPixmap, QColor
from PyQt6.QtCore import Qt, pyqtSignal
import logging

logger = logging.getLogger(__name__)


class LogWidget(QPlainTextEdit):
    """
    Widget pour afficher les logs en temps réel.
    Thread-safe via signaux Qt.
    """

    def __init__(self, parent=None):
        """Initialise le widget de logs."""
        super().__init__(parent)
        self.setReadOnly(True)
        self.setMaximumBlockCount(1000)  # Limite à 1000 lignes
        self.setStyleSheet("""
            QPlainTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 11px;
                border: 1px solid #3c3c3c;
                border-radius: 4px;
                padding: 8px;
            }
        """)

    def append_log(self, message: str) -> None:
        """
        Ajoute un message de log.

        Args:
            message: Message à afficher
        """
        self.appendPlainText(message)
        # Auto-scroll vers le bas
        scrollbar = self.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def clear_logs(self) -> None:
        """Efface tous les logs."""
        self.clear()


class ImagePreviewWidget(QWidget):
    """
    Widget pour afficher une prévisualisation d'image.
    """

    def __init__(self, title: str = "Image", parent=None):
        """
        Initialise le widget de prévisualisation.

        Args:
            title: Titre affiché au-dessus de l'image
        """
        super().__init__(parent)
        self.title = title
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Configure l'interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Titre
        self.title_label = QLabel(self.title)
        self.title_label.setStyleSheet("""
            QLabel {
                font-weight: bold;
                color: #e0e0e0;
                padding: 4px;
            }
        """)
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title_label)

        # Image
        self.image_label = QLabel()
        self.image_label.setMinimumSize(200, 200)
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("""
            QLabel {
                background-color: #2d2d2d;
                border: 1px solid #3c3c3c;
                border-radius: 4px;
            }
        """)
        layout.addWidget(self.image_label)

        # Info dimensions
        self.info_label = QLabel("")
        self.info_label.setStyleSheet("color: #888; font-size: 10px;")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.info_label)

    def load_image(self, image_path: Path, max_size: int = 300) -> bool:
        """
        Charge et affiche une image.

        Args:
            image_path: Chemin de l'image
            max_size: Taille maximale (largeur ou hauteur)

        Returns:
            True si succès
        """
        try:
            if not image_path or not Path(image_path).exists():
                self.image_label.setText("Aucune image")
                self.info_label.setText("")
                return False

            pixmap = QPixmap(str(image_path))
            if pixmap.isNull():
                self.image_label.setText("Erreur de chargement")
                return False

            # Afficher les dimensions originales
            orig_width = pixmap.width()
            orig_height = pixmap.height()
            self.info_label.setText(f"{orig_width} x {orig_height} px")

            # Redimensionner pour l'affichage
            scaled = pixmap.scaled(
                max_size, max_size,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.image_label.setPixmap(scaled)
            return True

        except Exception as e:
            logger.error(f"Erreur chargement image: {e}")
            self.image_label.setText("Erreur")
            return False

    def clear(self) -> None:
        """Efface l'image affichée."""
        self.image_label.clear()
        self.image_label.setText("Aucune image")
        self.info_label.setText("")


class ImageComparisonWidget(QWidget):
    """
    Widget pour comparer deux images côte à côte (avant/après).
    """

    def __init__(self, parent=None):
        """Initialise le widget de comparaison."""
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Configure l'interface."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Splitter pour redimensionner les panneaux
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Image avant
        self.before_widget = ImagePreviewWidget("Avant")
        splitter.addWidget(self.before_widget)

        # Image après
        self.after_widget = ImagePreviewWidget("Après")
        splitter.addWidget(self.after_widget)

        # Équilibrer les tailles
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)

        layout.addWidget(splitter)

    def load_comparison(self, before_path: Path, after_path: Path) -> None:
        """
        Charge les images à comparer.

        Args:
            before_path: Chemin de l'image avant
            after_path: Chemin de l'image après
        """
        self.before_widget.load_image(before_path)
        self.after_widget.load_image(after_path)

    def clear(self) -> None:
        """Efface les deux images."""
        self.before_widget.clear()
        self.after_widget.clear()


class FileListWidget(QListWidget):
    """
    Widget de liste de fichiers avec support drag & drop.
    """
    # Signal émis quand un fichier est sélectionné
    file_selected = pyqtSignal(str)

    def __init__(self, parent=None):
        """Initialise la liste de fichiers."""
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setDragDropMode(QListWidget.DragDropMode.InternalMove)
        self.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.setStyleSheet("""
            QListWidget {
                background-color: #252526;
                color: #d4d4d4;
                border: 1px solid #3c3c3c;
                border-radius: 4px;
                padding: 4px;
            }
            QListWidget::item {
                padding: 6px;
                border-radius: 2px;
            }
            QListWidget::item:selected {
                background-color: #094771;
            }
            QListWidget::item:hover {
                background-color: #2a2d2e;
            }
        """)

        # Connecter la sélection
        self.itemClicked.connect(self._on_item_clicked)

    def _on_item_clicked(self, item: QListWidgetItem) -> None:
        """Émet le signal quand un fichier est sélectionné."""
        file_path = item.data(Qt.ItemDataRole.UserRole)
        if file_path:
            self.file_selected.emit(file_path)

    def add_file(self, file_path: Path) -> None:
        """
        Ajoute un fichier à la liste.

        Args:
            file_path: Chemin du fichier
        """
        item = QListWidgetItem(file_path.name)
        item.setData(Qt.ItemDataRole.UserRole, str(file_path))
        self.addItem(item)

    def add_files(self, file_paths: list[Path]) -> None:
        """
        Ajoute plusieurs fichiers à la liste.

        Args:
            file_paths: Liste des chemins
        """
        for path in file_paths:
            self.add_file(path)

    def get_all_files(self) -> list[Path]:
        """
        Récupère tous les fichiers de la liste.

        Returns:
            Liste des chemins de fichiers
        """
        files = []
        for i in range(self.count()):
            item = self.item(i)
            path_str = item.data(Qt.ItemDataRole.UserRole)
            if path_str:
                files.append(Path(path_str))
        return files

    def clear_files(self) -> None:
        """Vide la liste des fichiers."""
        self.clear()

    def dragEnterEvent(self, event) -> None:
        """Gère l'entrée d'un drag."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dropEvent(self, event) -> None:
        """Gère le drop de fichiers."""
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                file_path = Path(url.toLocalFile())
                if file_path.is_file():
                    self.add_file(file_path)
            event.acceptProposedAction()
        else:
            super().dropEvent(event)


class ColorPickerButton(QWidget):
    """
    Bouton pour sélectionner une couleur de transparence.
    """
    # Signal émis quand la couleur change
    color_changed = pyqtSignal(tuple)

    def __init__(self, initial_color: tuple = (255, 0, 255), parent=None):
        """
        Initialise le sélecteur de couleur.

        Args:
            initial_color: Couleur initiale (R, G, B)
        """
        super().__init__(parent)
        self._color = initial_color
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Configure l'interface."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Label
        self.label = QLabel("Couleur de transparence:")
        layout.addWidget(self.label)

        # Bouton couleur
        self.color_button = QLabel()
        self.color_button.setFixedSize(60, 24)
        self.color_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self._update_button_color()
        layout.addWidget(self.color_button)

        # Valeur hex
        self.hex_label = QLabel()
        self._update_hex_label()
        layout.addWidget(self.hex_label)

        layout.addStretch()

    def _update_button_color(self) -> None:
        """Met à jour la couleur du bouton."""
        r, g, b = self._color
        self.color_button.setStyleSheet(f"""
            QLabel {{
                background-color: rgb({r}, {g}, {b});
                border: 2px solid #555;
                border-radius: 4px;
            }}
        """)

    def _update_hex_label(self) -> None:
        """Met à jour le label hexadécimal."""
        r, g, b = self._color
        self.hex_label.setText(f"#{r:02X}{g:02X}{b:02X}")

    def mousePressEvent(self, event) -> None:
        """Ouvre le dialogue de sélection de couleur."""
        from PyQt6.QtWidgets import QColorDialog

        color = QColorDialog.getColor(
            QColor(*self._color),
            self,
            "Sélectionner la couleur de transparence"
        )

        if color.isValid():
            self._color = (color.red(), color.green(), color.blue())
            self._update_button_color()
            self._update_hex_label()
            self.color_changed.emit(self._color)

    def get_color(self) -> tuple:
        """Retourne la couleur actuelle."""
        return self._color

    def set_color(self, rgb: tuple) -> None:
        """Définit la couleur."""
        self._color = rgb
        self._update_button_color()
        self._update_hex_label()
