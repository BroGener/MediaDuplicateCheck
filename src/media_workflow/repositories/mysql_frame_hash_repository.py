from __future__ import annotations

from collections.abc import Sequence

from media_workflow.domain.frame_hash import FrameHash
from media_workflow.repositories.frame_hash_repository import FrameHashRepository
from media_workflow.repositories.mysql_connection_factory import MySQLConnectionFactory


class MySQLFrameHashRepository(FrameHashRepository):
    """DAO for storing perceptual hashes in MySQL.

    The original script inserted into both hash2md5 and file2framehash in the
    same method. This class keeps that behavior, but isolates all SQL from the
    worker/service layer.
    """

    def __init__(self, connection_factory: MySQLConnectionFactory) -> None:
        self.connection_factory = connection_factory

    def save_many(self, hashes: Sequence[FrameHash]) -> None:
        if not hashes:
            return

        hash2md5_sql = """
            INSERT IGNORE INTO hash2md5 (phash_b, phash, md5, frame)
            VALUES (%s, %s, %s, %s)
        """
        file2framehash_sql = """
            INSERT IGNORE INTO file2framehash (md5, frame, phash, phash_b, hash_time)
            VALUES (%s, %s, %s, %s, %s)
        """

        hash2md5_rows = [
            (item.phash_bits, item.phash, item.md5, item.frame_number)
            for item in hashes
        ]
        file2framehash_rows = [
            (item.md5, item.frame_number, item.phash, item.phash_bits, item.hash_time_seconds)
            for item in hashes
        ]

        conn = self.connection_factory.create()
        try:
            cursor = conn.cursor()
            try:
                cursor.executemany(hash2md5_sql, hash2md5_rows)
                cursor.executemany(file2framehash_sql, file2framehash_rows)
                conn.commit()
            finally:
                cursor.close()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
