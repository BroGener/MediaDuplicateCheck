from __future__ import annotations

import re
from pathlib import Path

from media_workflow.adapters.image_hash_adapter import ImageHashAdapter
from media_workflow.repositories.frame_hash_repository import FrameHashRepository

FRAME_THUMB_PATTERN = re.compile(r"^(?P<md5>[a-fA-F0-9]{32}) -- (?P<frame>\d{5})\.jpg$", re.IGNORECASE)


class FrameHashService:
    def __init__(
        self,
        repository: FrameHashRepository,
        image_hash_adapter: ImageHashAdapter | None = None,
        batch_size: int = 100,
        delete_after_save: bool = True,
    ) -> None:
        self.repository = repository
        self.image_hash_adapter = image_hash_adapter or ImageHashAdapter()
        self.batch_size = batch_size
        self.delete_after_save = delete_after_save

    def hash_thumbnail_directory(self, thumb_dir: str | Path) -> int:
        root = Path(thumb_dir)
        batch = []
        files_to_delete: list[Path] = []
        saved_count = 0

        for image_path in sorted(root.glob("*.jpg")):
            parsed = self._parse_thumb_name(image_path)
            if parsed is None:
                continue
            md5, frame_number = parsed
            frame_hash = self.image_hash_adapter.calculate_phash(image_path, md5, frame_number)
            batch.append(frame_hash)
            files_to_delete.append(image_path)

            if len(batch) >= self.batch_size:
                saved_count += self._flush(batch, files_to_delete)
                batch = []
                files_to_delete = []

        if batch:
            saved_count += self._flush(batch, files_to_delete)
        return saved_count

    def _flush(self, batch, files_to_delete: list[Path]) -> int:
        self.repository.save_many(batch)
        if self.delete_after_save:
            for path in files_to_delete:
                path.unlink(missing_ok=True)
        return len(batch)

    def _parse_thumb_name(self, image_path: Path) -> tuple[str, int] | None:
        match = FRAME_THUMB_PATTERN.match(image_path.name)
        if not match:
            return None
        return match.group("md5").lower(), int(match.group("frame"))
