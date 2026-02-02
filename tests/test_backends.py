# Test suite for backends

from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import polars as pl
import pytest

from dwh_helpers.backends.backends import (
    AUTORIZED_EXTENSIONS,
    DataBackend,
    PandasBackend,
    PolarsBackend,
    check_file_extension,
    read_query,
    select_backend,
)
from dwh_helpers.backends.connections import ConnectorType


class TestDataBackendEnum:
    """Test DataBackend enum."""

    def test_backend_enum_values(self):
        """Test that DataBackend enum has expected values."""
        assert DataBackend.PANDAS.value == "pandas"
        assert DataBackend.POLARS.value == "polars"


class TestSelectBackend:
    """Test backend selection factory."""

    def test_select_pandas_backend(self):
        """Test selecting pandas backend."""
        backend = select_backend(
            DataBackend.PANDAS, ConnectorType.SQLITE, db_path=":memory:"
        )
        assert isinstance(backend, PandasBackend)

    def test_select_polars_backend(self):
        """Test selecting polars backend."""
        backend = select_backend(
            DataBackend.POLARS, ConnectorType.SQLITE, db_path=":memory:"
        )
        assert isinstance(backend, PolarsBackend)

    def test_select_backend_invalid(self):
        """Test that invalid backend raises ValueError."""

        # Create a mock invalid backend
        class InvalidBackend:
            pass

        with pytest.raises(ValueError, match="Unknown backend"):
            select_backend(InvalidBackend(), ConnectorType.SQLITE, db_path=":memory:")


class TestFileHelpers:
    """Test file helper functions."""

    def test_check_file_extension_valid(self):
        """Test checking valid file extensions."""
        for ext in AUTORIZED_EXTENSIONS:
            filepath = Path(f"test{ext}")
            check_file_extension(filepath)  # Should not raise

    def test_check_file_extension_invalid(self):
        """Test checking invalid file extensions."""
        filepath = Path("test.csv")
        with pytest.raises(ValueError, match="Unsupported file type"):
            check_file_extension(filepath)

    def test_read_query_success(self):
        """Test reading SQL query from file."""
        with TemporaryDirectory() as tmpdir:
            query_file = Path(tmpdir) / "test.sql"
            expected_sql = "SELECT * FROM test_table;"
            query_file.write_text(expected_sql, encoding="utf-8")

            result = read_query(query_file)
            assert result == expected_sql

    def test_read_query_file_not_found(self):
        """Test reading non-existent SQL file."""
        query_file = Path("nonexistent.sql")
        with pytest.raises(FileNotFoundError):
            read_query(query_file)


class TestPandasBackend:
    """Test PandasBackend functionality."""

    def test_save_and_load_parquet(self):
        """Test saving and loading parquet files with pandas backend."""
        with TemporaryDirectory() as tmpdir:
            # Create test DataFrame
            df = pd.DataFrame({"col1": [1, 2, 3], "col2": ["a", "b", "c"]})

            # Create backend
            backend = PandasBackend(ConnectorType.SQLITE, db_path=":memory:")

            # Save to parquet
            filepath = Path(tmpdir) / "test.parquet"
            backend.save_data(df, filepath)

            # Verify file exists
            assert filepath.exists()

            # Load and verify
            loaded_df = backend.load_from_file(filepath)
            pd.testing.assert_frame_equal(df, loaded_df)

    def test_save_unsupported_format(self):
        """Test saving to unsupported file format."""
        df = pd.DataFrame({"col1": [1, 2, 3]})
        backend = PandasBackend(ConnectorType.SQLITE, db_path=":memory:")
        filepath = Path("test.csv")

        # Should log error but not raise (based on implementation)
        backend.save_data(df, filepath)

    def test_load_unsupported_format(self):
        """Test loading from unsupported file format."""
        backend = PandasBackend(ConnectorType.SQLITE, db_path=":memory:")
        filepath = Path("test.csv")

        with pytest.raises(ValueError, match="Unsupported file type"):
            backend.load_from_file(filepath)


class TestPolarsBackend:
    """Test PolarsBackend functionality."""

    def test_save_and_load_parquet_dataframe(self):
        """Test saving and loading parquet files with polars DataFrame."""
        with TemporaryDirectory() as tmpdir:
            # Create test DataFrame
            df = pl.DataFrame({"col1": [1, 2, 3], "col2": ["a", "b", "c"]})

            # Create backend
            backend = PolarsBackend(ConnectorType.SQLITE, db_path=":memory:")

            # Save to parquet
            filepath = Path(tmpdir) / "test.parquet"
            backend.save_data(df, filepath)

            # Verify file exists
            assert filepath.exists()

            # Load and verify
            loaded_df = backend.df_from_file(filepath)
            assert df.equals(loaded_df)

    def test_save_and_load_parquet_lazyframe(self):
        """Test saving and loading parquet files with polars LazyFrame."""
        with TemporaryDirectory() as tmpdir:
            # Create test LazyFrame
            df = pl.DataFrame({"col1": [1, 2, 3], "col2": ["a", "b", "c"]}).lazy()

            # Create backend
            backend = PolarsBackend(ConnectorType.SQLITE, db_path=":memory:")

            # Save to parquet
            filepath = Path(tmpdir) / "test.parquet"
            backend.save_data(df, filepath)

            # Verify file exists
            assert filepath.exists()

            # Load and verify
            loaded_df = backend.df_from_file(filepath)
            assert df.collect().equals(loaded_df)

    def test_save_unsupported_format(self):
        """Test saving to unsupported file format."""
        df = pl.DataFrame({"col1": [1, 2, 3]})
        backend = PolarsBackend(ConnectorType.SQLITE, db_path=":memory:")
        filepath = Path("test.csv")

        # Should log error but not raise (based on implementation)
        backend.save_data(df, filepath)

    def test_load_unsupported_format(self):
        """Test loading from unsupported file format."""
        backend = PolarsBackend(ConnectorType.SQLITE, db_path=":memory:")
        filepath = Path("test.csv")

        with pytest.raises(ValueError, match="Unsupported file type"):
            backend.df_from_file(filepath)
