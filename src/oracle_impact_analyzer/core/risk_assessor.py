"""Risk assessment algorithm for database changes."""

from typing import Any

from oracle_impact_analyzer.core.models import (
    ChangeType,
    RiskAssessment,
    RiskFactor,
    RiskLevel,
)


class RiskAssessor:
    """Calculates risk scores for database changes."""

    # Weight multipliers for different object types
    OBJECT_WEIGHTS: dict[str, int] = {
        "PACKAGE": 10,
        "PACKAGE BODY": 10,
        "TRIGGER": 9,
        "FOREIGN_KEY": 9,
        "PROCEDURE": 8,
        "FUNCTION": 8,
        "TYPE": 8,
        "TYPE BODY": 8,
        "CONSTRAINT": 7,
        "MATERIALIZED VIEW": 7,
        "VIEW": 6,
        "INDEX": 4,
        "SYNONYM": 3,
    }

    # Risk thresholds
    CRITICAL_THRESHOLD = 80
    HIGH_THRESHOLD = 50
    MEDIUM_THRESHOLD = 20

    # Base scores for change types
    CHANGE_TYPE_SCORES: dict[str, int] = {
        "drop": 30,
        "rename": 25,
        "modify": 15,
        "add": 5,
    }

    def assess_table_change(
        self,
        dependencies: list[dict[str, Any]],
        triggers: list[dict[str, Any]],
        constraints: list[dict[str, Any]],
        foreign_keys: list[dict[str, Any]],
        views: list[dict[str, Any]],
    ) -> RiskAssessment:
        """Assess risk of changes to a table.

        Args:
            dependencies: List of dependent objects
            triggers: List of triggers on the table
            constraints: List of constraints on the table
            foreign_keys: List of tables with FKs to this table
            views: List of views using the table

        Returns:
            RiskAssessment with score and recommendations
        """
        factors: list[RiskFactor] = []
        total_score = 0

        # Assess dependencies
        if dependencies:
            dep_score = self._calculate_dependency_score(dependencies)
            total_score += dep_score
            factors.append(
                RiskFactor(
                    name="Direct Dependencies",
                    level=self._score_to_level(dep_score),
                    description=f"{len(dependencies)} objects directly depend on this table",
                    affected_objects=[d.get("dependent_name", "") for d in dependencies],
                )
            )

        # Assess triggers (high impact)
        if triggers:
            trigger_score = len(triggers) * self.OBJECT_WEIGHTS["TRIGGER"]
            total_score += trigger_score
            factors.append(
                RiskFactor(
                    name="Triggers",
                    level=self._score_to_level(trigger_score),
                    description=f"{len(triggers)} triggers will be affected",
                    affected_objects=[t.get("trigger_name", "") for t in triggers],
                )
            )

        # Assess foreign keys (highest risk - referential integrity)
        if foreign_keys:
            fk_score = len(foreign_keys) * self.OBJECT_WEIGHTS["FOREIGN_KEY"]
            total_score += fk_score
            factors.append(
                RiskFactor(
                    name="Foreign Key References",
                    level=RiskLevel.HIGH if len(foreign_keys) > 2 else RiskLevel.MEDIUM,
                    description=f"{len(foreign_keys)} tables have foreign keys to this table",
                    affected_objects=[fk.get("referencing_table", "") for fk in foreign_keys],
                )
            )

        # Assess views
        if views:
            view_score = len(views) * self.OBJECT_WEIGHTS["VIEW"]
            total_score += view_score
            factors.append(
                RiskFactor(
                    name="Dependent Views",
                    level=self._score_to_level(view_score),
                    description=f"{len(views)} views reference this table",
                    affected_objects=[v.get("view_name", "") for v in views],
                )
            )

        # Normalize score to 0-100
        normalized_score = min(100, total_score)
        overall_level = self._score_to_level(normalized_score)

        # Generate recommendations
        recommendations = self._generate_recommendations(factors, overall_level)
        testing_requirements = self._generate_testing_requirements(factors)

        return RiskAssessment(
            overall_level=overall_level,
            score=normalized_score,
            factors=factors,
            recommendations=recommendations,
            testing_requirements=testing_requirements,
        )

    def assess_column_change(
        self,
        change_type: ChangeType,
        references: list[dict[str, Any]],
        constraints: list[dict[str, Any]],
        indexes: list[dict[str, Any]],
    ) -> RiskAssessment:
        """Assess risk of changes to a column.

        Args:
            change_type: Type of change (add, modify, rename, drop)
            references: Source code references to the column
            constraints: Constraints involving the column
            indexes: Indexes including the column

        Returns:
            RiskAssessment with score and recommendations
        """
        factors: list[RiskFactor] = []
        total_score = 0

        # Base risk by change type
        base_score = self.CHANGE_TYPE_SCORES.get(change_type.value, 10)
        total_score += base_score

        # Source code references
        if references:
            # Group by object to count unique objects
            unique_objects = list({r.get("object_name", "") for r in references})
            ref_score = len(unique_objects) * 5

            total_score += ref_score
            factors.append(
                RiskFactor(
                    name="Source Code References",
                    level=self._score_to_level(ref_score),
                    description=(
                        f"Column referenced in {len(unique_objects)} objects "
                        f"({len(references)} locations)"
                    ),
                    affected_objects=unique_objects[:20],  # Limit for readability
                )
            )

        # Constraints
        if constraints:
            constraint_score = len(constraints) * self.OBJECT_WEIGHTS["CONSTRAINT"]
            total_score += constraint_score
            factors.append(
                RiskFactor(
                    name="Constraints",
                    level=self._score_to_level(constraint_score),
                    description=f"{len(constraints)} constraints use this column",
                    affected_objects=[c.get("constraint_name", "") for c in constraints],
                )
            )

        # Indexes
        if indexes:
            index_score = len(indexes) * self.OBJECT_WEIGHTS["INDEX"]
            total_score += index_score
            factors.append(
                RiskFactor(
                    name="Indexes",
                    level=self._score_to_level(index_score),
                    description=f"{len(indexes)} indexes include this column",
                    affected_objects=[i.get("index_name", "") for i in indexes],
                )
            )

        normalized_score = min(100, total_score)
        overall_level = self._score_to_level(normalized_score)

        recommendations = self._generate_column_recommendations(
            change_type, factors, overall_level
        )
        testing_requirements = self._generate_testing_requirements(factors)

        return RiskAssessment(
            overall_level=overall_level,
            score=normalized_score,
            factors=factors,
            recommendations=recommendations,
            testing_requirements=testing_requirements,
        )

    def assess_procedure_change(
        self,
        callers: list[dict[str, Any]],
    ) -> RiskAssessment:
        """Assess risk of changes to a procedure/function.

        Args:
            callers: Objects that call this procedure/function

        Returns:
            RiskAssessment with score and recommendations
        """
        factors: list[RiskFactor] = []
        total_score = 0

        if callers:
            caller_score = self._calculate_dependency_score(callers)
            total_score += caller_score
            factors.append(
                RiskFactor(
                    name="Callers",
                    level=self._score_to_level(caller_score),
                    description=f"{len(callers)} objects call this procedure/function",
                    affected_objects=[c.get("caller_name", "") for c in callers],
                )
            )

        normalized_score = min(100, total_score)
        overall_level = self._score_to_level(normalized_score)

        recommendations = self._generate_procedure_recommendations(factors, overall_level)
        testing_requirements = self._generate_testing_requirements(factors)

        return RiskAssessment(
            overall_level=overall_level,
            score=normalized_score,
            factors=factors,
            recommendations=recommendations,
            testing_requirements=testing_requirements,
        )

    def _calculate_dependency_score(self, dependencies: list[dict[str, Any]]) -> int:
        """Calculate weighted score for dependencies."""
        score = 0
        for dep in dependencies:
            obj_type = dep.get("dependent_type") or dep.get("caller_type", "UNKNOWN")
            weight = self.OBJECT_WEIGHTS.get(obj_type, 5)
            score += weight
        return score

    def _score_to_level(self, score: int) -> RiskLevel:
        """Convert numeric score to risk level."""
        if score >= self.CRITICAL_THRESHOLD:
            return RiskLevel.CRITICAL
        elif score >= self.HIGH_THRESHOLD:
            return RiskLevel.HIGH
        elif score >= self.MEDIUM_THRESHOLD:
            return RiskLevel.MEDIUM
        elif score > 0:
            return RiskLevel.LOW
        return RiskLevel.NONE

    def _generate_recommendations(
        self,
        factors: list[RiskFactor],
        overall_level: RiskLevel,
    ) -> list[str]:
        """Generate actionable recommendations based on risk factors."""
        recommendations: list[str] = []

        if overall_level == RiskLevel.CRITICAL:
            recommendations.append("Schedule change during maintenance window")
            recommendations.append("Create comprehensive rollback plan before proceeding")
            recommendations.append("Notify all dependent application teams")

        if overall_level in [RiskLevel.CRITICAL, RiskLevel.HIGH]:
            recommendations.append("Test thoroughly in non-production environment first")
            recommendations.append("Review all dependent objects for compatibility")

        for factor in factors:
            if "Foreign Key" in factor.name and factor.affected_objects:
                tables = factor.affected_objects[:5]
                recommendations.append(f"Coordinate with teams owning: {', '.join(tables)}")
            if "Trigger" in factor.name:
                recommendations.append(
                    "Review trigger logic for compatibility with change"
                )

        if not recommendations:
            recommendations.append("Low risk change - standard deployment process recommended")

        return recommendations

    def _generate_column_recommendations(
        self,
        change_type: ChangeType,
        factors: list[RiskFactor],
        overall_level: RiskLevel,
    ) -> list[str]:
        """Generate recommendations specific to column changes."""
        recommendations: list[str] = []

        if change_type == ChangeType.DROP:
            recommendations.append("Verify column is not used by any application code")
            recommendations.append("Consider marking as deprecated before dropping")

        if change_type == ChangeType.RENAME:
            recommendations.append("Update all source code references before renaming")
            recommendations.append("Consider using a synonym during transition period")

        if change_type == ChangeType.MODIFY:
            recommendations.append("Verify data type change is compatible with existing data")
            recommendations.append("Check if constraints allow the new data type/size")

        if change_type == ChangeType.ADD:
            if any("Constraint" in f.name for f in factors):
                recommendations.append(
                    "Consider adding NOT NULL constraint after backfilling data"
                )

        # Add standard recommendations based on risk level
        recommendations.extend(
            self._generate_recommendations(factors, overall_level)
        )

        return list(dict.fromkeys(recommendations))  # Remove duplicates

    def _generate_procedure_recommendations(
        self,
        factors: list[RiskFactor],
        overall_level: RiskLevel,
    ) -> list[str]:
        """Generate recommendations specific to procedure changes."""
        recommendations: list[str] = []

        if overall_level in [RiskLevel.CRITICAL, RiskLevel.HIGH]:
            recommendations.append("Review all caller objects for signature compatibility")
            recommendations.append("Consider versioning the procedure if API changes")

        recommendations.extend(
            self._generate_recommendations(factors, overall_level)
        )

        return list(dict.fromkeys(recommendations))

    def _generate_testing_requirements(
        self,
        factors: list[RiskFactor],
    ) -> list[str]:
        """Generate testing checklist based on risk factors."""
        requirements: list[str] = []

        for factor in factors:
            if factor.level in [RiskLevel.CRITICAL, RiskLevel.HIGH]:
                for obj in factor.affected_objects[:10]:
                    requirements.append(f"Test {obj} functionality after change")

        if not requirements:
            requirements.append("Basic smoke testing recommended")

        return requirements
