# Media Workflow Automation

A Python project for local media workflow automation. It scans media folders, identifies files by MD5, matches videos with thumbnails, classifies files into workflow states, and can store video-frame perceptual hashes in MySQL.

This project was refactored from an early script-based workflow into a modular structure suitable for testing and GitHub presentation.

## Features

- Scan local media folders recursively
- Parse MD5 values from filenames or calculate them directly
- Match videos with generated thumbnails
- Classify files as `deleted`, `need_cut_splendid_clips`, `error`, or `unprocessed`
- Move files into workflow folders
- Store media metadata in JSON for lightweight local tracking
- Extract video frames with FFmpeg
- Calculate perceptual hashes with OpenCV, Pillow, and ImageHash
- Save frame hash records into MySQL through DAO/repository classes

## Architecture

```text
src/media_workflow/
├── adapters/          # External tools: ffmpeg, ffprobe, image hashing
├── domain/            # Entities and value objects
├── repositories/      # DAO / Repository layer: JSON and MySQL
├── services/          # Business logic and workflow orchestration
└── strategies/        # Replaceable classification rules
```

## Design Patterns Used

- **Repository / DAO Pattern**: SQL is isolated inside repository classes such as `MySQLFrameHashRepository`.
- **Adapter Pattern**: FFmpeg, FFprobe, and image hashing libraries are wrapped behind adapter classes.
- **Strategy Pattern**: Review status classification is separated from the workflow service.
- **Factory-style construction**: `MediaFile.from_path()` creates a normalized domain object from file paths.
- **Service Layer**: Workflow logic is handled by services instead of being mixed into scripts.

## MySQL Setup

Create the database tables:

```bash
mysql -u root -p < sql/schema.mysql.sql
```

Then copy the example config:

```bash
cp config.example.toml config.toml
```

Update the MySQL section:

```toml
[mysql]
host = "localhost"
port = 3306
user = "root"
password = "root"
database = "media"
```

## Install

```bash
python -m venv .venv
.venv\Scripts\activate     # Windows
pip install -e .[dev]
```

FFmpeg must be installed and available from the command line.

## Run the Thumbnail Review Workflow

Dry run first:

```bash
media-workflow run --config config.toml --dry-run
```

Run with actual file moves:

```bash
media-workflow run --config config.toml
```

## Run the Frame Hash MySQL Pipeline

```bash
media-workflow hash-frames --config config.toml
```

This command does three things:

1. Reads videos from `video_dir`
2. Extracts frames into `thumbnail_dir`
3. Calculates perceptual hashes and inserts them into MySQL tables

## Original Script Mapping

The original `hash_sql 1.0.py` mixed these responsibilities in one file:

- `Producer.take_screenshot()` → `FrameExtractionService` + `FFmpegAdapter`
- `Consumer.hashthumb()` → `FrameHashService`
- `insert_data()` → `MySQLFrameHashRepository`
- global MySQL config → `config.toml` + `MySQLConnectionFactory`
- global paths → `config.toml`

The result is easier to test, safer to maintain, and more suitable for resume/GitHub presentation.

## Run Tests

```bash
pytest
```
