import httpx
from typing import Callable, Any
import asyncio
import os

HTTP_TIMEOUT = float(os.getenv('HTTP_TIMEOUT', '6'))
MAX_RETRIES = 2


async def fetch_json(url: str, params: dict = None, headers: dict = None, timeout: float = None):
    timeout = timeout or HTTP_TIMEOUT
    backoff = 0.5
    for attempt in range(MAX_RETRIES + 1):
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                r = await client.get(url, params=params, headers=headers)
                r.raise_for_status()
                return r
        except Exception as e:
            if attempt >= MAX_RETRIES:
                raise
            await asyncio.sleep(backoff * (2 ** attempt))


async def fetch_text(url: str, params: dict = None, headers: dict = None, timeout: float = None):
    r = await fetch_json(url, params=params, headers=headers, timeout=timeout)
    return await r.aread() if hasattr(r, 'aread') else r.text
