from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime

from media_workflow.domain.status import ReviewStatus


def now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@dataclass
class MediaRecord:
    md5: str
    filename: str
    status: ReviewStatus = ReviewStatus.UNPROCESSED
    filesize: int = 0
    duration_seconds: int = 0
    width: int | None = None
    height: int | None = None
    created_at: str = field(default_factory=now_text)
    processed_at: str | None = None

    def to_dict(self) -> dict:
        data = asdict(self)
        data["status"] = str(self.status)
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "MediaRecord":
        return cls(
            md5=data["md5"],
            filename=data.get("filename", ""),
            status=ReviewStatus(data.get("status", ReviewStatus.UNPROCESSED)),
            filesize=data.get("filesize", 0),
            duration_seconds=data.get("duration_seconds", 0),
            width=data.get("width"),
            height=data.get("height"),
            created_at=data.get("created_at", now_text()),
            processed_at=data.get("processed_at"),
        )
