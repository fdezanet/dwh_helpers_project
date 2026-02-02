# Test suite for connections

import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

import pytest

from dwh_helpers.backends.connections import (
    ConnectorType,
    RadiusConnector,
    SQLiteConnector,
    select_connector,
)


class TestConnectorTypeEnum:
    """Test ConnectorType enum."""

    def test_connector_type_enum_values(self):
        """Test that ConnectorType enum has expected values."""
        assert ConnectorType.RADIUS.value == "radius"
        assert ConnectorType.SQLITE.value == "sqlite"


class TestSelectConnector:
    """Test connector selection factory."""

    def test_select_radius_connector(self):
        """Test selecting Radius connector."""
        connector = select_connector(ConnectorType.RADIUS)
        assert isinstance(connector, RadiusConnector)

    def test_select_sqlite_connector(self):
        """Test selecting SQLite connector."""
        connector = select_connector(ConnectorType.SQLITE, db_path=":memory:")
        assert isinstance(connector, SQLiteConnector)

    def test_select_connector_invalid(self):
        """Test that invalid connector type raises ValueError."""

        class InvalidConnector:
            pass

        with pytest.raises(ValueError, match="Unknown connector"):
            select_connector(InvalidConnector())


class TestSQLiteConnector:
    """Test SQLite connector functionality."""

    def test_init_with_db_path(self):
        """Test initializing connector with db_path parameter."""
        connector = SQLiteConnector(db_path=":memory:")
        assert connector.db_path == ":memory:"

    def test_init_with_env_variable(self):
        """Test initializing connector with environment variable."""
        with patch.dict(os.environ, {"SQLITE_DB_PATH": "/tmp/test.db"}):
            connector = SQLiteConnector()
            assert connector.db_path == "/tmp/test.db"

    def test_init_without_path_raises_error(self):
        """Test that missing db_path raises ValueError."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="Database path must be provided"):
                SQLiteConnector()

    def test_connection_in_memory(self):
        """Test creating in-memory SQLite connection."""
        connector = SQLiteConnector(db_path=":memory:")
        conn = connector.connection()
        assert conn is not None

        # Test connection works
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        assert result[0] == 1
        conn.close()

    def test_connection_with_file(self):
        """Test creating file-based SQLite connection."""
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            connector = SQLiteConnector(db_path=str(db_path))
            conn = connector.connection()
            assert conn is not None

            # Create a table to verify it works
            cursor = conn.cursor()
            cursor.execute("CREATE TABLE test (id INTEGER)")
            cursor.execute("INSERT INTO test VALUES (1)")
            conn.commit()
            conn.close()

            # Verify the database file was created
            assert db_path.exists()

    def test_check_connection_success(self):
        """Test successful connection check."""
        connector = SQLiteConnector(db_path=":memory:")
        # Should not raise any exception
        connector.check_connection()

    def test_check_connection_failure(self):
        """Test connection check with invalid path."""
        connector = SQLiteConnector(db_path="/invalid/path/test.db")
        # Mock the connection method to raise an error
        with patch.object(
            connector, "connection", side_effect=Exception("Connection failed")
        ):
            with pytest.raises(Exception):
                connector.check_connection()


class TestRadiusConnector:
    """Test Radius connector functionality."""

    @patch("dwh_helpers.backends.connections.pymssql.connect")
    def test_connection_success(self, mock_connect):
        """Test successful Radius connection."""
        # Mock environment variables
        env_vars = {
            "DB_USERNAME": "test_user",
            "DB_PASSWORD": "test_pass",
            "SERVER": "test_server",
            "DATABASE": "test_db",
        }

        with patch.dict(os.environ, env_vars):
            mock_conn = MagicMock()
            mock_connect.return_value = mock_conn

            connector = RadiusConnector()
            conn = connector.connection()

            # Verify connection was created with correct parameters
            mock_connect.assert_called_once_with(
                "test_server", "test_user", "test_pass", "test_db"
            )
            assert conn == mock_conn

    def test_connection_missing_server(self):
        """Test connection fails when SERVER is missing."""
        env_vars = {"DB_USERNAME": "user", "DB_PASSWORD": "pass", "DATABASE": "db"}

        with patch.dict(os.environ, env_vars, clear=True):
            connector = RadiusConnector()
            with pytest.raises(ValueError, match="SERVER and DATABASE"):
                connector.connection()

    def test_connection_missing_database(self):
        """Test connection fails when DATABASE is missing."""
        env_vars = {"DB_USERNAME": "user", "DB_PASSWORD": "pass", "SERVER": "server"}

        with patch.dict(os.environ, env_vars, clear=True):
            connector = RadiusConnector()
            with pytest.raises(ValueError, match="SERVER and DATABASE"):
                connector.connection()

    @patch("dwh_helpers.backends.connections.pymssql.connect")
    def test_connection_operational_error(self, mock_connect):
        """Test handling of connection operational errors."""
        import pymssql

        env_vars = {
            "DB_USERNAME": "user",
            "DB_PASSWORD": "pass",
            "SERVER": "server",
            "DATABASE": "db",
        }

        with patch.dict(os.environ, env_vars):
            mock_connect.side_effect = pymssql.OperationalError("Connection failed")

            connector = RadiusConnector()
            with pytest.raises(pymssql.OperationalError):
                connector.connection()
