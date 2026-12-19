# PackSieve

PackSieve est une petite application de bureau locale qui permet de compresser un dossier en archive ZIP, avec une interface graphique simple et la possibilité d'exclure des fichiers ou dossiers.

## Fonctionnalités actuelles

- Sélection d'un dossier avec un sélecteur de fichiers.
- Glisser-déposer d'un dossier dans la fenêtre.
- Création d'une archive `.zip` à l'emplacement choisi.
- Règles d'exclusion personnalisables :
  - nom de dossier ou de fichier, par exemple `.venv` ou `.git` ;
  - motif avec joker, par exemple `*.log` ou `*.pyc` ;
  - chemin relatif, par exemple `data/cache`.
- Quelques exclusions courantes sont préchargées : `.venv`, `.git`, `__pycache__`, `*.pyc`.
- Barre de progression et état de la compression.
- Compression exécutée dans un thread séparé pour garder l'interface réactive.
- Fenêtre redimensionnable, minimisable et fermable.

Tout le traitement est effectué localement. Aucun fichier n'est envoyé sur Internet.

## Prérequis

- Python 3.10 ou plus récent recommandé.
- Windows, macOS ou Linux avec Tkinter disponible.
- `pip`.

## Lancer depuis le code source

Dans un terminal, à la racine du projet :

```bash
python -m venv .venv
```

Activation de l'environnement :

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Installer les dépendances :

```bash
python -m pip install -r requirements.txt
```

Lancer l'application :

```bash
python main.py
```

## Structure du projet

```text
PackSieve/
├── main.py              # Point d'entrée
├── ui.py                # Interface graphique et interactions
├── zip_service.py       # Logique ZIP, exclusions et progression
├── requirements.txt     # Dépendances Python
├── build_windows.bat    # Exemple de construction Windows
├── README.md
└── assets/
    └── app_icon.svg     # Icône Lucide existante (Archive)
```

### Ajouter des fonctionnalités

La séparation en modules vise à faciliter les évolutions :

- **Interface** : ajouter les contrôles et interactions dans `ui.py`.
- **Compression** : ajouter les comportements de fichiers ZIP dans `zip_service.py`.
- **Démarrage** : `main.py` reste le point d'entrée.

Par exemple, une future fonctionnalité de mot de passe ZIP pourrait être ajoutée dans `zip_service.py`, puis exposée par un contrôle dans `ui.py`.

## Créer une application Windows (.exe)

Le script `build_windows.bat` automatise la construction avec PyInstaller. Il crée un exécutable dans `dist/PackSieve/`.

1. Activez votre environnement virtuel.
2. Installez les dépendances et PyInstaller :

```powershell
python -m pip install -r requirements.txt
python -m pip install pyinstaller
```

3. Lancez :

```powershell
.\build_windows.bat
```

L'application est générée dans `dist\PackSieve\PackSieve.exe`. Le mode `--onedir` est volontaire : il est généralement plus simple à diagnostiquer et à faire évoluer qu'un exécutable monolithique.

## Icône de l'application

L'icône fournie est l'icône **Archive** de [Lucide](https://lucide.dev/icons/archive), une bibliothèque d'icônes open source (licence ISC). Elle est réutilisée telle quelle, sans création d'un nouveau pictogramme.

PyInstaller attend une icône `.ico` sous Windows. Pour convertir le SVG fourni, vous pouvez utiliser Inkscape :

```powershell
inkscape assets\app_icon.svg --export-filename=assets\app_icon.png --export-width=256 --export-height=256
```

Puis convertir le PNG en ICO avec ImageMagick :

```powershell
magick assets\app_icon.png -define icon:auto-resize=256,128,64,48,32,16 assets\app_icon.ico
```

Le script de construction utilise `assets\app_icon.ico` si ce fichier existe. Si vous ne faites pas la conversion, il construit simplement l'application sans icône personnalisée.

## Notes et limites actuelles

- Les exclusions sont comparées au chemin relatif ou au nom de chaque élément. Une règle `.venv` exclut donc tous les dossiers portant ce nom, quel que soit leur emplacement.
- Les liens symboliques ne sont pas suivis volontairement par `os.walk`.
- L'application ne propose pas encore de prévisualisation du contenu, de profils d'exclusion, de mot de passe ZIP ni d'annulation en cours de compression.
- La fenêtre utilise la barre de titre native du système : elle peut être déplacée, redimensionnée, minimisée et fermée avec les contrôles habituels.
