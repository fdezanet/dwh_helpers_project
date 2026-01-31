from pathlib import Path

from loguru import logger

from dwh_helpers.backends.backends import (
    DataBackend,
)
from dwh_helpers.backends.connections import ConnectorType
from dwh_helpers.wrappers import load_data


def test_radius():
    connector = ConnectorType.RADIUS

    path_to_query = Path(
        "C:/Users/u173350/OneDrive - Universite de Liege/_POWERBI/tdb_domaines_project/data/sql"
    )
    query = path_to_query / "sql_01_ulis.sql"

    backends = [DataBackend.PANDAS, DataBackend.POLARS]
    for backend in backends:
        logger.info(f"Using backend: {backend}")
        logger.info(f"Using query: {query}")
        df = load_data(backend, connector, query)

        logger.info(f"Data loaded in {type(df)}.")


def test_fake_sqlite():
    connector = ConnectorType.SQLITE
    main_path = Path(
        "C:/Users/u173350/OneDrive - Universite de Liege/_MY PROJECTS/HELPERS/dwh_helpers_project"
    )
    query_path = main_path / "data/sql" / "fakedata_query.sql"
    db_path = main_path / "data" / "fakedata.db"

    backends = [DataBackend.PANDAS, DataBackend.POLARS]
    for backend in backends:
        logger.info(f"Using backend: {backend}")
        logger.info(f"Using query: {query_path}")
        df = load_data(backend, connector, query_path, db_path=str(db_path))
        print(df)

        logger.info(f"Data loaded in {type(df)}.")


if __name__ == "__main__":
    # test_radius()
    test_fake_sqlite()
