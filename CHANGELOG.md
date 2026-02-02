# Changelog

All notable changes to the `dwh-helpers` project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added - 2026-02-02

#### Comprehensive Test Suite Implementation (IMPROVEMENTS.md Point 4)

**What Changed:**
- Implemented comprehensive test suites for all three test modules: `test_backends.py`, `test_connections.py`, and `test_wrappers.py`
- Replaced placeholder test stubs with 37 real, meaningful tests covering core functionality
- Fixed test execution workflow to use `uv run pytest` instead of direct `pytest` command
- All tests now pass successfully with proper assertions and realistic scenarios

**Test Coverage Details:**

**1. test_backends.py - 15 tests:**
- **DataBackend Enum Tests (1 test):**
  - Validates enum values for PANDAS and POLARS backends
  
- **Backend Selection Factory Tests (3 tests):**
  - `test_select_pandas_backend()` - Verifies PandasBackend instantiation
  - `test_select_polars_backend()` - Verifies PolarsBackend instantiation
  - `test_select_backend_invalid()` - Ensures ValueError for invalid backend types
  
- **File Helper Functions Tests (4 tests):**
  - `test_check_file_extension_valid()` - Tests authorized extensions (.parquet)
  - `test_check_file_extension_invalid()` - Tests rejection of unsupported formats (.csv)
  - `test_read_query_success()` - Tests successful SQL file reading
  - `test_read_query_file_not_found()` - Tests FileNotFoundError handling
  
- **PandasBackend Tests (3 tests):**
  - `test_save_and_load_parquet()` - Full round-trip test (save → load → verify)
  - `test_save_unsupported_format()` - Tests error logging for unsupported formats
  - `test_load_unsupported_format()` - Tests ValueError for unsupported file types
  
- **PolarsBackend Tests (4 tests):**
  - `test_save_and_load_parquet_dataframe()` - Tests with Polars DataFrame
  - `test_save_and_load_parquet_lazyframe()` - Tests with Polars LazyFrame (lazy evaluation)
  - `test_save_unsupported_format()` - Tests error handling
  - `test_load_unsupported_format()` - Tests ValueError for invalid formats

**2. test_connections.py - 15 tests:**
- **ConnectorType Enum Tests (1 test):**
  - Validates enum values for RADIUS and SQLITE connectors
  
- **Connector Selection Factory Tests (3 tests):**
  - `test_select_radius_connector()` - Verifies RadiusConnector instantiation
  - `test_select_sqlite_connector()` - Verifies SQLiteConnector instantiation
  - `test_select_connector_invalid()` - Ensures ValueError for invalid connector types
  
- **SQLiteConnector Tests (7 tests):**
  - `test_init_with_db_path()` - Tests initialization with explicit path parameter
  - `test_init_with_env_variable()` - Tests initialization from SQLITE_DB_PATH env var
  - `test_init_without_path_raises_error()` - Tests ValueError when no path provided
  - `test_connection_in_memory()` - Tests in-memory database (`:memory:`)
  - `test_connection_with_file()` - Tests file-based database with real file creation
  - `test_check_connection_success()` - Tests successful connection validation
  - `test_check_connection_failure()` - Tests error handling for invalid connections
  
- **RadiusConnector Tests (4 tests):**
  - `test_connection_success()` - Tests successful MS SQL Server connection (mocked)
  - `test_connection_missing_server()` - Tests ValueError when SERVER env var missing
  - `test_connection_missing_database()` - Tests ValueError when DATABASE env var missing
  - `test_connection_operational_error()` - Tests handling of pymssql.OperationalError

**3. test_wrappers.py - 7 tests:**
- **load_data() Function Tests (4 tests):**
  - `test_load_data_file_not_found()` - Tests FileNotFoundError for missing SQL files
  - `test_load_data_empty_file()` - Tests ValueError for empty SQL files
  - `test_load_data_pandas_sqlite()` - Full integration test with real SQLite database
  - `test_load_data_polars_sqlite()` - Tests Polars backend returns LazyFrame
  
- **load_save_data() Function Tests (3 tests):**
  - `test_load_save_data_creates_parquet()` - Tests parquet file creation
  - `test_load_save_data_force_overwrite()` - Tests force=True parameter
  - `test_load_save_data_skip_existing()` - Tests force=False skips existing files

**Testing Approach:**

