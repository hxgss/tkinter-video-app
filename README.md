# Tkinter Video Player

A small desktop video player I built with Python and Tkinter. It opens in
fullscreen, plays a video through VLC, and has play/pause, volume and seek
controls at the bottom. When the video ends, a Close button appears.

## Requirements

- Python 3
- Tkinter (included with most Python installations)
- VLC installed on your computer
- The `python-vlc` package

## Run it

```powershell
pip install -r requirements.txt
python src/main.py
```

Click **Open Video** and choose a video file to play. Press **Escape** to
close the player.

## Built with

- Python
- Tkinter for the window and controls
- python-vlc / VLC for video playback
- PyInstaller (`src/main.spec`) for building an executable
