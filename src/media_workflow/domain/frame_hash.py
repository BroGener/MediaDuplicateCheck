from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FrameHash:
    md5: str
    frame_number: int
    phash: str
    phash_bits: bytes
    hash_time_seconds: float = 0.0
