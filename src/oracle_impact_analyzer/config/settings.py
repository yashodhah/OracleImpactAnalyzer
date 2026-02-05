"""Configuration management using pydantic-settings."""

from pathlib import Path
from typing import Optional

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class OracleSettings(BaseSettings):
    """Oracle database connection settings.

    Settings are loaded from environment variables with ORACLE_ prefix,
    or from a .env file in the current directory.
    """

    model_config = SettingsConfigDict(
        env_prefix="ORACLE_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Connection settings
    host: str = Field(default="localhost", description="Oracle database host")
    port: int = Field(default=1521, description="Oracle database port")
    service_name: str = Field(description="Oracle service name")

    # Authentication
    username: str = Field(description="Database username")
    password: Optional[SecretStr] = Field(default=None, description="Database password")

    # Optional settings
    default_schema: Optional[str] = Field(
        default=None,
        description="Default schema to analyze (defaults to username)"
    )
    connection_timeout: int = Field(default=30, description="Connection timeout in seconds")

    @property
    def dsn(self) -> str:
        """Build Oracle DSN string using service name format."""
        return f"{self.host}:{self.port}/{self.service_name}"

    def get_schema(self, override: Optional[str] = None) -> str:
        """Get the schema to use for queries.

        Args:
            override: Schema name to use instead of default

        Returns:
            Schema name (uppercase)
        """
        schema = override or self.default_schema or self.username
        return schema.upper()


class AppSettings(BaseSettings):
    """Application-level settings."""

    model_config = SettingsConfigDict(
        env_prefix="ORACLE_IMPACT_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Output settings
    output_dir: Path = Field(
        default=Path("."),
        description="Default directory for report output"
    )
    default_format: str = Field(
        default="markdown",
        description="Default output format (markdown, json, excel)"
    )

    # Analysis settings
    max_dependency_depth: int = Field(
        default=5,
        description="Maximum depth for dependency tree traversal"
    )
    include_synonyms: bool = Field(
        default=True,
        description="Include synonyms in dependency analysis"
    )


def get_oracle_settings() -> OracleSettings:
    """Load Oracle settings from environment/config."""
    return OracleSettings()


def get_app_settings() -> AppSettings:
    """Load application settings from environment/config."""
    return AppSettings()
