"""5.3 MCP-сервер з інструментами про рейси."""
from typing import Any

from mcp.server.mcpserver import Context, MCPServer

from app import db, domain
from app.ai import identity

server = MCPServer("dispatch")


def register_tools(server: MCPServer) -> None:
    # ВСТАВИТИ 5.3.1: інструменти get_shipment і find_delays
    return None


register_tools(server)

if __name__ == "__main__":
    import asyncio

    async def main() -> None:
        await db.init()
        await server.run_streamable_http_async(host="0.0.0.0", port=8001, stateless_http=True)

    asyncio.run(main())
