import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import threading
import windnd
import tempfile
from PIL import Image, ImageTk
from core.settings import SettingsManager
from core.ffmpeg_engine import FFmpegEngine
from ui.tools_dialog import VideoToolsDialog

class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.settings = SettingsManager()
        self.engine = FFmpegEngine()
        
        # State
        self.video_speed = 1.0
        self.video_target_duration = None
        self.total_duration_estimate = 0.0
        self.queue = []
        self.temp_preview_dir = tempfile.TemporaryDirectory()

        self.title("Media Loop Converter Pro")
        self.geometry("1100x950")
        
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.setup_ui()
        windnd.hook_dropfiles(self, self.handle_drop)

    def __del__(self):
        if hasattr(self, 'temp_preview_dir'):
            self.temp_preview_dir.cleanup()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Header
        self.header = ctk.CTkFrame(self, height=80, fg_color="transparent")
        self.header.grid(row=0, column=0, sticky="ew", padx=20, pady=10)
        ctk.CTkLabel(self.header, text="Media Loop Converter Pro", font=ctk.CTkFont(size=32, weight="bold")).pack(side="left")
        self.lbl_hw = ctk.CTkLabel(self.header, text=f"Encoder: {self.engine.encoder}", font=ctk.CTkFont(size=12, slant="italic"))
        self.lbl_hw.pack(side="right", padx=20)

        # TabView
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        self.tab_single = self.tabview.add("Single Conversion")
        self.tab_batch = self.tabview.add("Batch Queue")

        self.setup_single_tab()
        self.setup_batch_tab()

        # Log Text Area
        self.log_text = ctk.CTkTextbox(self, height=120, font=ctk.CTkFont(family="Consolas", size=11))
        self.log_text.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="ew")
        self.log_text.configure(state="disabled")

    def setup_single_tab(self):
        self.tab_single.grid_columnconfigure(0, weight=3)
        self.tab_single.grid_columnconfigure(1, weight=2)
        self.tab_single.grid_rowconfigure(0, weight=1)

        left_panel = ctk.CTkFrame(self.tab_single)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=10)
        left_panel.grid_columnconfigure(0, weight=1)

        # Files Frame
        f_frame = ctk.CTkFrame(left_panel)
        f_frame.grid(row=0, column=0, padx=15, pady=15, sticky="ew")
        f_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkButton(f_frame, text="Select Audio", command=self.browse_audio).grid(row=0, column=0, padx=10, pady=10)
        self.lbl_mp3_path = ctk.CTkLabel(f_frame, text=self.get_basename(self.settings.get("last_mp3_path")), anchor="w")
        self.lbl_mp3_path.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        self.mode_var = ctk.StringVar(value=self.settings.get("mode"))
        m_frame = ctk.CTkFrame(f_frame, fg_color="transparent")
        m_frame.grid(row=1, column=0, columnspan=2, pady=5)
        ctk.CTkRadioButton(m_frame, text="Image", variable=self.mode_var, value="image", command=self.toggle_mode).grid(row=0, column=0, padx=20)
        ctk.CTkRadioButton(m_frame, text="MP4", variable=self.mode_var, value="video", command=self.toggle_mode).grid(row=0, column=1, padx=20)

        self.btn_visual = ctk.CTkButton(f_frame, text="Select Visual", command=self.browse_visual)
        self.btn_visual.grid(row=2, column=0, padx=10, pady=10)
        self.lbl_visual_path = ctk.CTkLabel(f_frame, text="", anchor="w")
        self.lbl_visual_path.grid(row=2, column=1, padx=10, pady=10, sticky="ew")

        # Polish Frame (Fades, Normalization, Res)
        p_frame = ctk.CTkFrame(left_panel)
        p_frame.grid(row=1, column=0, padx=15, pady=15, sticky="ew")
        p_frame.grid_columnconfigure((0,1,2), weight=1)
        
        # Fade Controls
        fade_ctrl = ctk.CTkFrame(p_frame, fg_color="transparent")
        fade_ctrl.grid(row=0, column=0, padx=10, pady=10)
        
        self.fade_in_var = ctk.BooleanVar(value=True)
        self.fade_out_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(fade_ctrl, text="Fade In", variable=self.fade_in_var).grid(row=0, column=0, sticky="w")
        ctk.CTkCheckBox(fade_ctrl, text="Fade Out", variable=self.fade_out_var).grid(row=1, column=0, sticky="w")
        
        self.fade_dur_var = ctk.DoubleVar(value=1.0)
        self.lbl_fade_val = ctk.CTkLabel(fade_ctrl, text="1.0s")
        self.lbl_fade_val.grid(row=2, column=0)
        ctk.CTkSlider(fade_ctrl, from_=0, to=5, variable=self.fade_dur_var, command=self.update_fade_label).grid(row=3, column=0, pady=5)

        self.normalize_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(p_frame, text="Normalize", variable=self.normalize_var).grid(row=0, column=1, padx=10)
        
        res_ctrl = ctk.CTkFrame(p_frame, fg_color="transparent")
        res_ctrl.grid(row=0, column=2, padx=10)
        ctk.CTkLabel(res_ctrl, text="Resolution:").pack()
        self.res_var = ctk.StringVar(value="1080p (16:9)")
        res_opts = ["1080p (16:9)", "720p (16:9)", "Square (1:1)", "Vertical (9:16)", "TikTok (720x1280)"]
        ctk.CTkOptionMenu(res_ctrl, values=res_opts, variable=self.res_var).pack()

        # Duration Frame
        d_frame = ctk.CTkFrame(left_panel)
        d_frame.grid(row=2, column=0, padx=15, pady=15, sticky="ew")
        self.custom_duration_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(d_frame, text="Custom Dur (s):", variable=self.custom_duration_var, command=self.toggle_duration_entry).grid(row=0, column=0, padx=10)
        self.entry_duration = ctk.CTkEntry(d_frame, width=70)
        self.entry_duration.grid(row=0, column=1, padx=5)
        self.entry_duration.insert(0, "60")
        self.entry_duration.configure(state="disabled")
        self.btn_video_tools = ctk.CTkButton(d_frame, text="MP4 Tools", command=self.open_video_tools, width=100)
        self.btn_video_tools.grid(row=0, column=2, padx=10)

        # Action Panel
        a_panel = ctk.CTkFrame(left_panel, fg_color="transparent")
        a_panel.grid(row=3, column=0, padx=15, pady=20, sticky="ew")
        self.btn_convert = ctk.CTkButton(a_panel, text="CONVERT NOW", font=ctk.CTkFont(size=20, weight="bold"), height=60, command=self.start_conversion)
        self.btn_convert.grid(row=0, column=0, sticky="ew", pady=5)
        self.btn_add_queue = ctk.CTkButton(a_panel, text="Add to Batch Queue", fg_color="gray30", command=self.add_to_queue)
        self.btn_add_queue.grid(row=1, column=0, sticky="ew", pady=5)

        # Right: Preview Panel
        right_panel = ctk.CTkFrame(self.tab_single)
        right_panel.grid(row=0, column=1, sticky="nsew", pady=10, padx=(10, 0))
        right_panel.grid_rowconfigure(0, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)
        self.lbl_preview = ctk.CTkLabel(right_panel, text="Drop files here", fg_color="gray15", corner_radius=15)
        self.lbl_preview.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)

        # Progress Area
        self.progress_frame = ctk.CTkFrame(self.tab_single)
        self.progress_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=10)
        self.progress_frame.grid_columnconfigure(0, weight=1)
        self.progress_bar = ctk.CTkProgressBar(self.progress_frame)
        self.progress_bar.grid(row=0, column=0, padx=20, pady=10, sticky="ew")
        self.progress_bar.set(0)
        self.lbl_status = ctk.CTkLabel(self.progress_frame, text="Ready", font=ctk.CTkFont(weight="bold"))
        self.lbl_status.grid(row=1, column=0, pady=(0, 10))

        self.toggle_mode()

    def update_fade_label(self, val):
        self.lbl_fade_val.configure(text=f"{float(val):.1f}s")

    def setup_batch_tab(self):
        self.tab_batch.grid_columnconfigure(0, weight=1)
        self.tab_batch.grid_rowconfigure(0, weight=1)
        self.queue_listbox = ctk.CTkTextbox(self.tab_batch, font=ctk.CTkFont(family="Consolas", size=12))
        self.queue_listbox.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.queue_listbox.configure(state="disabled")
        btn_frame = ctk.CTkFrame(self.tab_batch, fg_color="transparent")
        btn_frame.grid(row=1, column=0, pady=20)
        ctk.CTkButton(btn_frame, text="Clear Queue", fg_color="red", command=self.clear_queue).pack(side="left", padx=10)
        self.btn_run_queue = ctk.CTkButton(btn_frame, text="PROCESS QUEUE", font=ctk.CTkFont(weight="bold"), command=self.process_queue)
        self.btn_run_queue.pack(side="left", padx=10)

    def get_basename(self, path):
        if not path: return "No file selected"
        return os.path.basename(path)

    def handle_drop(self, files):
        for f in files:
            path = f.decode('gbk') if isinstance(f, bytes) else f
            ext = os.path.splitext(path)[1].lower()
            if ext in [".mp3", ".wav"]: self.set_audio(path)
            elif ext in [".png", ".jpg", ".jpeg"]:
                self.mode_var.set("image")
                self.set_visual(path)
            elif ext == ".mp4":
                self.mode_var.set("video")
                self.set_visual(path)
        self.toggle_mode()

    def set_audio(self, path):
        self.settings.set("last_mp3_path", path)
        self.lbl_mp3_path.configure(text=os.path.basename(path))

    def set_visual(self, path):
        mode = self.mode_var.get()
        self.settings.set(f"last_{mode}_path", path)
        self.update_visual_label()
        self.update_previews()

    def update_previews(self):
        mode = self.mode_var.get()
        path = self.settings.get(f"last_{mode}_path")
        if not path or not os.path.exists(path):
            self.lbl_preview.configure(text="Drop files here", image=None)
            return

        def load():
            try:
                preview_path = path
                if mode == "video":
                    temp_img = os.path.join(self.temp_preview_dir.name, "preview.jpg")
                    if self.engine.extract_frame(path, temp_img):
                        preview_path = temp_img
                    else:
                        self.after(0, lambda: self.lbl_preview.configure(text=f"Video: {os.path.basename(path)}", image=None))
                        return

                img = Image.open(preview_path)
                img.thumbnail((500, 500))
                ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
                self.after(0, lambda: self.lbl_preview.configure(text="", image=ctk_img))
            except Exception as e:
                self.after(0, lambda: self.lbl_preview.configure(text=f"No preview available\n{e}", image=None))

        threading.Thread(target=load, daemon=True).start()

    def toggle_mode(self):
        mode = self.mode_var.get()
        self.settings.set("mode", mode)
        self.update_visual_label()
        self.btn_video_tools.configure(state="normal" if mode == "video" else "disabled")
        self.update_previews()

    def update_visual_label(self):
        mode = self.mode_var.get()
        path = self.settings.get(f"last_{mode}_path")
        self.lbl_visual_path.configure(text=os.path.basename(path) if path else f"No {mode} selected")
        self.btn_visual.configure(text=f"Select {mode.upper()}")

    def browse_audio(self):
        path = filedialog.askopenfilename(filetypes=[("Audio Files", "*.mp3 *.wav")])
        if path: self.set_audio(path)

    def browse_visual(self):
        mode = self.mode_var.get()
        ftypes = [("Images", "*.png *.jpg *.jpeg")] if mode == "image" else [("MP4", "*.mp4")]
        path = filedialog.askopenfilename(filetypes=ftypes)
        if path: self.set_visual(path)

    def open_video_tools(self):
        video_path = self.settings.get("last_video_path")
        if not video_path: return
        dialog = VideoToolsDialog(self, video_path, self.engine.get_video_duration(video_path))
        self.wait_window(dialog)
        if dialog.result: self.video_speed = dialog.result['speed']

    def toggle_duration_entry(self):
        self.entry_duration.configure(state="normal" if self.custom_duration_var.get() else "disabled")

    def log(self, message, current_time=None):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message)
        self.log_text.see("end")
        self.log_text.configure(state="disabled")
        if current_time is not None and getattr(self, 'current_total_dur', 0) > 0:
            p = min(current_time / self.current_total_dur, 1.0)
            self.progress_bar.set(p)
            self.lbl_status.configure(text=f"Converting... {int(p*100)}%")

    def get_current_task(self, output_path):
        mode = self.mode_var.get()
        audio = self.settings.get("last_mp3_path")
        visual = self.settings.get(f"last_{mode}_path")
        dur = float(self.entry_duration.get()) if self.custom_duration_var.get() else None
        
        res_map = {
            "1080p (16:9)": "1920:1080", "720p (16:9)": "1280:720", 
            "Square (1:1)": "1080:1080", "Vertical (9:16)": "1080:1920",
            "TikTok (720x1280)": "720:1280"
        }
        res = res_map.get(self.res_var.get(), "1920:1080")
        
        f_in = self.fade_dur_var.get() if self.fade_in_var.get() else 0
        f_out = self.fade_dur_var.get() if self.fade_out_var.get() else 0
        
        if mode == "image":
            cmd = self.engine.build_image_command(visual, audio, output_path, dur, f_in, f_out, self.normalize_var.get(), res)
        else:
            cmd = self.engine.build_video_command(visual, audio, output_path, dur, self.video_speed, f_in, f_out, self.normalize_var.get(), res)
        
        return {"cmd": cmd, "mp3": audio, "visual": visual, "out": output_path}

    def start_conversion(self):
        out = filedialog.asksaveasfilename(defaultextension=".mp4")
        if not out: return
        task = self.get_current_task(out)
        self.current_total_dur = self.engine.get_video_duration(task['mp3'])
        if self.custom_duration_var.get():
             try: self.current_total_dur = float(self.entry_duration.get())
             except: pass
        
        self.btn_convert.configure(state="disabled")
        self.lbl_status.configure(text="Processing...")
        threading.Thread(target=self.run_task, args=(task,), daemon=True).start()

    def run_task(self, task):
        rc = self.engine.run_command(task['cmd'], progress_callback=self.log)
        def fin():
            self.btn_convert.configure(state="normal")
            if rc == 0:
                self.progress_bar.set(1.0)
                self.lbl_status.configure(text="Finished: 100%")
                messagebox.showinfo("Success", f"Saved to {task['out']}")
            else:
                self.lbl_status.configure(text="Error occurred!")
        self.after(0, fin)

    def add_to_queue(self):
        mode = self.mode_var.get()
        mp3 = self.settings.get("last_mp3_path")
        visual = self.settings.get(f"last_{mode}_path")
        if not mp3 or not visual: return
        out = os.path.join(os.path.dirname(mp3), f"output_{len(self.queue)+1}.mp4")
        self.queue.append(self.get_current_task(out))
        self.update_queue_ui()

    def update_queue_ui(self):
        self.queue_listbox.configure(state="normal")
        self.queue_listbox.delete("1.0", "end")
        for i, t in enumerate(self.queue):
            self.queue_listbox.insert("end", f"[{i+1}] {os.path.basename(t['visual'])} -> {os.path.basename(t['out'])}\n")
        self.queue_listbox.configure(state="disabled")

    def clear_queue(self):
        self.queue = []
        self.update_queue_ui()

    def process_queue(self):
        if not self.queue: return
        self.btn_run_queue.configure(state="disabled")
        threading.Thread(target=self.run_queue, daemon=True).start()

    def run_queue(self):
        for task in self.queue:
            self.current_total_dur = self.engine.get_video_duration(task['mp3'])
            self.engine.run_command(task['cmd'], progress_callback=self.log)
        def fin():
            self.btn_run_queue.configure(state="normal")
            self.queue = []
            self.update_queue_ui()
            messagebox.showinfo("Batch", "All tasks completed!")
        self.after(0, fin)

if __name__ == "__main__":
    app = MainWindow()
    app.mainloop()