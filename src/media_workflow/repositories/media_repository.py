from abc import ABC, abstractmethod

from media_workflow.domain.record import MediaRecord


class MediaRepository(ABC):
    @abstractmethod
    def get(self, md5: str) -> MediaRecord | None:
        raise NotImplementedError

    @abstractmethod
    def save(self, record: MediaRecord) -> None:
        raise NotImplementedError
