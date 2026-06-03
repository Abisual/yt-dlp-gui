import customtkinter as ctk
from tkinter import filedialog
from downloader import download_video, fetch_info
from utils import run_in_thread
from config import load_config, save_config

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class YtDlpGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("YT-DLP GUI")
        self.root.geometry("720x620")

        bg_color = "#1e1e1e"
        card_color = "#2b2b2b"

        self.config = load_config()
        self.format_map = {}

        self.main = ctk.CTkFrame(root, fg_color=bg_color)
        self.main.pack(fill="both", expand=True)

        url_card = ctk.CTkFrame(self.main, fg_color=card_color, corner_radius=8)
        url_card.pack(fill="x", padx=20, pady=(15, 10))

        ctk.CTkLabel(url_card, text="Video URL").pack(anchor="w", padx=10, pady=(10, 5))

        url_frame = ctk.CTkFrame(url_card, fg_color=card_color)
        url_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.url_entry = ctk.CTkTextbox(url_frame, height=60)
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(5, 5))

        ctk.CTkButton(url_frame, text="✖", width=35, command=self.clear_url).pack(side="right")

        btn_frame = ctk.CTkFrame(url_card, fg_color=card_color)
        btn_frame.pack(anchor="w", padx=10, pady=(0, 10))

        ctk.CTkButton(btn_frame, text="Paste", command=self.paste).pack(side="left")
        ctk.CTkButton(btn_frame, text="Find Video", command=self.check_video).pack(side="left", padx=8)

        path_card = ctk.CTkFrame(self.main, fg_color=card_color, corner_radius=8)
        path_card.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(path_card, text="Download Folder").pack(anchor="w", padx=10, pady=(10, 5))

        path_frame = ctk.CTkFrame(path_card, fg_color=card_color)
        path_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.path_entry = ctk.CTkEntry(path_frame)
        self.path_entry.insert(0, self.config["download_path"])
        self.path_entry.pack(side="left", fill="x", expand=True, padx=(5, 5))

        ctk.CTkButton(path_frame, text="Browse", command=self.browse).pack(side="right")

        settings_card = ctk.CTkFrame(self.main, fg_color=card_color, corner_radius=8)
        settings_card.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(settings_card, text="Format").pack(anchor="w", padx=10, pady=(10, 5))

        self.format_box = ctk.CTkComboBox(
            settings_card,
            values=[],
            state="readonly"
        )
        self.format_box.pack(fill="x", padx=10)

        self.format_box.bind("<Button-1>", lambda e: self.format_box._open_dropdown_menu())

        ctk.CTkLabel(settings_card, text="Mode").pack(anchor="w", padx=10, pady=(10, 5))

        self.mode = ctk.StringVar(value=self.config["mode"])

        mode_frame = ctk.CTkFrame(settings_card, fg_color=card_color)
        mode_frame.pack(anchor="w", padx=10, pady=(0, 10))

        ctk.CTkRadioButton(mode_frame, text="Video + Audio", variable=self.mode, value="video").pack(side="left")
        ctk.CTkRadioButton(mode_frame, text="Video only", variable=self.mode, value="video_only").pack(side="left", padx=15)
        ctk.CTkRadioButton(mode_frame, text="Audio only", variable=self.mode, value="audio").pack(side="left")

        self.progress = ctk.CTkProgressBar(self.main)
        self.progress.set(0)
        self.progress.pack(fill="x", padx=20, pady=10)

        self.log_text = ctk.CTkTextbox(self.main, height=90)
        self.log_text.pack(fill="x", padx=20, pady=(0, 5))

        btn_container = ctk.CTkFrame(self.main, fg_color="transparent")
        btn_container.pack(fill="x", padx=20, pady=(5, 10))

        self.download_btn = ctk.CTkButton(
            btn_container,
            text="Download",
            height=45,
            command=self.start_download
        )
        self.download_btn.pack(fill="x")

        self.download_btn.configure(state="disabled")

    def get_url(self):
        return self.url_entry.get("1.0", "end").strip()

    def clear_url(self):
        self.url_entry.delete("1.0", "end")

    def paste(self):
        try:
            text = self.root.clipboard_get()
            self.clear_url()
            self.url_entry.insert("1.0", text)
        except Exception as e:
            self.log(f"Clipboard error: {e}\n")

    def browse(self):
        folder = filedialog.askdirectory()
        self.path_entry.delete(0, "end")
        self.path_entry.insert(0, folder)

    def log(self, text):
        self.log_text.insert("end", text)
        self.log_text.see("end")

    def update_progress(self, percent_str):
        try:
            percent = float(percent_str.replace('%', '').strip()) / 100
            self.progress.set(percent)
        except:
            pass

    def update_formats(self, labels, mapping):
        def update():
            self.format_map = mapping
            self.format_box.configure(values=labels)

            if labels:
                self.format_box.set(labels[-1])
                self.download_btn.configure(state="normal")

        self.root.after(0, update)

    def check_video(self):
        url = self.get_url()

        if not url:
            self.log("❌ URL is empty\n")
            return

        self.download_btn.configure(state="disabled")
        self.log("🔍 Fetching video info...\n")

        run_in_thread(
            fetch_info,
            url,
            self.log,
            self.update_formats
        )

    def start_download(self):
        url = self.get_url()
        path = self.path_entry.get()
        mode = self.mode.get()

        selected = self.format_box.get()
        format_id = self.format_map.get(selected)

        if mode != "audio" and not format_id:
            self.log("❌ No format selected\n")
            return

        save_config({
            "download_path": path,
            "mode": mode
        })

        self.progress.set(0)
        self.log("🚀 Starting download...\n")

        run_in_thread(
            download_video,
            url,
            path,
            format_id,
            mode,
            self.log,
            self.update_progress
        )
