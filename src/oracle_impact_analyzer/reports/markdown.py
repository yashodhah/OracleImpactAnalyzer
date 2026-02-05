"""Markdown report generator for impact analysis."""

from oracle_impact_analyzer.core.models import (
    ColumnImpactAnalysis,
    ProcedureImpactAnalysis,
    RiskLevel,
    TableImpactAnalysis,
)


class MarkdownReportGenerator:
    """Generates Markdown impact analysis reports."""

    RISK_INDICATORS: dict[RiskLevel, str] = {
        RiskLevel.CRITICAL: "CRITICAL",
        RiskLevel.HIGH: "HIGH",
        RiskLevel.MEDIUM: "MEDIUM",
        RiskLevel.LOW: "LOW",
        RiskLevel.NONE: "NONE",
    }

    def generate_table_report(self, analysis: TableImpactAnalysis) -> str:
        """Generate comprehensive table impact report.

        Args:
            analysis: Table impact analysis results

        Returns:
            Markdown formatted report string
        """
        lines: list[str] = []
        risk = analysis.risk_assessment

        # Header
        lines.extend([
            f"# Impact Analysis: {analysis.schema_name}.{analysis.table_name}",
            "",
            f"**Generated:** {analysis.analysis_timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "---",
            "",
        ])

        # Executive Summary
        lines.extend([
            "## Summary",
            "",
            "| Metric | Value |",
            "|--------|-------|",
            f"| **Risk Level** | {self.RISK_INDICATORS[risk.overall_level]} |",
            f"| **Risk Score** | {risk.score}/100 |",
            f"| **Direct Dependencies** | {len(analysis.dependencies)} |",
            f"| **Triggers** | {len(analysis.triggers)} |",
            f"| **Foreign Key References** | {len(analysis.foreign_key_references)} |",
            f"| **Dependent Views** | {len(analysis.views)} |",
            "",
        ])

        # Risk factors
        if risk.factors:
            lines.extend([
                "## Risk Factors",
                "",
            ])
            for factor in risk.factors:
                lines.append(f"### {self.RISK_INDICATORS[factor.level]}: {factor.name}")
                lines.append("")
                lines.append(factor.description)
                lines.append("")
                if factor.affected_objects:
                    lines.append("**Affected Objects:**")
                    for obj in factor.affected_objects[:20]:
                        lines.append(f"- `{obj}`")
                    if len(factor.affected_objects) > 20:
                        remaining = len(factor.affected_objects) - 20
                        lines.append(f"- ... and {remaining} more")
                lines.append("")

        # Dependencies table
        if analysis.dependencies:
            lines.extend([
                "## Dependencies",
                "",
                "| Object Name | Type | Status | Last Modified |",
                "|-------------|------|--------|---------------|",
            ])
            for dep in analysis.dependencies:
                last_mod = dep.last_modified.strftime("%Y-%m-%d") if dep.last_modified else "N/A"
                lines.append(
                    f"| `{dep.name}` | {dep.object_type} | "
                    f"{dep.status or 'N/A'} | {last_mod} |"
                )
            lines.append("")

        # Triggers table
        if analysis.triggers:
            lines.extend([
                "## Triggers",
                "",
                "| Trigger Name | Type | Event | Status |",
                "|--------------|------|-------|--------|",
            ])
            for trigger in analysis.triggers:
                lines.append(
                    f"| `{trigger.trigger_name}` | {trigger.trigger_type} | "
                    f"{trigger.triggering_event} | {trigger.status} |"
                )
            lines.append("")

        # Foreign key references
        if analysis.foreign_key_references:
            lines.extend([
                "## Foreign Key References",
                "",
                "Tables with foreign keys pointing to this table:",
                "",
                "| Referencing Table | Constraint | Column |",
                "|-------------------|------------|--------|",
            ])
            for fk in analysis.foreign_key_references:
                lines.append(
                    f"| `{fk.referencing_table}` | {fk.constraint_name} | "
                    f"{fk.referencing_column} |"
                )
            lines.append("")

        # Views
        if analysis.views:
            lines.extend([
                "## Dependent Views",
                "",
            ])
            for view in analysis.views:
                status = f" (Status: {view.status})" if view.status else ""
                lines.append(f"- `{view.view_name}`{status}")
            lines.append("")

        # Synonyms
        if analysis.synonyms:
            lines.extend([
                "## Synonyms",
                "",
            ])
            for syn in analysis.synonyms:
                lines.append(f"- `{syn.synonym_name}` ({syn.synonym_type})")
            lines.append("")

        # Recommendations
        lines.extend([
            "## Recommendations",
            "",
        ])
        for i, rec in enumerate(risk.recommendations, 1):
            lines.append(f"{i}. {rec}")
        lines.append("")

        # Testing checklist
        lines.extend([
            "## Testing Checklist",
            "",
        ])
        for req in risk.testing_requirements:
            lines.append(f"- [ ] {req}")
        lines.append("")

        return "\n".join(lines)

    def generate_column_report(self, analysis: ColumnImpactAnalysis) -> str:
        """Generate column change impact report.

        Args:
            analysis: Column impact analysis results

        Returns:
            Markdown formatted report string
        """
        lines: list[str] = []
        risk = analysis.risk_assessment

        # Header
        lines.extend([
            f"# Column Impact Analysis: {analysis.table_name}.{analysis.column_name}",
            "",
            f"**Proposed Change:** {analysis.change_type.value.upper()}",
            f"**Generated:** {analysis.analysis_timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "---",
            "",
        ])

        # Summary
        lines.extend([
            "## Summary",
            "",
            "| Metric | Value |",
            "|--------|-------|",
            f"| **Risk Level** | {self.RISK_INDICATORS[risk.overall_level]} |",
            f"| **Risk Score** | {risk.score}/100 |",
            f"| **Source References** | {len(analysis.source_references)} |",
            f"| **Constraints Affected** | {len(analysis.constraints)} |",
            f"| **Indexes Affected** | {len(analysis.indexes)} |",
            "",
        ])

        # Source references grouped by object
        if analysis.source_references:
            lines.extend([
                "## Source Code References",
                "",
            ])

            # Group by object
            by_object: dict[str, list] = {}
            for ref in analysis.source_references:
                key = f"{ref.object_name} ({ref.object_type})"
                by_object.setdefault(key, []).append(ref)

            for obj_name, refs in by_object.items():
                lines.append(f"### {obj_name}")
                lines.append("```sql")
                for ref in refs[:5]:
                    lines.append(f"Line {ref.line_number}: {ref.source_line}")
                if len(refs) > 5:
                    lines.append(f"... and {len(refs) - 5} more references")
                lines.append("```")
                lines.append("")

        # Constraints
        if analysis.constraints:
            lines.extend([
                "## Affected Constraints",
                "",
                "| Constraint | Type | Status |",
                "|------------|------|--------|",
            ])
            for con in analysis.constraints:
                lines.append(
                    f"| `{con.constraint_name}` | {con.constraint_type} | {con.status} |"
                )
            lines.append("")

        # Indexes
        if analysis.indexes:
            lines.extend([
                "## Affected Indexes",
                "",
                "| Index Name | Type | Unique | Position |",
                "|------------|------|--------|----------|",
            ])
            for idx in analysis.indexes:
                lines.append(
                    f"| `{idx.index_name}` | {idx.index_type} | "
                    f"{idx.uniqueness} | {idx.column_position} |"
                )
            lines.append("")

        # Recommendations
        lines.extend([
            "## Recommendations",
            "",
        ])
        for rec in risk.recommendations:
            lines.append(f"- {rec}")
        lines.append("")

        # Testing checklist
        lines.extend([
            "## Testing Checklist",
            "",
        ])
        for req in risk.testing_requirements:
            lines.append(f"- [ ] {req}")

        return "\n".join(lines)

    def generate_procedure_report(self, analysis: ProcedureImpactAnalysis) -> str:
        """Generate procedure/function impact report.

        Args:
            analysis: Procedure impact analysis results

        Returns:
            Markdown formatted report string
        """
        lines: list[str] = []
        risk = analysis.risk_assessment

        # Header
        lines.extend([
            f"# Impact Analysis: {analysis.schema_name}.{analysis.object_name}",
            "",
            f"**Object Type:** {analysis.object_type}",
            f"**Generated:** {analysis.analysis_timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "---",
            "",
        ])

        # Summary
        lines.extend([
            "## Summary",
            "",
            "| Metric | Value |",
            "|--------|-------|",
            f"| **Risk Level** | {self.RISK_INDICATORS[risk.overall_level]} |",
            f"| **Risk Score** | {risk.score}/100 |",
            f"| **Callers** | {len(analysis.callers)} |",
            "",
        ])

        # Callers
        if analysis.callers:
            lines.extend([
                "## Objects That Call This Procedure",
                "",
                "| Caller | Type | Status | Last Modified |",
                "|--------|------|--------|---------------|",
            ])
            for caller in analysis.callers:
                last_mod = (
                    caller.last_modified.strftime("%Y-%m-%d")
                    if caller.last_modified
                    else "N/A"
                )
                lines.append(
                    f"| `{caller.name}` | {caller.object_type} | "
                    f"{caller.status or 'N/A'} | {last_mod} |"
                )
            lines.append("")
        else:
            lines.extend([
                "## Callers",
                "",
                "No objects found that call this procedure/function.",
                "",
            ])

        # Recommendations
        lines.extend([
            "## Recommendations",
            "",
        ])
        for rec in risk.recommendations:
            lines.append(f"- {rec}")
        lines.append("")

        # Testing checklist
        if risk.testing_requirements:
            lines.extend([
                "## Testing Checklist",
                "",
            ])
            for req in risk.testing_requirements:
                lines.append(f"- [ ] {req}")

        return "\n".join(lines)
