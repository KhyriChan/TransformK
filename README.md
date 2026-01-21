# SpriteUpscaler

Outil d'upscaling de sprites en batch avec gestion automatique de la transparence.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![PyQt6](https://img.shields.io/badge/PyQt6-6.4+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## Fonctionnalités

- **Upscaling IA** avec Real-ESRGAN (via upscayl-ncnn)
- **Traitement batch** de dossiers complets
- **Détection automatique** de la couleur de fond de chaque sprite
- **Suppression du halo** : élimine le contour coloré autour des sprites
- **Double upscaling** (2 passes) pour une qualité maximale
- **Mode TTA** (Test-Time Augmentation) pour de meilleurs résultats
- **Gestion de la transparence** : conversion automatique couleur unie ↔ canal alpha
- **Interface moderne** avec thème sombre (PyQt6)
- **Prévisualisation** avant/après en temps réel

## Captures d'écran

*À venir*

## Installation

### Prérequis

- Python 3.10 ou supérieur
- GPU compatible Vulkan (recommandé pour les performances)

### Installation des dépendances

```bash
pip install -r requirements.txt
```

### Lancement

```bash
python src/main.py
```

Ou double-cliquez sur `run.bat` (Windows).

## Utilisation

1. **Sélectionner** le dossier d'entrée contenant vos sprites
2. **Sélectionner** le dossier de sortie
3. **Configurer** les paramètres :
   - Modèle IA (Ultrasharp recommandé)
   - Échelle finale (2x, 3x, 4x)
   - Mode TTA (meilleure qualité)
   - Double Upscayl (2 passes)
   - Détection auto du fond (recommandé)
4. **Charger** les fichiers
5. **Démarrer** le traitement

## Formats supportés

### Entrée
- BMP, PNG, JPG, JPEG

### Sortie
- PNG (avec canal alpha pour la transparence)
- BMP (avec couleur de fond restaurée)

## Workflow de traitement

```
1. Sprite original (ex: fond rouge)
       ↓
2. Détection automatique de la couleur de fond
       ↓
3. Conversion en PNG avec transparence (rouge → alpha)
       ↓
4. Upscaling x4 (passe 1) + TTA
       ↓
5. Upscaling x4 (passe 2) = x16 total
       ↓
6. Redimensionnement à l'échelle finale (ex: x3)
       ↓
7. Suppression du halo coloré (defringe)
       ↓
8. Export PNG (avec alpha) + BMP (fond restauré)
```

## Structure du projet

```
SpriteUpscaler/
├── src/
│   ├── main.py              # Point d'entrée
│   ├── ui/
│   │   ├── main_window.py   # Fenêtre principale
│   │   └── widgets.py       # Widgets personnalisés
│   ├── core/
│   │   ├── upscaler.py      # Wrapper upscayl CLI
│   │   ├── image_converter.py  # Conversion + détection fond
│   │   └── batch_processor.py  # Traitement batch
│   └── utils/
│       ├── config.py        # Gestion configuration
│       └── constants.py     # Constantes
├── bin/
│   ├── upscayl-bin.exe      # Binaire upscayl
│   └── models/              # Modèles IA
├── requirements.txt
├── run.bat
└── README.md
```

## Modèles IA inclus

| Modèle | Description |
|--------|-------------|
| Ultrasharp 4x | Netteté maximale (recommandé pour sprites) |
| High Fidelity 4x | Haute fidélité aux détails |

### Télécharger d'autres modèles

D'autres modèles sont disponibles sur [upscayl/custom-models](https://github.com/upscayl/custom-models) :

- **Remacri 4x** - Bon équilibre qualité/netteté
- **Digital Art 4x** - Optimisé pour l'art numérique
- **Ultramix Balanced 4x** - Équilibré
- **4xNomos8kSC** - Très haute qualité
- Et bien d'autres...

**Installation :** Téléchargez les fichiers `.bin` et `.param` et placez-les dans le dossier `bin/models/`

## Crédits

- **Créateur** : Khyri
- **Upscaling IA** : [Upscayl](https://github.com/upscayl/upscayl) / Real-ESRGAN
- **Interface** : PyQt6
- **Traitement d'images** : Pillow

## Licence

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

## Contribuer

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou une pull request.
