# -*- coding: utf-8 -*-
"""
Fenêtre principale de SpriteUpscaler.
Créateur: Khyri
"""

import logging
from pathlib import Path
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QLabel, QLineEdit, QComboBox, QCheckBox,
    QProgressBar, QFileDialog, QGroupBox, QSpinBox, QMessageBox,
    QSplitter, QFrame, QSizePolicy, QDialog
)
from PyQt6.QtCore import Qt, QThreadPool, QUrl
from PyQt6.QtGui import QFont, QIcon, QDesktopServices

from .widgets import (
    LogWidget, ImageComparisonWidget, FileListWidget, ColorPickerButton
)
from ..core.batch_processor import BatchProcessor, get_image_files
from ..utils.config import ConfigManager
from ..utils.constants import (
    APP_NAME, APP_VERSION, APP_AUTHOR, AVAILABLE_MODELS, AVAILABLE_SCALES,
    DEFAULT_MODEL, DEFAULT_SCALE, DEFAULT_TTA, DEFAULT_DOUBLE_UPSCAYL,
    MAGENTA_RGB
)

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    """
    Fenêtre principale de l'application SpriteUpscaler.
    Interface graphique pour le traitement batch de sprites.
    """

    def __init__(self):
        """Initialise la fenêtre principale."""
        super().__init__()
        self.config = ConfigManager()
        self.thread_pool = QThreadPool()
        self.current_processor = None

        self._setup_ui()
        self._connect_signals()
        self._load_settings()

        logger.info(f"{APP_NAME} v{APP_VERSION} démarré")

    def _setup_ui(self) -> None:
        """Configure l'interface utilisateur."""
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION} - par {APP_AUTHOR}")
        self.setMinimumSize(1000, 700)

        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Layout principal
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(10, 10, 10, 10)

        # Splitter principal (gauche: config + fichiers, droite: preview + logs)
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Panneau gauche
        left_panel = self._create_left_panel()
        splitter.addWidget(left_panel)

        # Panneau droit
        right_panel = self._create_right_panel()
        splitter.addWidget(right_panel)

        # Proportions
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)

        main_layout.addWidget(splitter)

        # Appliquer le style sombre
        self._apply_dark_theme()

    def _create_left_panel(self) -> QWidget:
        """Crée le panneau gauche (dossiers + paramètres + fichiers)."""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)

        # Groupe: Dossiers
        folders_group = QGroupBox("Dossiers")
        folders_layout = QGridLayout(folders_group)

        # Dossier d'entrée
        folders_layout.addWidget(QLabel("Entrée:"), 0, 0)
        self.input_folder_edit = QLineEdit()
        self.input_folder_edit.setPlaceholderText("Sélectionner un dossier...")
        folders_layout.addWidget(self.input_folder_edit, 0, 1)
        self.input_browse_btn = QPushButton("Parcourir")
        self.input_browse_btn.setFixedWidth(90)
        folders_layout.addWidget(self.input_browse_btn, 0, 2)

        # Dossier de sortie
        folders_layout.addWidget(QLabel("Sortie:"), 1, 0)
        self.output_folder_edit = QLineEdit()
        self.output_folder_edit.setPlaceholderText("Sélectionner un dossier...")
        folders_layout.addWidget(self.output_folder_edit, 1, 1)
        self.output_browse_btn = QPushButton("Parcourir")
        self.output_browse_btn.setFixedWidth(90)
        folders_layout.addWidget(self.output_browse_btn, 1, 2)

        layout.addWidget(folders_group)

        # Groupe: Paramètres d'upscaling
        settings_group = QGroupBox("Paramètres d'Upscaling")
        settings_layout = QGridLayout(settings_group)

        # Modèle
        settings_layout.addWidget(QLabel("Modèle IA:"), 0, 0)
        self.model_combo = QComboBox()
        for display_name in AVAILABLE_MODELS.keys():
            self.model_combo.addItem(display_name)
        settings_layout.addWidget(self.model_combo, 0, 1)

        # Échelle
        settings_layout.addWidget(QLabel("Échelle finale:"), 1, 0)
        self.scale_spin = QSpinBox()
        self.scale_spin.setMinimum(2)
        self.scale_spin.setMaximum(4)
        self.scale_spin.setValue(DEFAULT_SCALE)
        self.scale_spin.setSuffix("x")
        settings_layout.addWidget(self.scale_spin, 1, 1)

        # TTA
        self.tta_checkbox = QCheckBox("Mode TTA (meilleure qualité, plus lent)")
        self.tta_checkbox.setChecked(DEFAULT_TTA)
        settings_layout.addWidget(self.tta_checkbox, 2, 0, 1, 2)

        # Double Upscayl
        self.double_checkbox = QCheckBox("Double Upscayl (2 passes)")
        self.double_checkbox.setChecked(DEFAULT_DOUBLE_UPSCAYL)
        settings_layout.addWidget(self.double_checkbox, 3, 0, 1, 2)

        # Détection automatique du fond
        self.auto_detect_checkbox = QCheckBox("Détection auto du fond (recommandé)")
        self.auto_detect_checkbox.setChecked(True)
        self.auto_detect_checkbox.setToolTip(
            "Détecte automatiquement la couleur de fond de chaque sprite.\n"
            "Utile si vos sprites ont des fonds de couleurs différentes."
        )
        settings_layout.addWidget(self.auto_detect_checkbox, 4, 0, 1, 2)

        # Couleur de transparence (manuelle)
        self.color_picker = ColorPickerButton(MAGENTA_RGB)
        self.color_picker.setToolTip("Couleur utilisée si détection auto désactivée")
        self.color_picker.setEnabled(False)  # Désactivé par défaut car auto-detect est ON
        settings_layout.addWidget(self.color_picker, 5, 0, 1, 2)

        # Suppression du halo de couleur
        self.defringe_checkbox = QCheckBox("Supprimer le halo de couleur")
        self.defringe_checkbox.setChecked(True)
        self.defringe_checkbox.setToolTip(
            "Élimine les pixels colorés qui restent autour du sprite\n"
            "après la suppression du fond (contour rouge, vert, etc.)"
        )
        settings_layout.addWidget(self.defringe_checkbox, 6, 0, 1, 2)

        # Tolérance du defringe
        tolerance_layout = QHBoxLayout()
        tolerance_layout.addWidget(QLabel("Tolérance halo:"))
        self.defringe_slider = QSpinBox()
        self.defringe_slider.setMinimum(20)
        self.defringe_slider.setMaximum(150)
        self.defringe_slider.setValue(60)
        self.defringe_slider.setToolTip("Plus élevé = suppression plus agressive du halo")
        tolerance_layout.addWidget(self.defringe_slider)
        tolerance_layout.addStretch()
        settings_layout.addLayout(tolerance_layout, 7, 0, 1, 2)

        layout.addWidget(settings_group)

        # Lien téléchargement modèles
        models_link = QLabel('<a href="https://github.com/upscayl/custom-models">Télécharger d\'autres modèles IA</a>')
        models_link.setOpenExternalLinks(True)
        models_link.setStyleSheet("color: #4da6ff; font-size: 11px;")
        layout.addWidget(models_link)

        # Groupe: Liste des fichiers
        files_group = QGroupBox("Fichiers à traiter")
        files_layout = QVBoxLayout(files_group)

        # Boutons de gestion
        files_buttons_layout = QHBoxLayout()
        self.load_files_btn = QPushButton("Charger le dossier")
        self.clear_files_btn = QPushButton("Effacer la liste")
        files_buttons_layout.addWidget(self.load_files_btn)
        files_buttons_layout.addWidget(self.clear_files_btn)
        files_buttons_layout.addStretch()
        files_layout.addLayout(files_buttons_layout)

        # Liste des fichiers
        self.file_list = FileListWidget()
        files_layout.addWidget(self.file_list)

        # Compteur
        self.files_count_label = QLabel("0 fichiers")
        files_layout.addWidget(self.files_count_label)

        layout.addWidget(files_group)

        return panel

    def _create_right_panel(self) -> QWidget:
        """Crée le panneau droit (preview + progression + logs)."""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)

        # Groupe: Prévisualisation
        preview_group = QGroupBox("Prévisualisation")
        preview_layout = QVBoxLayout(preview_group)
        self.comparison_widget = ImageComparisonWidget()
        preview_layout.addWidget(self.comparison_widget)
        layout.addWidget(preview_group)

        # Groupe: Progression
        progress_group = QGroupBox("Progression")
        progress_layout = QVBoxLayout(progress_group)

        # Barre de progression
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        progress_layout.addWidget(self.progress_bar)

        # Label de statut
        self.status_label = QLabel("Prêt")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        progress_layout.addWidget(self.status_label)

        # Boutons d'action
        action_layout = QHBoxLayout()
        self.start_btn = QPushButton("Démarrer le traitement")
        self.start_btn.setMinimumHeight(40)
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e639c;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #1177bb;
            }
            QPushButton:disabled {
                background-color: #3c3c3c;
            }
        """)
        action_layout.addWidget(self.start_btn)

        self.cancel_btn = QPushButton("Annuler")
        self.cancel_btn.setMinimumHeight(40)
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c1414;
            }
            QPushButton:hover {
                background-color: #8c1a1a;
            }
            QPushButton:disabled {
                background-color: #3c3c3c;
            }
        """)
        action_layout.addWidget(self.cancel_btn)

        progress_layout.addLayout(action_layout)
        layout.addWidget(progress_group)

        # Groupe: Logs
        logs_group = QGroupBox("Logs")
        logs_layout = QVBoxLayout(logs_group)
        self.log_widget = LogWidget()
        logs_layout.addWidget(self.log_widget)

        # Boutons en bas des logs
        logs_buttons_layout = QHBoxLayout()

        clear_logs_btn = QPushButton("Effacer les logs")
        clear_logs_btn.clicked.connect(self.log_widget.clear_logs)
        logs_buttons_layout.addWidget(clear_logs_btn)

        logs_buttons_layout.addStretch()

        about_btn = QPushButton("À propos")
        about_btn.clicked.connect(self._show_about)
        about_btn.setStyleSheet("""
            QPushButton {
                background-color: #4a4a4a;
                border: 1px solid #666;
            }
        """)
        logs_buttons_layout.addWidget(about_btn)

        logs_layout.addLayout(logs_buttons_layout)

        layout.addWidget(logs_group)

        return panel

    def _apply_dark_theme(self) -> None:
        """Applique le thème sombre à l'application."""
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #1e1e1e;
                color: #d4d4d4;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #3c3c3c;
                border-radius: 6px;
                margin-top: 12px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QLineEdit, QComboBox, QSpinBox {
                background-color: #3c3c3c;
                border: 1px solid #555;
                border-radius: 4px;
                padding: 6px;
                color: #d4d4d4;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
                border-color: #0e639c;
            }
            QPushButton {
                background-color: #3c3c3c;
                border: 1px solid #555;
                border-radius: 4px;
                padding: 8px 16px;
                color: #d4d4d4;
            }
            QPushButton:hover {
                background-color: #4c4c4c;
            }
            QPushButton:pressed {
                background-color: #2c2c2c;
            }
            QCheckBox {
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
            }
            QProgressBar {
                border: 1px solid #3c3c3c;
                border-radius: 4px;
                text-align: center;
                background-color: #2d2d2d;
            }
            QProgressBar::chunk {
                background-color: #0e639c;
                border-radius: 3px;
            }
            QSplitter::handle {
                background-color: #3c3c3c;
            }
            QLabel {
                color: #d4d4d4;
            }
        """)

    def _connect_signals(self) -> None:
        """Connecte les signaux aux slots."""
        # Boutons parcourir
        self.input_browse_btn.clicked.connect(self._browse_input_folder)
        self.output_browse_btn.clicked.connect(self._browse_output_folder)

        # Toggle détection auto / color picker manuel
        self.auto_detect_checkbox.toggled.connect(self._on_auto_detect_toggled)

        # Gestion des fichiers
        self.load_files_btn.clicked.connect(self._load_files_from_folder)
        self.clear_files_btn.clicked.connect(self._clear_files)
        self.file_list.file_selected.connect(self._on_file_selected)

        # Actions
        self.start_btn.clicked.connect(self._start_processing)
        self.cancel_btn.clicked.connect(self._cancel_processing)

    def _load_settings(self) -> None:
        """Charge les paramètres sauvegardés."""
        config = self.config.load_all()

        self.input_folder_edit.setText(config.get("input_folder", ""))
        self.output_folder_edit.setText(config.get("output_folder", ""))

        # Trouver le modèle dans la combobox
        model_name = config.get("model", DEFAULT_MODEL)
        for display_name, internal_name in AVAILABLE_MODELS.items():
            if internal_name == model_name:
                self.model_combo.setCurrentText(display_name)
                break

        self.scale_spin.setValue(config.get("scale", DEFAULT_SCALE))
        self.tta_checkbox.setChecked(config.get("tta_enabled", DEFAULT_TTA))
        self.double_checkbox.setChecked(config.get("double_upscayl", DEFAULT_DOUBLE_UPSCAYL))
        self.auto_detect_checkbox.setChecked(config.get("auto_detect_background", True))
        self.defringe_checkbox.setChecked(config.get("remove_fringe", True))
        self.defringe_slider.setValue(config.get("fringe_tolerance", 60))

        # Couleur de transparence
        color = self.config.get_transparency_color()
        self.color_picker.set_color(color)
        # Activer/désactiver selon l'état de auto_detect
        self.color_picker.setEnabled(not self.auto_detect_checkbox.isChecked())

        self._log("Paramètres chargés")

    def _save_settings(self) -> None:
        """Sauvegarde les paramètres."""
        model_display = self.model_combo.currentText()
        model_internal = AVAILABLE_MODELS.get(model_display, DEFAULT_MODEL)

        self.config.save_all({
            "input_folder": self.input_folder_edit.text(),
            "output_folder": self.output_folder_edit.text(),
            "model": model_internal,
            "scale": self.scale_spin.value(),
            "tta_enabled": self.tta_checkbox.isChecked(),
            "double_upscayl": self.double_checkbox.isChecked(),
            "auto_detect_background": self.auto_detect_checkbox.isChecked(),
            "remove_fringe": self.defringe_checkbox.isChecked(),
            "fringe_tolerance": self.defringe_slider.value(),
        })
        self.config.set_transparency_color(self.color_picker.get_color())

    def _browse_input_folder(self) -> None:
        """Ouvre le dialogue pour sélectionner le dossier d'entrée."""
        folder = QFileDialog.getExistingDirectory(
            self, "Sélectionner le dossier d'entrée",
            self.input_folder_edit.text() or ""
        )
        if folder:
            self.input_folder_edit.setText(folder)
            self._log(f"Dossier d'entrée: {folder}")

    def _browse_output_folder(self) -> None:
        """Ouvre le dialogue pour sélectionner le dossier de sortie."""
        folder = QFileDialog.getExistingDirectory(
            self, "Sélectionner le dossier de sortie",
            self.output_folder_edit.text() or ""
        )
        if folder:
            self.output_folder_edit.setText(folder)
            self._log(f"Dossier de sortie: {folder}")

    def _load_files_from_folder(self) -> None:
        """Charge les fichiers images du dossier d'entrée."""
        input_folder = self.input_folder_edit.text()
        if not input_folder:
            QMessageBox.warning(
                self, "Erreur",
                "Veuillez d'abord sélectionner un dossier d'entrée."
            )
            return

        folder_path = Path(input_folder)
        if not folder_path.exists():
            QMessageBox.warning(
                self, "Erreur",
                f"Le dossier n'existe pas: {input_folder}"
            )
            return

        # Charger les fichiers
        self.file_list.clear_files()
        files = get_image_files(folder_path)
        self.file_list.add_files(files)

        count = len(files)
        self.files_count_label.setText(f"{count} fichiers")
        self._log(f"{count} fichiers trouvés dans {folder_path.name}")

    def _clear_files(self) -> None:
        """Vide la liste des fichiers."""
        self.file_list.clear_files()
        self.files_count_label.setText("0 fichiers")
        self.comparison_widget.clear()

    def _on_file_selected(self, file_path: str) -> None:
        """Affiche la prévisualisation du fichier sélectionné."""
        self.comparison_widget.before_widget.load_image(Path(file_path))
        self.comparison_widget.after_widget.clear()

    def _on_auto_detect_toggled(self, checked: bool) -> None:
        """Active/désactive le color picker selon l'état de la détection auto."""
        self.color_picker.setEnabled(not checked)
        if checked:
            self._log("Détection automatique du fond activée")
        else:
            self._log("Mode manuel: couleur de fond fixe")

    def _log(self, message: str) -> None:
        """Ajoute un message aux logs."""
        self.log_widget.append_log(message)
        logger.info(message)

    def _start_processing(self) -> None:
        """Démarre le traitement batch."""
        # Valider les entrées
        if not self._validate_inputs():
            return

        # Récupérer les paramètres
        files = self.file_list.get_all_files()
        output_dir = Path(self.output_folder_edit.text())

        model_display = self.model_combo.currentText()
        model = AVAILABLE_MODELS.get(model_display, DEFAULT_MODEL)

        # Créer le processeur
        self.current_processor = BatchProcessor(
            input_files=files,
            output_dir=output_dir,
            model=model,
            target_scale=self.scale_spin.value(),
            tta_enabled=self.tta_checkbox.isChecked(),
            double_upscayl=self.double_checkbox.isChecked(),
            transparency_color=self.color_picker.get_color(),
            auto_detect_background=self.auto_detect_checkbox.isChecked(),
            remove_fringe=self.defringe_checkbox.isChecked(),
            fringe_tolerance=self.defringe_slider.value()
        )

        # Connecter les signaux
        self.current_processor.signals.progress.connect(self._on_progress)
        self.current_processor.signals.file_progress.connect(self._on_file_progress)
        self.current_processor.signals.log.connect(self._log)
        self.current_processor.signals.file_completed.connect(self._on_file_completed)
        self.current_processor.signals.finished.connect(self._on_finished)
        self.current_processor.signals.error.connect(self._on_error)
        self.current_processor.signals.cancelled.connect(self._on_cancelled)

        # Mettre à jour l'UI
        self.start_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("Traitement en cours...")

        # Sauvegarder les paramètres
        self._save_settings()

        # Démarrer le traitement
        self.thread_pool.start(self.current_processor)
        self._log("Traitement démarré")

    def _validate_inputs(self) -> bool:
        """Valide les entrées utilisateur."""
        if not self.input_folder_edit.text():
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un dossier d'entrée.")
            return False

        if not self.output_folder_edit.text():
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un dossier de sortie.")
            return False

        if self.file_list.count() == 0:
            QMessageBox.warning(self, "Erreur", "Aucun fichier à traiter. Chargez d'abord le dossier.")
            return False

        return True

    def _cancel_processing(self) -> None:
        """Annule le traitement en cours."""
        if self.current_processor:
            self.current_processor.cancel()
            self.status_label.setText("Annulation en cours...")
            self._log("Annulation demandée...")

    def _on_progress(self, value: int) -> None:
        """Met à jour la barre de progression."""
        self.progress_bar.setValue(value)

    def _on_file_progress(self, filename: str, current: int, total: int) -> None:
        """Met à jour le statut avec le fichier en cours."""
        self.status_label.setText(f"Traitement: {filename} ({current}/{total})")

    def _on_file_completed(self, original: str, png_path: str, bmp_path: str) -> None:
        """Affiche le résultat du fichier traité."""
        self.comparison_widget.load_comparison(Path(original), Path(png_path))

    def _on_finished(self) -> None:
        """Appelé quand le traitement est terminé."""
        self.start_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.status_label.setText("Traitement terminé!")
        self._log("Traitement terminé avec succès")
        self.current_processor = None

        QMessageBox.information(
            self, "Terminé",
            "Le traitement est terminé!\n\n"
            f"Les fichiers ont été sauvegardés dans:\n{self.output_folder_edit.text()}"
        )

    def _on_error(self, error_msg: str) -> None:
        """Appelé en cas d'erreur."""
        self.start_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.status_label.setText("Erreur!")
        self._log(f"ERREUR: {error_msg}")
        self.current_processor = None

        QMessageBox.critical(self, "Erreur", f"Une erreur s'est produite:\n\n{error_msg}")

    def _on_cancelled(self) -> None:
        """Appelé quand l'annulation est confirmée."""
        self.start_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.status_label.setText("Annulé")
        self._log("Traitement annulé par l'utilisateur")
        self.current_processor = None

    def _show_about(self) -> None:
        """Affiche la boîte de dialogue À propos."""
        about_dialog = QDialog(self)
        about_dialog.setWindowTitle("À propos")
        about_dialog.setFixedSize(420, 320)
        about_dialog.setStyleSheet("""
            QDialog {
                background-color: #252526;
            }
            QLabel {
                color: #d4d4d4;
            }
            QPushButton {
                background-color: #0e639c;
                border: none;
                border-radius: 4px;
                padding: 8px 20px;
                color: white;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1177bb;
            }
        """)

        layout = QVBoxLayout(about_dialog)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        # Titre
        title_label = QLabel(f"{APP_NAME}")
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #ffffff;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # Version
        version_label = QLabel(f"Version {APP_VERSION}")
        version_label.setStyleSheet("font-size: 14px; color: #888;")
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version_label)

        layout.addSpacing(10)

        # Description
        desc_label = QLabel(
            "Outil d'upscaling de sprites en batch avec IA.\n\n"
            "Transformez vos vieux sprites en haute résolution\n"
            "avec détection automatique du fond et suppression du halo."
        )
        desc_label.setStyleSheet("font-size: 12px; line-height: 1.5;")
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)

        layout.addSpacing(10)

        # Crédits
        credits_label = QLabel(f"Développé par {APP_AUTHOR}")
        credits_label.setStyleSheet("font-size: 12px; color: #aaa;")
        credits_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(credits_label)

        # Lien YouTube
        youtube_btn = QPushButton("Chaîne YouTube")
        youtube_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        youtube_btn.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl("https://www.youtube.com/@Khyri_Chan"))
        )
        layout.addWidget(youtube_btn)

        # Lien GitHub
        github_label = QLabel(
            '<a href="https://github.com/upscayl/custom-models" style="color: #4da6ff;">'
            'Télécharger plus de modèles IA</a>'
        )
        github_label.setOpenExternalLinks(True)
        github_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(github_label)

        layout.addStretch()

        # Bouton Fermer
        close_btn = QPushButton("Fermer")
        close_btn.clicked.connect(about_dialog.close)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #3c3c3c;
            }
            QPushButton:hover {
                background-color: #4c4c4c;
            }
        """)
        layout.addWidget(close_btn)

        about_dialog.exec()

    def closeEvent(self, event) -> None:
        """Sauvegarde les paramètres avant de fermer."""
        self._save_settings()
        super().closeEvent(event)
