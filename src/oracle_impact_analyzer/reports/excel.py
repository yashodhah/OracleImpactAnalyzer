"""Excel report generator for impact analysis."""

from datetime import datetime
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from oracle_impact_analyzer.core.models import (
    ColumnImpactAnalysis,
    ProcedureImpactAnalysis,
    RiskLevel,
    TableImpactAnalysis,
)


class ExcelReportGenerator:
    """Generates Excel impact analysis reports with multiple sheets."""

    RISK_COLORS: dict[RiskLevel, str] = {
        RiskLevel.CRITICAL: "FF6B6B",
        RiskLevel.HIGH: "FFA94D",
        RiskLevel.MEDIUM: "FFE066",
        RiskLevel.LOW: "8CE99A",
        RiskLevel.NONE: "FFFFFF",
    }

    def __init__(self) -> None:
        """Initialize report generator with styles."""
        self.header_font = Font(bold=True, color="FFFFFF")
        self.header_fill = PatternFill(
            start_color="4472C4", end_color="4472C4", fill_type="solid"
        )
        self.border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

    def generate_table_report(
        self,
        analysis: TableImpactAnalysis,
        output_dir: Path,
    ) -> Path:
        """Generate Excel workbook with multiple sheets.

        Args:
            analysis: Table impact analysis results
            output_dir: Directory to save the report

        Returns:
            Path to the generated Excel file
        """
        wb = Workbook()

        # Summary sheet
        ws_summary = wb.active
        ws_summary.title = "Summary"
        self._create_summary_sheet(ws_summary, analysis)

        # Dependencies sheet
        if analysis.dependencies:
            ws_deps = wb.create_sheet("Dependencies")
            self._create_dependencies_sheet(ws_deps, analysis)

        # Triggers sheet
        if analysis.triggers:
            ws_triggers = wb.create_sheet("Triggers")
            self._create_triggers_sheet(ws_triggers, analysis)

        # Foreign Keys sheet
        if analysis.foreign_key_references:
            ws_fk = wb.create_sheet("Foreign Keys")
            self._create_foreign_keys_sheet(ws_fk, analysis)

        # Views sheet
        if analysis.views:
            ws_views = wb.create_sheet("Views")
            self._create_views_sheet(ws_views, analysis)

        # Risk Analysis sheet
        ws_risk = wb.create_sheet("Risk Analysis")
        self._create_risk_sheet(ws_risk, analysis.risk_assessment)

        # Save workbook
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = output_dir / f"impact_{analysis.schema_name}_{analysis.table_name}_{timestamp}.xlsx"
        output_dir.mkdir(parents=True, exist_ok=True)
        wb.save(filename)
        return filename

    def generate_column_report(
        self,
        analysis: ColumnImpactAnalysis,
        output_dir: Path,
    ) -> Path:
        """Generate Excel workbook for column analysis.

        Args:
            analysis: Column impact analysis results
            output_dir: Directory to save the report

        Returns:
            Path to the generated Excel file
        """
        wb = Workbook()

        # Summary sheet
        ws_summary = wb.active
        ws_summary.title = "Summary"
        self._create_column_summary_sheet(ws_summary, analysis)

        # Source References sheet
        if analysis.source_references:
            ws_refs = wb.create_sheet("Source References")
            self._create_source_refs_sheet(ws_refs, analysis)

        # Constraints sheet
        if analysis.constraints:
            ws_cons = wb.create_sheet("Constraints")
            self._create_column_constraints_sheet(ws_cons, analysis)

        # Indexes sheet
        if analysis.indexes:
            ws_idx = wb.create_sheet("Indexes")
            self._create_indexes_sheet(ws_idx, analysis)

        # Risk Analysis sheet
        ws_risk = wb.create_sheet("Risk Analysis")
        self._create_risk_sheet(ws_risk, analysis.risk_assessment)

        # Save workbook
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = output_dir / f"impact_{analysis.table_name}_{analysis.column_name}_{timestamp}.xlsx"
        output_dir.mkdir(parents=True, exist_ok=True)
        wb.save(filename)
        return filename

    def generate_procedure_report(
        self,
        analysis: ProcedureImpactAnalysis,
        output_dir: Path,
    ) -> Path:
        """Generate Excel workbook for procedure analysis.

        Args:
            analysis: Procedure impact analysis results
            output_dir: Directory to save the report

        Returns:
            Path to the generated Excel file
        """
        wb = Workbook()

        # Summary sheet
        ws_summary = wb.active
        ws_summary.title = "Summary"
        self._create_procedure_summary_sheet(ws_summary, analysis)

        # Callers sheet
        if analysis.callers:
            ws_callers = wb.create_sheet("Callers")
            self._create_callers_sheet(ws_callers, analysis)

        # Risk Analysis sheet
        ws_risk = wb.create_sheet("Risk Analysis")
        self._create_risk_sheet(ws_risk, analysis.risk_assessment)

        # Save workbook
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = output_dir / f"impact_{analysis.object_name}_{timestamp}.xlsx"
        output_dir.mkdir(parents=True, exist_ok=True)
        wb.save(filename)
        return filename

    # Sheet creation methods

    def _create_summary_sheet(
        self,
        ws: Worksheet,
        analysis: TableImpactAnalysis,
    ) -> None:
        """Create summary worksheet for table analysis."""
        risk = analysis.risk_assessment

        ws["A1"] = "Impact Analysis Summary"
        ws["A1"].font = Font(bold=True, size=16)
        ws.merge_cells("A1:D1")

        ws["A3"] = "Table:"
        ws["B3"] = f"{analysis.schema_name}.{analysis.table_name}"
        ws["A4"] = "Generated:"
        ws["B4"] = analysis.analysis_timestamp.strftime("%Y-%m-%d %H:%M:%S")

        ws["A6"] = "Risk Assessment"
        ws["A6"].font = Font(bold=True, size=14)

        ws["A7"] = "Risk Level:"
        ws["B7"] = risk.overall_level.value
        ws["B7"].fill = PatternFill(
            start_color=self.RISK_COLORS[risk.overall_level],
            end_color=self.RISK_COLORS[risk.overall_level],
            fill_type="solid",
        )

        ws["A8"] = "Risk Score:"
        ws["B8"] = f"{risk.score}/100"

        ws["A10"] = "Impact Summary"
        ws["A10"].font = Font(bold=True, size=14)

        metrics = [
            ("Direct Dependencies", len(analysis.dependencies)),
            ("Triggers", len(analysis.triggers)),
            ("Foreign Key References", len(analysis.foreign_key_references)),
            ("Dependent Views", len(analysis.views)),
            ("Synonyms", len(analysis.synonyms)),
        ]

        for i, (label, value) in enumerate(metrics, start=11):
            ws[f"A{i}"] = label
            ws[f"B{i}"] = value

        ws.column_dimensions["A"].width = 25
        ws.column_dimensions["B"].width = 40

    def _create_column_summary_sheet(
        self,
        ws: Worksheet,
        analysis: ColumnImpactAnalysis,
    ) -> None:
        """Create summary worksheet for column analysis."""
        risk = analysis.risk_assessment

        ws["A1"] = "Column Impact Analysis"
        ws["A1"].font = Font(bold=True, size=16)
        ws.merge_cells("A1:D1")

        ws["A3"] = "Table:"
        ws["B3"] = f"{analysis.schema_name}.{analysis.table_name}"
        ws["A4"] = "Column:"
        ws["B4"] = analysis.column_name
        ws["A5"] = "Change Type:"
        ws["B5"] = analysis.change_type.value.upper()
        ws["A6"] = "Generated:"
        ws["B6"] = analysis.analysis_timestamp.strftime("%Y-%m-%d %H:%M:%S")

        ws["A8"] = "Risk Assessment"
        ws["A8"].font = Font(bold=True, size=14)

        ws["A9"] = "Risk Level:"
        ws["B9"] = risk.overall_level.value
        ws["B9"].fill = PatternFill(
            start_color=self.RISK_COLORS[risk.overall_level],
            end_color=self.RISK_COLORS[risk.overall_level],
            fill_type="solid",
        )

        ws["A10"] = "Risk Score:"
        ws["B10"] = f"{risk.score}/100"

        ws["A12"] = "Impact Summary"
        ws["A12"].font = Font(bold=True, size=14)

        metrics = [
            ("Source References", len(analysis.source_references)),
            ("Constraints Affected", len(analysis.constraints)),
            ("Indexes Affected", len(analysis.indexes)),
        ]

        for i, (label, value) in enumerate(metrics, start=13):
            ws[f"A{i}"] = label
            ws[f"B{i}"] = value

        ws.column_dimensions["A"].width = 25
        ws.column_dimensions["B"].width = 40

    def _create_procedure_summary_sheet(
        self,
        ws: Worksheet,
        analysis: ProcedureImpactAnalysis,
    ) -> None:
        """Create summary worksheet for procedure analysis."""
        risk = analysis.risk_assessment

        ws["A1"] = "Procedure Impact Analysis"
        ws["A1"].font = Font(bold=True, size=16)
        ws.merge_cells("A1:D1")

        ws["A3"] = "Object:"
        ws["B3"] = f"{analysis.schema_name}.{analysis.object_name}"
        ws["A4"] = "Type:"
        ws["B4"] = analysis.object_type
        ws["A5"] = "Generated:"
        ws["B5"] = analysis.analysis_timestamp.strftime("%Y-%m-%d %H:%M:%S")

        ws["A7"] = "Risk Assessment"
        ws["A7"].font = Font(bold=True, size=14)

        ws["A8"] = "Risk Level:"
        ws["B8"] = risk.overall_level.value
        ws["B8"].fill = PatternFill(
            start_color=self.RISK_COLORS[risk.overall_level],
            end_color=self.RISK_COLORS[risk.overall_level],
            fill_type="solid",
        )

        ws["A9"] = "Risk Score:"
        ws["B9"] = f"{risk.score}/100"

        ws["A11"] = "Callers:"
        ws["B11"] = len(analysis.callers)

        ws.column_dimensions["A"].width = 25
        ws.column_dimensions["B"].width = 40

    def _create_dependencies_sheet(
        self,
        ws: Worksheet,
        analysis: TableImpactAnalysis,
    ) -> None:
        """Create dependencies worksheet."""
        headers = ["Object Name", "Type", "Status", "Created", "Last Modified"]
        self._write_header_row(ws, headers)

        for row_num, dep in enumerate(analysis.dependencies, start=2):
            ws.cell(row=row_num, column=1, value=dep.name)
            ws.cell(row=row_num, column=2, value=dep.object_type)
            ws.cell(row=row_num, column=3, value=dep.status or "N/A")
            ws.cell(
                row=row_num, column=4,
                value=dep.created.strftime("%Y-%m-%d") if dep.created else "N/A"
            )
            ws.cell(
                row=row_num, column=5,
                value=dep.last_modified.strftime("%Y-%m-%d") if dep.last_modified else "N/A"
            )

        self._auto_width_columns(ws, len(headers))

    def _create_triggers_sheet(
        self,
        ws: Worksheet,
        analysis: TableImpactAnalysis,
    ) -> None:
        """Create triggers worksheet."""
        headers = ["Trigger Name", "Type", "Event", "Status"]
        self._write_header_row(ws, headers)

        for row_num, trigger in enumerate(analysis.triggers, start=2):
            ws.cell(row=row_num, column=1, value=trigger.trigger_name)
            ws.cell(row=row_num, column=2, value=trigger.trigger_type)
            ws.cell(row=row_num, column=3, value=trigger.triggering_event)
            ws.cell(row=row_num, column=4, value=trigger.status)

        self._auto_width_columns(ws, len(headers))

    def _create_foreign_keys_sheet(
        self,
        ws: Worksheet,
        analysis: TableImpactAnalysis,
    ) -> None:
        """Create foreign keys worksheet."""
        headers = [
            "Referencing Table", "Constraint Name",
            "Referencing Column", "Referenced Column"
        ]
        self._write_header_row(ws, headers)

        for row_num, fk in enumerate(analysis.foreign_key_references, start=2):
            ws.cell(row=row_num, column=1, value=fk.referencing_table)
            ws.cell(row=row_num, column=2, value=fk.constraint_name)
            ws.cell(row=row_num, column=3, value=fk.referencing_column)
            ws.cell(row=row_num, column=4, value=fk.referenced_column)

        self._auto_width_columns(ws, len(headers))

    def _create_views_sheet(
        self,
        ws: Worksheet,
        analysis: TableImpactAnalysis,
    ) -> None:
        """Create views worksheet."""
        headers = ["View Name", "Status", "Last Modified"]
        self._write_header_row(ws, headers)

        for row_num, view in enumerate(analysis.views, start=2):
            ws.cell(row=row_num, column=1, value=view.view_name)
            ws.cell(row=row_num, column=2, value=view.status or "N/A")
            ws.cell(
                row=row_num, column=3,
                value=view.last_modified.strftime("%Y-%m-%d") if view.last_modified else "N/A"
            )

        self._auto_width_columns(ws, len(headers))

    def _create_source_refs_sheet(
        self,
        ws: Worksheet,
        analysis: ColumnImpactAnalysis,
    ) -> None:
        """Create source references worksheet."""
        headers = ["Object Name", "Object Type", "Line", "Source Line"]
        self._write_header_row(ws, headers)

        for row_num, ref in enumerate(analysis.source_references, start=2):
            ws.cell(row=row_num, column=1, value=ref.object_name)
            ws.cell(row=row_num, column=2, value=ref.object_type)
            ws.cell(row=row_num, column=3, value=ref.line_number)
            ws.cell(row=row_num, column=4, value=ref.source_line[:100])  # Truncate

        self._auto_width_columns(ws, len(headers))

    def _create_column_constraints_sheet(
        self,
        ws: Worksheet,
        analysis: ColumnImpactAnalysis,
    ) -> None:
        """Create constraints worksheet for column analysis."""
        headers = ["Constraint Name", "Type", "Status"]
        self._write_header_row(ws, headers)

        for row_num, con in enumerate(analysis.constraints, start=2):
            ws.cell(row=row_num, column=1, value=con.constraint_name)
            ws.cell(row=row_num, column=2, value=con.constraint_type)
            ws.cell(row=row_num, column=3, value=con.status)

        self._auto_width_columns(ws, len(headers))

    def _create_indexes_sheet(
        self,
        ws: Worksheet,
        analysis: ColumnImpactAnalysis,
    ) -> None:
        """Create indexes worksheet."""
        headers = ["Index Name", "Type", "Uniqueness", "Status", "Column Position"]
        self._write_header_row(ws, headers)

        for row_num, idx in enumerate(analysis.indexes, start=2):
            ws.cell(row=row_num, column=1, value=idx.index_name)
            ws.cell(row=row_num, column=2, value=idx.index_type)
            ws.cell(row=row_num, column=3, value=idx.uniqueness)
            ws.cell(row=row_num, column=4, value=idx.status)
            ws.cell(row=row_num, column=5, value=idx.column_position)

        self._auto_width_columns(ws, len(headers))

    def _create_callers_sheet(
        self,
        ws: Worksheet,
        analysis: ProcedureImpactAnalysis,
    ) -> None:
        """Create callers worksheet."""
        headers = ["Caller Name", "Type", "Status", "Last Modified"]
        self._write_header_row(ws, headers)

        for row_num, caller in enumerate(analysis.callers, start=2):
            ws.cell(row=row_num, column=1, value=caller.name)
            ws.cell(row=row_num, column=2, value=caller.object_type)
            ws.cell(row=row_num, column=3, value=caller.status or "N/A")
            ws.cell(
                row=row_num, column=4,
                value=caller.last_modified.strftime("%Y-%m-%d") if caller.last_modified else "N/A"
            )

        self._auto_width_columns(ws, len(headers))

    def _create_risk_sheet(
        self,
        ws: Worksheet,
        risk: Any,  # RiskAssessment
    ) -> None:
        """Create risk analysis worksheet."""
        ws["A1"] = "Risk Factors"
        ws["A1"].font = Font(bold=True, size=14)

        headers = ["Factor", "Risk Level", "Description", "Affected Objects"]
        self._write_header_row(ws, headers, start_row=3)

        for row_num, factor in enumerate(risk.factors, start=4):
            ws.cell(row=row_num, column=1, value=factor.name)
            cell = ws.cell(row=row_num, column=2, value=factor.level.value)
            cell.fill = PatternFill(
                start_color=self.RISK_COLORS[factor.level],
                end_color=self.RISK_COLORS[factor.level],
                fill_type="solid",
            )
            ws.cell(row=row_num, column=3, value=factor.description)
            ws.cell(row=row_num, column=4, value=len(factor.affected_objects))

        # Recommendations section
        rec_start = len(risk.factors) + 6
        ws.cell(row=rec_start, column=1, value="Recommendations")
        ws.cell(row=rec_start, column=1).font = Font(bold=True, size=14)

        for i, rec in enumerate(risk.recommendations, start=rec_start + 1):
            ws.cell(row=i, column=1, value=f"{i - rec_start}. {rec}")

        self._auto_width_columns(ws, len(headers))

    # Helper methods

    def _write_header_row(
        self,
        ws: Worksheet,
        headers: list[str],
        start_row: int = 1,
    ) -> None:
        """Write formatted header row."""
        for col_num, header in enumerate(headers, start=1):
            cell = ws.cell(row=start_row, column=col_num, value=header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.alignment = Alignment(horizontal="center")
            cell.border = self.border

    def _auto_width_columns(self, ws: Worksheet, num_columns: int) -> None:
        """Auto-adjust column widths."""
        for col in range(1, num_columns + 1):
            max_length = 0
            column_letter = get_column_letter(col)
            for cell in ws[column_letter]:
                try:
                    if cell.value and len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except Exception:
                    pass
            ws.column_dimensions[column_letter].width = min(max_length + 2, 50)
