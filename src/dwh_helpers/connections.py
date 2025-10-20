import os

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
