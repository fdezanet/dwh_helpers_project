import os
import sqlite3
from enum import Enum
from pathlib import Path
from typing import Protocol

import pymssql
from dotenv import load_dotenv
from loguru import logger

#############################
# Database connection factory
##############################

load_dotenv()  # Load environment variables from .env file


class ConnectorType(Enum):
    RADIUS = "radius"
    SQLITE = "sqlite"


def select_connector(connector: ConnectorType, **kwargs):
    if connector == ConnectorType.RADIUS:
        return RadiusConnector()
    elif connector == ConnectorType.SQLITE:
        db_path = kwargs.get("db_path")
        return SQLiteConnector(db_path)
    else:
        raise ValueError(f"Unknown connector: {connector}")


#############################
# Connector class
##############################


class Connector(Protocol):
    def connection(self): ...
    def check_connection(self): ...


class RadiusConnector:
    def connection(self):
        username = os.getenv("DB_USERNAME")
        password = os.getenv("DB_PASSWORD")
        server = os.getenv("SERVER")
        database = os.getenv("DATABASE")

        if server is None or database is None:
            logger.error(
                "SERVER and DATABASE environment variables must be set and not None."
            )
            raise ValueError("SERVER and DATABASE environment variables must be set.")
        try:
            conn = pymssql.connect(server, username, password, database)
            return conn
        except pymssql.OperationalError as e:
            logger.error(f"Failed to connect to database: {e}")
            raise

    def check_connection(self):
        try:
            conn = self.connect()
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            if result and result[0] == 1:
                logger.info("Database connection is valid.")
            else:
                logger.error("Database connection test failed.")
                raise ConnectionError("Database connection test failed.")
        except Exception as e:
            logger.error(f"Error during connection check: {e}")


class SQLiteConnector:
    def __init__(self, db_path: str | None = None):
        """
        Initialize SQLiteConnector with database path.

        Parameters
        ----------
        db_path : str, optional
            Path to the SQLite database file. If None, uses SQLITE_DB_PATH environment variable.
            If neither is provided, raises ValueError.
        """
        self.db_path = db_path or os.getenv("SQLITE_DB_PATH")

        if not self.db_path:
            logger.error(
                "Database path must be provided or SQLITE_DB_PATH environment variable must be set."
            )
            raise ValueError(
                "Database path must be provided or SQLITE_DB_PATH environment variable must be set."
            )

        # Ensure the path exists
        db_file = Path(self.db_path)
        if not db_file.exists():
            logger.warning(
                f"Database file does not exist at {self.db_path}. It will be created on first connection."
            )

    def connection(self):
        """
        Establish and return a SQLite database connection.

        Returns
        -------
        sqlite3.Connection
            Connection object to the SQLite database.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            logger.info(f"Connected to SQLite database at {self.db_path}.")
            return conn
        except sqlite3.Error as e:
            logger.error(f"Failed to connect to SQLite database: {e}")
            raise

    def check_connection(self):
        """
        Check if the SQLite database connection is valid.

        Raises
        ------
        ConnectionError
            If the connection check fails.
        """
        try:
            conn = self.connection()
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            conn.close()

            if result and result[0] == 1:
                logger.info("SQLite database connection is valid.")
            else:
                logger.error("SQLite database connection test failed.")
                raise ConnectionError("SQLite database connection test failed.")
        except Exception as e:
            logger.error(f"Error during SQLite connection check: {e}")
            raise


# #############################
# # Old connection
# ##############################


# def _conn():
#     if server is None or database is None:
#         logger.error(
#             "SERVER and DATABASE environment variables must be set and not None."
#         )
#         raise ValueError("SERVER and DATABASE environment variables must be set.")
#     try:
#         conn = pymssql.connect(server, username, password, database)
#         return conn
#     except pymssql.OperationalError as e:
#         logger.error(f"Failed to connect to database: {e}")
#         raise
