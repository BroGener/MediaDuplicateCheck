from enum import StrEnum


class ReviewStatus(StrEnum):
    UNPROCESSED = "unprocessed"
    DELETED = "deleted"
    NEED_CUT = "need_cut_splendid_clips"
    ERROR = "error"
