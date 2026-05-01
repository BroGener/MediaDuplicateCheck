from __future__ import annotations

import argparse

from media_workflow.config import load_config
from media_workflow.repositories.json_repository import JsonMediaRepository
from media_workflow.repositories.mysql_connection_factory import MySQLConnectionFactory
from media_workflow.repositories.mysql_frame_hash_repository import MySQLFrameHashRepository
from media_workflow.services.frame_extraction_service import FrameExtractionService
from media_workflow.services.frame_hash_pipeline import FrameHashPipeline
from media_workflow.services.frame_hash_service import FrameHashService
from media_workflow.services.workflow_service import WorkflowService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the media workflow automation pipeline.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Scan, classify, update records, and move files.")
    run_parser.add_argument("--config", required=True, help="Path to config.toml")
    run_parser.add_argument("--dry-run", action="store_true", help="Preview operations without moving files.")

    hash_parser = subparsers.add_parser("hash-frames", help="Extract video frames and save perceptual hashes to MySQL.")
    hash_parser.add_argument("--config", required=True, help="Path to config.toml")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    config = load_config(args.config)

    if args.command == "run":
        repository = JsonMediaRepository(config.json_path)
        service = WorkflowService(repository=repository, paths=config.paths, dry_run=args.dry_run)
        summary = service.run()
        print(summary)

    if args.command == "hash-frames":
        connection_factory = MySQLConnectionFactory(config.mysql)
        hash_repository = MySQLFrameHashRepository(connection_factory)
        extraction_service = FrameExtractionService(
            thumb_dir=config.paths.thumbnail_dir,
            archive_dir=config.hash_archive_dir,
            fps=config.frame_hash.fps,
        )
        hash_service = FrameHashService(
            repository=hash_repository,
            batch_size=config.frame_hash.batch_size,
            delete_after_save=config.frame_hash.delete_thumbnails_after_save,
        )
        pipeline = FrameHashPipeline(
            extraction_service=extraction_service,
            hash_service=hash_service,
            worker_count=config.frame_hash.worker_count,
        )
        count = pipeline.run(config.video_dir, config.paths.thumbnail_dir)
        print(f"Saved {count} frame hashes.")
