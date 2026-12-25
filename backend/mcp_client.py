
import os
from contextlib import asynccontextmanager

import httpx2
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from dotenv import load_dotenv


load_dotenv()

MCP_URL = os.getenv(
    "MCP_URL",
    "http://127.0.0.1:8000/mcp"
)


@asynccontextmanager
async def connect_mcp(token: str):

    headers = {
        "Authorization": f"Bearer {token}"
    }

    async with httpx2.AsyncClient(
        headers=headers,
        timeout=60.0
    ) as http_client:

        async with streamable_http_client(
            MCP_URL,
            http_client=http_client
        ) as streams:

            read_stream, write_stream = streams

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                await session.initialize()

                yield session


async def list_mcp_tools(token: str):

    async with connect_mcp(token) as session:

        result = await session.list_tools()

        return result.tools


async def call_mcp_tool(
    token: str,
    tool_name: str,
    arguments: dict | None = None
):

    async with connect_mcp(token) as session:

        result = await session.call_tool(
            tool_name,
            arguments=arguments or {}
        )

        return result
