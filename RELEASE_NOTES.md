# SpriteUpscaler v1.1.0

## Première release !

Outil d'upscaling de sprites en batch utilisant l'IA Real-ESRGAN.

### Fonctionnalités

- **Upscaling IA** avec Real-ESRGAN (via upscayl-ncnn)
- **Détection automatique** de la couleur de fond de chaque sprite
- **Suppression du halo** : élimine le contour coloré résiduel
- **Double upscaling** (2 passes) pour une qualité maximale
- **Mode TTA** (Test-Time Augmentation) pour de meilleurs résultats
- **Gestion de la transparence** : conversion automatique couleur unie ↔ canal alpha
- **Interface moderne** avec thème sombre (PyQt6)
- **Prévisualisation** avant/après en temps réel

### Modèles IA inclus

| Modèle | Description |
|--------|-------------|
| Ultrasharp 4x | Netteté maximale (recommandé pour sprites) |
| High Fidelity 4x | Haute fidélité aux détails |

D'autres modèles disponibles sur [upscayl/custom-models](https://github.com/upscayl/custom-models)

### Installation

1. Télécharger le ZIP ci-dessous
2. Extraire dans un dossier
3. Installer les dépendances : `pip install -r requirements.txt`
4. Lancer : `python src/main.py` ou double-clic sur `run.bat`

### Configuration requise

- Windows 10/11
- Python 3.10+
- GPU compatible Vulkan (recommandé)

### Crédits

- **Développeur** : [Khyri](https://www.youtube.com/@Khyri_Chan)
- **Upscaling IA** : [Upscayl](https://github.com/upscayl/upscayl) / Real-ESRGAN
