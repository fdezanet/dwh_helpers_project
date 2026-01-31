import os
from enum import Enum
from typing import Protocol

import pymssql
from dotenv import load_dotenv
from loguru import logger

#############################
# Database connection setup
##############################
load_dotenv()  # Load environment variables from .env file

username = os.getenv("DB_USERNAME")
password = os.getenv("DB_PASSWORD")
server = os.getenv("SERVER")
database = os.getenv("DATABASE")

#############################
# Database connection factory
# ##############################


class ConnectorType(Enum):
    RADIUS = "radius"


def select_connector(connector: ConnectorType):
    if connector == ConnectorType.RADIUS:
        return RadiusConnector()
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
            raise


#############################
# Old connection
##############################


def _conn():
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
