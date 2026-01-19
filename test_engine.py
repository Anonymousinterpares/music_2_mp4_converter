import unittest
from core.ffmpeg_engine import FFmpegEngine
import os

class TestFFmpegEngine(unittest.TestCase):
    def setUp(self):
        self.engine = FFmpegEngine()

    def test_image_command_generation(self):
        # We now use explicit duration for fades, default to 0 if file doesn't exist in test
        cmd = self.engine.build_image_command("img.jpg", "snd.mp3", "out.mp4")
        self.assertIn("-loop", cmd)
        self.assertIn("img.jpg", cmd)
        # It should have either -shortest or -t
        self.assertTrue("-shortest" in cmd or "-t" in cmd)

    def test_image_command_with_duration(self):
        cmd = self.engine.build_image_command("img.jpg", "snd.mp3", "out.mp4", duration=10)
        self.assertIn("-t", cmd)
        self.assertIn("10", cmd)

    def test_video_command_looping(self):
        cmd = self.engine.build_video_command("vid.mp4", "snd.mp3", "out.mp4")
        self.assertIn("-stream_loop", cmd)
        self.assertIn("-1", cmd)
        self.assertTrue("-shortest" in cmd or "-t" in cmd)

    def test_video_command_speed(self):
        cmd = self.engine.build_video_command("vid.mp4", "snd.mp3", "out.mp4", speed=2.0)
        # Look for the PTS filter in the -vf argument
        vf_arg = cmd[cmd.index("-vf")+1]
        self.assertIn("setpts=0.5*PTS", vf_arg)

if __name__ == "__main__":
    unittest.main()