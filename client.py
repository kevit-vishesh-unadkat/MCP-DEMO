import asyncio
import json
import logging
import sys

from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import AnyUrl


# ==========================================
# Logging configuration
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

LOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            LOG_DIR / "tool_call.log",
            mode="w",
            encoding="utf-8"
        ),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger("MCP-Client")


# ==========================================
# MCP server configuration
# ==========================================

server_params = StdioServerParameters (
    command=sys.executable,
    args=[str(BASE_DIR / "server.py")]
)


# ==========================================
# Helper function for displaying results
# ==========================================

def display_result(result):

    for content in result.content:

        if content.type == "text":

            try:
                parsed_data = json.loads(content.text)

                logger.info(
                    "Result:\n%s",
                    json.dumps(parsed_data, indent=2)
                )

            except json.JSONDecodeError:

                logger.info(
                    "Result: %s",
                    content.text
                )

        else:

            logger.info(
                "Result: %s",
                content.model_dump_json()
            )


# ==========================================
# Helper function for calling tools
# ==========================================

async def execute_tool(
    session: ClientSession,
    tool_name: str,
    arguments: dict
):

    logger.info(
        "Calling tool: %s",
        tool_name
    )

    logger.info(
        "Arguments: %s",
        arguments
    )

    result = await session.call_tool(
        tool_name,
        arguments=arguments
    )

    display_result(result)

    if result.isError:

        logger.error("Tool execution failed")

    else:

        logger.info("Tool execution successful")

    return result


# ==========================================
# Helper function for reading resources
# ==========================================

async def read_resource(
    session: ClientSession,
    uri: str
):

    logger.info("Reading resource: %s", uri)

    result = await session.read_resource(
        AnyUrl(uri)
    )

    for content in result.contents:

        if hasattr(content, "text"):

            logger.info(
                "Resource content:\n%s",
                content.text
            )

        else:

            logger.info(
                "Resource content: %s",
                content.model_dump_json()
            )

    return result


# ==========================================
# Main MCP client
# ==========================================

async def main():

    logger.info("Starting MCP client")

    async with stdio_client(
        server_params
    ) as (read_stream, write_stream):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            # 1. Initialize MCP connection

            initialization = await session.initialize()

            logger.info(
                "Connected to server: %s",
                initialization.serverInfo.name
            )

            logger.info(
                "Protocol version: %s",
                initialization.protocolVersion
            )


            # 2. Discover available tools

            logger.info("Discovering tools")

            tools = await session.list_tools()

            for tool in tools.tools:

                logger.info("Tool: %s", tool.name)

                logger.info(
                    "Description: %s",
                    tool.description
                )

                logger.info(
                    "Input schema:\n%s",
                    json.dumps(
                        tool.inputSchema,
                        indent=2
                    )
                )


            # 3. Discover available resources

            logger.info("Discovering resources")

            resources = await session.list_resources()

            for resource in resources.resources:

                logger.info(
                    "Resource: %s | URI: %s",
                    resource.name,
                    resource.uri
                )


            # 4. Discover resource templates

            templates = await session.list_resource_templates()

            for template in templates.resourceTemplates:

                logger.info(
                    "Resource template: %s",
                    template.uriTemplate
                )


            # 5. Execute get_employee tool

            employee_result = await execute_tool(
                session,
                "get_employee",
                {
                    "employee_id": "E101"
                }
            )


            # 6. Execute salary calculation tool

            salary_result = await execute_tool(
                session,
                "calculate_annual_salary",
                {
                    "monthly_salary": 50000
                }
            )


            # 7. Read company policy resource

            await read_resource(
                session,
                "company://policy"
            )


            # 8. Read employee directory resource

            await read_resource(
                session,
                "employee://directory"
            )


            # 9. Read dynamic resource

            await read_resource(
                session,
                "employee://details/E102"
            )


            # 10. Test invalid employee ID

            logger.info("Testing invalid employee ID")

            invalid_id = await execute_tool(
                session,
                "get_employee",
                {
                    "employee_id": "ABC"
                }
            )


            # 11. Test non-existing employee

            logger.info("Testing non-existing employee")

            missing_employee = await execute_tool(
                session,
                "get_employee",
                {
                    "employee_id": "E999"
                }
            )


            # 12. Test invalid salary

            logger.info("Testing invalid salary")

            invalid_salary = await execute_tool(
                session,
                "calculate_annual_salary",
                {
                    "monthly_salary": -5000
                }
            )


            # 13. Verify expected results

            assert not employee_result.isError
            assert not salary_result.isError

            assert invalid_id.isError
            assert missing_employee.isError
            assert invalid_salary.isError

            logger.info("All test cases passed")


    logger.info("MCP connection closed")

    logger.info(
        "Execution log saved to: %s",
        LOG_DIR / "tool_call.log"
    )


if __name__ == "__main__":

    asyncio.run(main())