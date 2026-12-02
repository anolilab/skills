"""HTTP with a shared client, polite retries, and a small disk cache."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import time
from pathlib import Path

import httpx

USER_AGENT = "writing-social-posts-research/2.0 (+https://github.com/anolilab/skills)"
CACHE_TTL_SECONDS = 6 * 3600


class Blocked(Exception):
    """The service refused this client, as Reddit does for many cloud and VPN addresses."""


def cache_dir() -> Path:
    base = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    return Path(base) / "writing-social-posts"


class Net:
    def __init__(self, use_cache: bool = True, timeout: float = 20.0) -> None:
        self.use_cache = use_cache
        self.client = httpx.AsyncClient(
            headers={"User-Agent": USER_AGENT},
            timeout=timeout,
            follow_redirects=True,
        )

    async def close(self) -> None:
        await self.client.aclose()

    async def get(self, url: str, params: dict | None = None, headers: dict | None = None) -> httpx.Response:
        return await self._send("GET", url, params=params, headers=headers)

    async def post(self, url: str, payload: dict, headers: dict | None = None) -> httpx.Response:
        return await self._send("POST", url, json=payload, headers=headers)

    async def get_json(self, url: str, params: dict | None = None, headers: dict | None = None, cache: bool = True):
        key = self._key(url, params, headers)
        if cache and (hit := self._read(key)) is not None:
            return hit
        data = (await self.get(url, params=params, headers=headers)).json()
        if cache:
            self._write(key, data)
        return data

    async def get_text(self, url: str, params: dict | None = None, cache: bool = True) -> str:
        key = self._key(url, params)
        if cache and (hit := self._read(key)) is not None:
            return hit
        text = (await self.get(url, params=params)).text
        if cache:
            self._write(key, text)
        return text

    async def _send(self, method: str, url: str, **kwargs) -> httpx.Response:
        for attempt in range(3):
            response = await self.client.request(method, url, **kwargs)
            if response.status_code not in (429, 503) or attempt == 2:
                break
            retry_after = response.headers.get("retry-after", "")
            await asyncio.sleep(min(float(retry_after) if retry_after.isdigit() else 2 ** (attempt + 1), 10))
        if response.status_code == 403 and "reddit.com" in url:
            raise Blocked("reddit refused this network (HTTP 403)")
        response.raise_for_status()
        return response

    def _key(self, url: str, params: dict | None, headers: dict | None = None) -> str:
        # Headers carry the credentials, so a changed key never reads another key's cached answer.
        raw = url + "?" + json.dumps(params or {}, sort_keys=True) + json.dumps(headers or {}, sort_keys=True)
        return hashlib.sha256(raw.encode()).hexdigest()

    def _read(self, key: str):
        if not self.use_cache:
            return None
        path = cache_dir() / f"{key}.json"
        try:
            if time.time() - path.stat().st_mtime > CACHE_TTL_SECONDS:
                return None
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None

    def _write(self, key: str, value) -> None:
        if not self.use_cache:
            return
        try:
            directory = cache_dir()
            directory.mkdir(parents=True, exist_ok=True)
            (directory / f"{key}.json").write_text(json.dumps(value), encoding="utf-8")
        except OSError:
            pass
