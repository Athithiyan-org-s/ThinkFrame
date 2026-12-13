"""Bounded read-only profile synchronization with a dedicated SQL identity."""
import asyncio
import json
import os
import logging
from uuid import UUID

import asyncpg
import httpx

from github_profile import options, read_profile


async def sync_one(http):
    db = await asyncpg.connect(**options(consumer=True))
    try:
        job = await db.fetchval("select private.claim_github_profile()")
        if not job:
            return False
        data = json.loads(job)
        payload = None
        try:
            profile = await read_profile(http, data["token"])
            if profile.id == data["id"]:
                payload = profile.model_dump_json()
        except (ValueError, TypeError, KeyError, httpx.HTTPError):
            pass
        await db.fetchval("select private.finish_github_profile($1,$2,$3)",
                          UUID(data["lease"]), data["revision"], payload)
        return True
    finally:
        await db.close(timeout=1)


async def main():
    if (os.getenv("THINKFRAME_GITHUB_SYNC_ENABLED") != "true"
            or os.getenv("THINKFRAME_GITHUB_PROFILE_ENABLED") != "true"):
        raise RuntimeError("GitHub sync disabled")
    async with httpx.AsyncClient(timeout=7, trust_env=False, follow_redirects=False,
                                 headers={"Accept":"application/json", "User-Agent":"ThinkFrame"}) as http:
        while True:
            try:
                async with asyncio.timeout(20):
                    processed = await sync_one(http)
                await asyncio.sleep(2 if processed else 30)
            except Exception:
                logging.warning("Profile synchronization unavailable")
                await asyncio.sleep(60)


if __name__ == "__main__":
    asyncio.run(main())
