
import asyncio
import httpx

from backend.mcp_client import (
    list_mcp_tools,
    call_mcp_tool
)


async def main():

    base_url = "http://127.0.0.1:8000"

    response = httpx.post(
        base_url + "/api/eval/token",
        json={
            "diet": "veg",
            "allergens": ["peanut"],
            "city": "Bengaluru",
            "budget": 300
        },
        timeout=60
    )

    response.raise_for_status()

    token = response.json()["token"]

    print("1. Authentication: PASSED")

    tools = await list_mcp_tools(token)

    expected_tools = {
        "search_restaurants",
        "get_menu",
        "add_to_cart",
        "view_cart",
        "preview_order",
        "place_order",
        "track_order",
        "cancel_order"
    }

    actual_tools = {tool.name for tool in tools}

    assert expected_tools == actual_tools

    print("2. MCP tool discovery: PASSED")
    print("Total tools:", len(tools))

    for tool in tools:
        print("-", tool.name)

    result = await call_mcp_tool(
        token,
        "search_restaurants",
        {
            "max_price": 300,
            "min_spice": 3,
            "max_eta": 30
        }
    )

    assert not result.is_error, result

    print("\n3. MCP restaurant search: PASSED")
    print(result)

    result = await call_mcp_tool(
        token,
        "view_cart",
        {}
    )

    assert not result.is_error, result

    print("\n4. MCP view cart: PASSED")
    print(result)

    print("\nALL 4 MCP SMOKE TESTS PASSED!")


if __name__ == "__main__":
    asyncio.run(main())
