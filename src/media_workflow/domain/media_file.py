from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

MediaType = Literal["video", "image", "other"]

VIDEO_EXTENSIONS = {".mp4", ".wma", ".flv", ".mpg", ".avi", ".3gp", ".mkv", ".mov", ".vob", ".wmv", ".ts", ".rmvb", ".webm", ".rm"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".gif", ".png"}
MD5_IN_NAME_PATTERN = re.compile(r"^(?P<name>.*?)\s*-\s*(?P<md5>[a-fA-F0-9]{32})$")


@dataclass(frozen=True)
class MediaFile:
    path: Path
    media_type: MediaType
    real_name: str
    md5: str | None = None

    @classmethod
    def from_path(cls, path: str | Path) -> "MediaFile":
        p = Path(path)
        ext = p.suffix.lower()
        if ext in VIDEO_EXTENSIONS:
            media_type: MediaType = "video"
        elif ext in IMAGE_EXTENSIONS:
            media_type = "image"
        else:
            media_type = "other"

        name = p.stem
        md5_match = MD5_IN_NAME_PATTERN.match(name)
        if md5_match:
            real_name = md5_match.group("name").strip()
            md5 = md5_match.group("md5").lower()
        else:
            real_name = name
            md5 = None
        return cls(path=p, media_type=media_type, real_name=real_name, md5=md5)

    def calculate_md5(self, chunk_size: int = 1024 * 1024) -> str:
        digest = hashlib.md5()
        with self.path.open("rb") as file:
            for chunk in iter(lambda: file.read(chunk_size), b""):
                digest.update(chunk)
        return digest.hexdigest()
