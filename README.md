# PackSieve

PackSieve is a small, local desktop application for compressing a folder into a ZIP archive. It provides a simple graphical interface and lets you exclude files or folders.

> **AI-generated software:** This application was generated with AI assistance. Review the code and test it carefully before relying on it, especially before using it with important files.

## Features

- Select a folder using a file dialog.
- Drag and drop a folder into the window.
- Create a `.zip` archive at the chosen location.
- Configure exclusion rules:
  - a file or folder name, such as `.venv` or `.git`;
  - a wildcard pattern, such as `*.log` or `*.pyc`;
  - a relative path, such as `data/cache`.
- Common exclusions are preloaded: `.venv`, `.git`, `__pycache__`, and `*.pyc`.
- Track compression progress and status.
- Run compression in a separate thread to keep the interface responsive.
- Resize, minimize, and close the window.

All processing is performed locally. No files are sent over the Internet.

## Requirements

- Python 3.10 or later is recommended.
- Windows, macOS, or Linux with Tkinter available.
- `pip`.

## Run from source

From a terminal at the project root, create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the application:

```bash
python main.py
```

## Project structure

```text
PackSieve/
├── main.py              # Entry point
├── ui.py                # Graphical interface and interactions
├── zip_service.py       # ZIP logic, exclusions, and progress
├── requirements.txt     # Python dependencies
├── build_windows.bat    # Windows build script
├── LICENSE              # MIT license
├── README.md
└── assets/
    └── app_icon.svg     # Existing Lucide Archive icon
```

### Adding features

The modules are separated to make future changes easier:

- **Interface:** Add controls and interactions in `ui.py`.
- **Compression:** Add ZIP file behavior in `zip_service.py`.
- **Startup:** Keep `main.py` as the entry point.

For example, ZIP password support could be added to `zip_service.py` and exposed through a control in `ui.py`.

## Build a Windows application (.exe)

The `build_windows.bat` script automates the build with PyInstaller. It creates the application in `dist/PackSieve/`.

1. Activate your virtual environment.
2. Install the dependencies and PyInstaller:

```powershell
python -m pip install -r requirements.txt
python -m pip install pyinstaller
```

3. Run:

```powershell
.\build_windows.bat
```

The application is generated at `dist\PackSieve\PackSieve.exe`. The `--onedir` mode is intentional: it is generally easier to diagnose and maintain than a single-file executable.

## Application icon

The supplied icon is Lucide's **Archive** icon from [Lucide](https://lucide.dev/icons/archive), an open-source icon library (ISC license). It is reused as-is; no new icon artwork has been created.

PyInstaller expects an `.ico` icon on Windows. You can convert the supplied SVG with Inkscape:

```powershell
inkscape assets\app_icon.svg --export-filename=assets\app_icon.png --export-width=256 --export-height=256
```

Then convert the PNG to ICO with ImageMagick:

```powershell
magick assets\app_icon.png -define icon:auto-resize=256,128,64,48,32,16 assets\app_icon.ico
```

The build script uses `assets\app_icon.ico` if it exists. If you skip the conversion, it builds the application without a custom icon.

## License

This project is licensed under the [MIT License](LICENSE).

## Current notes and limitations

- Exclusions are matched against each item's relative path or name. A `.venv` rule therefore excludes every folder with that name, wherever it appears.
- Symbolic links are intentionally not followed by `os.walk`.
- The application does not yet support content previews, exclusion profiles, ZIP passwords, or cancellation during compression.
- The window uses the system's native title bar and can be moved, resized, minimized, and closed using the usual controls.
