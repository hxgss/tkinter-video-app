from tkinter import Tk, Button, Frame, BOTH, Toplevel, HORIZONTAL, Scale, filedialog

import vlc

import os

import threading

import time

import sys


def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """

    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, relative_path)


VIDEO_PATH = resource_path("sample.mp4")


class MainApp:
    def __init__(self, master):
        self.master = master

        master.title("Video Player")
        master.attributes('-fullscreen', True)
        master.bind("<Escape>", lambda event: master.destroy())

        self.frame = Frame(master, bg="#704ca0")
        self.frame.pack(expand=True, fill=BOTH)

        self.button = Button(
            self.frame,
            text="Open Video",
            font=("Open Sans", 24),
            bg="#8c4ae2",
            fg="white",
            padx=40,
            pady=20,
            command=self.open_video_player,
            relief="flat"
        )
        self.button.pack(expand=True)

    def open_video_player(self):
        video_path = filedialog.askopenfilename(
            title="Choose a video",
            initialdir=os.path.dirname(VIDEO_PATH),
            filetypes=[
                ("Video files", "*.mp4 *.mkv *.avi *.mov *.webm"),
                ("All files", "*.*"),
            ],
        )

        if video_path:
            VideoPlayer(self.master, video_path)


class VideoPlayer:
    def __init__(self, master, video_path):
        self.closed = False

        self.window = Toplevel(master)
        self.window.title("Video Player")
        self.window.attributes('-fullscreen', True)
        self.window.bind("<Escape>", lambda event: self.close_player())

        self.video_frame = Frame(self.window, bg="black")
        self.video_frame.pack(fill=BOTH, expand=True)

        # VLC player instance
        self.instance = vlc.Instance()
        self.player = self.instance.media_player_new()

        # Get the window handle for embedding
        self.window.update_idletasks()
        handle = self.video_frame.winfo_id()

        if os.name == "nt":  # Windows
            self.player.set_hwnd(handle)
        else:
            self.player.set_xwindow(handle)

        # Load and play the video
        media = self.instance.media_new(video_path)
        self.player.set_media(media)
        self.player.play()

        # Controls frame at the bottom
        self.controls_frame = Frame(self.window, bg="#222")
        self.controls_frame.pack(fill="x", side="bottom")

        # Play/Pause button
        self.is_paused = False

        self.play_pause_btn = Button(
            self.controls_frame, text="⏸", font=("Open Sans", 12),
            command=self.toggle_play_pause, bg="#222", fg="#704ca0",
            relief="flat", highlightbackground="#222", highlightcolor="#8c4ae2",
            highlightthickness=0, borderwidth=0, activebackground="#222", activeforeground="#8c4ae2",
            border=0
        )
        self.play_pause_btn.pack(side="left")

        # Volume control
        self.volume_scale = Scale(
            self.controls_frame, from_=0, to=100, orient=HORIZONTAL,
            command=self.set_volume, bg="#704ca0", fg="black", length=200, relief="flat",
            highlightbackground="#222", highlightcolor="#8c4ae2",
            highlightthickness=0, troughcolor="#222", sliderlength=20,
            sliderrelief="flat", activebackground="#8c4ae2"
        )
        self.volume_scale.set(100)
        self.volume_scale.pack(side="right")

        self.player.audio_set_volume(100)

        # Seeker (position slider)
        screen_width = self.window.winfo_screenwidth()

        self.seeker = Scale(
            self.controls_frame, from_=0, to=1000, orient=HORIZONTAL,
            length=screen_width, showvalue=0, bg="#704ca0", fg="black", relief="flat", activebackground="#8c4ae2",
            highlightbackground="#222", highlightcolor="#8c4ae2",
            highlightthickness=0, troughcolor="#222", sliderlength=20,
            sliderrelief="flat", borderwidth=0,
            command=self.seek_video
        )
        self.seeker.pack(side="top")

        self.seeker_dragging = False

        # Hide close button initially
        self.close_btn = Button(
            self.controls_frame, text="Close", font=("Open Sans", 64),
            command=self.close_player, bg="#3c004e", fg="white", relief="flat"
        )
        self.close_btn.pack(side="left", fill=BOTH, expand=True)
        self.close_btn.pack_forget()

        # Check for end of video
        self.events = self.player.event_manager()
        self.events.event_attach(vlc.EventType.MediaPlayerEndReached, self.on_video_end)

        # Start thread to update seeker
        self.update_seeker_thread = threading.Thread(target=self.update_seeker, daemon=True)
        self.update_seeker_thread.start()

        # Bind mouse events to detect dragging
        self.seeker.bind("<ButtonPress-1>", self.on_seeker_press)
        self.seeker.bind("<ButtonRelease-1>", self.on_seeker_release)

    def toggle_play_pause(self):
        if self.player.is_playing():
            self.player.pause()
            self.play_pause_btn.config(text="▶")
            self.is_paused = True
        else:
            self.player.play()
            self.play_pause_btn.config(text="⏸")
            self.is_paused = False

    def set_volume(self, val):
        self.player.audio_set_volume(int(val))

    def seek_video(self, val):
        if self.seeker_dragging:
            length = self.player.get_length()

            if length > 0:
                pos = int(val) / 1000.0
                self.player.set_position(pos)

    def on_seeker_press(self, event):
        self.seeker_dragging = True

    def on_seeker_release(self, event):
        self.seeker_dragging = False
        self.seek_video(self.seeker.get())

    def update_seeker(self):
        while not self.closed:
            if self.player is not None and not self.seeker_dragging:
                length = self.player.get_length()

                if length > 0:
                    pos = self.player.get_position()
                    self.seeker.set(int(pos * 1000))

            time.sleep(0.2)

    def on_video_end(self, event):
        self.closed = True

        self.play_pause_btn.destroy()
        self.volume_scale.destroy()
        self.seeker.destroy()

        self.close_btn.pack(side="left", fill=BOTH, expand=True)

    def close_player(self):
        self.closed = True

        self.player.stop()
        self.window.destroy()
        self.window.master.destroy()


if __name__ == "__main__":
    root = Tk()
    app = MainApp(root)
    root.mainloop()
