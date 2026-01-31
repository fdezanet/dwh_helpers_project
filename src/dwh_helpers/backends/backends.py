from enum import Enum
from pathlib import Path
from typing import Protocol

import pandas as pd
import polars as pl
from loguru import logger

from dwh_helpers.backends.connections import ConnectorType, select_connector

# Autorized extensions
AUTORIZED_EXTENSIONS = [".parquet"]

#############################
# Define Backends
#############################


class DataBackend(Enum):
    PANDAS = "pandas"
    POLARS = "polars"


def select_backend(backend: DataBackend, connector: ConnectorType, **kwargs):
    if backend == DataBackend.PANDAS:
        return PandasBackend(connector, **kwargs)
    elif backend == DataBackend.POLARS:
        return PolarsBackend(connector, **kwargs)
    else:
        raise ValueError(f"Unknown backend: {backend}")


#############################
# Define Backend Protocol and Implementations
#############################


class Backend(Protocol):
    def load_from_sql(self, connector: ConnectorType, query: str): ...

    def save_data(self, df, filepath: Path) -> None: ...

    def load_from_file(self, filepath: Path): ...

    def check_query(self, query: str) -> None: ...


class PandasBackend:
    def __init__(self, connector: ConnectorType, **kwargs) -> None:
        self.conn = select_connector(connector, **kwargs).connection()

    def check_query(self, query: str) -> None:
        """
        Check if the SQL query is valid by attempting to execute it.

        Parameters
        ----------
        query : str
            The SQL query to be checked.
        """

        # Extract the query content
        sql = read_query(query)

        with self.conn as conn:
            q_count = f"SELECT COUNT(*) AS n FROM ({sql}) Q"
            n = pd.read_sql_query(q_count, self.conn).iloc[0, 0]
            print("COUNT(*) depuis Python:", n)

    def load_from_sql(self, query: str):
        """
        Loads data from the ORBi system by executing a SQL query against a remote database.

        Returns
        -------
        pd.DataFrame
            DataFrame containing the data loaded from the ORBi system.
        """

        sql = read_query(query)

        try:
            df = pd.read_sql_query(sql, self.conn)
            nb_records = df.shape[0]
            logger.info(f"{nb_records:,} records loaded from DWH.")
        except Exception as e:
            logger.error(f"Failed to execute SQL query: {e}")
            raise
        finally:
            self.conn.close()

        return df

    def save_data(self, df, filepath: Path) -> None:
        """
        Saves the DataFrame to a Parquet file.

        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to be saved.
        """

        match filepath.suffix:
            case ".parquet":
                logger.info(f"Saving DataFrame to Parquet file: {filepath}")
                filepath.parent.mkdir(parents=True, exist_ok=True)
                df.to_parquet(filepath)
            case _:
                logger.error(f"Unsupported file type: {filepath.suffix}")

    def load_from_file(self, filepath: Path):
        """
        Loads a DataFrame from a Parquet file.

        Parameters
        ----------
        filepath : Path
            The path to the Parquet file.

        Returns
        -------
        pd.DataFrame | pl.DataFrame
            The DataFrame loaded from the Parquet file.
        """
        match filepath.suffix:
            case ".parquet":
                return pd.read_parquet(filepath)
            case _:
                raise ValueError(f"Unsupported file type: {filepath.suffix}")


class PolarsBackend:
    def __init__(self, connector: ConnectorType, **kwargs) -> None:
        self.conn = select_connector(connector, **kwargs).connection()

    def check_query(self, query: str) -> None:
        """
        Check if the SQL query is valid by attempting to execute it.

        Parameters
        ----------
        query : str
            The SQL query to be checked.
        """

        # Extract the query content
        sql = read_query(query)

        with self.conn as conn:
            q_count = f"SELECT COUNT(*) AS n FROM ({sql}) Q"
            n = pd.read_sql_query(q_count, self.conn).iloc[0, 0]
            print("COUNT(*) depuis Python:", n)

    def load_from_sql(self, query: str):
        """
        Loads data from the ORBi system by executing a SQL query against a remote database, using polars as backend.

        Returns
        -------
        pl.DataFrame
            DataFrame containing the data loaded from the ORBi system.
        """

        sql = read_query(query)

        try:
            # Use pandas to fetch, then convert to polars
            df_pd = pd.read_sql_query(sql, self.conn)
            nb_records = df_pd.shape[0]
            logger.info(f"{nb_records:,} records loaded from DWH.")
            df = pl.from_pandas(df_pd).lazy()
        except Exception as e:
            logger.error(f"Failed to execute SQL query: {e}")
            raise
        finally:
            self.conn.close()

        return df

    def save_data(self, df, filepath: Path) -> None:
        """
        Saves the DataFrame to a Parquet file.

        Parameters
        ----------
        df : pl.DataFrame
            The DataFrame to be saved.
        """
        match filepath.suffix:
            case ".parquet":
                if isinstance(df, pl.LazyFrame):
                    df = df.collect()
                filepath.parent.mkdir(parents=True, exist_ok=True)
                df.write_parquet(filepath)
            case _:
                logger.error(f"Unsupported file type: {filepath.suffix}")

    def df_from_file(self, filepath: Path):
        """
        Loads a DataFrame from a Parquet file.

        Parameters
        ----------
        filepath : Path
            The path to the Parquet file.

        Returns
        -------
        pd.DataFrame | pl.DataFrame
            The DataFrame loaded from the Parquet file.
        """
        match filepath.suffix:
            case ".parquet":
                return pl.read_parquet(filepath)
            case _:
                raise ValueError(f"Unsupported file type: {filepath.suffix}")


#############################
# Helpers
#############################


def check_file_extension(file: Path) -> None:
    if file.suffix not in AUTORIZED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {file.suffix}")


def read_query(query) -> str:
    try:
        with open(query, "r", encoding="utf-8") as file:
            sql = file.read()
            return sql

    except FileNotFoundError as e:
        logger.error(f"SQL file not found: {e}")
        raise


#############################
# Check server
#############################


# def _check_server() -> None:
#     """
#     Check if the SQL query is valid by attempting to execute it.

#     Parameters
#     ----------
#     query : str
#         The SQL query to be checked.
#     """

#     with _conn() as conn:
#         print(
#             pd.read_sql_query(
#                 """
#             SELECT
#             @@SERVERNAME         AS server_name,
#             DB_NAME()            AS database_name,
#             SUSER_SNAME()        AS login_name,
#             ORIGINAL_LOGIN()     AS original_login,
#             USER_NAME()          AS db_user,
#             SCHEMA_NAME()        AS default_schema;
#         """,
#                 conn,
#             )
#         )
#         print(pd.read_sql_query("DBCC USEROPTIONS WITH NO_INFOMSGS;", conn))
