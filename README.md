# GT7 Output Extension - GT7OE

Inkscape output extension that converts SVG 2.0 artwork into SVG 1.1 files compatible with the Gran Turismo 7 Livery Editor.

## Quick User Guide

GT7OE is platform-independent and requires Inkscape 1.4 or later.

Installation consists of only a few steps. Begin with [downloading the Latest Release](https://github.com/Holo-John/GT7-Output-Extension/releases/latest).

### Extension Manager
Folow these steps if you prefer a guided installation. This will install the extension and copy the included user manual into your Inkscape extensions folder:

1. Start Inkscape and open the **Extension Manager** under **Extensions** → **Manage Extensions ...**
2. Switch to the second tab (**Install Packages**) and click the folder button at the bottom
3. Select the `gt7_output_extension.zip` archive and click Open
4. Verify on the first tab (**Active Packages**) that the extension is installed (locally installed extensions are shown as Orphan Extensions)

### Manual Installation
If you prefer a minimal installation, follow these instructions:

1. Extract the contents of the `gt7_output_extension.zip` archive.
2. Open Inkscape and navigate to **Preferences**.
3. Click the **Open** button next to **User Extensions**. This will open the user extensions directory in your operating system's file manager.
4. Copy `gt7_output.inx` and `gt7_output.py` into the user extensions directory.

Further usage instructions, feature documentation, and practical examples are included in the user manual contained in the release ZIP archive.

## Quick Development Guide

If you want to contribute to GT7OE or build it from source, follow these steps to set up a local development environment:

### Prerequisites

- Inkscape 1.4.2 or later
- Python
- Git
- Visual Studio Code
- GnuPG (only for official releases)

### Setup

1. Clone the repository.
2. Copy `.env.example` to `.env` and follow the instructions inside the file to configure the required paths.
3. Open the repository in Visual Studio Code.
4. Create the development environment:
   - Press `CTRL+SHIFT+P`
   - Select **Tasks: Run Task**
   - Select **GT7: Setup .venv**

This creates a `.venv` folder containing the Python environment required for testing and Visual Studio Code tasks. All modules listed in `requirements.txt` are automatically installed.

### Other Available Tasks

- **GT7: Deploy** → Deploys the extension into the local Inkscape installation.
- **GT7: Package** → Builds an unsigned ZIP archive in the `dist/build` folder containing the extension, license, and user manual.
- **GT7: Release** → Builds a signed ZIP archive and signature file in the `dist/build` folder containing the extension, license, and user manual.
- **GT7: API Docs** → Generates API documentation in `docs/build`.
