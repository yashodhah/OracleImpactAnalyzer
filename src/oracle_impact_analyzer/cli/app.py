"""Typer CLI application for Oracle Impact Analyzer."""

from enum import Enum
from pathlib import Path
from typing import Annotated, Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from oracle_impact_analyzer import __version__
from oracle_impact_analyzer.config.credentials import CredentialManager
from oracle_impact_analyzer.config.settings import OracleSettings, get_oracle_settings
from oracle_impact_analyzer.core.analyzer import ImpactAnalyzer
from oracle_impact_analyzer.core.models import ChangeType, RiskLevel
from oracle_impact_analyzer.database.connection import ConnectionError
from oracle_impact_analyzer.reports.excel import ExcelReportGenerator
from oracle_impact_analyzer.reports.markdown import MarkdownReportGenerator

app = typer.Typer(
    name="oracle-impact",
    help="Analyze Oracle database change impacts before modifications.",
    add_completion=False,
)

console = Console()


class OutputFormat(str, Enum):
    """Output format options."""

    MARKDOWN = "markdown"
    JSON = "json"
    EXCEL = "excel"


RISK_COLORS = {
    RiskLevel.CRITICAL: "red",
    RiskLevel.HIGH: "yellow",
    RiskLevel.MEDIUM: "bright_yellow",
    RiskLevel.LOW: "green",
    RiskLevel.NONE: "white",
}


def version_callback(value: bool) -> None:
    """Print version and exit."""
    if value:
        console.print(f"oracle-impact version {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        Optional[bool],
        typer.Option(
            "--version", "-v",
            help="Show version and exit.",
            callback=version_callback,
            is_eager=True,
        ),
    ] = None,
) -> None:
    """Oracle Impact Analyzer - Analyze database change impacts."""
    pass


@app.command()
def configure(
    connection_name: Annotated[
        str,
        typer.Option("--name", "-n", help="Connection name for multiple environments"),
    ] = "default",
) -> None:
    """Configure Oracle database connection credentials.

    Credentials are stored securely in your OS keyring.
    """
    console.print(Panel("Oracle Impact Analyzer Configuration", style="blue"))

    host = typer.prompt("Oracle Host", default="localhost")
    port = typer.prompt("Oracle Port", default="1521")
    service_name = typer.prompt("Service Name")
    username = typer.prompt("Username")
    password = typer.prompt("Password", hide_input=True)

    # Store credentials
    CredentialManager.store_password(username, password, connection_name)

    # Show configuration to add to environment
    console.print("\n[green]Credentials stored securely in keyring.[/green]\n")
    console.print("Add these environment variables to your shell or .env file:")
    console.print(f"  ORACLE_HOST={host}")
    console.print(f"  ORACLE_PORT={port}")
    console.print(f"  ORACLE_SERVICE_NAME={service_name}")
    console.print(f"  ORACLE_USERNAME={username}")
    console.print("\n[dim]Password is retrieved from secure storage automatically.[/dim]")


@app.command("test-connection")
def test_connection() -> None:
    """Test the Oracle database connection."""
    try:
        settings = get_oracle_settings()
    except Exception as e:
        console.print(f"[red]Configuration error:[/red] {e}")
        console.print("\nRun 'oracle-impact configure' to set up credentials.")
        raise typer.Exit(1)

    console.print(f"Connecting to {settings.host}:{settings.port}/{settings.service_name}...")

    try:
        with ImpactAnalyzer(settings) as analyzer:
            success, message = analyzer.test_connection()
            if success:
                console.print(f"[green]{message}[/green]")
            else:
                console.print(f"[red]{message}[/red]")
                raise typer.Exit(1)
    except ConnectionError as e:
        console.print(f"[red]Connection failed:[/red] {e}")
        raise typer.Exit(1)


