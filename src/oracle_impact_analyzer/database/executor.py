"""Query execution utilities."""

from typing import Any

from oracle_impact_analyzer.database.connection import OracleConnectionManager
from oracle_impact_analyzer.database.queries import QUERIES, QueryTemplate


class QueryExecutor:
    """Executes parameterized queries against Oracle database."""

    def __init__(self, connection_manager: OracleConnectionManager):
        """Initialize query executor.

        Args:
            connection_manager: Database connection manager
        """
        self.conn_manager = connection_manager

    def execute(
        self,
        query_name: str,
        params: dict[str, Any]
    ) -> list[dict[str, Any]]:
        """Execute a named query template.

        Args:
            query_name: Name of query template from QUERIES
            params: Parameters to bind to query

        Returns:
            List of result dictionaries

        Raises:
            KeyError: If query name not found
        """
        if query_name not in QUERIES:
            raise KeyError(f"Unknown query: {query_name}")

        template: QueryTemplate = QUERIES[query_name]
        return self.conn_manager.execute_query(template.sql, params)

    def execute_raw(
        self,
        sql: str,
        params: dict[str, Any] | None = None
    ) -> list[dict[str, Any]]:
        """Execute a raw SQL query.

        Args:
            sql: SQL query string
            params: Optional parameters to bind

        Returns:
            List of result dictionaries
        """
        return self.conn_manager.execute_query(sql, params)

    def get_table_dependencies(self, table_name: str) -> list[dict[str, Any]]:
        """Get all objects that depend on a table.

        Args:
            table_name: Table name to analyze

        Returns:
            List of dependent objects
        """
        return self.execute("table_dependencies", {"table_name": table_name.upper()})

    def get_table_direct_usage(self, table_name: str) -> list[dict[str, Any]]:
        """Get source code references to a table.

        Args:
            table_name: Table name to search for

        Returns:
            List of source code references
        """
        return self.execute("table_direct_usage", {"table_name": table_name.upper()})

    def get_column_references(self, column_name: str) -> list[dict[str, Any]]:
        """Get source code references to a column.

        Args:
            column_name: Column name to search for

        Returns:
            List of source code references
        """
        return self.execute("column_references", {"column_name": column_name.upper()})

    def get_procedure_callers(self, object_name: str) -> list[dict[str, Any]]:
        """Get objects that call a procedure/function.

        Args:
            object_name: Procedure or function name

        Returns:
            List of caller objects
        """
        return self.execute("procedure_callers", {"object_name": object_name.upper()})

    def get_triggers_on_table(self, table_name: str) -> list[dict[str, Any]]:
        """Get triggers defined on a table.

        Args:
            table_name: Table name

        Returns:
            List of triggers
        """
        return self.execute("triggers_on_table", {"table_name": table_name.upper()})

    def get_constraints_on_table(self, table_name: str) -> list[dict[str, Any]]:
        """Get constraints on a table.

        Args:
            table_name: Table name

        Returns:
            List of constraints
        """
        return self.execute("constraints_on_table", {"table_name": table_name.upper()})

    def get_foreign_key_references(self, table_name: str) -> list[dict[str, Any]]:
        """Get tables with foreign keys pointing to this table.

        Args:
            table_name: Table name

        Returns:
            List of referencing tables
        """
        return self.execute("foreign_key_references", {"table_name": table_name.upper()})

    def get_views_using_table(self, table_name: str) -> list[dict[str, Any]]:
        """Get views that reference a table.

        Args:
            table_name: Table name

        Returns:
            List of views
        """
        return self.execute("views_using_table", {"table_name": table_name.upper()})

    def get_synonyms_for_object(self, object_name: str) -> list[dict[str, Any]]:
        """Get synonyms pointing to an object.

        Args:
            object_name: Object name

        Returns:
            List of synonyms
        """
        return self.execute("synonyms_for_object", {"object_name": object_name.upper()})

    def get_column_in_constraints(
        self,
        table_name: str,
        column_name: str
    ) -> list[dict[str, Any]]:
        """Get constraints involving a specific column.

        Args:
            table_name: Table name
            column_name: Column name

        Returns:
            List of constraints
        """
        return self.execute(
            "column_in_constraints",
            {"table_name": table_name.upper(), "column_name": column_name.upper()}
        )

    def get_indexes_on_column(
        self,
        table_name: str,
        column_name: str
    ) -> list[dict[str, Any]]:
        """Get indexes that include a specific column.

        Args:
            table_name: Table name
            column_name: Column name

        Returns:
            List of indexes
        """
        return self.execute(
            "indexes_on_column",
            {"table_name": table_name.upper(), "column_name": column_name.upper()}
        )

    def get_materialized_views_using_table(self, table_name: str) -> list[dict[str, Any]]:
        """Get materialized views that reference a table.

        Args:
            table_name: Table name

        Returns:
            List of materialized views
        """
        return self.execute(
            "materialized_views_using_table",
            {"table_name": table_name.upper()}
        )
