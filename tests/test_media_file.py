from pathlib import Path

from media_workflow.domain.media_file import MediaFile


def test_media_file_parses_md5_from_name():
    media = MediaFile.from_path(Path("Example Video - aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.mp4"))
    assert media.media_type == "video"
    assert media.real_name == "Example Video"
    assert media.md5 == "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
