import os
import sys
from pathlib import Path
import tkinter as tk
from tkinter import filedialog
import yt_dlp
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.progress import (
    Progress, SpinnerColumn, TextColumn, BarColumn, 
    DownloadColumn, TransferSpeedColumn, TimeRemainingColumn
)

for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, 'reconfigure'):
        stream.reconfigure(encoding='utf-8', errors='replace')

console = Console()

def get_bundled_ffmpeg_location():
    """Returns the bundled FFmpeg directory when running as a packaged app."""
    bundle_dir = getattr(sys, '_MEIPASS', None)
    if not bundle_dir:
        return None

    ffmpeg_dir = Path(bundle_dir) / 'ffmpeg'
    return str(ffmpeg_dir) if ffmpeg_dir.is_dir() else None

def get_default_download_dir():
    return str(Path.home() / "Downloads")

def select_destination_folder(initial_dir):
    """Opens a native OS folder picker window while hiding the root Tk window."""
    try:
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)  # Bring window to front
        
        folder_selected = filedialog.askdirectory(
            title="Select Destination Directory",
            initialdir=initial_dir
        )
        root.destroy()
        
        # If user cancels the file picker, fall back to default
        return folder_selected if folder_selected else initial_dir
    except Exception:
        # Fallback to manual input if no GUI display server is detected
        return Prompt.ask(
            "\n[bold cyan]📁 Enter download directory[/]", 
            default=initial_dir
        )

def get_metadata(url):
    """Fetches video or playlist metadata quickly without processing all videos."""
    ydl_opts = {'quiet': True, 'no_warnings': True, 'extract_flat': 'in_playlist'}
    with console.status("[bold cyan]Analyzing URL...", spinner="dots"):
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                return ydl.extract_info(url, download=False)
        except Exception as e:
            console.print(f"[bold red]Error fetching info:[/] {e}")
            sys.exit(1)

def main():
    console.clear()
    console.print(Panel.fit("[bold magenta]⚡ YouTube Downloader CLI ⚡[/]", border_style="cyan"))

    url = Prompt.ask("[bold cyan]🔗 Enter YouTube URL (Video or Playlist)[/]").strip()
    if not url:
        return

    info = get_metadata(url)
    
    is_playlist = info.get('_type') == 'playlist'
    
    if is_playlist:
        title = info.get('title', 'Unknown Playlist')
        count = info.get('playlist_count') or len(info.get('entries', []))
        console.print(f"\n[bold green]📌 Found Playlist:[/] {title} ({count} videos)\n")
    else:
        title = info.get('title', 'Unknown Video')
        console.print(f"\n[bold green]📌 Found Video:[/] {title}\n")

    console.print("[bold yellow]Available Formats:[/]")
    console.print("  [bold cyan]1.[/] 🎬 MP4 (Video)")
    console.print("  [bold cyan]2.[/] 🎵 MP3 (Audio)")
    choice = Prompt.ask("\n[bold cyan]Select format[/]", choices=["1", "2"], default="1")

    ydl_opts = {'quiet': True, 'no_warnings': True}
    ffmpeg_location = get_bundled_ffmpeg_location()
    if ffmpeg_location:
        ydl_opts['ffmpeg_location'] = ffmpeg_location
    
    if choice == '1':
        console.print("\n[bold yellow]Select Maximum Video Quality:[/]")
        console.print("  [bold cyan]1.[/] Best Available")
        console.print("  [bold cyan]2.[/] 1080p")
        console.print("  [bold cyan]3.[/] 720p")
        res_choice = Prompt.ask("[bold cyan]Choice[/]", choices=["1", "2", "3"], default="1")
        
        if res_choice == "1":
            ydl_opts['format'] = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
        elif res_choice == "2":
            ydl_opts['format'] = 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best'
        elif res_choice == "3":
            ydl_opts['format'] = 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best'
            
        ydl_opts['merge_output_format'] = 'mp4'

    elif choice == '2':
        ydl_opts['format'] = 'bestaudio/best'
        ydl_opts['postprocessors'] = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }]

    # Launch Native File Explorer Dialog
    console.print("\n[bold yellow]📂 Opening file picker to select download destination...[/]")
    default_dir = get_default_download_dir()
    download_path = select_destination_folder(default_dir)
    
    Path(download_path).mkdir(parents=True, exist_ok=True)
    console.print(f"[bold green]Selected folder:[/] {download_path}")

    if is_playlist:
        ydl_opts['noplaylist'] = False
        if choice == '1':
            filename = '%(playlist_index)s - %(title)s [%(height)sp].%(ext)s'
        else:
            filename = '%(playlist_index)s - %(title)s.%(ext)s'
        ydl_opts['outtmpl'] = os.path.join(download_path, '%(playlist_title)s', filename)
    else:
        ydl_opts['noplaylist'] = True
        if choice == '1':
            filename = '%(title)s [%(height)sp].%(ext)s'
        else:
            filename = '%(title)s.%(ext)s'
        ydl_opts['outtmpl'] = os.path.join(download_path, filename)

    console.print(f"\n[bold blue]⬇️  Downloading to:[/bold blue] {download_path}")
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=40, style="cyan", complete_style="green"),
        "[progress.percentage]{task.percentage:>3.1f}%",
        "•",
        DownloadColumn(),
        "•",
        TransferSpeedColumn(),
        "•",
        TimeRemainingColumn(),
        console=console,
    ) as progress:
        
        task_id = progress.add_task("[cyan]Starting...", total=None)
        current_video_id = None

        def progress_hook(d):
            nonlocal current_video_id
            
            info = d.get('info_dict', {})
            vid_id = info.get('id')
            p_index = info.get('playlist_index')
            p_count = info.get('playlist_count')
            
            if vid_id and vid_id != current_video_id:
                current_video_id = vid_id
                progress.reset(task_id)

            if d['status'] == 'downloading':
                total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
                downloaded = d.get('downloaded_bytes', 0)
                
                if p_index and p_count:
                    desc = f"[cyan]({p_index}/{p_count}) Downloading..."
                else:
                    desc = f"[cyan]Downloading..."
                    
                if total:
                    progress.update(task_id, description=desc, completed=downloaded, total=total)
                else:
                    progress.update(task_id, description=desc, completed=downloaded)
                    
            elif d['status'] == 'finished':
                progress.update(task_id, description="[bold green]Processing...", completed=100, total=100)

        ydl_opts['progress_hooks'] = [progress_hook]

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            progress.update(task_id, description="[bold green]✨ All Downloads Complete![/]", completed=100)
        except Exception as e:
            console.print(f"\n[bold red]❌ An error occurred:[/] {e}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[bold red]Canceled by user.[/]")
        sys.exit(0)