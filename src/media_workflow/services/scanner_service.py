from pathlib import Path
from collections.abc import Iterable

from media_workflow.domain.media_file import MediaFile


class ScannerService:
    def scan_media_files(self, directories: Iterable[str | Path]) -> list[MediaFile]:
        files: list[MediaFile] = []
        for directory in directories:
            root = Path(directory)
            if not root.exists():
                continue
            for path in root.rglob("*"):
                if path.is_file():
                    media = MediaFile.from_path(path)
                    if media.media_type in {"video", "image"}:
                        files.append(media)
        return files
