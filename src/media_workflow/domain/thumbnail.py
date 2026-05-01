from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

THUMBNAIL_PATTERN = re.compile(
    r"^(?P<video_name>.*?)\s*-\s*\[(?P<timestamp>\d{2};\d{2};\d{2})\]\s*(?P<index>\d+)\s*of\s*(?P<total>\d+)\.jpg$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Thumbnail:
    path: Path
    video_name: str
    timestamp: str
    index: int
    total: int

    @classmethod
    def try_parse(cls, path: str | Path) -> "Thumbnail | None":
        p = Path(path)
        match = THUMBNAIL_PATTERN.match(p.name)
        if not match:
            return None
        return cls(
            path=p,
            video_name=match.group("video_name").strip(),
            timestamp=match.group("timestamp"),
            index=int(match.group("index")),
            total=int(match.group("total")),
        )
