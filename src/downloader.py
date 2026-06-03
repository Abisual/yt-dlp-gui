import os
import sys
import shutil

from yt_dlp import YoutubeDL


def get_ffmpeg_path():
    if hasattr(sys, '_MEIPASS'):
        bundled = os.path.join(sys._MEIPASS, "ffmpeg")
        if os.path.exists(os.path.join(bundled, "ffmpeg.exe")):
            return bundled

    local = os.path.join(os.path.dirname(__file__), "ffmpeg")
    if os.path.exists(os.path.join(local, "ffmpeg.exe")):
        return local

    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return os.path.dirname(system_ffmpeg)

    return None


def download_video(url, path, format_id, mode, log_callback, progress_callback):
    ffmpeg_path = get_ffmpeg_path()

    if not ffmpeg_path:
        log_callback("❌ FFmpeg not found!\n")
        log_callback("👉 To install it automatically run:\n")
        log_callback("   winget install ffmpeg\n")
        log_callback("👉 Then restart the app\n")
        return

    ydl_opts = {
        'outtmpl': f'{path}/%(title)s.%(ext)s',
        'progress_hooks': [lambda d: progress_hook(d, progress_callback)],
        'logger': Logger(log_callback),
        'ffmpeg_location': ffmpeg_path,
        'merge_output_format': 'mp4',
    }

    if mode == "audio":
        ydl_opts.update({
            'format': 'bestaudio[ext=m4a]/bestaudio',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
            }]
        })

    elif mode == "video_only":
        ydl_opts['format'] = format_id

    else:
        ydl_opts['format'] = f"{format_id}+bestaudio[ext=m4a]/bestaudio"

    try:
        with YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        log_callback("✅ Download completed\n")
    except Exception as e:
        log_callback(f"❌ Error: {e}\n")


def fetch_info(url, log_callback, formats_callback=None):
    ydl_opts = {
        'quiet': True,
        'skip_download': True
    }

    try:
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        title = info.get("title", "Unknown")
        duration = info.get("duration", 0)

        log_callback(f"📹 Title: {title}\n")
        log_callback(f"⏱ Duration: {duration} sec\n")

        formats = info.get("formats", [])

        format_list = []

        for f in formats:
            height = f.get("height")
            ext = f.get("ext")
            format_id = f.get("format_id")

            if height and ext in ("mp4", "webm"):
                label = f"{height}p ({ext})"
                format_list.append((label, format_id))

        unique = {}
        for label, fid in format_list:
            if label not in unique:
                unique[label] = fid

        sorted_formats = sorted(
            unique.items(),
            key=lambda x: int(x[0].split("p")[0])
        )

        labels = [item[0] for item in sorted_formats]
        mapping = dict(sorted_formats)

        if labels:
            log_callback(f"🎯 Available formats: {', '.join(labels)}\n")

            if formats_callback:
                formats_callback(labels, mapping)

    except Exception as e:
        log_callback(f"❌ Invalid URL: {e}\n")


def progress_hook(d, callback):
    if d['status'] == 'downloading':
        percent = d.get('_percent_str', '0%')
        callback(percent)
    elif d['status'] == 'finished':
        callback("100%")


class Logger:
    def __init__(self, callback):
        self.callback = callback

    def debug(self, msg):
        self.callback(msg + "\n")

    def warning(self, msg):
        self.callback("⚠️ " + msg + "\n")

    def error(self, msg):
        self.callback("❌ " + msg + "\n")
