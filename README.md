# Oracle Impact Analyzer

Analyze Oracle database change impacts before modifications. Automates the tedious process of running multiple queries to understand dependencies.

## The Problem

Before making database changes, developers typically spend 30-45 minutes:
1. Running queries against `USER_DEPENDENCIES`
2. Searching `USER_SOURCE` for references
3. Checking triggers, constraints, and foreign keys
4. Copying results to Excel
5. Formatting and sharing with the team

## The Solution

Run one command, get a comprehensive impact report in seconds:

```bash
oracle-impact analyze-table EMPLOYEES
```

## Features

- **Table Impact Analysis**: Find all objects depending on a table
- **Column Change Analysis**: Understand what breaks when modifying columns
- **Procedure/Function Callers**: Find all callers of stored procedures
- **Risk Assessment**: Automatic scoring with recommendations
- **Multiple Output Formats**: Markdown, JSON, or Excel reports
- **GitHub Copilot Integration**: Agent Skill for natural language queries

## Installation

```bash
# Clone the repository
git clone https://github.com/TheCloudPlumbingCo/OracleImpactAnalyzer.git
cd OracleImpactAnalyzer

# Install in development mode
pip install -e .

# Configure credentials (one-time)
oracle-impact configure
```

## Quick Start

```bash
# Test your connection
oracle-impact test-connection

# Analyze a table
oracle-impact analyze-table EMPLOYEES

# Analyze a column change
oracle-impact analyze-column EMPLOYEES PHONE --change-type rename

# Find procedure callers
oracle-impact analyze-procedure CALCULATE_BONUS

# Generate Excel report
oracle-impact report EMPLOYEES --format excel --output ./reports/
```

## Configuration

Set environment variables or create a `.env` file:

```bash
ORACLE_HOST=your-db-host
ORACLE_PORT=1521
ORACLE_SERVICE_NAME=your-service
ORACLE_USERNAME=your-user
```

Password is stored securely in your OS keyring after running `oracle-impact configure`.

## CLI Commands

| Command | Description |
|---------|-------------|
| `configure` | Set up database credentials |
| `test-connection` | Verify database connectivity |
| `analyze-table` | Analyze table dependencies |
| `analyze-column` | Analyze column change impact |
| `analyze-procedure` | Find procedure/function callers |
| `report` | Generate comprehensive report |

## GitHub Copilot Integration

The tool includes an Agent Skill that enables natural language queries:

**Developer**: "What depends on the EMPLOYEES table?"

**Copilot**: *runs `oracle-impact analyze-table EMPLOYEES` and presents results*

See `.github/skills/oracle-impact/SKILL.md` for the skill definition.

## Risk Assessment

The analyzer categorizes impacts by risk:

| Level | Score | Description |
|-------|-------|-------------|
| CRITICAL | 80-100 | Breaking changes to core business objects |
| HIGH | 50-79 | Multiple dependent objects affected |
| MEDIUM | 20-49 | Limited, manageable impact |
| LOW | 1-19 | Minimal dependencies |

## Output Example

```markdown
# Impact Analysis: HR.EMPLOYEES

## Summary

| Metric | Value |
|--------|-------|
| **Risk Level** | HIGH |
| **Risk Score** | 67/100 |
| **Direct Dependencies** | 12 |
| **Triggers** | 3 |
| **Foreign Key References** | 5 |

## Recommendations

1. Schedule change during maintenance window
2. Test thoroughly in non-production first
3. Coordinate with teams owning: DEPARTMENTS, PAYROLL
```

## Requirements

- Python 3.11+
- Oracle database access with SELECT privileges on:
  - `USER_DEPENDENCIES`
  - `USER_SOURCE`
  - `USER_OBJECTS`
  - `USER_TRIGGERS`
  - `USER_CONSTRAINTS`
  - `USER_CONS_COLUMNS`
  - `USER_VIEWS`
  - `USER_SYNONYMS`
  - `USER_INDEXES`
  - `USER_IND_COLUMNS`

## License

MIT