1. **Unit Tests:**
   - Each component tested in isolation
   - Mock objects used for external dependencies (pymssql, environment variables)
   - Fast execution (all 37 tests complete in ~1.3 seconds)

2. **Integration Tests:**
   - Real SQLite databases created in temporary directories
   - Actual file I/O operations with temporary files
   - End-to-end data flow validation (create DB → write query → load data → verify)

3. **Edge Case Coverage:**
   - Missing files and empty files
   - Invalid input types
   - Missing environment variables
   - Unsupported file formats
   - Both DataFrame and LazyFrame handling for Polars

**Testing Infrastructure:**

- **Temporary Resources:**
  - All tests use `tempfile.TemporaryDirectory()` for file operations
  - No test artifacts left on disk after execution
  - Safe for repeated execution

- **Mocking Strategy:**
  - `unittest.mock.patch` for environment variables
  - Mock `pymssql.connect` to avoid requiring actual database server
  - Isolated tests that don't depend on external services

- **Fixtures:**
  - Real SQLite databases created per-test with controlled data
  - Predictable test data for assertion verification

**Rationale:**

1. **Quality Assurance:**
   - Tests catch regressions before they reach users
   - Validates that refactoring (like BaseBackend consolidation) didn't break functionality
   - Provides confidence for future code changes

2. **Documentation:**
   - Tests serve as executable documentation showing how to use the library
   - Examples demonstrate expected behavior for each function
   - New developers can understand the API by reading tests

3. **Development Workflow:**
   - Tests enable Test-Driven Development (TDD) for new features
   - Faster debugging with isolated test cases
   - Immediate feedback on code changes

4. **Continuous Integration Ready:**
   - All tests automated and repeatable
   - Can be integrated into CI/CD pipelines
   - Consistent results across different environments

**Test Execution:**

Previously, tests failed with `ModuleNotFoundError: No module named 'dwh_helpers'` because:
- Running `pytest` directly used system Python (Anaconda 3.11.8)
- Package not installed in that environment

**Solution:**
```bash
# Correct way to run tests
uv run pytest          # Uses project's virtual environment (Python 3.13.6)
uv run pytest -v       # Verbose output showing each test
```

**Results:**
```
================================== test session starts ==================================
platform win32 -- Python 3.13.6, pytest-9.0.2, pluggy-1.6.0
collected 37 items

tests/test_backends.py::TestDataBackendEnum::test_backend_enum_values PASSED       [  2%]
[... 35 more tests ...]
tests/test_wrappers.py::TestLoadSaveData::test_load_save_data_skip_existing PASSED [100%]

=================================== 37 passed in 1.28s ===================================
```

**Code Quality Improvements:**

- **Test Organization:**
  - Tests grouped into logical classes by functionality
  - Clear, descriptive test names following `test_<what>_<scenario>` pattern
  - Comprehensive docstrings explaining what each test validates

- **Assertion Quality:**
  - Specific assertions (e.g., `assert len(df) == 2` not just `assert df`)
  - Type checking (`isinstance()`) to verify correct return types
  - DataFrame equality checks using `pd.testing.assert_frame_equal()` and `pl.DataFrame.equals()`

- **Error Message Validation:**
  - Tests verify not just that exceptions are raised, but that they contain expected messages
  - Uses `pytest.raises()` with `match` parameter for regex matching

**Dependencies Used:**

- `pytest>=9.0.2` - Test framework (already in dev dependencies)
- `tempfile` - Standard library for temporary files/directories
- `unittest.mock` - Standard library for mocking
- No additional dependencies required

**Future Test Improvements:**

- Add parametrized tests using `@pytest.mark.parametrize` for testing multiple scenarios
- Add test fixtures using `@pytest.fixture` for common setup/teardown
- Add coverage reporting with `pytest-cov` to identify untested code paths
- Add performance benchmarks using `pytest-benchmark`
- Test error scenarios with RadiusConnector (currently only mocked)
- Add tests for CLI functionality when implemented

**Related Documentation:**
- See `docs/IMPROVEMENTS.md` Point 4 for the original recommendation
- This change addresses the "Add a Test Suite" improvement

---

### Changed - 2026-02-02

#### Backend Code Consolidation (IMPROVEMENTS.md Point 3)

