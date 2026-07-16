"""Small integration check for the real EEG WebSocket."""

from __future__ import annotations

import asyncio
import json

from websockets.asyncio.client import connect


async def main() -> None:
    received: list[str] = []
    async with connect("ws://127.0.0.1:8010/ws/stream") as socket:
        for _ in range(4):
            message = json.loads(await socket.recv())
            received.append(str(message["type"]))
    print("WebSocket messages:", received)


if __name__ == "__main__":
    asyncio.run(main())

