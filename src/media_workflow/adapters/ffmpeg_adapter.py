from __future__ import annotations

import subprocess
from pathlib import Path


class FFmpegAdapter:
    def extract_frames(self, video_path: str | Path, output_pattern: str | Path, fps: int = 10) -> None:
        command = [
            "ffmpeg",
            "-hwaccel",
            "auto",
            "-i",
            str(video_path),
            "-vf",
            f"fps={fps}",
            str(output_pattern),
        ]
        subprocess.run(command, check=True)
