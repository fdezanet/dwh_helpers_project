from enum import Enum
from pathlib import Path
from typing import Protocol

import pandas as pd
import polars as pl
from loguru import logger

from dwh_helpers.connections import _conn

#############################
# Define Backends
#############################


class DataBackend(Enum):
    PANDAS = "pandas"
    POLARS = "polars"


def select_backend(backend: DataBackend):
    if backend == DataBackend.PANDAS:
        return PandasBackend()
    elif backend == DataBackend.POLARS:
        return PolarsBackend()
    else:
        raise ValueError(f"Unknown backend: {backend}")


#############################
# Define Backend Protocol and Implementations
#############################


class Backend(Protocol):
    def load_data_from_sql(self, query: str) -> pd.DataFrame | pl.LazyFrame: ...

    def save_data(self, df: pd.DataFrame | pl.DataFrame, filepath: Path) -> None: ...

    def load_from_parquet(self, filepath: Path) -> pd.DataFrame | pl.LazyFrame: ...

    def check_query(self, query: str) -> None: ...


class PandasBackend:
    def __init__(self) -> None:
        pass

    def check_query(self, query: str) -> None:
        """
        Check if the SQL query is valid by attempting to execute it.

        Parameters
        ----------
        query : str
            The SQL query to be checked.
        """

        # Extract the query content
        sql = _read_query(query)

        with _conn() as conn:
            q_count = f"SELECT COUNT(*) AS n FROM ({sql}) Q"
            n = pd.read_sql_query(q_count, conn).iloc[0, 0]
            print("COUNT(*) depuis Python:", n)

    def load_data_from_sql(self, query: str) -> pd.DataFrame:
        """
        Loads data from the ORBi system by executing a SQL query against a remote database.

        Returns
        -------
        pd.DataFrame
            DataFrame containing the data loaded from the ORBi system.
        """

        conn = _conn()

        sql = _read_query(query)

        try:
            df = pd.read_sql_query(sql, conn)
            nb_records = df.shape[0]
            logger.info(f"{nb_records:,} records loaded from DWH.")
        except Exception as e:
            logger.error(f"Failed to execute SQL query: {e}")
            raise
        finally:
            conn.close()

        return df

    def save_data(self, df: pd.DataFrame, filepath: Path) -> None:
        """
        Saves the DataFrame to a Parquet file.

        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to be saved.
        """
        filepath.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(filepath)

    def load_from_parquet(self, filepath: Path) -> pd.DataFrame | pl.DataFrame:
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
        if filepath.suffix == ".parquet":
            return pd.read_parquet(filepath)
        else:
            raise ValueError(f"Unsupported file type: {filepath.suffix}")


class PolarsBackend:
    def __init__(self) -> None:
        pass

    def check_query(self, query: str) -> None:
        """
        Check if the SQL query is valid by attempting to execute it.

        Parameters
        ----------
        query : str
            The SQL query to be checked.
        """

        # Extract the query content
        sql = _read_query(query)

        with _conn() as conn:
            q_count = f"SELECT COUNT(*) AS n FROM ({sql}) Q"
            n = pd.read_sql_query(q_count, conn).iloc[0, 0]
            print("COUNT(*) depuis Python:", n)

    def load_data_from_sql(self, query: str) -> pl.LazyFrame:
        """
        Loads data from the ORBi system by executing a SQL query against a remote database, using polars as backend.

        Returns
        -------
        pl.DataFrame
            DataFrame containing the data loaded from the ORBi system.
        """
        conn = _conn()

        sql = _read_query(query)

        try:
            # Use pandas to fetch, then convert to polars
            df_pd = pd.read_sql_query(sql, conn)
            nb_records = df_pd.shape[0]
            logger.info(f"{nb_records:,} records loaded from DWH.")
            df = pl.from_pandas(df_pd).lazy()
        except Exception as e:
            logger.error(f"Failed to execute SQL query: {e}")
            raise
        finally:
            conn.close()

        return df

    def save_data(self, df: pl.DataFrame | pl.LazyFrame, filepath: Path) -> None:
        """
        Saves the DataFrame to a Parquet file.

        Parameters
        ----------
        df : pl.DataFrame
            The DataFrame to be saved.
        """
        if isinstance(df, pl.LazyFrame):
            df = df.collect()
        filepath.parent.mkdir(parents=True, exist_ok=True)
        df.write_parquet(filepath)

    def df_from_parquet(self, filepath: Path) -> pd.DataFrame | pl.DataFrame:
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
        if filepath.suffix == ".parquet":
            return pl.read_parquet(filepath)
        else:
            raise ValueError(f"Unsupported file type: {filepath.suffix}")

    def df_lazy_from_parquet(self, filepath: Path) -> pl.LazyFrame:
        """
        Scans a Parquet file into a lazy Polars DataFrame.

        Parameters
        ----------
        filepath : Path
            The path to the Parquet file.

        Returns
        -------
        pl.DataFrame
            The lazy DataFrame scanned from the Parquet file.
        """
        if filepath.suffix == ".parquet":
            return pl.scan_parquet(filepath)
        else:
            raise ValueError(f"Unsupported file type: {filepath.suffix}")


#############################
# Check server
#############################


def _check_server() -> None:
    """
    Check if the SQL query is valid by attempting to execute it.

    Parameters
    ----------
    query : str
        The SQL query to be checked.
    """

    with _conn() as conn:
        print(
            pd.read_sql_query(
                """
            SELECT
            @@SERVERNAME         AS server_name,
            DB_NAME()            AS database_name,
            SUSER_SNAME()        AS login_name,
            ORIGINAL_LOGIN()     AS original_login,
            USER_NAME()          AS db_user,
            SCHEMA_NAME()        AS default_schema;
        """,
                conn,
            )
        )
        print(pd.read_sql_query("DBCC USEROPTIONS WITH NO_INFOMSGS;", conn))


#############################
# Data loaders
#############################


def _read_query(query) -> str:
    try:
        with open(query, "r", encoding="utf-8") as file:
            sql = file.read()
            return sql

    except FileNotFoundError as e:
        logger.error(f"SQL file not found: {e}")
        raise


def load_data(
    backend: DataBackend, query: Path, save: bool = True, force: bool = False
) -> pl.LazyFrame:
    """
    Load data either from a SQL query or a Parquet file.
    If requested, saves data to Parquet if loaded from SQL.
    Returns a lazy DataFrame.
    """
    backend_instance = select_backend(backend)
    logger.info(f"Using backend: {backend.name}")
    # create an empty lazyframe
    df = pl.LazyFrame()

    parquet_file = Path("./data/load_from_dwh") / query.with_suffix(".parquet").name

    if parquet_file.is_file() and not force:
        logger.info(f"Parquet file already exists: {parquet_file}")
        df = backend_instance.df_lazy_from_parquet(parquet_file)
        logger.info(f"Data loaded from Parquet file: {parquet_file}")

    else:
        # Check file existence
        if not query.is_file():
            logger.error(f"SQL file not found: {query}")
            return df

        # check query is not empty
        if query.stat().st_size == 0:
            logger.error(f"SQL file is empty: {query}")
            return df

        df = backend_instance.load_data_from_sql(query)
        logger.info(f"Data loaded from SQL query: {query}")
        backend_instance.save_data(df, parquet_file)

    return df
