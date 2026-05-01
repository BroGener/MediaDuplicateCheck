from __future__ import annotations

import time
from pathlib import Path

import cv2
import imagehash
from PIL import Image

from media_workflow.domain.frame_hash import FrameHash


class ImageHashAdapter:
    def calculate_phash(self, image_path: str | Path, md5: str, frame_number: int) -> FrameHash:
        started_at = time.time()
        image = cv2.imread(str(image_path), 1)
        if image is None:
            raise ValueError(f"Cannot read image: {image_path}")

        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        phash = str(imagehash.phash(Image.fromarray(rgb_image)))
        phash_bits = bytes(bin(int(phash, 16))[2:], "UTF-8")
        return FrameHash(
            md5=md5,
            frame_number=frame_number,
            phash=phash,
            phash_bits=phash_bits,
            hash_time_seconds=time.time() - started_at,
        )
