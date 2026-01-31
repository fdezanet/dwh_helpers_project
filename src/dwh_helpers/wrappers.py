from pathlib import Path

from loguru import logger

from dwh_helpers.backends.backends import DataBackend, select_backend
from dwh_helpers.backends.connections import ConnectorType


def load_data(backend: DataBackend, connector: ConnectorType, query: Path, **kwargs):
    """
    Load data either from a SQL query.

    Parameters
    ----------
    backend : DataBackend
        The data backend to use (PANDAS or POLARS)
    connector : ConnectorType
        The database connector type (RADIUS or SQLITE)
    query : Path
        Path to the SQL query file
    **kwargs
        Additional keyword arguments passed to the backend
        (e.g., db_path for SQLITE connector)
    """
    # Check file existence
    if not query.is_file():
        logger.error(f"SQL file not found: {query}")
        raise FileNotFoundError(f"SQL file not found: {query}")

    # check query is not empty
    if query.stat().st_size == 0:
        logger.error(f"SQL file is empty: {query}")
        raise ValueError(f"SQL file is empty: {query}")

    backend_instance = select_backend(backend, connector, **kwargs)
    logger.info(f"Using backend: {backend.name}")

    df = backend_instance.load_from_sql(query)
    logger.info(f"Data loaded from SQL query: {query}")

    return df


def load_save_data(
    backend: DataBackend, query: Path, destination: Path, force: bool = False
):
    """
    Load data either from a SQL query or a Parquet file.
    If requested, saves data to Parquet if loaded from SQL.
    Returns a lazy DataFrame.
    """

    backend_instance = select_backend(backend)
    logger.info(f"Using backend: {backend.name}")
    # create an empty lazyframe
    # df = pl.LazyFrame()

    # load the data
    df = load_data(backend, query)

    # Save the data
    _check_file_extension(destination)

    if destination.exists() and not force:
        logger.info(f"Parquet file already exists: {destination}")
        return

    else:
        backend_instance.save_data(df, destination)

    return df
