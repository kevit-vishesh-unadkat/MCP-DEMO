import json
import httpx

from typing import Annotated
from pydantic import Field
from mcp.server.fastmcp import FastMCP


# Initialize the FastMCP server

mcp = FastMCP("Employee Management Server")

BASE_URL = "http://127.0.0.1:8000"


# Common function for calling REST API

async def fetch_api(endpoint: str) -> dict | list:

    url = f"{BASE_URL.rstrip('/')}/{endpoint.lstrip('/')}"

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:

            response = await client.get(url)

            response.raise_for_status()

            return response.json()

    except httpx.HTTPStatusError as exc:

        if exc.response.status_code == 404:

            raise ValueError(
                f"Requested resource not found: {endpoint}"
            ) from exc

        raise RuntimeError(
            f"API returned status {exc.response.status_code}"
        ) from exc

    except httpx.TimeoutException as exc:

        raise RuntimeError(
            "Employee REST API request timed out"
        ) from exc

    except httpx.RequestError as exc:

        raise RuntimeError(
            "Unable to connect with Employee REST API"
        ) from exc


# TOOL 1: Retrieve Employee Details

@mcp.tool()
async def get_employee(
    employee_id: Annotated[
        str,
        Field(
            description="Employee ID, for example E101",
            pattern=r"^[a-zA-Z0-9]+$",
        )
    ]
) -> dict:
    """Retrieve employee details using an employee ID."""

    return await fetch_api(
        f"/employees/{employee_id}"
    )


# TOOL 2: Calculate Annual Salary

@mcp.tool()
def calculate_annual_salary(
    monthly_salary: Annotated[
        int,
        Field(
            description="Monthly Salary in INR",
            gt=0
        )
    ]
) -> dict:
    """Calculate annual salary using monthly salary."""

    return {
        "monthly_salary": monthly_salary,
        "annual_salary": monthly_salary * 12,
        "currency": "INR"
    }


# RESOURCE 1: Employee Directory

@mcp.resource("employee://directory")
async def employee_directory() -> str:
    """
    Provides the complete employee directory.
    """

    employees = await fetch_api("/employees")

    return json.dumps(employees, indent=2)


# RESOURCE 2: Company Policy

@mcp.resource("company://policy")
async def company_policy() -> str:
    """Provides company policies and working hours."""

    policy = await fetch_api("/company/policy")

    return json.dumps(policy, indent=2)


# RESOURCE TEMPLATE: Individual Employee

@mcp.resource("employee://details/{employee_id}")
async def employee_details(employee_id: str) -> str:
    """
    Provides details of a specific employee.
    """

    employee = await fetch_api(
        f"/employees/{employee_id}"
    )

    return json.dumps(employee, indent=2)


# Start MCP Server

if __name__ == "__main__":

    mcp.run(transport="stdio")