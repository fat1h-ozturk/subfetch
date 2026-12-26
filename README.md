# subfetch 🎬

[![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)

**subfetch** is a smart command-line (CLI) tool focused on **synchronized Turkish subtitles** for movies and TV shows, combining embedded subtitle extraction, **TurkceAltyazi.org**, and global subtitle pools (**Subliminal / OpenSubtitles / BSPlayer / Podnapisi**).

It resolves IMDb IDs and analyzes video filenames, parent folder context, and stream metadata (`FPS`, `1080p`, `x265`, `Joy`, `PSA`, `FLUX`, `RARBG`, etc.) to score candidates by release group and frame rate, automatically picking the best synchronized subtitle and converting every file to clean **UTF-8** with automatic mojibake repair.

---

## 🎯 Why subfetch?

| Feature | Subliminal / Other Tools | **subfetch (v0.4.0)** |
| :--- | :---: | :---: |
| **Embedded Subtitle Extraction** | ❌ None | **Yes (Extracts internal Turkish tracks from MKV/MP4 to `.srt`)** |
| **Smart IMDb ID Lookup** | ❌ Title-only search | **Yes (Exact IMDb ID cross-matching)** |
| **TurkceAltyazi.org Support** | ❌ None | **Yes (Direct & Free)** |
| **Multi-Provider Pool** | ⚠️ Manual per-provider setup | **Yes (Embedded + TurkceAltyazi + OpenSubtitles + BSPlayer + Podnapisi)** |
| **Turkish Subtitle Focus** | ⚠️ Global (TR translations often missing) | **100% Turkish-Focused** |
| **Synchronization Engine** | ⚪ Hash / Basic Matching Only | **Advanced Scoring Engine (HDTV Penalty, P2P Re-Encode Matching, Real FPS)** |
| **Character Encoding** | ⚠️ Frequent broken characters (`ş, ğ, ı`) | **Automatic Clean UTF-8 & Mojibake Repair** |
| **Folder & Stream Analysis** | ⚪ Filename only | **Parent Directory Context + `pymediainfo` Real FPS Detection** |
| **Archive (`.zip`) Handling** | ⚠️ Sometimes requires manual extraction | **Automatic Extraction & Renaming** |
| **CLI Experience (UX)** | ⚪ Plain terminal output | **Rich Colored Tables & Interactive Selection Menu** |

---

## 📦 Installation

Make sure you have Python 3.9 or newer installed on your system.

### 🪟 Windows Installation

#### Method 1: Install with `pipx` (Isolated & Cleanest)
`pipx` installs CLI tools in their own isolated environments without affecting other system Python packages:

```powershell
# 1. Install pipx and add it to PATH (if not already installed)
python -m pip install --user pipx
pipx ensurepath

# (Close and reopen your terminal, then clone the repository and install:)
git clone https://github.com/fat1h-ozturk/subfetch.git
cd subfetch
pipx install .
```
*(Alternatively, you can install directly without cloning in a single command: `pipx install git+https://github.com/fat1h-ozturk/subfetch.git`)*

#### Method 2: Install with Standard `pip` (Quick & Practical)
Open your terminal (PowerShell or CMD) and install the project:

```powershell
# 1. Clone the repository
git clone https://github.com/fat1h-ozturk/subfetch.git
cd subfetch

# 2. Install as a global CLI tool
python -m pip install -e .
```
> [!TIP]
> Once installation is complete, you can run `subfetch` directly from anywhere on your machine without activating a virtual environment.

---

### 🐧 Linux (Ubuntu / Debian / Arch / Fedora) Installation

On modern Linux distributions (PEP 668 - Externally Managed Environment), the cleanest way to run CLI tools is via **`pipx`** or a user-level (`--user`) installation:

#### Method A: Install with `pipx` (Cleanest)
```bash
# Ubuntu / Debian
sudo apt update && sudo apt install -y python3-pip pipx git
pipx ensurepath

# Arch Linux
sudo pacman -S python-pipx git
pipx ensurepath

# Clone the repository and install
git clone https://github.com/fat1h-ozturk/subfetch.git
cd subfetch
pipx install .
```

#### Method B: Install with Standard `pip`
```bash
git clone https://github.com/fat1h-ozturk/subfetch.git
cd subfetch

# Install into your user environment
python3 -m pip install --user -e .
```
*(If `~/.local/bin` is not in your PATH, add `export PATH="$HOME/.local/bin:$PATH"` to your shell profile.)*

---

### 🔄 Updating

When a new release or update is available, you can upgrade using the commands below:

#### 1. If installed with `pipx`:
```bash
# If installed directly from the repository:
pipx install --force git+https://github.com/fat1h-ozturk/subfetch.git

# If installed from a local clone:
cd subfetch
git pull
pipx install --force .
```

#### 2. If installed with standard `pip` (`-e .`):
Because the package is installed in editable mode, you only need to pull the latest changes:
```bash
cd subfetch
git pull
```
*(If new dependencies were added, run `pip install -e .`)*

---

## 🚀 Usage

Open a terminal and navigate to the directory containing your movies or TV shows:

### 1. Scan All Videos in the Current Directory (Subliminal-Style)
Scans all video files in the folder and downloads missing Turkish subtitles:
```bash
subfetch .
# or
subfetch download .
```
*(Note: Even without `.`, the current directory is scanned by default: `subfetch`)*

### 2. Automatic Mode (`-a` / `--auto`)
Automatically selects and downloads the highest-scoring (best-matching) subtitle without prompting:
```bash
subfetch download . -a
```

### 3. Recursive Directory Scan (`-r` / `--recursive`)
Scans nested subdirectories as well (ideal for TV show libraries like `Show/Season 1/...`):
```bash
subfetch download . -a -r
```

### 4. Download for a Single Video File
```bash
# With interactive selection menu
subfetch download "Severance.S02E01.1080p.WEB.H264-FLUX.mkv"

# Automatically download the best match
subfetch download "Inception.2010.1080p.BluRay.x264-REFiNED.mkv" -a
```

### 5. Scan a Specific Directory
```bash
subfetch download "D:\Movies" -a
# On Linux:
subfetch download "/media/hdd/movies" -a
```

---

## ⚙️ Parameters & Options

| Parameter | Shortcut | Description |
| :--- | :---: | :--- |
| `target` | *(Argument)* | Folder, file path, or movie title to scan. (Default: `.`) |
| `--auto` | `-a` | Automatically downloads the highest-scoring match without prompting. |
| `--recursive` | `-r` | Scans subdirectories recursively when a folder is provided. |
| `--force` | `-f` | Re-downloads and overwrites subtitles even if one already exists. |
| `--no-suffix` | | Saves directly as `video.srt` instead of `video.tr.srt`. |
| `--help` | | Displays the help message and usage details. |

---

## 🔑 OpenSubtitles Support (Optional)

TurkceAltyazi.org works out of the box with no API key or account required.

If you would like to enable **OpenSubtitles.com** v3 REST API as an additional provider, get a free API key from [OpenSubtitles.com](https://www.opensubtitles.com) and set it as an environment variable:

```bash
# Linux / macOS (Bash / Zsh):
export OPENSUBTITLES_API_KEY="your-api-key"

# Windows (PowerShell):
$env:OPENSUBTITLES_API_KEY="your-api-key"

# Windows (CMD):
set OPENSUBTITLES_API_KEY=your-api-key
```

---

## 🛠 Contributing

1. Fork this repository.
2. Create a feature branch (`git checkout -b feature/new-feature`).
3. Commit your changes (`git commit -m 'feat: Add new feature'`).
4. Push your branch (`git push origin feature/new-feature`).
5. Open a Pull Request (PR).
