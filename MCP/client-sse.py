import asyncio

from mcp import ClientSession
from mcp.client.sse import sse_client


async def main() -> None:
    async with sse_client("http://127.0.0.1:8000/sse") as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as client:
            await client.initialize()
            result = await client.call_tool("add", {"a": 2, "b": 3})
            print(result.content[0].text)


if __name__ == "__main__":
    asyncio.run(main())
