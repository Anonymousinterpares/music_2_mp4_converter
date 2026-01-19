import customtkinter as ctk

class VideoToolsDialog(ctk.CTkToplevel):
    def __init__(self, parent, video_path, duration):
        super().__init__(parent)
        self.title("MP4 Management")
        self.geometry("400x300")
        self.result = None
        
        # Center on parent
        self.transient(parent)
        self.grab_set()

        self.video_path = video_path
        self.duration = duration

        self.setup_ui()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(self, text=f"File: {self.video_path.split('/')[-1]}", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, pady=10)
        ctk.CTkLabel(self, text=f"Original Duration: {self.duration:.2f}s").grid(row=1, column=0, pady=5)

        # Speed Slider
        self.speed_var = ctk.DoubleVar(value=1.0)
        ctk.CTkLabel(self, text="Speed Multiplier:").grid(row=2, column=0, pady=(10, 0))
        self.speed_slider = ctk.CTkSlider(self, from_=0.1, to=3.0, number_of_steps=29, variable=self.speed_var, command=self.update_speed_label)
        self.speed_slider.grid(row=3, column=0, padx=20, pady=5, sticky="ew")
        self.lbl_speed = ctk.CTkLabel(self, text="1.0x")
        self.lbl_speed.grid(row=4, column=0)

        # Target Duration Match
        self.target_dur_entry = ctk.CTkEntry(self, placeholder_text="Target Duration (s)")
        self.target_dur_entry.grid(row=5, column=0, pady=10)
        
        btn_match = ctk.CTkButton(self, text="Match to Duration", command=self.calculate_match)
        btn_match.grid(row=6, column=0, pady=5)

        btn_save = ctk.CTkButton(self, text="Apply & Close", command=self.save_and_close)
        btn_save.grid(row=7, column=0, pady=20)

    def update_speed_label(self, val):
        self.lbl_speed.configure(text=f"{float(val):.1f}x")

    def calculate_match(self):
        try:
            target = float(self.target_dur_entry.get())
            speed = self.duration / target
            if 0.1 <= speed <= 3.0:
                self.speed_var.set(speed)
                self.update_speed_label(speed)
            else:
                # Clamp or warn? Let's just set it and warn if way off
                self.speed_var.set(max(0.1, min(3.0, speed)))
                self.update_speed_label(self.speed_var.get())
        except ValueError:
            pass

    def save_and_close(self):
        self.result = {
            'speed': round(self.speed_var.get(), 2),
            'target_duration': None # We don't force it here, just the speed
        }
        self.destroy()
