from pathlib import Path

import pandas as pd
import polars as pl
from loguru import logger

from dwh_helpers.backends.backends import (
    DataBackend,
    load_data,
    select_backend,
)

##############################
# Main Functions
##############################


def analyze_data(df: pl.LazyFrame) -> None:
    """
    Perform exploratory data analysis (EDA) on the DataFrame.

    Parameters
    ----------
    df : pl.LazyFrame
        The DataFrame to analyze.
    """
    # print(df.collect_schema())
    print(df.describe())


def check_for_missing_values(df: pl.LazyFrame) -> None:
    """
    Check for missing values in the DataFrame.
    """
    missing_values = df.null_count().collect()
    print("Missing values:")
    print(missing_values)


def NB_HANDLE_BY_COUNTRY(df: pl.LazyFrame) -> None:
    """
    Get number of unique value in FOR_COD_HANDLE
    """
    year = "YEAR"

    excluded_countries = ["BE"]

    res = (
        df.cast({year: pl.Int32})
        .filter(~pl.col("ISO2").is_in(excluded_countries))
        .select(pl.col("FOR_COD_HANDLE").n_unique().alias("unique_handle"))
    ).collect()

    print("\nTotal number of handles :")
    print(res)

    res1 = (
        df.cast({year: pl.Int32})
        .filter(~pl.col("ISO2").is_in(excluded_countries))
        .group_by(year)
        .agg(pl.col("FOR_COD_HANDLE").n_unique().alias("unique_handle"))
        .sort(year)
    ).collect()

    excluded_countries = ["BE", "FR"]
    res2 = (
        df.cast({year: pl.Int32})
        .filter(~pl.col("ISO2").is_in(excluded_countries))
        .group_by(year)
        .agg(pl.col("FOR_COD_HANDLE").n_unique().alias("unique_handle_No_FR"))
        .sort(year)
    ).collect()

    # res = pl.align_frames([res1, res2], on=year)
    res = res1.join(res2, on=year, how="outer").drop(f"{year}_right")

    print("\nTotal number of handles by year :")
    print(res)


# TODO : à faire
def contributeur_uliege_non_be(df: pl.LazyFrame):
    res = (
        df.filter(pl.col("DMAT_LIB_UMATRICULE") != "SOBJ")
        .select(pl.col("ISO2"), pl.col("DMAT_LIB_UMATRICULE"))
        .unique()
        .with_columns(is_be=pl.col("ISO2") == "BE")
        .select(pl.col("is_be").value_counts(name="is_be_perc", normalize=True))
        .unnest("is_be")
    )
    print(res.collect())
    # print(res.collect().sample(10))


def main():
    # CHECK SERVER
    # _check_server()

    # LOAD DATA
    backend = DataBackend.POLARS
    # backend = DataBackend.PANDAS
    logger.info(f"Using backend: {backend}")

    # LOAD QUERY
    path_to_query = Path(
        "C:/Users/u173350/OneDrive - Universite de Liege/_POWERBI/tdb_domaines_project/data/sql"
    )
    query = path_to_query / "sql_01_ulis.sql"
    # query = path_to_query / "sql_01_ulis_b.sql"
    # query = path_to_query / "sql_02_orbi_b.sql"

    logger.info(f"Using query: {query}")

    # CHECK MY QUERY
    mybackend = select_backend(backend)

    mybackend.check_query(query)

    df = load_data(backend, query, force=True)
    if isinstance(df, pd.DataFrame):
        logger.info("DF converted to lazy polars DataFrame")
        df = pl.from_pandas(df).lazy()
    if not isinstance(df, pl.LazyFrame):
        raise ValueError("DataFrame is not a polars LazyFrame")

    # EXPORT TO CSV
    df.collect().write_csv("./data/load_from_dwh/ulis_pandas.csv", separator=";")

    # COUNT & REMOVE DUPLICATES

    # Nbre de records
    logger.info(f"Nbre de records : {df.select(pl.len()).collect()[0, 0]}")

    df = df.unique()
    logger.info(
        f"Nbre de records après suppression des doublons : {df.select(pl.len()).collect()[0, 0]}"
    )

    # print(df.head(10).collect())
    # print(df.schema)

    # Count records by AFFECTATION
    # res = (
    #     df.group_by("AFFECTATION")
    #     .agg(pl.count().alias("Nbre records"))
    #     .sort("Nbre records", descending=True)
    # ).collect()
    # print(res)

    # PIPELINE

    pipeline = [
        # partial(analyze_data, df=df),
        # partial(check_for_missing_values, df=df),
        # NB_HANDLE_BY_COUNTRY,
        # partial(contributeur_uliege_non_be, df=df),
    ]

    for p in pipeline:
        p()

    # res = (
    #     df.select(pl.col("ISO2").value_counts())
    #     .unnest("ISO2")
    #     .sort("count", descending=True)
    # ).collect()
    # print(res)

    # res = (
    #     df.select(pl.col("ISO2"), pl.col("DMAT_LIB_UMATRICULE"))
    #     .filter(
    #         pl.col("ISO2").is_not_null()
    #         & pl.col("DMAT_LIB_UMATRICULE").is_not_null()
    #         & (pl.col("DMAT_LIB_UMATRICULE") != "SOBJ")
    #     )
    #     .unique()
    #     .group_by("ISO2")
    #     .agg(pl.col("DMAT_LIB_UMATRICULE").n_unique().alias("Nb Matricules uniques"))
    #     .sort("Nb Matricules uniques", descending=True)
    # ).collect()
    # print(res)

    # res = (
    #     df.select(pl.col("ISO2"), pl.col("DMAT_LIB_UMATRICULE"))
    #     .filter(
    #         pl.col("ISO2").is_not_null()
    #         & pl.col("DMAT_LIB_UMATRICULE").is_not_null()
    #         & (pl.col("DMAT_LIB_UMATRICULE") != "SOBJ")
    #     )
    #     .unique()
    #     .with_columns(is_matricule_u=pl.col("DMAT_LIB_UMATRICULE").str.starts_with("U"))
    #     .group_by("is_matricule_u")
    #     .n_unique()
    # ).collect()
    # print(res)


if __name__ == "__main__":
    main()
