# toGPT

`toGPT` is a desktop and command-line tool that copies a directory tree, file
contents, or both to the clipboard. It is useful for preparing project context
for ChatGPT and other LLMs.

## Install

The recommended installation uses `uv`. It installs the application directly
from this repository into an isolated environment and exposes `togpt`
globally. Cloning the repository, installing Git, and activating a virtual
environment are not required.

| Method | Isolated | Windows | macOS | Linux |
| --- | --- | --- | --- | --- |
| `uv tool` | Yes | Yes | Yes | Yes |
| `pipx` | Yes | Yes | Yes | Yes |

### uv tool (recommended)

If `uv` is already installed:

```shell
uv tool install https://github.com/nikmedoed/toGPT/archive/refs/heads/main.zip
```

If the command is not found after installation, run `uv tool update-shell` and
open a new terminal.

Install `uv` first when necessary:

```powershell
# Windows (WinGet)
winget install --id Astral-sh.uv -e
```

```shell
# macOS (Homebrew)
brew install uv

# Linux/macOS standalone installer
curl -LsSf https://astral.sh/uv/install.sh | sh
```

On Windows without WinGet:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Update to the latest commit from `main`, or remove the application, with:

```shell
uv tool install --force https://github.com/nikmedoed/toGPT/archive/refs/heads/main.zip
uv tool uninstall togpt
```

### pipx (without uv, isolated)

Use this when Python and `pipx` are already available:

```shell
pipx install https://github.com/nikmedoed/toGPT/archive/refs/heads/main.zip
```

For example, install `pipx` through the system package manager:

```powershell
# Windows
winget install Python.Pipx
pipx ensurepath
```

```shell
# macOS
brew install pipx
pipx ensurepath

# Ubuntu/Debian
sudo apt install pipx
pipx ensurepath
```

Open a new terminal after `ensurepath`.

Update or remove the `pipx` installation with:

```shell
pipx install --force https://github.com/nikmedoed/toGPT/archive/refs/heads/main.zip
pipx uninstall togpt
```

For local development, run this from a checkout:

```shell
uv tool install --editable .
```

### Linux clipboard support

Linux needs a clipboard command supplied by the desktop environment. Install
one of these if `togpt` reports that no clipboard backend is available:

```shell
# Wayland (Ubuntu/Debian)
sudo apt install wl-clipboard

# X11 (Ubuntu/Debian)
sudo apt install xclip
```

On Fedora use `sudo dnf install wl-clipboard` or `sudo dnf install xclip`; on
Arch use `sudo pacman -S wl-clipboard` or `sudo pacman -S xclip`.

For SSH sessions, containers, CI, or machines without a graphical clipboard,
use `--stdout` and redirect or pipe the generated context instead.

## Usage

### Desktop window on Windows

From a local checkout, install the GUI extra and add a shortcut to the current
user's Start menu. The GUI uses Tk, which is included in standard Windows
Python distributions.

```powershell
uv tool install --editable ".[gui]"
uv tool update-shell
```

Open a new PowerShell window in the checkout and run:

```powershell
.\install-start.ps1
```

Search for **toGPT** in Start, or run `togpt-gui`. To keep it in the pinned
section, right-click the Start result and choose **Pin to Start**. Select the
output mode, then drop files or folders onto the window or click the drop area
to open a file or folder picker. The result goes straight to the clipboard.
To remove the shortcut, delete
`toGPT.lnk` from `shell:Programs`.

### Command line

```text
togpt [OPTIONS] PATH [PATH ...]
```

Examples:

```shell
# Copy the current directory tree and its file contents
togpt .

# Copy only the tree
togpt --structure ./project

# Copy only the contents of selected files
togpt --content file1.py file2.js

# Print instead of copying (works in SSH, containers, and CI)
togpt --stdout . > context.txt
```

Options:

- `-s`, `--structure`: copy only the directory tree.
- `-c`, `--content`: copy only file contents.
- `-h`, `--help`: show command help.
- `--version`: show the installed version.
- `--stdout`: print the result instead of accessing the clipboard.

The legacy mixed-case command `toGPT` is also installed. Prefer lowercase
`togpt`, which behaves consistently across case-sensitive and case-insensitive
systems.

## Excluded by default

Common generated or private directories and files are skipped, including
`.git`, `.venv`, `node_modules`, `__pycache__`, `build`, `dist`, and `target`.