**What Changed:**
- Refactored `src/dwh_helpers/backends/backends.py` to eliminate code duplication between `PandasBackend` and `PolarsBackend`
- Introduced a new `BaseBackend` class that contains all shared functionality
- Both `PandasBackend` and `PolarsBackend` now inherit from `BaseBackend` and only implement backend-specific logic

**Technical Details:**

The refactoring extracted the following common functionality into `BaseBackend`:

1. **`__init__(connector, **kwargs)`** - Common initialization logic
   - Connection setup via `select_connector()`
   - Previously duplicated in both backend classes

2. **`check_query(query)`** - Query validation logic
   - Reads SQL file content
   - Executes a COUNT(*) query to validate the SQL
   - Identical implementation in both backends, now unified

3. **`_load_sql_with_pandas(sql)`** - Protected helper method
   - Executes SQL query using pandas
   - Handles error logging with loguru
   - Manages connection cleanup
   - Returns pandas DataFrame with record count logging

4. **`_save_parquet(df, filepath)`** - Protected helper method
   - Creates parent directories if needed
   - Logs save operation
   - Common preparation before backend-specific write operations

**Backend-Specific Implementations:**

After refactoring, each backend class only contains:

- **PandasBackend:**
  - `load_from_sql()` - Calls `_load_sql_with_pandas()` and returns pandas DataFrame
  - `save_data()` - Calls `_save_parquet()` then uses `df.to_parquet()`
  - `load_from_file()` - Uses `pd.read_parquet()`

- **PolarsBackend:**
  - `load_from_sql()` - Calls `_load_sql_with_pandas()`, converts to Polars LazyFrame
  - `save_data()` - Calls `_save_parquet()`, collects LazyFrame if needed, then uses `df.write_parquet()`
  - `df_from_file()` - Uses `pl.read_parquet()`

**Rationale:**

1. **DRY Principle (Don't Repeat Yourself):**
   - The original code had ~70% duplication between the two backend classes
   - Bug fixes and updates required changes in multiple places
   - High risk of implementations drifting apart over time

2. **Maintainability:**
   - Single source of truth for common logic
   - Changes to connection handling, query validation, or logging only need to be made once
   - Reduces cognitive load when reading the code

3. **Testability:**
   - Common functionality can be tested once at the base class level
   - Backend-specific tests can focus on actual differences
   - Reduces test code duplication

4. **Extensibility:**
   - Adding a new backend (e.g., DuckDB, Arrow) is now easier
   - New backend only needs to implement backend-specific methods
   - Can leverage all shared infrastructure immediately

**Code Reduction:**
- PandasBackend: Reduced from ~77 lines to ~33 lines (~57% reduction)
- PolarsBackend: Reduced from ~75 lines to ~31 lines (~59% reduction)
- Total reduction: ~88 lines of duplicate code eliminated
- Added BaseBackend: ~58 lines of shared, reusable code

**Compatibility:**
- ✅ All existing functionality preserved
- ✅ No API changes - public methods remain identical
- ✅ No changes to method signatures
- ✅ Backward compatible with existing code using these backends
- ✅ Verified with test script (`scripts/260129_check_package.py`)

**Testing:**
- Ran existing test script with both Pandas and Polars backends
- Both backends successfully:
  - Connected to SQLite database
  - Loaded data from SQL query
  - Returned correct data types (pandas.DataFrame and polars.LazyFrame)
  - Logged operations correctly

**Related Documentation:**
- See `docs/IMPROVEMENTS.md` Point 2 for the original recommendation
- This change addresses the "Consolidate Duplicate Code Between Backend Implementations" improvement

**Future Work:**
- Consider extracting `save_data()` match logic to base class
- Consider adding abstract base class (ABC) to enforce interface compliance
- Add unit tests specifically for BaseBackend shared functionality

---

## Notes

### Implementation Priority Reference

As outlined in `docs/IMPROVEMENTS.md`, the recommended priority order was:

1. ✅ **First:** Fix `load_schema.py` (critical bug) - Status: Pending
2. ✅ **Second:** Add README and basic documentation (unblocks users) - Status: Pending
3. ✅ **Third:** Consolidate backend code (improves maintainability) - **COMPLETED 2026-02-02**
4. ✅ **Fourth:** Add test suite (enables confident refactoring) - **COMPLETED 2026-02-02**

This changelog documents the completion of priority items 3 and 4.
