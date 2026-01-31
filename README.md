# DWH Helpers

A Python package for loading and managing data from data warehouses using multiple backends and connectors.

## Overview

`dwh-helpers` provides a unified interface for interacting with different data warehouses and processing data with multiple backend systems (Pandas, Polars). It abstracts away database connection details and provides consistent data loading and saving functionality.

### Key Features

- **Multiple Backends**: Support for Pandas and Polars dataframes
- **Multiple Connectors**: Easy integration with Radius databases and SQLite
- **Type Safety**: Full type hints throughout the codebase
- **Logging**: Built-in logging with `loguru` for debugging and monitoring
- **Configuration**: Environment-based configuration using `.env` files
- **SQL Query Management**: SQL queries stored in external files for easy management and version control

## Installation

### From Source

1. Clone the repository:
```bash
git clone <repository-url>
cd dwh_helpers_project
```

2. Install with `uv` (recommended):
```bash
uv sync
```

Or with `pip`:
```bash
pip install -e .
```

3. Create a `.env` file for your database credentials (see Configuration section below)

## Configuration

### Environment Variables

Create a `.env` file in your project root with the following variables:

```env
# For Radius database connector
DB_USERNAME=your_database_username
DB_PASSWORD=your_database_password
SERVER=your_server_address
DATABASE=your_database_name

# For SQLite connector
# DB_PATH=/path/to/your/database.db
```

**Security Note**: Never commit `.env` files to version control. Add `.env` to your `.gitignore`.

## Quick Start

### Basic Usage

Load data from a SQL query using Pandas backend:

```python
from pathlib import Path
from dwh_helpers.wrappers import load_data
from dwh_helpers.backends.backends import DataBackend
from dwh_helpers.backends.connections import ConnectorType

# Load data from Radius database
query_path = Path("data/sql/my_query.sql")
df = load_data(
    backend=DataBackend.PANDAS,
    connector=ConnectorType.RADIUS,
    query=query_path
)

print(df.head())
```

### Using Polars Backend

```python
from dwh_helpers.wrappers import load_data
from dwh_helpers.backends.backends import DataBackend
from dwh_helpers.backends.connections import ConnectorType

# Load data with Polars for better performance
df = load_data(
    backend=DataBackend.POLARS,
    connector=ConnectorType.RADIUS,
    query=Path("data/sql/my_query.sql")
)
```

### Using SQLite Connector

```python
from dwh_helpers.wrappers import load_data
from dwh_helpers.backends.backends import DataBackend
from dwh_helpers.backends.connections import ConnectorType

# Load data from SQLite database
df = load_data(
    backend=DataBackend.PANDAS,
    connector=ConnectorType.SQLITE,
    query=Path("data/sql/my_query.sql"),
    db_path=Path("data/my_database.db")
)
```

## API Reference

### Main Functions

#### `load_data(backend, connector, query, **kwargs)`

Load data from a SQL query file.

**Parameters:**
- `backend` (DataBackend): The data processing backend (PANDAS or POLARS)
- `connector` (ConnectorType): The database connector type (RADIUS or SQLITE)
- `query` (Path): Path to the SQL query file
- `**kwargs`: Additional arguments (e.g., `db_path` for SQLITE)

**Returns:**
- DataFrame (Pandas or Polars depending on backend)

**Example:**
```python
df = load_data(
    backend=DataBackend.PANDAS,
    connector=ConnectorType.RADIUS,
    query=Path("queries/users.sql")
)
```

#### `load_save_data(backend, query, destination, force=False)`

Load data from SQL and save it to Parquet format.

**Parameters:**
- `backend` (DataBackend): The data processing backend
- `query` (Path): Path to the SQL query file
- `destination` (Path): Output Parquet file path
- `force` (bool): Overwrite existing file if True

**Example:**
```python
load_save_data(
    backend=DataBackend.POLARS,
    query=Path("queries/large_dataset.sql"),
    destination=Path("data/output/dataset.parquet"),
    force=False
)
```

### Enums

#### `DataBackend`
- `DataBackend.PANDAS`: Use Pandas for data processing
- `DataBackend.POLARS`: Use Polars for data processing

#### `ConnectorType`
- `ConnectorType.RADIUS`: Connect to Radius database
- `ConnectorType.SQLITE`: Connect to SQLite database

## Project Structure

```
dwh_helpers_project/
├── README.md                    # This file
├── pyproject.toml              # Project configuration
├── .env                        # Environment variables (not in repo)
├── .env.template              # Environment variables template
│
├── src/dwh_helpers/            # Main package
│   ├── __init__.py
│   ├── wrappers.py            # User-facing API functions
│   ├── backends/              # Backend implementations
│   │   ├── backends.py        # Pandas and Polars backends
│   │   └── connections.py     # Database connectors
│   ├── cli/                   # Command-line interface
│   ├── helpers/               # Utility functions
│   └── __pycache__/           # Cache files
│
├── data/                      # Data files
│   ├── sql/                   # SQL query files
│   └── load_from_dwh/         # Output data
│
├── scripts/                   # Development and utility scripts
├── tests/                     # Unit tests (to be added)
└── docs/                      # Documentation
```

## Database Connectors

### Radius Connector

Connects to Radius data warehouse using SQL Server (pymssql).

**Requirements:**
- Valid credentials in `.env`: `DB_USERNAME`, `DB_PASSWORD`, `SERVER`, `DATABASE`

### SQLite Connector

Connects to local SQLite database files.

**Requirements:**
- Path to database file passed as `db_path` parameter

## SQL Query Files

SQL queries should be stored in separate `.sql` files (typically in `data/sql/`).

**Example query file** (`data/sql/users.sql`):
```sql
SELECT 
    user_id,
    username,
    email,
    created_at
FROM users
WHERE created_at > '2024-01-01'
ORDER BY created_at DESC
```

The `load_data` function expects the file path to the SQL file, not the SQL string directly.

## Development

### Running Scripts

Example scripts are provided in the `scripts/` directory:

```bash
# Check package installation
python scripts/260129_check_package.py

# Analyze data
python scripts/data_analysis.py
```

### Project Dependencies

Core dependencies:
- `loguru`: Advanced logging
- `pymssql`: SQL Server connector
- `python-dotenv`: Environment configuration
- `pandas`: Data manipulation with Pandas backend
- `polars`: High-performance data manipulation with Polars backend
- `pyarrow`: Parquet file support
- `openpyxl`: Excel file support
- `rich`: Rich terminal output

## Notes

- The package requires Python 3.13+
- For large datasets, the Polars backend offers better performance
- All SQL files should be UTF-8 encoded
- Parquet is the default file format for data storage

## Support and Contributing

For issues, questions, or contributions, please contact the project maintainer.

**Author:** Fabrice De Zanet (Université de Liège)  
**Email:** fabrice.dezanet@uliege.be
