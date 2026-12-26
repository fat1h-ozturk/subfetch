# subfetch 🎬

[![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)

**subfetch** is a smart **multi-language** command-line (CLI) tool for downloading synchronized subtitles for movies and TV shows. It defaults to **English (`en`)**, offers first-class **Turkish (`tr`)** support (including **TurkceAltyazi.org** and UTF-8/mojibake repair), and supports any ISO 639-1 language via `-l` / `--lang` by combining embedded subtitle extraction with global subtitle pools (**OpenSubtitles / Podnapisi / BSPlayer / Subliminal**).

It resolves IMDb IDs and analyzes video filenames, parent folder context, and stream metadata (`FPS`, `1080p`, `x265`, `Joy`, `PSA`, `FLUX`, `RARBG`, etc.) to score candidates by release group and frame rate, automatically picking the best synchronized subtitle and converting every file to clean **UTF-8** with automatic mojibake repair.

---

## 🎯 Why subfetch?

| Feature | Subliminal / Other Tools | **subfetch (v0.4.0)** |
| :--- | :---: | :---: |
| **Multi-Language Support** | ⚠️ Varying provider coverage | **Yes (Defaults to English `en`, any ISO 639-1 via `-l`, first-class Turkish `tr`)** |
| **Embedded Subtitle Extraction** | ❌ None | **Yes (Extracts internal matching language tracks from MKV/MP4 to `.srt`)** |
| **Smart IMDb ID Lookup** | ❌ Title-only search | **Yes (Exact IMDb ID cross-matching)** |
| **TurkceAltyazi.org Support** | ❌ None | **Yes (Direct & Free for Turkish `tr`)** |
| **Multi-Provider Pool** | ⚠️ Manual per-provider setup | **Yes (Embedded + OpenSubtitles + Podnapisi + BSPlayer + TurkceAltyazi)** |
| **Synchronization Engine** | ⚪ Hash / Basic Matching Only | **Advanced Scoring Engine (HDTV Penalty, P2P Re-Encode Matching, Real FPS)** |
| **Character Encoding** | ⚠️ Frequent broken characters (`ş, ğ, ı`, diacritics) | **Automatic Clean UTF-8 & Mojibake Repair** |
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

### 1. Scan All Videos in the Current Directory (Default: English)
Scans all video files in the folder and downloads missing English (`en`) subtitles by default:
```bash
subfetch .
# or
subfetch download .
```
*(Note: Even without `.`, the current directory is scanned by default: `subfetch`)*

### 2. Automatic Mode (`-a` / `--auto`)
Automatically selects and downloads the highest-scoring (best-matching) English subtitle without prompting:
```bash
subfetch download . -a
```

### 3. Choosing a Language (`-l` / `--lang`)
Specify any ISO 639-1 language code (e.g. `en`, `tr`, `de`, `fr`, `es`):
```bash
# Download Turkish subtitles (uses Embedded + TurkceAltyazi.org + global providers)
subfetch download . -l tr -a

# Download English subtitles for a single movie
subfetch download "Inception.2010.mkv" -l en -a

# Download German subtitles recursively across subdirectories
subfetch download . -l de -a -r
```

### 4. Recursive Directory Scan (`-r` / `--recursive`)
Scans nested subdirectories as well (ideal for TV show libraries like `Show/Season 1/...`):
```bash
subfetch download . -a -r
```

### 5. Download for a Single Video File
```bash
# With interactive selection menu
subfetch download "Severance.S02E01.1080p.WEB.H264-FLUX.mkv"

# Automatically download the best match
subfetch download "Inception.2010.1080p.BluRay.x264-REFiNED.mkv" -a
```

### 6. Scan a Specific Directory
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
| `--lang` | `-l` | Subtitle language as an ISO 639-1 code (Default: `en`, e.g. `en`, `tr`, `de`, `fr`, `es`). |
| `--auto` | `-a` | Automatically downloads the highest-scoring match without prompting. |
| `--recursive` | `-r` | Scans subdirectories recursively when a folder is provided. |
| `--force` | `-f` | Re-downloads and overwrites subtitles even if one already exists. |
| `--no-suffix` | | Saves directly as `video.srt` instead of `video.<lang>.srt`. |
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
