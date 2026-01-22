# sqlite3 is the built-in Python library to work with SQLite databases
import sqlite3

# re is used for regular expressions (we use it to validate SQL)
import re

# Path helps handle file paths safely and cleanly
from pathlib import Path


# Path to the SQLite database file (created in Step 1)
DB_PATH = Path("demo.db")


# Regular expression to allow ONLY SELECT queries
# ^\s*select\b means:
#   - optional whitespace at the beginning
#   - query must start with the word SELECT
#   - case-insensitive (SELECT, select, SeLeCt all allowed)
SELECT_ONLY_REGEX = re.compile(r"^\s*select\b", re.IGNORECASE)


def run_readonly_query(query: str):
    """
    Runs a SAFE, READ-ONLY SQL query against the SQLite database.

    Rules:
    - Only SELECT queries are allowed
    - No INSERT, UPDATE, DELETE, DROP, etc.
    """

    # Step 1: Validate the query
    # If the query does NOT start with SELECT, reject it immediately
    if not SELECT_ONLY_REGEX.match(query):
        raise ValueError("Only SELECT queries are allowed")

    # Step 2: Open a connection to the database
    conn = sqlite3.connect(DB_PATH)

    # This makes query results behave like dictionaries
    # Instead of tuples, we can access columns by name
    conn.row_factory = sqlite3.Row

    try:
        # Step 3: Execute the SQL query
        cursor = conn.execute(query)

        # Step 4: Fetch all rows returned by the query
        rows = cursor.fetchall()

        # Step 5: Convert rows into a list of dictionaries
        # This is VERY important for MCP later (JSON-friendly)
        return [dict(row) for row in rows]

    finally:
        # Step 6: Always close the database connection
        conn.close()


# This block runs ONLY when you execute this file directly
# It does NOT run when this file is imported elsewhere
if __name__ == "__main__":

    # Example test query:
    # Count OPEN encounters per patient
    q = """
    SELECT PatientID, COUNT(*) AS VisitCount
    FROM Encounter
    WHERE EncounterStatus = 'O'
    GROUP BY PatientID
    """

    # Run the safe query function
    result = run_readonly_query(q)

    # Print the result to verify everything works
    print(result)
