from pathlib import Path

from media_workflow.domain.status import ReviewStatus
from media_workflow.domain.thumbnail import Thumbnail
from media_workflow.strategies.status_strategy import ThumbnailCountStatusStrategy


def test_complete_thumbnail_set_is_deleted():
    thumbs = [Thumbnail(Path(f"x{i}.jpg"), "Video", "00;00;01", i, 3) for i in [1, 2, 3]]
    assert ThumbnailCountStatusStrategy().decide(thumbs) == ReviewStatus.DELETED


def test_incomplete_thumbnail_set_needs_cut():
    thumbs = [Thumbnail(Path("x1.jpg"), "Video", "00;00;01", 1, 3)]
    assert ThumbnailCountStatusStrategy().decide(thumbs) == ReviewStatus.NEED_CUT
