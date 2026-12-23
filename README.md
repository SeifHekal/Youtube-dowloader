# YouTube Downloader CLI

A terminal-based YouTube video and playlist downloader built with Python, `yt-dlp`, and `rich`.

## Features

- **Single Videos & Playlists**: Automatically detects whether a URL is a single video or a playlist and organizes playlist downloads into a subfolder named after the playlist.
- **Format Selection**:
  - **MP4 (Video)** — Best available, 1080p, or 720p max resolution
  - **MP3 (Audio)** — Extracted at 192 kbps using FFmpeg
- **Interactive Folder Picker**: Opens a native OS directory dialog (falls back to manual CLI path input if no GUI is available).
- **Live Progress UI**: Styled terminal interface with spinner, progress bar, download size, transfer speed, and ETA via `rich`.
- **Portable Packaging**: Bundled FFmpeg/FFprobe support when built as a standalone executable with PyInstaller.

## Requirements

- Python 3.x
- [FFmpeg](https://ffmpeg.org/) installed on `PATH` (required for merging MP4 streams and extracting MP3 audio; bundled automatically inside the packaged `.exe`)
- Dependencies in `requirements.txt`:
  - `yt-dlp>=2025.1.1`
  - `rich>=13.7.0`
  - `pyinstaller>=6.4.0` (only needed for building the executable)

## Running from Source

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python ytp-downloader.py
```

## Building the Standalone Executable

Update the `ffmpeg_bin` path in `YouTubeDownloader.spec` to point to your local FFmpeg `bin` directory (`ffmpeg.exe` and `ffprobe.exe`), then run:

```bash
pyinstaller --noconfirm --clean YouTubeDownloader.spec
```

The standalone executable is written to `dist\YouTubeDownloader.exe`.

## Downloads

Pre-built Windows executables are available on the [Releases](https://github.com/SeifHekal/Youtube-dowloader/releases) page.
