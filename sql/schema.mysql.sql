CREATE DATABASE IF NOT EXISTS media CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE media;

CREATE TABLE IF NOT EXISTS hash2md5 (
    phash_b VARBINARY(128) NOT NULL,
    phash CHAR(16) NOT NULL,
    md5 CHAR(32) NOT NULL,
    frame INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (md5, frame),
    INDEX idx_hash2md5_phash (phash)
);

CREATE TABLE IF NOT EXISTS file2framehash (
    md5 CHAR(32) NOT NULL,
    frame INT NOT NULL,
    phash CHAR(16) NOT NULL,
    phash_b VARBINARY(128) NOT NULL,
    hash_time DOUBLE DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (md5, frame),
    INDEX idx_file2framehash_phash (phash)
);
