import logging
import re
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

from mcp.server.fastmcp import FastMCP

# -----------------------------
# Logging (to STDERR, safe for STDIO MCP servers)
# -----------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mcp-sql-readonly")

# -----------------------------
# DB config
# -----------------------------
DB_PATH = Path(r"C:\Users\tanma\OneDrive\Desktop\mcp_sql_server\demo.db")

# Allow only safe table identifiers (avoid injection in PRAGMA / string formatting)
SAFE_IDENT_REGEX = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

# Allow only SELECT queries
SELECT_ONLY_REGEX = re.compile(r"^\s*select\b", re.IGNORECASE)

# Disallow multiple statements (very simple safety check)
MULTI_STMT_REGEX = re.compile(r";\s*\S+")

# Initialize FastMCP server
mcp = FastMCP("readonly-sqlite")


# -----------------------------
# Helper functions (NOT MCP tools)
# -----------------------------
def _connect() -> sqlite3.Connection:
    """Open DB connection with row_factory for dict-friendly results."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _list_tables() -> List[str]:
    """Return a list of user-defined tables in the SQLite DB."""
    with _connect() as conn:
        cur = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )
        return [row["name"] for row in cur.fetchall()]


def _describe_table(table: str) -> List[Dict[str, Any]]:
    """Return column metadata for a given table."""
    if not SAFE_IDENT_REGEX.match(table):
        raise ValueError("Invalid table name (allowed: letters, numbers, underscore; cannot start with a number).")

    # Confirm table exists
    tables = set(_list_tables())
    if table not in tables:
        raise ValueError(f"Unknown table: {table}. Available tables: {sorted(tables)}")

    with _connect() as conn:
        # PRAGMA table_info returns: cid, name, type, notnull, dflt_value, pk
        cur = conn.execute(f"PRAGMA table_info({table})")
        rows = cur.fetchall()

    return [
        {
            "column": r["name"],
            "type": r["type"],
            "notnull": bool(r["notnull"]),
            "default": r["dflt_value"],
            "pk": bool(r["pk"]),
        }
        for r in rows
    ]


def _run_readonly_select(query: str, max_rows: int = 50) -> List[Dict[str, Any]]:
    """
    Execute a SELECT-only query with basic safety checks and an optional enforced row limit.
    Returns list[dict] which is JSON-friendly for MCP.
    """
    if not isinstance(max_rows, int) or max_rows < 1 or max_rows > 500:
        raise ValueError("max_rows must be an integer between 1 and 500.")

    q = query.strip()

    # Block multi-statement attempts (e.g., "SELECT ...; DROP TABLE ...")
    if MULTI_STMT_REGEX.search(q):
        raise ValueError("Multiple SQL statements are not allowed.")

    # Strip a trailing semicolon if present (common in SQL editors)
    q = q.rstrip(";").strip()

    # Enforce SELECT-only
    if not SELECT_ONLY_REGEX.match(q):
        raise ValueError("Only SELECT queries are allowed.")

    # Enforce a LIMIT if none is provided
    # (Simple heuristic: if LIMIT isn't present, append one)
    if re.search(r"\blimit\b", q, re.IGNORECASE) is None:
        q = f"{q} LIMIT {max_rows}"

    with _connect() as conn:
        cur = conn.execute(q)
        rows = cur.fetchmany(max_rows)  # extra safety
        return [dict(r) for r in rows]


# -----------------------------
# MCP Tools (these are callable by the MCP host)
# -----------------------------
@mcp.tool()
async def list_tables() -> List[str]:
    """
    List all available tables in the SQLite database.
    """
    logger.info("Tool called: list_tables")
    return _list_tables()


@mcp.tool()
async def describe_table(table: str) -> List[Dict[str, Any]]:
    """
    Describe a table's columns and constraints.

    Args:
        table: Table name (example: Encounter)
    """
    logger.info("Tool called: describe_table(%s)", table)
    return _describe_table(table)


@mcp.tool()
async def run_select_query(query: str, max_rows: int = 50) -> List[Dict[str, Any]]:
    """
    Run a safe, SELECT-only query (read-only).

    Args:
        query: A SQL SELECT statement (no INSERT/UPDATE/DELETE, no multi-statement)
        max_rows: Maximum number of rows to return (1..500)
    """
    logger.info("Tool called: run_select_query(max_rows=%s)", max_rows)
    return _run_readonly_select(query, max_rows=max_rows)


def main() -> None:
    # Start MCP server over STDIO (for local MCP hosts)
    mcp.run(transport="stdio")  # official pattern for FastMCP stdio servers :contentReference[oaicite:2]{index=2}


if __name__ == "__main__":
    main()