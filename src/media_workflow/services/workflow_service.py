from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from media_workflow.adapters.ffprobe_adapter import FFProbeAdapter
from media_workflow.domain.record import MediaRecord, now_text
from media_workflow.domain.status import ReviewStatus
from media_workflow.repositories.media_repository import MediaRepository
from media_workflow.services.file_mover import FileMover
from media_workflow.services.scanner_service import ScannerService
from media_workflow.services.thumbnail_matcher import ThumbnailMatcher
from media_workflow.strategies.status_strategy import StatusStrategy, ThumbnailCountStatusStrategy


@dataclass(frozen=True)
class WorkflowPaths:
    processed_dirs: list[Path]
    thumbnail_dir: Path
    need_delete_dir: Path
    need_cut_dir: Path
    error_dir: Path


@dataclass
class WorkflowSummary:
    processed: int = 0
    moved_to_delete: int = 0
    moved_to_need_cut: int = 0
    errors: int = 0
    unprocessed: int = 0


class WorkflowService:
    def __init__(
        self,
        repository: MediaRepository,
        paths: WorkflowPaths,
        dry_run: bool = True,
        scanner: ScannerService | None = None,
        matcher: ThumbnailMatcher | None = None,
        strategy: StatusStrategy | None = None,
        ffprobe: FFProbeAdapter | None = None,
    ) -> None:
        self.repository = repository
        self.paths = paths
        self.dry_run = dry_run
        self.scanner = scanner or ScannerService()
        self.matcher = matcher or ThumbnailMatcher()
        self.strategy = strategy or ThumbnailCountStatusStrategy()
        self.ffprobe = ffprobe or FFProbeAdapter()
        self.mover = FileMover(dry_run=dry_run)

    def run(self) -> WorkflowSummary:
        summary = WorkflowSummary()
        thumbnails_by_video = self.matcher.load_thumbnails(self.paths.thumbnail_dir)
        media_files = self.scanner.scan_media_files(self.paths.processed_dirs)

        for media in media_files:
            if media.media_type != "video":
                continue
            summary.processed += 1
            thumbnails = thumbnails_by_video.get(media.real_name, [])
            status = self.strategy.decide(thumbnails)

            md5 = media.md5 or media.calculate_md5()
            metadata = self.ffprobe.read_metadata(media.path)
            record = self.repository.get(md5) or MediaRecord(md5=md5, filename=media.path.name)
            record.filename = media.path.name
            record.status = status
            record.filesize = media.path.stat().st_size if media.path.exists() else record.filesize
            record.duration_seconds = metadata.duration_seconds
            record.width = metadata.width
            record.height = metadata.height
            record.processed_at = now_text()
            self.repository.save(record)

            destination = self._destination_for(status)
            if destination:
                self.mover.move(media.path, destination)
                for thumbnail in thumbnails:
                    self.mover.move(thumbnail.path, destination)

            if status == ReviewStatus.DELETED:
                summary.moved_to_delete += 1
            elif status == ReviewStatus.NEED_CUT:
                summary.moved_to_need_cut += 1
            elif status == ReviewStatus.ERROR:
                summary.errors += 1
            else:
                summary.unprocessed += 1
        return summary

    def _destination_for(self, status: ReviewStatus) -> Path | None:
        if status == ReviewStatus.DELETED:
            return self.paths.need_delete_dir
        if status == ReviewStatus.NEED_CUT:
            return self.paths.need_cut_dir
        if status == ReviewStatus.ERROR:
            return self.paths.error_dir
        return None
