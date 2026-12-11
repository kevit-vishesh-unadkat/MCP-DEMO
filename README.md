# Employee Management MCP Server

## Overview

A simple Model Context Protocol (MCP) server that integrates with an internal Employee Management REST API. The project demonstrates MCP tools, resources, resource templates, input schema validation, client-server communication, and error handling.

## Objectives

- Build an MCP server using the official Python MCP SDK.
- Wrap an existing REST API.
- Expose tools and resources.
- Implement input validation using Pydantic.
- Connect to a custom MCP client.
- Execute and log end-to-end tool calls.

## Technology Stack

Python 3.11, FastAPI, FastMCP, MCP Python SDK, HTTPX, Pydantic, Uvicorn and uv.

## Architecture

Custom MCP Client → MCP Server → Employee REST API → Employee Data

The MCP client communicates with the MCP server through stdio. The MCP server communicates with the REST API through HTTP.

## Available Tools

| Tool | Input | Description |
|---|---|---|
| get_employee | employee_id | Retrieves employee information |
| calculate_annual_salary | monthly_salary | Calculates annual salary |

## Available Resources

| URI | Description |
|---|---|
| employee://directory | Complete employee directory |
| company://policy | Company policies |
| employee://details/{employee_id} | Dynamic employee resource |

## Installation

Install Python 3.11 and the uv package manager.

Run `uv sync` from the project directory to install the required dependencies.

## Running the Application

Terminal 1:

`uv run uvicorn api:app --reload --port 8000`

Terminal 2:

`uv run python client.py`

The custom MCP client automatically launches the MCP server.

## Transport

The project uses stdio transport because the server runs locally and can be managed directly by the MCP client. This avoids the need for a separate MCP HTTP service.

## Input Validation

Employee IDs must match the pattern E followed by three digits. Monthly salary must be a positive integer. Invalid inputs and missing employee records return appropriate tool errors.

## Testing

The client tests valid employee retrieval, salary calculation, resource reading, invalid employee IDs, missing employee records, and negative salary values.

Run the client to execute the tests.

## Execution Evidence

The client generates an execution log at `logs/tool_call.log`.

MCP Inspector can also be used to verify tool execution and capture screenshots.

## Limitations

This project uses fictional employee records stored in memory. Authentication, authorization, persistent storage, and production deployment are outside the scope of this exercise.

## Conclusion

This project demonstrates how MCP provides a standardized interface for exposing existing APIs and contextual data to AI applications and other MCP-compatible clients.
