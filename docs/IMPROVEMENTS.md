# Package Maintainability Improvements

## Overview
This document outlines three key recommendations to improve the maintainability of the `dwh-helpers` package. These recommendations are based on code review focusing on simplicity, clarity, and maintainability principles.

---

## 1. Fix Incomplete Implementation in `load_schema.py`

**Priority:** HIGH 🔴

### Current Issue
The [load_schema.py](../src/dwh_helpers/load_schema.py) file contains broken code with undefined variables (`query` and `columns`):

```python
def load_schema() -> SchemaInfo:
    return SchemaInfo(query=query, columns=columns)  # NameError: query and columns are not defined
```

### Impact
- This code will raise a `NameError` at runtime
- The module is currently non-functional
- Creates confusion about the intended purpose of this module

### Recommendation
Either:
1. **Complete the implementation** with proper logic to load schema information from a configuration file (e.g., YAML)
2. **Remove the file entirely** if it's not currently needed
3. **Mark it as TODO** with clear comments if it's planned for future development

### Benefits
- Eliminates runtime errors
- Clarifies the module's purpose and status
- Prevents confusion for future maintainers

---

## 2. Consolidate Duplicate Code Between Backend Implementations

**Priority:** MEDIUM 🟡

### Current Issue
The `PandasBackend` and `PolarsBackend` classes in [backends.py](../src/dwh_helpers/backends/backends.py) contain significant code duplication:

- Both implement nearly identical `check_query()` methods
- Both have similar `save_data()` logic with match statements
- Error handling and logging are duplicated
- The `read_query()` helper function is used identically in both

### Impact
- Maintenance burden: bug fixes must be applied twice
- Inconsistency risk: implementations can drift over time
- Harder to test: duplicate test cases needed
- Violates DRY (Don't Repeat Yourself) principle

### Recommendation
Create a **base backend class** with shared functionality:

```python
class BaseBackend:
    """Base class with common backend functionality."""
    
    def __init__(self, connector: ConnectorType, **kwargs):
        self.conn = select_connector(connector, **kwargs).connection()
    
    def check_query(self, query: str) -> None:
        """Common query validation logic."""
        sql = read_query(query)
        with self.conn as conn:
            q_count = f"SELECT COUNT(*) AS n FROM ({sql}) Q"
            # Backend-specific execution handled by subclasses
            self._execute_count_query(q_count)
    
    def _execute_count_query(self, query: str):
        """Override in subclasses."""
        raise NotImplementedError
```

Then have `PandasBackend` and `PolarsBackend` inherit from this base class and only implement backend-specific logic.

### Benefits
- Single source of truth for shared logic
- Easier maintenance and testing
- Clearer separation of concerns
- Reduces code by ~30-40%

---

## 3. Add Missing Tests and Documentation

**Priority:** MEDIUM 🟡

### Current Issue
The package lacks:
- **Unit tests**: No test files found in the workspace
- **Documentation**: [README.md](../README.md) is empty
- **API documentation**: Functions lack usage examples
- **Package description**: Generic "Add your description here" in [pyproject.toml](../pyproject.toml)

### Impact
- New contributors cannot understand how to use the package
- Regression bugs may go undetected
- Difficult to onboard new team members
- Unclear what the package does and how to use it

### Recommendation
Implement a minimal testing and documentation structure:

1. **Create test directory structure:**
   ```
   tests/
   ├── __init__.py
   ├── test_backends.py
   ├── test_connections.py
   └── test_wrappers.py
   ```

2. **Write basic unit tests** for core functionality (at minimum test the connection factories and backend selection logic)

3. **Fill the README.md** with:
   - Package description and purpose
   - Installation instructions
   - Basic usage examples
   - Environment variables needed (`.env` template)

4. **Update pyproject.toml** with proper description

5. **Add docstring examples** to main public functions showing typical usage

### Benefits
- Confidence in code changes
- Faster onboarding
- Clearer API contract
- Easier debugging with concrete examples

---

## Implementation Priority

1. **First:** Fix `load_schema.py` (critical bug)
2. **Second:** Add README and basic documentation (unblocks users)
3. **Third:** Consolidate backend code (improves maintainability)
4. **Fourth:** Add test suite (enables confident refactoring)

---

## Additional Notes

**Positive Aspects Already in Place:**
- ✅ Good use of type hints
- ✅ Proper logging with `loguru`
- ✅ Clean separation of concerns (backends, connections, wrappers)
- ✅ Protocol-based design for extensibility
- ✅ Environment variable configuration with `python-dotenv`

The package has a solid foundation. These three improvements will significantly enhance its long-term maintainability while keeping the code simple and clear.
