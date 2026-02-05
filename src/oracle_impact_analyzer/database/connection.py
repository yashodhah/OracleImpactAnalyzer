"""Oracle database connection management."""

from contextlib import contextmanager
from typing import Any, Generator, Optional

import oracledb

from oracle_impact_analyzer.config.credentials import CredentialManager
from oracle_impact_analyzer.config.settings import OracleSettings


class ConnectionError(Exception):
    """Raised when database connection fails."""


class OracleConnectionManager:
    """Manages Oracle database connections.

    Uses python-oracledb in thin mode (no Oracle Instant Client required).
    """

    def __init__(self, settings: OracleSettings):
        """Initialize connection manager.

        Args:
            settings: Oracle connection settings
        """
        self.settings = settings
        self._connection: Optional[oracledb.Connection] = None

    def _get_password(self) -> str:
        """Get password from settings or credential manager.

        Returns:
            Password string

        Raises:
            ConnectionError: If no password is available
        """
        # Check settings first
        if self.settings.password:
            return self.settings.password.get_secret_value()

        # Fall back to credential manager
        password = CredentialManager.get_password(self.settings.username)
        if password:
            return password.get_secret_value()

        raise ConnectionError(
            f"No password found for user '{self.settings.username}'. "
            "Run 'oracle-impact configure' to set up credentials."
        )

    def connect(self) -> oracledb.Connection:
        """Establish database connection.

        Returns:
            Oracle database connection

        Raises:
            ConnectionError: If connection fails
        """
        if self._connection is not None:
            return self._connection

        try:
            password = self._get_password()
            self._connection = oracledb.connect(
                user=self.settings.username,
                password=password,
                dsn=self.settings.dsn,
            )
            return self._connection
        except oracledb.Error as e:
            raise ConnectionError(f"Failed to connect to Oracle: {e}") from e

    def disconnect(self) -> None:
        """Close the database connection."""
        if self._connection is not None:
            try:
                self._connection.close()
            except oracledb.Error:
                pass  # Ignore errors during close
            finally:
                self._connection = None

    @contextmanager
    def connection(self) -> Generator[oracledb.Connection, None, None]:
        """Context manager for database connection.

        Yields:
            Oracle database connection
        """
        conn = self.connect()
        try:
            yield conn
        finally:
            # Keep connection open for reuse within the same session
            pass

    @contextmanager
    def cursor(self) -> Generator[oracledb.Cursor, None, None]:
        """Context manager for database cursor.

        Yields:
            Oracle database cursor
        """
        with self.connection() as conn:
            cursor = conn.cursor()
            try:
                yield cursor
            finally:
                cursor.close()

    def execute_query(
        self,
        sql: str,
        params: Optional[dict[str, Any]] = None
    ) -> list[dict[str, Any]]:
        """Execute a query and return results as list of dicts.

        Args:
            sql: SQL query to execute
            params: Named parameters for the query

        Returns:
            List of dictionaries with column names as keys
        """
        with self.cursor() as cursor:
            cursor.execute(sql, params or {})
            columns = [col[0].lower() for col in cursor.description]
            rows = cursor.fetchall()
            return [dict(zip(columns, row)) for row in rows]

    def test_connection(self) -> tuple[bool, str]:
        """Test database connectivity.

        Returns:
            Tuple of (success, message)
        """
        try:
            with self.cursor() as cursor:
                cursor.execute("SELECT 1 FROM DUAL")
                cursor.fetchone()

            # Get additional info
            with self.cursor() as cursor:
                cursor.execute("SELECT SYS_CONTEXT('USERENV', 'CURRENT_SCHEMA') FROM DUAL")
                schema = cursor.fetchone()[0]

            return True, f"Connected successfully. Current schema: {schema}"

        except ConnectionError as e:
            return False, str(e)
        except oracledb.Error as e:
            return False, f"Connection test failed: {e}"

    def __enter__(self) -> "OracleConnectionManager":
        """Enter context manager."""
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Exit context manager and close connection."""
        self.disconnect()
