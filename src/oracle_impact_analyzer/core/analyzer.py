"""Main impact analysis orchestrator."""

from datetime import datetime
from typing import Any, Optional

from oracle_impact_analyzer.config.settings import OracleSettings
from oracle_impact_analyzer.core.models import (
    ChangeType,
    ColumnImpactAnalysis,
    ConstraintInfo,
    DependentObject,
    ForeignKeyReference,
    IndexInfo,
    ProcedureImpactAnalysis,
    SourceReference,
    SynonymInfo,
    TableImpactAnalysis,
    TriggerInfo,
    ViewInfo,
)
from oracle_impact_analyzer.core.risk_assessor import RiskAssessor
from oracle_impact_analyzer.database.connection import OracleConnectionManager
from oracle_impact_analyzer.database.executor import QueryExecutor


class ImpactAnalyzer:
    """Orchestrates impact analysis for Oracle database objects."""

    def __init__(self, settings: OracleSettings):
        """Initialize the analyzer.

        Args:
            settings: Oracle connection settings
        """
        self.settings = settings
        self.conn_manager = OracleConnectionManager(settings)
        self.executor = QueryExecutor(self.conn_manager)
        self.risk_assessor = RiskAssessor()

    def analyze_table(
        self,
        table_name: str,
        schema: Optional[str] = None,
        include_synonyms: bool = True,
    ) -> TableImpactAnalysis:
        """Perform comprehensive impact analysis on a table.

        Args:
            table_name: Name of the table to analyze
            schema: Schema name (defaults to current user)
            include_synonyms: Whether to include synonym analysis

        Returns:
            TableImpactAnalysis with all dependencies and risk assessment
        """
        table_name = table_name.upper()
        schema_name = self.settings.get_schema(schema)

        # Gather all dependency information
        raw_dependencies = self.executor.get_table_dependencies(table_name)
        raw_triggers = self.executor.get_triggers_on_table(table_name)
        raw_constraints = self.executor.get_constraints_on_table(table_name)
        raw_foreign_keys = self.executor.get_foreign_key_references(table_name)
        raw_views = self.executor.get_views_using_table(table_name)
        raw_source_refs = self.executor.get_table_direct_usage(table_name)

        synonyms: list[SynonymInfo] = []
        if include_synonyms:
            raw_synonyms = self.executor.get_synonyms_for_object(table_name)
            synonyms = self._map_synonyms(raw_synonyms)

        # Map raw data to models
        dependencies = self._map_dependencies(raw_dependencies)
        triggers = self._map_triggers(raw_triggers)
        constraints = self._map_constraints(raw_constraints)
        foreign_keys = self._map_foreign_keys(raw_foreign_keys)
        views = self._map_views(raw_views)
        source_references = self._map_source_references(raw_source_refs)

        # Calculate risk assessment
        risk_assessment = self.risk_assessor.assess_table_change(
            dependencies=raw_dependencies,
            triggers=raw_triggers,
            constraints=raw_constraints,
            foreign_keys=raw_foreign_keys,
            views=raw_views,
        )

        return TableImpactAnalysis(
            table_name=table_name,
            schema_name=schema_name,
            analysis_timestamp=datetime.now(),
            dependencies=dependencies,
            source_references=source_references,
            triggers=triggers,
            constraints=constraints,
            foreign_key_references=foreign_keys,
            views=views,
            synonyms=synonyms,
            risk_assessment=risk_assessment,
        )

    def analyze_column(
        self,
        table_name: str,
        column_name: str,
        change_type: ChangeType,
        schema: Optional[str] = None,
    ) -> ColumnImpactAnalysis:
        """Analyze impact of changes to a column.

        Args:
            table_name: Table containing the column
            column_name: Column to analyze
            change_type: Type of change (add, modify, rename, drop)
            schema: Schema name (defaults to current user)

        Returns:
            ColumnImpactAnalysis with references and risk assessment
        """
        table_name = table_name.upper()
        column_name = column_name.upper()
        schema_name = self.settings.get_schema(schema)

        # Gather column-specific information
        raw_references = self.executor.get_column_references(column_name)
        raw_constraints = self.executor.get_column_in_constraints(table_name, column_name)
        raw_indexes = self.executor.get_indexes_on_column(table_name, column_name)

        # Map raw data to models
        source_references = self._map_source_references(raw_references)
        constraints = self._map_column_constraints(raw_constraints)
        indexes = self._map_indexes(raw_indexes)

        # Calculate risk assessment
        risk_assessment = self.risk_assessor.assess_column_change(
            change_type=change_type,
            references=raw_references,
            constraints=raw_constraints,
            indexes=raw_indexes,
        )

        return ColumnImpactAnalysis(
            table_name=table_name,
            column_name=column_name,
            change_type=change_type,
            schema_name=schema_name,
            analysis_timestamp=datetime.now(),
            source_references=source_references,
            constraints=constraints,
            indexes=indexes,
            risk_assessment=risk_assessment,
        )

    def analyze_procedure(
        self,
        object_name: str,
        object_type: str = "PROCEDURE",
        schema: Optional[str] = None,
    ) -> ProcedureImpactAnalysis:
        """Analyze what calls a procedure or function.

        Args:
            object_name: Name of the procedure/function
            object_type: Type (PROCEDURE, FUNCTION, or PACKAGE)
            schema: Schema name (defaults to current user)

        Returns:
            ProcedureImpactAnalysis with callers and risk assessment
        """
        object_name = object_name.upper()
        object_type = object_type.upper()
        schema_name = self.settings.get_schema(schema)

        # Get callers
        raw_callers = self.executor.get_procedure_callers(object_name)

        # Map to models
        callers = self._map_callers(raw_callers)

        # Calculate risk assessment
        risk_assessment = self.risk_assessor.assess_procedure_change(
            callers=raw_callers,
        )

        return ProcedureImpactAnalysis(
            object_name=object_name,
            object_type=object_type,
            schema_name=schema_name,
            analysis_timestamp=datetime.now(),
            callers=callers,
            risk_assessment=risk_assessment,
        )

    def test_connection(self) -> tuple[bool, str]:
        """Test database connectivity.

        Returns:
            Tuple of (success, message)
        """
        return self.conn_manager.test_connection()

    def close(self) -> None:
        """Close database connection."""
        self.conn_manager.disconnect()

    def __enter__(self) -> "ImpactAnalyzer":
        """Enter context manager."""
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Exit context manager."""
        self.close()

    # Mapping methods

    def _map_dependencies(
        self,
        raw: list[dict[str, Any]],
    ) -> list[DependentObject]:
        """Map raw dependency data to model objects."""
        return [
            DependentObject(
                name=d.get("dependent_name", ""),
                object_type=d.get("dependent_type", ""),
                status=d.get("object_status"),
                created=d.get("created"),
                last_modified=d.get("last_ddl_time"),
            )
            for d in raw
        ]

    def _map_callers(
        self,
        raw: list[dict[str, Any]],
    ) -> list[DependentObject]:
        """Map raw caller data to model objects."""
        return [
            DependentObject(
                name=c.get("caller_name", ""),
                object_type=c.get("caller_type", ""),
                status=c.get("status"),
                last_modified=c.get("last_ddl_time"),
            )
            for c in raw
        ]

    def _map_source_references(
        self,
        raw: list[dict[str, Any]],
    ) -> list[SourceReference]:
        """Map raw source reference data to model objects."""
        return [
            SourceReference(
                object_name=r.get("object_name", ""),
                object_type=r.get("object_type", ""),
                line_number=r.get("line_number", 0),
                source_line=r.get("source_line", "").strip(),
            )
            for r in raw
        ]

    def _map_triggers(
        self,
        raw: list[dict[str, Any]],
    ) -> list[TriggerInfo]:
        """Map raw trigger data to model objects."""
        return [
            TriggerInfo(
                trigger_name=t.get("trigger_name", ""),
                trigger_type=t.get("trigger_type", ""),
                triggering_event=t.get("triggering_event", ""),
                table_name=t.get("table_name", ""),
                status=t.get("status", ""),
            )
            for t in raw
        ]

    def _map_constraints(
        self,
        raw: list[dict[str, Any]],
    ) -> list[ConstraintInfo]:
        """Map raw constraint data to model objects."""
        return [
            ConstraintInfo(
                constraint_name=c.get("constraint_name", ""),
                constraint_type=c.get("constraint_type", ""),
                column_name=c.get("column_name", ""),
                status=c.get("status", ""),
                position=c.get("position"),
                referenced_table=c.get("referenced_table"),
                referenced_constraint=c.get("referenced_constraint"),
            )
            for c in raw
        ]

    def _map_column_constraints(
        self,
        raw: list[dict[str, Any]],
    ) -> list[ConstraintInfo]:
        """Map raw column constraint data to model objects."""
        return [
            ConstraintInfo(
                constraint_name=c.get("constraint_name", ""),
                constraint_type=c.get("constraint_type", ""),
                column_name=c.get("column_name", ""),
                status=c.get("status", ""),
                position=c.get("position"),
            )
            for c in raw
        ]

    def _map_foreign_keys(
        self,
        raw: list[dict[str, Any]],
    ) -> list[ForeignKeyReference]:
        """Map raw foreign key data to model objects."""
        return [
            ForeignKeyReference(
                referencing_table=fk.get("referencing_table", ""),
                constraint_name=fk.get("constraint_name", ""),
                referencing_column=fk.get("referencing_column", ""),
                referenced_column=fk.get("referenced_column", ""),
            )
            for fk in raw
        ]

    def _map_views(
        self,
        raw: list[dict[str, Any]],
    ) -> list[ViewInfo]:
        """Map raw view data to model objects."""
        return [
            ViewInfo(
                view_name=v.get("view_name", ""),
                status=v.get("status"),
                last_modified=v.get("last_ddl_time"),
            )
            for v in raw
        ]

    def _map_synonyms(
        self,
        raw: list[dict[str, Any]],
    ) -> list[SynonymInfo]:
        """Map raw synonym data to model objects."""
        return [
            SynonymInfo(
                synonym_name=s.get("synonym_name", ""),
                table_owner=s.get("table_owner"),
                table_name=s.get("table_name", ""),
                synonym_type=s.get("synonym_type", "PRIVATE"),
            )
            for s in raw
        ]

    def _map_indexes(
        self,
        raw: list[dict[str, Any]],
    ) -> list[IndexInfo]:
        """Map raw index data to model objects."""
        return [
            IndexInfo(
                index_name=i.get("index_name", ""),
                index_type=i.get("index_type", ""),
                uniqueness=i.get("uniqueness", ""),
                status=i.get("status", ""),
                column_position=i.get("column_position", 0),
            )
            for i in raw
        ]
