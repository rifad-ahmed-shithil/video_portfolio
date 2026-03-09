import tkinter as tk
from tkinter import filedialog
from tkinter import ttk
import vlc
import os
import cv2
from PIL import Image, ImageTk
from datetime import datetime

class AdvancedVideoPlayer:

    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Python Video Player")
        self.root.geometry("1000x650")
        self.root.configure(bg="#121212")

        self.instance = vlc.Instance()
        self.player = self.instance.media_player_new()

        self.video_path = None
        self.save_folder = os.getcwd()

        # ===== VIDEO PANEL =====
        self.video_panel = tk.Frame(root, bg="black")
        self.video_panel.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(self.video_panel, bg="black")
        self.canvas.pack(fill="both", expand=True)

        self.player.set_hwnd(self.canvas.winfo_id())

        # ===== CONTROLS =====
        controls = tk.Frame(root, bg="#1e1e1e")
        controls.pack(fill="x")

        tk.Button(controls, text="Open", command=self.open_video, bg="#333", fg="white").pack(side="left", padx=5)
        tk.Button(controls, text="⏪ 5s", command=lambda: self.skip(-5000)).pack(side="left")
        tk.Button(controls, text="⏩ 5s", command=lambda: self.skip(5000)).pack(side="left")

        self.play_btn = tk.Button(controls, text="Play", command=self.toggle_play, bg="green", fg="white")
        self.play_btn.pack(side="left", padx=5)

        tk.Button(controls, text="Capture", command=self.capture_frame).pack(side="left", padx=5)
        tk.Button(controls, text="Save Folder", command=self.choose_folder).pack(side="left")

        # Volume
        tk.Label(controls, text="🔊", bg="#1e1e1e", fg="white").pack(side="left")
        self.volume_slider = tk.Scale(controls, from_=0, to=100,
                                       orient="horizontal",
                                       command=self.set_volume,
                                       bg="#1e1e1e", fg="white",
                                       highlightthickness=0)
        self.volume_slider.set(80)
        self.volume_slider.pack(side="left")

        # Time label
        self.time_label = tk.Label(controls, text="00:00 / 00:00",
                                   bg="#1e1e1e", fg="white")
        self.time_label.pack(side="right", padx=10)

        # Progress Bar
        self.progress = ttk.Scale(root, from_=0, to=100,
                                  orient="horizontal",
                                  command=self.seek_video)
        self.progress.pack(fill="x")

        self.update_time()

    # ==========================

    def open_video(self):
        self.video_path = filedialog.askopenfilename(
            filetypes=[("Video Files", "*.mp4 *.avi *.mkv *.mov")]
        )

        if self.video_path:
            media = self.instance.media_new(self.video_path)
            self.player.set_media(media)
            self.player.play()

            self.root.after(1000, self.show_thumbnail)

    def show_thumbnail(self):
        cap = cv2.VideoCapture(self.video_path)
        ret, frame = cap.read()
        if ret:
            frame = cv2.resize(frame, (200, 120))
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame)
            img.show()   # Shows thumbnail preview
        cap.release()

    def toggle_play(self):
        if self.player.is_playing():
            self.player.pause()
            self.play_btn.config(text="Play", bg="green")
        else:
            self.player.play()
            self.play_btn.config(text="Pause", bg="red")

    def skip(self, ms):
        current = self.player.get_time()
        self.player.set_time(current + ms)

    def set_volume(self, val):
        self.player.audio_set_volume(int(val))

    def seek_video(self, val):
        length = self.player.get_length()
        self.player.set_time(int(float(val) * length / 100))

    def capture_frame(self):
        if self.video_path:
            os.makedirs(self.save_folder, exist_ok=True)
            filename = os.path.join(
                self.save_folder,
                f"capture_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            )
            self.player.video_take_snapshot(0, filename, 0, 0)
            print("Saved:", filename)

    def choose_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.save_folder = folder

    def format_time(self, ms):
        seconds = int(ms / 1000)
        mins = seconds // 60
        secs = seconds % 60
        return f"{mins:02}:{secs:02}"

    def update_time(self):
        if self.player:
            length = self.player.get_length()
            current = self.player.get_time()

            if length > 0:
                self.progress.set(current / length * 100)
                self.time_label.config(
                    text=f"{self.format_time(current)} / {self.format_time(length)}"
                )

        self.root.after(500, self.update_time)


# RUN
root = tk.Tk()
app = AdvancedVideoPlayer(root)
root.mainloop()
