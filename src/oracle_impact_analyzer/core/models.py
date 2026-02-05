"""Pydantic data models for impact analysis."""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class ObjectType(str, Enum):
    """Oracle object types."""

    TABLE = "TABLE"
    VIEW = "VIEW"
    MATERIALIZED_VIEW = "MATERIALIZED VIEW"
    PROCEDURE = "PROCEDURE"
    FUNCTION = "FUNCTION"
    PACKAGE = "PACKAGE"
    PACKAGE_BODY = "PACKAGE BODY"
    TRIGGER = "TRIGGER"
    TYPE = "TYPE"
    TYPE_BODY = "TYPE BODY"
    SYNONYM = "SYNONYM"
    INDEX = "INDEX"
    CONSTRAINT = "CONSTRAINT"
    SEQUENCE = "SEQUENCE"


class ChangeType(str, Enum):
    """Types of changes that can be analyzed."""

    ADD = "add"
    MODIFY = "modify"
    RENAME = "rename"
    DROP = "drop"


class RiskLevel(str, Enum):
    """Risk levels for changes."""

    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    NONE = "NONE"


class DependentObject(BaseModel):
    """Represents an object that depends on the analyzed object."""

    name: str = Field(description="Object name")
    object_type: str = Field(description="Type of the object")
    status: Optional[str] = Field(default=None, description="Object status (VALID/INVALID)")
    created: Optional[datetime] = Field(default=None, description="Creation timestamp")
    last_modified: Optional[datetime] = Field(default=None, description="Last DDL timestamp")


class SourceReference(BaseModel):
    """Represents a source code reference to an object."""

    object_name: str = Field(description="Name of the object containing the reference")
    object_type: str = Field(description="Type of the containing object")
    line_number: int = Field(description="Line number of the reference")
    source_line: str = Field(description="Source code line content")


class TriggerInfo(BaseModel):
    """Information about a trigger."""

    trigger_name: str
    trigger_type: str
    triggering_event: str
    table_name: str
    status: str


class ConstraintInfo(BaseModel):
    """Information about a constraint."""

    constraint_name: str
    constraint_type: str
    column_name: str
    status: str
    position: Optional[int] = None
    referenced_table: Optional[str] = None
    referenced_constraint: Optional[str] = None


class ForeignKeyReference(BaseModel):
    """Information about a foreign key reference."""

    referencing_table: str
    constraint_name: str
    referencing_column: str
    referenced_column: str


class IndexInfo(BaseModel):
    """Information about an index."""

    index_name: str
    index_type: str
    uniqueness: str
    status: str
    column_position: int


class ViewInfo(BaseModel):
    """Information about a view."""

    view_name: str
    status: Optional[str] = None
    last_modified: Optional[datetime] = None


class SynonymInfo(BaseModel):
    """Information about a synonym."""

    synonym_name: str
    table_owner: Optional[str] = None
    table_name: str
    synonym_type: str  # PRIVATE or PUBLIC


class RiskFactor(BaseModel):
    """Individual risk factor contributing to overall assessment."""

    name: str = Field(description="Name of the risk factor")
    level: RiskLevel = Field(description="Risk level for this factor")
    description: str = Field(description="Human-readable description")
    affected_objects: list[str] = Field(
        default_factory=list,
        description="List of affected object names"
    )


class RiskAssessment(BaseModel):
    """Complete risk assessment for a proposed change."""

    overall_level: RiskLevel = Field(description="Overall risk level")
    score: int = Field(ge=0, le=100, description="Risk score 0-100")
    factors: list[RiskFactor] = Field(
        default_factory=list,
        description="Individual risk factors"
    )
    recommendations: list[str] = Field(
        default_factory=list,
        description="Actionable recommendations"
    )
    testing_requirements: list[str] = Field(
        default_factory=list,
        description="Testing checklist items"
    )


class TableImpactAnalysis(BaseModel):
    """Complete impact analysis for a table."""

    table_name: str = Field(description="Analyzed table name")
    schema_name: str = Field(description="Schema name")
    analysis_timestamp: datetime = Field(
        default_factory=datetime.now,
        description="When the analysis was performed"
    )

    # Dependencies
    dependencies: list[DependentObject] = Field(
        default_factory=list,
        description="Objects that depend on this table"
    )
    source_references: list[SourceReference] = Field(
        default_factory=list,
        description="Source code references"
    )

    # Related objects
    triggers: list[TriggerInfo] = Field(
        default_factory=list,
        description="Triggers on this table"
    )
    constraints: list[ConstraintInfo] = Field(
        default_factory=list,
        description="Constraints on this table"
    )
    foreign_key_references: list[ForeignKeyReference] = Field(
        default_factory=list,
        description="Tables with FKs pointing to this table"
    )
    views: list[ViewInfo] = Field(
        default_factory=list,
        description="Views referencing this table"
    )
    synonyms: list[SynonymInfo] = Field(
        default_factory=list,
        description="Synonyms pointing to this table"
    )

    # Risk assessment
    risk_assessment: RiskAssessment = Field(description="Risk assessment results")

    @property
    def total_affected_objects(self) -> int:
        """Total count of affected objects."""
        return (
            len(self.dependencies)
            + len(self.triggers)
            + len(self.foreign_key_references)
            + len(self.views)
        )


class ColumnImpactAnalysis(BaseModel):
    """Complete impact analysis for a column change."""

    table_name: str = Field(description="Table containing the column")
    column_name: str = Field(description="Analyzed column name")
    change_type: ChangeType = Field(description="Type of change being analyzed")
    schema_name: str = Field(description="Schema name")
    analysis_timestamp: datetime = Field(
        default_factory=datetime.now,
        description="When the analysis was performed"
    )

    # References
    source_references: list[SourceReference] = Field(
        default_factory=list,
        description="Source code references to this column"
    )
    constraints: list[ConstraintInfo] = Field(
        default_factory=list,
        description="Constraints involving this column"
    )
    indexes: list[IndexInfo] = Field(
        default_factory=list,
        description="Indexes including this column"
    )

    # Risk assessment
    risk_assessment: RiskAssessment = Field(description="Risk assessment results")


class ProcedureImpactAnalysis(BaseModel):
    """Complete impact analysis for a procedure/function."""

    object_name: str = Field(description="Analyzed procedure/function name")
    object_type: str = Field(description="PROCEDURE, FUNCTION, or PACKAGE")
    schema_name: str = Field(description="Schema name")
    analysis_timestamp: datetime = Field(
        default_factory=datetime.now,
        description="When the analysis was performed"
    )

    # Callers
    callers: list[DependentObject] = Field(
        default_factory=list,
        description="Objects that call this procedure/function"
    )

    # Risk assessment
    risk_assessment: RiskAssessment = Field(description="Risk assessment results")
