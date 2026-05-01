from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence

from media_workflow.domain.frame_hash import FrameHash


class FrameHashRepository(ABC):
    @abstractmethod
    def save_many(self, hashes: Sequence[FrameHash]) -> None:
        raise NotImplementedError
