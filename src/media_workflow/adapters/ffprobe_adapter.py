from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class VideoMetadata:
    width: int | None = None
    height: int | None = None
    duration_seconds: int = 0


class FFProbeAdapter:
    def read_metadata(self, video_path: str | Path) -> VideoMetadata:
        command = [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(video_path),
        ]
        try:
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            lines = result.stdout.splitlines()
            width = int(lines[0]) if len(lines) > 0 and lines[0].isdigit() else None
            height = int(lines[1]) if len(lines) > 1 and lines[1].isdigit() else None
            duration = int(float(lines[2])) if len(lines) > 2 and lines[2] != "N/A" else 0
            return VideoMetadata(width=width, height=height, duration_seconds=duration)
        except Exception:
            return VideoMetadata()
