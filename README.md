# YT-DLP GUI

A desktop GUI wrapper around [yt-dlp](https://github.com/yt-dlp/yt-dlp) for downloading videos and audio from supported sites (YouTube and others). Built with Python and [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter).

## Features

- Dark-themed desktop interface
- Paste or type a video URL, then **Find Video** to load metadata and available formats
- Choose resolution/format from a dropdown (mp4/webm, sorted by height)
- Download modes:
  - **Video + Audio** — merges selected video with best audio into MP4
  - **Video only** — downloads the selected stream without merging audio
  - **Audio only** — extracts audio and converts to MP3
- Progress bar and live log output
- Persists download folder and mode in `config.json`
- Background downloads via worker threads (UI stays responsive)

## Requirements

- **Python 3.10+** (3.11+ recommended)
- **FFmpeg** — required for merging streams and audio extraction. The app looks for FFmpeg in this order:
  1. Bundled `src/ffmpeg/` (when running from source or packaged with PyInstaller)
  2. FFmpeg on your system `PATH`

On Windows, if FFmpeg is missing, the app suggests:

```powershell
winget install ffmpeg
```

Then restart the application.

## Project structure

```
yt-dlp-gui/
├── README.md
├── requirements.txt
├── .gitignore
└── src/
    ├── main.py          # Entry point
    ├── gui.py           # CustomTkinter UI
    ├── downloader.py    # yt-dlp integration, FFmpeg discovery
    ├── config.py        # Load/save user settings
    ├── utils.py         # Thread helper for async work
    ├── config.json      # User settings (created/updated at runtime; gitignored)
    └── ffmpeg/          # Optional local FFmpeg binaries (gitignored)
```

| Module | Role |
|--------|------|
| `main.py` | Starts the app with dark appearance mode |
| `gui.py` | URL input, folder picker, format/mode controls, progress and log |
| `downloader.py` | `fetch_info()`, `download_video()`, progress hooks, custom logger |
| `config.py` | JSON config: `download_path`, `mode` |
| `utils.py` | `run_in_thread()` for non-blocking network/download work |

## Installation

1. Clone the repository:

```bash
git clone <your-repo-url>
cd yt-dlp-gui
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. *(Optional)* Place `ffmpeg` and `ffprobe` in `src/ffmpeg/` so downloads work without a system-wide install. On Windows, use `ffmpeg.exe` and `ffprobe.exe`. This folder is gitignored because binaries are large.

5. Ensure FFmpeg is available (bundled path or `PATH`). Verify:

```bash
ffmpeg -version
```

## Usage

Run the app from the `src` directory (config is read/written as `config.json` in the current working directory):

```bash
cd src
python main.py
```

### Workflow

1. Paste or enter a video URL.
2. Click **Find Video** — title, duration, and formats appear in the log; the format dropdown is filled.
3. Set **Download Folder** (Browse or type a path).
4. Pick **Format** and **Mode**.
5. Click **Download** — progress updates in the bar; messages stream in the log.

Settings (`download_path`, `mode`) are saved when you start a download.

### Download modes (technical)

| Mode | yt-dlp behavior |
|------|-----------------|
| Video + Audio | `format_id+bestaudio[ext=m4a]/bestaudio`, merge to MP4 |
| Video only | Selected `format_id` only |
| Audio only | Best audio → FFmpeg extract → MP3 |

Output template: `{download_path}/%(title)s.%(ext)s`

## Configuration

`config.json` in the working directory (typically `src/` when you run the app):

```json
{
    "download_path": "C:/Users/You/Downloads",
    "mode": "video"
}
```

| Field | Values | Description |
|-------|--------|-------------|
| `download_path` | Directory path | Default save location |
| `mode` | `video`, `video_only`, `audio` | Last selected download mode |

The file is auto-created on first run if missing. Default `download_path` may be empty until you choose a folder.

## Building a standalone executable (optional)

The code supports [PyInstaller](https://pyinstaller.org/) via `sys._MEIPASS` and a bundled `ffmpeg` folder inside the executable. Example (install PyInstaller separately):

```bash
pip install pyinstaller
cd src
pyinstaller --onefile --windowed --add-data "ffmpeg;ffmpeg" main.py
```

Adjust paths and data files for your OS. You are responsible for licensing and redistributing FFmpeg if you ship binaries.

## Limitations

- Format list is built from streams with a known height and `mp4` or `webm` extension; some site-specific formats may not appear.
- GUI updates from background threads use `root.after()` for thread safety.
- Site availability and format options depend on yt-dlp and the target site; keep yt-dlp updated for best compatibility.

## Updating yt-dlp

```bash
pip install -U yt-dlp
```

## License

This project is a thin GUI over yt-dlp. Respect the terms of service of sites you download from and comply with applicable copyright law in your jurisdiction. yt-dlp is licensed under [Unlicense](https://github.com/yt-dlp/yt-dlp/blob/master/LICENSE); CustomTkinter has its own license — see their repositories.

## Acknowledgments

- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)
- [FFmpeg](https://ffmpeg.org/)