@app.command("analyze-table")
def analyze_table(
    table_name: Annotated[str, typer.Argument(help="Name of the table to analyze")],
    schema: Annotated[
        Optional[str],
        typer.Option("--schema", "-s", help="Schema name (defaults to current user)"),
    ] = None,
    output_format: Annotated[
        OutputFormat,
        typer.Option("--format", "-f", help="Output format"),
    ] = OutputFormat.MARKDOWN,
    output_path: Annotated[
        Optional[Path],
        typer.Option("--output", "-o", help="Output directory for reports"),
    ] = None,
    no_synonyms: Annotated[
        bool,
        typer.Option("--no-synonyms", help="Exclude synonyms from analysis"),
    ] = False,
) -> None:
    """Analyze the impact of changes to a table.

    Returns all dependent objects, procedures, views, triggers, and foreign keys.
    """
    try:
        settings = get_oracle_settings()
    except Exception as e:
        console.print(f"[red]Configuration error:[/red] {e}")
        raise typer.Exit(1)

    with console.status(f"Analyzing table {table_name}..."):
        try:
            with ImpactAnalyzer(settings) as analyzer:
                analysis = analyzer.analyze_table(
                    table_name=table_name,
                    schema=schema,
                    include_synonyms=not no_synonyms,
                )
        except ConnectionError as e:
            console.print(f"[red]Connection error:[/red] {e}")
            raise typer.Exit(1)
        except Exception as e:
            console.print(f"[red]Analysis error:[/red] {e}")
            raise typer.Exit(1)

    if output_format == OutputFormat.MARKDOWN:
        generator = MarkdownReportGenerator()
        report = generator.generate_table_report(analysis)
        console.print(report)

    elif output_format == OutputFormat.JSON:
        console.print(analysis.model_dump_json(indent=2))

    elif output_format == OutputFormat.EXCEL:
        output_dir = output_path or Path(".")
        generator = ExcelReportGenerator()
        filepath = generator.generate_table_report(analysis, output_dir)
        console.print(f"[green]Report saved to:[/green] {filepath}")


@app.command("analyze-column")
def analyze_column(
    table_name: Annotated[str, typer.Argument(help="Table containing the column")],
    column_name: Annotated[str, typer.Argument(help="Column to analyze")],
    change_type: Annotated[
        ChangeType,
        typer.Option("--change-type", "-c", help="Type of change to analyze"),
    ] = ChangeType.MODIFY,
    schema: Annotated[
        Optional[str],
        typer.Option("--schema", "-s", help="Schema name"),
    ] = None,
    output_format: Annotated[
        OutputFormat,
        typer.Option("--format", "-f", help="Output format"),
    ] = OutputFormat.MARKDOWN,
    output_path: Annotated[
        Optional[Path],
        typer.Option("--output", "-o", help="Output directory for reports"),
    ] = None,
) -> None:
    """Analyze the impact of changes to a column.

    Identifies what breaks if a column is modified, renamed, or dropped.
    """
    try:
        settings = get_oracle_settings()
    except Exception as e:
        console.print(f"[red]Configuration error:[/red] {e}")
        raise typer.Exit(1)

    with console.status(f"Analyzing column {table_name}.{column_name}..."):
        try:
            with ImpactAnalyzer(settings) as analyzer:
                analysis = analyzer.analyze_column(
                    table_name=table_name,
                    column_name=column_name,
                    change_type=change_type,
                    schema=schema,
                )
        except ConnectionError as e:
            console.print(f"[red]Connection error:[/red] {e}")
            raise typer.Exit(1)
        except Exception as e:
            console.print(f"[red]Analysis error:[/red] {e}")
            raise typer.Exit(1)

    if output_format == OutputFormat.MARKDOWN:
        generator = MarkdownReportGenerator()
        report = generator.generate_column_report(analysis)
        console.print(report)

    elif output_format == OutputFormat.JSON:
        console.print(analysis.model_dump_json(indent=2))

    elif output_format == OutputFormat.EXCEL:
        output_dir = output_path or Path(".")
        generator = ExcelReportGenerator()
        filepath = generator.generate_column_report(analysis, output_dir)
        console.print(f"[green]Report saved to:[/green] {filepath}")


