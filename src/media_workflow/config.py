from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

from media_workflow.repositories.mysql_connection_factory import MySQLConfig
from media_workflow.services.workflow_service import WorkflowPaths


@dataclass(frozen=True)
class FrameHashConfig:
    fps: int = 10
    batch_size: int = 100
    worker_count: int = 4
    delete_thumbnails_after_save: bool = True


@dataclass(frozen=True)
class AppConfig:
    paths: WorkflowPaths
    json_path: Path
    video_dir: Path
    hash_archive_dir: Path
    mysql: MySQLConfig
    frame_hash: FrameHashConfig


class ConfigError(ValueError):
    pass


def load_config(path: str | Path) -> AppConfig:
    config_path = Path(path)
    data = tomllib.loads(config_path.read_text(encoding="utf-8"))
    try:
        paths_data = data["paths"]
        db_data = data["database"]
        mysql_data = data["mysql"]
        frame_hash_data = data.get("frame_hash", {})

        paths = WorkflowPaths(
            processed_dirs=[Path(p) for p in paths_data["processed_dirs"]],
            thumbnail_dir=Path(paths_data["thumbnail_dir"]),
            need_delete_dir=Path(paths_data["need_delete_dir"]),
            need_cut_dir=Path(paths_data["need_cut_dir"]),
            error_dir=Path(paths_data["error_dir"]),
        )

        mysql = MySQLConfig(
            host=mysql_data["host"],
            port=int(mysql_data.get("port", 3306)),
            user=mysql_data["user"],
            password=mysql_data["password"],
            database=mysql_data["database"],
        )

        frame_hash = FrameHashConfig(
            fps=int(frame_hash_data.get("fps", 10)),
            batch_size=int(frame_hash_data.get("batch_size", 100)),
            worker_count=int(frame_hash_data.get("worker_count", 4)),
            delete_thumbnails_after_save=bool(frame_hash_data.get("delete_thumbnails_after_save", True)),
        )

        return AppConfig(
            paths=paths,
            json_path=Path(db_data["json_path"]),
            video_dir=Path(paths_data["video_dir"]),
            hash_archive_dir=Path(paths_data["hash_archive_dir"]),
            mysql=mysql,
            frame_hash=frame_hash,
        )
    except KeyError as exc:
        raise ConfigError(f"Missing config key: {exc}") from exc
