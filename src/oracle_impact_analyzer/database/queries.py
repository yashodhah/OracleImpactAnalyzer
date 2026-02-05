"""Oracle query templates for impact analysis."""

from dataclasses import dataclass


@dataclass
class QueryTemplate:
    """Represents a parameterized Oracle query."""

    name: str
    description: str
    sql: str


# All query templates for impact analysis
QUERIES: dict[str, QueryTemplate] = {
    "table_dependencies": QueryTemplate(
        name="table_dependencies",
        description="Find all objects that depend on a specific table",
        sql="""
            SELECT
                d.name AS dependent_name,
                d.type AS dependent_type,
                d.referenced_name,
                d.referenced_type,
                o.status AS object_status,
                o.created,
                o.last_ddl_time
            FROM user_dependencies d
            JOIN user_objects o
                ON d.name = o.object_name
                AND d.type = o.object_type
            WHERE d.referenced_name = :table_name
              AND d.referenced_type = 'TABLE'
            ORDER BY d.type, d.name
        """,
    ),
    "table_direct_usage": QueryTemplate(
        name="table_direct_usage",
        description="Find where a table is directly referenced in source code",
        sql="""
            SELECT
                s.name AS object_name,
                s.type AS object_type,
                s.line AS line_number,
                s.text AS source_line
            FROM user_source s
            WHERE UPPER(s.text) LIKE '%' || UPPER(:table_name) || '%'
              AND s.type IN (
                  'PROCEDURE', 'FUNCTION', 'PACKAGE', 'PACKAGE BODY',
                  'TRIGGER', 'TYPE', 'TYPE BODY'
              )
            ORDER BY s.name, s.type, s.line
        """,
    ),
    "column_references": QueryTemplate(
        name="column_references",
        description="Find where a specific column is referenced in source code",
        sql="""
            SELECT
                s.name AS object_name,
                s.type AS object_type,
                s.line AS line_number,
                s.text AS source_line
            FROM user_source s
            WHERE REGEXP_LIKE(
                UPPER(s.text),
                '(^|[^A-Z0-9_])' || UPPER(:column_name) || '([^A-Z0-9_]|$)'
            )
            ORDER BY s.name, s.type, s.line
        """,
    ),
    "procedure_callers": QueryTemplate(
        name="procedure_callers",
        description="Find all objects that call a specific procedure or function",
        sql="""
            SELECT
                d.name AS caller_name,
                d.type AS caller_type,
                d.referenced_name AS called_object,
                d.referenced_type AS called_type,
                o.status,
                o.last_ddl_time
            FROM user_dependencies d
            JOIN user_objects o
                ON d.name = o.object_name
                AND d.type = o.object_type
            WHERE d.referenced_name = :object_name
              AND d.referenced_type IN ('PROCEDURE', 'FUNCTION', 'PACKAGE')
            ORDER BY d.type, d.name
        """,
    ),
    "triggers_on_table": QueryTemplate(
        name="triggers_on_table",
        description="List all triggers defined on a table",
        sql="""
            SELECT
                trigger_name,
                trigger_type,
                triggering_event,
                table_name,
                status,
                action_type
            FROM user_triggers
            WHERE table_name = :table_name
            ORDER BY trigger_name
        """,
    ),
    "constraints_on_table": QueryTemplate(
        name="constraints_on_table",
        description="List all constraints on a table including foreign key relationships",
        sql="""
            SELECT
                c.constraint_name,
                c.constraint_type,
                c.status,
                c.validated,
                cc.column_name,
                cc.position,
                c.r_constraint_name AS referenced_constraint,
                rc.table_name AS referenced_table
            FROM user_constraints c
            JOIN user_cons_columns cc
                ON c.constraint_name = cc.constraint_name
            LEFT JOIN user_constraints rc
                ON c.r_constraint_name = rc.constraint_name
            WHERE c.table_name = :table_name
            ORDER BY c.constraint_type, c.constraint_name, cc.position
        """,
    ),
    "foreign_key_references": QueryTemplate(
        name="foreign_key_references",
        description="Find all tables that have foreign keys pointing to this table",
        sql="""
            SELECT
                c.table_name AS referencing_table,
                c.constraint_name,
                cc.column_name AS referencing_column,
                rc.table_name AS referenced_table,
                rcc.column_name AS referenced_column
            FROM user_constraints c
            JOIN user_cons_columns cc
                ON c.constraint_name = cc.constraint_name
            JOIN user_constraints rc
                ON c.r_constraint_name = rc.constraint_name
            JOIN user_cons_columns rcc
                ON rc.constraint_name = rcc.constraint_name
                AND cc.position = rcc.position
            WHERE rc.table_name = :table_name
              AND c.constraint_type = 'R'
            ORDER BY c.table_name, c.constraint_name, cc.position
        """,
    ),
    "views_using_table": QueryTemplate(
        name="views_using_table",
        description="Find all views that reference a table",
        sql="""
            SELECT
                v.view_name,
                v.text_length,
                o.status,
                o.last_ddl_time
            FROM user_views v
            JOIN user_objects o
                ON v.view_name = o.object_name
                AND o.object_type = 'VIEW'
            WHERE UPPER(v.text) LIKE '%' || UPPER(:table_name) || '%'
            ORDER BY v.view_name
        """,
    ),
    "synonyms_for_object": QueryTemplate(
        name="synonyms_for_object",
        description="Find all synonyms pointing to an object",
        sql="""
            SELECT
                synonym_name,
                table_owner,
                table_name,
                db_link,
                'PRIVATE' AS synonym_type
            FROM user_synonyms
            WHERE table_name = :object_name
            UNION ALL
            SELECT
                synonym_name,
                table_owner,
                table_name,
                db_link,
                'PUBLIC' AS synonym_type
            FROM all_synonyms
            WHERE table_name = :object_name
              AND owner = 'PUBLIC'
            ORDER BY synonym_type, synonym_name
        """,
    ),
    "column_in_constraints": QueryTemplate(
        name="column_in_constraints",
        description="Find all constraints that involve a specific column",
        sql="""
            SELECT
                c.constraint_name,
                c.constraint_type,
                c.table_name,
                c.status,
                cc.column_name,
                cc.position
            FROM user_constraints c
            JOIN user_cons_columns cc
                ON c.constraint_name = cc.constraint_name
            WHERE cc.table_name = :table_name
              AND cc.column_name = :column_name
            ORDER BY c.constraint_type, c.constraint_name
        """,
    ),
    "indexes_on_column": QueryTemplate(
        name="indexes_on_column",
        description="Find all indexes that include a specific column",
        sql="""
            SELECT
                i.index_name,
                i.index_type,
                i.uniqueness,
                i.status,
                ic.column_position,
                ic.descend
            FROM user_indexes i
            JOIN user_ind_columns ic
                ON i.index_name = ic.index_name
            WHERE ic.table_name = :table_name
              AND ic.column_name = :column_name
            ORDER BY i.index_name, ic.column_position
        """,
    ),
    "materialized_views_using_table": QueryTemplate(
        name="materialized_views_using_table",
        description="Find materialized views that reference a table",
        sql="""
            SELECT
                m.mview_name,
                m.refresh_mode,
                m.refresh_method,
                m.fast_refreshable,
                o.status,
                o.last_ddl_time
            FROM user_mviews m
            JOIN user_objects o
                ON m.mview_name = o.object_name
                AND o.object_type = 'MATERIALIZED VIEW'
            WHERE UPPER(m.query) LIKE '%' || UPPER(:table_name) || '%'
            ORDER BY m.mview_name
        """,
    ),
}


def get_query(name: str) -> QueryTemplate:
    """Get a query template by name.

    Args:
        name: Query template name

    Returns:
        QueryTemplate instance

    Raises:
        KeyError: If query name not found
    """
    if name not in QUERIES:
        raise KeyError(f"Unknown query: {name}. Available: {list(QUERIES.keys())}")
    return QUERIES[name]
