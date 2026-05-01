from __future__ import annotations

import json
from pathlib import Path

from media_workflow.domain.record import MediaRecord
from media_workflow.repositories.media_repository import MediaRepository


class JsonMediaRepository(MediaRepository):
    def __init__(self, json_path: str | Path) -> None:
        self.json_path = Path(json_path)
        self.json_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.json_path.exists():
            self.json_path.write_text("{}", encoding="utf-8")

    def _load(self) -> dict[str, dict]:
        return json.loads(self.json_path.read_text(encoding="utf-8") or "{}")

    def _write(self, data: dict[str, dict]) -> None:
        self.json_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def get(self, md5: str) -> MediaRecord | None:
        data = self._load().get(md5.lower())
        return MediaRecord.from_dict(data) if data else None

    def save(self, record: MediaRecord) -> None:
        data = self._load()
        data[record.md5.lower()] = record.to_dict()
        self._write(data)
