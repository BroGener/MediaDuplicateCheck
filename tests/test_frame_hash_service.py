from pathlib import Path

from media_workflow.services.frame_hash_service import FrameHashService


class FakeRepository:
    def __init__(self):
        self.saved = []

    def save_many(self, hashes):
        self.saved.extend(hashes)


class FakeImageHashAdapter:
    def calculate_phash(self, image_path, md5, frame_number):
        from media_workflow.domain.frame_hash import FrameHash
        return FrameHash(md5=md5, frame_number=frame_number, phash="abcd", phash_bits=b"1010")


def test_parse_valid_frame_thumbnail_name(tmp_path: Path):
    image_path = tmp_path / "0123456789abcdef0123456789abcdef -- 00042.jpg"
    image_path.write_bytes(b"fake")
    repo = FakeRepository()
    service = FrameHashService(repository=repo, image_hash_adapter=FakeImageHashAdapter(), delete_after_save=False)

    count = service.hash_thumbnail_directory(tmp_path)

    assert count == 1
    assert repo.saved[0].md5 == "0123456789abcdef0123456789abcdef"
    assert repo.saved[0].frame_number == 42
