import json
import os
from pathlib import Path

class SettingsManager:
    def __init__(self, config_file="config.json"):
        self.config_path = Path(config_file)
        self.defaults = {
            "last_mp3_dir": "",
            "last_image_dir": "",
            "last_video_dir": "",
            "last_mp3_path": "",
            "last_image_path": "",
            "last_video_path": "",
            "mode": "image"  # 'image' or 'video'
        }
        self.settings = self.load_settings()

    def load_settings(self):
        if self.config_path.exists():
            try:
                with open(self.config_path, "r") as f:
                    data = json.load(f)
                    # Merge defaults with loaded data to ensure all keys exist
                    return {**self.defaults, **data}
            except (json.JSONDecodeError, IOError):
                return self.defaults.copy()
        return self.defaults.copy()

    def save_settings(self):
        try:
            with open(self.config_path, "w") as f:
                json.dump(self.settings, f, indent=4)
        except IOError as e:
            print(f"Error saving settings: {e}")

    def get(self, key):
        return self.settings.get(key, self.defaults.get(key))

    def set(self, key, value):
        self.settings[key] = value
        self.save_settings()

    def get_last_dir(self, file_type):
        """Returns the last directory for a given file type (mp3, image, video)."""
        key = f"last_{file_type}_dir"
        path_key = f"last_{file_type}_path"
        
        # If we have a last path, use its parent
        last_path = self.get(path_key)
        if last_path and os.path.exists(os.path.dirname(last_path)):
            return os.path.dirname(last_path)
            
        # Fallback to last dir
        last_dir = self.get(key)
        if last_dir and os.path.exists(last_dir):
            return last_dir
            
        return os.path.expanduser("~")
