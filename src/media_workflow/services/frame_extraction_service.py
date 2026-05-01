from __future__ import annotations

from pathlib import Path

from media_workflow.adapters.ffmpeg_adapter import FFmpegAdapter
from media_workflow.domain.media_file import MediaFile
from media_workflow.services.file_mover import FileMover


class FrameExtractionService:
    def __init__(
        self,
        thumb_dir: str | Path,
        archive_dir: str | Path,
        ffmpeg: FFmpegAdapter | None = None,
        mover: FileMover | None = None,
        fps: int = 10,
    ) -> None:
        self.thumb_dir = Path(thumb_dir)
        self.archive_dir = Path(archive_dir)
        self.ffmpeg = ffmpeg or FFmpegAdapter()
        self.mover = mover or FileMover(dry_run=False)
        self.fps = fps

    def extract_and_archive(self, video_path: str | Path) -> str:
        media_file = MediaFile.from_path(video_path)
        md5 = media_file.md5 or media_file.calculate_md5()
        self.thumb_dir.mkdir(parents=True, exist_ok=True)
        output_pattern = self.thumb_dir / f"{md5} -- %05d.jpg"
        self.ffmpeg.extract_frames(media_file.path, output_pattern, fps=self.fps)
        self.mover.move(media_file.path, self.archive_dir)
        return md5
