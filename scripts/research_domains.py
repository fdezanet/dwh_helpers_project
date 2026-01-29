from pathlib import Path

import polars as pl
from loguru import logger

from dwh_helpers.backends.backends import (
    DataBackend,
    load_data,
)


def _load_from_sql(sql_file: str) -> pl.LazyFrame:
    sql_path = Path(
        r"C:\Users\u173350\OneDrive - Universite de Liege\_POWERBI\tdb_domaines_project\data\sql"
    )
    sql_file = sql_path / sql_file
    backend_type = DataBackend.POLARS

    # Load data
    df = load_data(backend_type, sql_file)
    return df


def main():
    """
    Main function to perform data analysis on research domains data.
    """
    # Load data
    ulis = _load_from_sql("sql_01_ulis.sql")
    logger.info(f"ULIS shape: {ulis.collect().unique().shape}")

    orbi_by_domain = _load_from_sql("sql_02_orbi_b.sql")
    logger.info(f"ORBI by domain shape: {orbi_by_domain.collect().unique().shape}")

    orbi_by_category = _load_from_sql("sql_02_orbi_detail_asjc.sql")
    logger.info(f"ORBI by category shape: {orbi_by_category.collect().unique().shape}")

    orbi_by_domain_cte = _load_from_sql("sql_02_orbi_b_CTE.sql")
    logger.info(
        f"ORBI by domain CTE shape: {orbi_by_domain_cte.collect().unique().shape}"
    )

    # Nb academic staff by unit
    res = (
        ulis.unique()
        .group_by("AFFECTATION")
        .agg(
            pl.len().alias("Len"),
            pl.col(("UMATRICULE")).n_unique().alias("Nbre chercheurs"),
        )
        .rename({"AFFECTATION": "UR"})
        .sort("Nbre chercheurs", descending=True)
    )
    print(res.collect())

    res = orbi_by_domain_cte.select(
        pl.col(("DMAT_LIB_UMATRICULE")).n_unique().alias("Nbre chercheurs")
    )
    print(res.collect())

    # Nb of domains by researcher

    res = (
        orbi_by_domain_cte.unique()
        .group_by("DMAT_LIB_UMATRICULE")
        .agg(
            pl.len().alias("Len"),
            # pl.col(("UMATRICULE")).n_unique().alias("Nbre chercheurs"),
        )
        # .sort("Nbre row by chercheurs", descending=True)
    )
    print(res.collect())


if __name__ == "__main__":
    main()
