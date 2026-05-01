from __future__ import annotations

import shutil
from pathlib import Path


class FileMover:
    def __init__(self, dry_run: bool = True) -> None:
        self.dry_run = dry_run
        self.operations: list[tuple[Path, Path]] = []

    def move(self, source: str | Path, destination_dir: str | Path) -> Path:
        source_path = Path(source)
        destination = Path(destination_dir) / source_path.name
        self.operations.append((source_path, destination))
        if self.dry_run:
            return destination
        destination.parent.mkdir(parents=True, exist_ok=True)
        return Path(shutil.move(str(source_path), str(destination)))
