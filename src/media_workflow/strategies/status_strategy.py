from abc import ABC, abstractmethod

from media_workflow.domain.status import ReviewStatus
from media_workflow.domain.thumbnail import Thumbnail


class StatusStrategy(ABC):
    @abstractmethod
    def decide(self, thumbnails: list[Thumbnail]) -> ReviewStatus:
        raise NotImplementedError


class ThumbnailCountStatusStrategy(StatusStrategy):
    def decide(self, thumbnails: list[Thumbnail]) -> ReviewStatus:
        if not thumbnails:
            return ReviewStatus.UNPROCESSED
        expected_total = thumbnails[0].total
        actual_indexes = {thumb.index for thumb in thumbnails}
        if len(actual_indexes) == expected_total:
            return ReviewStatus.DELETED
        if len(actual_indexes) < expected_total:
            return ReviewStatus.NEED_CUT
        return ReviewStatus.ERROR
