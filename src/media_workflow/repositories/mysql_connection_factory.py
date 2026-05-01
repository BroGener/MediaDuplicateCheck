from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import mysql.connector
from mysql.connector import MySQLConnection


@dataclass(frozen=True)
class MySQLConfig:
    host: str
    user: str
    password: str
    database: str
    port: int = 3306


class MySQLConnectionFactory:
    def __init__(self, config: MySQLConfig) -> None:
        self.config = config

    def create(self) -> MySQLConnection:
        kwargs: dict[str, Any] = {
            "host": self.config.host,
            "user": self.config.user,
            "password": self.config.password,
            "database": self.config.database,
            "port": self.config.port,
        }
        return mysql.connector.connect(**kwargs)
