import subprocess
import os
import json

class FFmpegEngine:
    def __init__(self):
        self.ffmpeg_path = "ffmpeg"
        self.ffprobe_path = "ffprobe"
        self.check_ffmpeg()
        self.encoder = self.detect_encoder()

    def check_ffmpeg(self):
        """Verifies that ffmpeg and ffprobe are available."""
        try:
            subprocess.run([self.ffmpeg_path, "-version"], capture_output=True)
            subprocess.run([self.ffprobe_path, "-version"], capture_output=True)
        except FileNotFoundError:
            # We could try to look in local folder
            local_ffmpeg = os.path.join(os.getcwd(), "ffmpeg.exe")
            if os.path.exists(local_ffmpeg):
                self.ffmpeg_path = local_ffmpeg
                self.ffprobe_path = os.path.join(os.getcwd(), "ffprobe.exe")
            else:
                raise RuntimeError("FFmpeg not found. Please install FFmpeg and add it to PATH.")

    def detect_encoder(self):
        """Detects the best available hardware encoder."""
        try:
            result = subprocess.run([self.ffmpeg_path, "-encoders"], capture_output=True, text=True)
            if "h264_nvenc" in result.stdout:
                return "h264_nvenc"
            if "h264_amf" in result.stdout:
                return "h264_amf"
            if "h264_qsv" in result.stdout:
                return "h264_qsv"
        except:
            pass
        return "libx264"

    def get_video_duration(self, file_path):
        """Returns the duration of a video or audio file in seconds."""
        cmd = [
            self.ffprobe_path, 
            "-v", "error", 
            "-show_entries", "format=duration", 
            "-of", "default=noprint_wrappers=1:nokey=1", 
            file_path
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return float(result.stdout.strip())
        except (subprocess.CalledProcessError, ValueError):
            return 0.0

    def extract_frame(self, video_path, output_path):
        """Extracts the first frame of a video for preview."""
        cmd = [
            self.ffmpeg_path, "-y",
            "-i", video_path,
            "-vframes", "1",
            "-f", "image2",
            output_path
        ]
        try:
            import subprocess
            subprocess.run(cmd, capture_output=True, check=True)
            return True
        except:
            return False

    def build_image_command(self, image_path, audio_path, output_path, duration=None, fade_in=0, fade_out=0, normalize=False, resolution="1920:1080"):
        """
        Builds command to create a video from a single image and an audio file.
        """
        if duration is None:
            duration = self.get_video_duration(audio_path)
        
        v_filter = f"scale={resolution}:force_original_aspect_ratio=decrease,pad={resolution}:(ow-iw)/2:(oh-ih)/2"
        if fade_in > 0:
            v_filter += f",fade=t=in:st=0:d={fade_in}"
        if fade_out > 0:
            v_filter += f",fade=t=out:st={max(0, duration-fade_out)}:d={fade_out}"
        
        a_filter = []
        if normalize:
            a_filter.append("loudnorm")
        if fade_in > 0:
            a_filter.append(f"afade=t=in:st=0:d={fade_in}")
        if fade_out > 0:
            a_filter.append(f"afade=t=out:st={max(0, duration-fade_out)}:d={fade_out}")
        
        cmd = [
            self.ffmpeg_path, "-y",
            "-loop", "1",
            "-t", str(duration),
            "-i", image_path,
            "-i", audio_path,
            "-vf", v_filter
        ]
        
        if a_filter:
            cmd.extend(["-af", ",".join(a_filter)])
            
        cmd.extend([
            "-c:v", self.encoder, "-tune", "stillimage" if self.encoder == "libx264" else "hq",
            "-c:a", "aac", "-b:a", "192k",
            "-pix_fmt", "yuv420p",
            output_path
        ])
        return cmd

    def build_video_command(self, video_path, audio_path, output_path, duration=None, speed=1.0, fade_in=0, fade_out=0, normalize=False, resolution="1920:1080"):
        """
        Builds command to loop a video to match an audio file or a fixed duration.
        """
        if duration is None:
            duration = self.get_video_duration(audio_path)
            
        v_filter = f"setpts={1.0/speed}*PTS,scale={resolution}:force_original_aspect_ratio=decrease,pad={resolution}:(ow-iw)/2:(oh-ih)/2"
        if fade_in > 0:
            v_filter += f",fade=t=in:st=0:d={fade_in}"
        if fade_out > 0:
            v_filter += f",fade=t=out:st={max(0, duration-fade_out)}:d={fade_out}"
            
        a_filter = []
        if normalize:
            a_filter.append("loudnorm")
        if fade_in > 0:
            a_filter.append(f"afade=t=in:st=0:d={fade_in}")
        if fade_out > 0:
            a_filter.append(f"afade=t=out:st={max(0, duration-fade_out)}:d={fade_out}")

        cmd = [
            self.ffmpeg_path, "-y",
            "-stream_loop", "-1",
            "-i", video_path,
            "-i", audio_path,
            "-t", str(duration),
            "-vf", v_filter
        ]
        
        if a_filter:
            cmd.extend(["-af", ",".join(a_filter)])

        cmd.extend([
            "-c:v", self.encoder, "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            output_path
        ])
        return cmd

    def run_command(self, cmd, progress_callback=None):
        """Executes the ffmpeg command and yields output lines."""
        import re
        # Regex to match time=00:00:00.00
        time_pattern = re.compile(r"time=(\d{2}:\d{2}:\d{2}\.\d{2})")
        
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1,
            encoding='utf-8',
            errors='replace'
        )
        
        if progress_callback:
            for line in process.stdout:
                # Check for time pattern
                match = time_pattern.search(line)
                if match:
                    time_str = match.group(1)
                    # Convert HH:MM:SS.ms to seconds
                    h, m, s = time_str.split(':')
                    seconds = int(h) * 3600 + int(m) * 60 + float(s)
                    progress_callback(line, current_time=seconds)
                else:
                    progress_callback(line, current_time=None)
        
        process.wait()
        return process.returncode
