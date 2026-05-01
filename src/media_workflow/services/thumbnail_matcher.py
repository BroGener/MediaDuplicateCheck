from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from media_workflow.domain.thumbnail import Thumbnail


class ThumbnailMatcher:
    def load_thumbnails(self, thumbnail_dir: str | Path) -> dict[str, list[Thumbnail]]:
        root = Path(thumbnail_dir)
        grouped: dict[str, list[Thumbnail]] = defaultdict(list)
        if not root.exists():
            return grouped
        for path in root.rglob("*.jpg"):
            thumb = Thumbnail.try_parse(path)
            if thumb:
                grouped[thumb.video_name].append(thumb)
        return dict(grouped)
