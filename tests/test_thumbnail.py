from pathlib import Path

from media_workflow.domain.thumbnail import Thumbnail


def test_parse_thumbnail_name():
    thumb = Thumbnail.try_parse(Path("Movie Name - [00;01;20] 3 of 10.jpg"))
    assert thumb is not None
    assert thumb.video_name == "Movie Name"
    assert thumb.index == 3
    assert thumb.total == 10
