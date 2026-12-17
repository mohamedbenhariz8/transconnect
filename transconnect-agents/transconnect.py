import asyncio
import os
import time
from contextlib import asynccontextmanager

import httpx2
from dotenv import load_dotenv
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

load_dotenv()
URL_TRANSCONNECT = os.environ.get("TRANSCONNECT_URL", "http://127.0.0.1:8000")
jetons = {"access": None, "expire": 0.0}
verrou = asyncio.Lock()


async def jeton_acces() -> str:
    async with verrou:
        if jetons["access"] and time.time() < jetons["expire"]:
            return jetons["access"]
        async with httpx2.AsyncClient() as http:
            reponse = await http.post(
                f"{URL_TRANSCONNECT}/api/token/refresh/",
                json={"refresh": os.environ["TRANSCONNECT_REFRESH_TOKEN"]},
            )
            reponse.raise_for_status()
            data = reponse.json()
        if "refresh" in data:
            os.environ["TRANSCONNECT_REFRESH_TOKEN"] = data["refresh"]
        jetons.update(access=data["access"], expire=time.time() + 10 * 60)
        return data["access"]


@asynccontextmanager
async def connexion_mcp():
    jeton = await jeton_acces()
    async with httpx2.AsyncClient(headers={"Authorization": f"Bearer {jeton}"}) as http:
        async with Client(streamable_http_client(f"{URL_TRANSCONNECT}/mcp", http_client=http)) as mcp:
            yield mcp
