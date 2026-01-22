# MCP SQLite Natural Language Analytics
A secure system that allows natural language queries on structured data using the Model Context Protocol (MCP), without giving the AI direct access to the database.

## What this project does
This project demonstrates how an AI assistant can answer questions about live, structured data by translating natural language into safe, read-only database queries through an MCP server.
The AI never connects to the database directly. All access is controlled and enforced by the MCP server layer.

## Architecture
User → Claude → MCP Server (Python) → SQLite Database

## Example questions
- What patients are in the database?
- How many visits does Ava Patel have?
- Show all encounters for patient P0001.
- Which encounters are still open?
- Show all open encounters with patient names and staff IDs.
- How many encounters does each patient have?
- Which patient has the most visits?
- What visits happened in 2025?
- Which staff member handled the most encounters?
- Show patient names along with their visit dates.