@app.command("analyze-procedure")
def analyze_procedure(
    object_name: Annotated[str, typer.Argument(help="Procedure or function name")],
    object_type: Annotated[
        str,
        typer.Option("--type", "-t", help="Object type (PROCEDURE, FUNCTION, PACKAGE)"),
    ] = "PROCEDURE",
    schema: Annotated[
        Optional[str],
        typer.Option("--schema", "-s", help="Schema name"),
    ] = None,
    output_format: Annotated[
        OutputFormat,
        typer.Option("--format", "-f", help="Output format"),
    ] = OutputFormat.MARKDOWN,
    output_path: Annotated[
        Optional[Path],
        typer.Option("--output", "-o", help="Output directory for reports"),
    ] = None,
) -> None:
    """Analyze what calls a procedure or function.

    Identifies all objects that invoke the specified procedure/function.
    """
    try:
        settings = get_oracle_settings()
    except Exception as e:
        console.print(f"[red]Configuration error:[/red] {e}")
        raise typer.Exit(1)

    with console.status(f"Analyzing {object_type.lower()} {object_name}..."):
        try:
            with ImpactAnalyzer(settings) as analyzer:
                analysis = analyzer.analyze_procedure(
                    object_name=object_name,
                    object_type=object_type,
                    schema=schema,
                )
        except ConnectionError as e:
            console.print(f"[red]Connection error:[/red] {e}")
            raise typer.Exit(1)
        except Exception as e:
            console.print(f"[red]Analysis error:[/red] {e}")
            raise typer.Exit(1)

    if output_format == OutputFormat.MARKDOWN:
        generator = MarkdownReportGenerator()
        report = generator.generate_procedure_report(analysis)
        console.print(report)

    elif output_format == OutputFormat.JSON:
        console.print(analysis.model_dump_json(indent=2))

    elif output_format == OutputFormat.EXCEL:
        output_dir = output_path or Path(".")
        generator = ExcelReportGenerator()
        filepath = generator.generate_procedure_report(analysis, output_dir)
        console.print(f"[green]Report saved to:[/green] {filepath}")


@app.command("report")
def generate_report(
    table_name: Annotated[str, typer.Argument(help="Table to generate report for")],
    schema: Annotated[
        Optional[str],
        typer.Option("--schema", "-s", help="Schema name"),
    ] = None,
    output_format: Annotated[
        OutputFormat,
        typer.Option("--format", "-f", help="Output format"),
    ] = OutputFormat.EXCEL,
    output_path: Annotated[
        Path,
        typer.Option("--output", "-o", help="Output directory"),
    ] = Path("."),
) -> None:
    """Generate a comprehensive impact report for a table.

    Saves the report to the specified output directory.
    """
    try:
        settings = get_oracle_settings()
    except Exception as e:
        console.print(f"[red]Configuration error:[/red] {e}")
        raise typer.Exit(1)

    with console.status(f"Generating report for {table_name}..."):
        try:
            with ImpactAnalyzer(settings) as analyzer:
                analysis = analyzer.analyze_table(
                    table_name=table_name,
                    schema=schema,
                )
        except ConnectionError as e:
            console.print(f"[red]Connection error:[/red] {e}")
            raise typer.Exit(1)
        except Exception as e:
            console.print(f"[red]Analysis error:[/red] {e}")
            raise typer.Exit(1)

    if output_format == OutputFormat.EXCEL:
        generator = ExcelReportGenerator()
        filepath = generator.generate_table_report(analysis, output_path)
        console.print(f"[green]Excel report saved to:[/green] {filepath}")

    elif output_format == OutputFormat.MARKDOWN:
        generator_md = MarkdownReportGenerator()
        report = generator_md.generate_table_report(analysis)
        filepath = output_path / f"impact_{analysis.schema_name}_{analysis.table_name}.md"
        filepath.parent.mkdir(parents=True, exist_ok=True)
        filepath.write_text(report)
        console.print(f"[green]Markdown report saved to:[/green] {filepath}")

    elif output_format == OutputFormat.JSON:
        filepath = output_path / f"impact_{analysis.schema_name}_{analysis.table_name}.json"
        filepath.parent.mkdir(parents=True, exist_ok=True)
        filepath.write_text(analysis.model_dump_json(indent=2))
        console.print(f"[green]JSON report saved to:[/green] {filepath}")


if __name__ == "__main__":
    app()
