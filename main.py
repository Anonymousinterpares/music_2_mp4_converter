from ui.main_window import MainWindow
from tkinter import messagebox
import sys

if __name__ == "__main__":
    try:
        app = MainWindow()
        app.mainloop()
    except RuntimeError as e:
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Dependency Error", str(e) + "\n\nDownload FFmpeg from https://ffmpeg.org/download.html")
        sys.exit(1)
    except Exception as e:
        print(f"Unhandled error: {e}")
        sys.exit(1)
