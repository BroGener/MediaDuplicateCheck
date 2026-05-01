from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from media_workflow.services.frame_extraction_service import FrameExtractionService
from media_workflow.services.frame_hash_service import FrameHashService


class FrameHashPipeline:
    """Coordinates frame extraction and MySQL hash persistence.

    This replaces the original global Producer/Consumer threads with a small
    orchestration class. The DAO and adapters are injected, so each part can be
    tested independently.
    """

    def __init__(
        self,
        extraction_service: FrameExtractionService,
        hash_service: FrameHashService,
        worker_count: int = 4,
    ) -> None:
        self.extraction_service = extraction_service
        self.hash_service = hash_service
        self.worker_count = worker_count

    def run(self, video_dir: str | Path, thumb_dir: str | Path) -> int:
        video_paths = [p for p in Path(video_dir).iterdir() if p.is_file()]

        with ThreadPoolExecutor(max_workers=self.worker_count) as executor:
            futures = [executor.submit(self.extraction_service.extract_and_archive, path) for path in video_paths]
            for future in as_completed(futures):
                future.result()

        return self.hash_service.hash_thumbnail_directory(thumb_dir)
