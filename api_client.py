import hashlib
import json
import os
import time
from pathlib import Path
from urllib.parse import urlencode

import requests

try:
    from config import API_CACHE_DIR, API_CACHE_TTL_SECONDS, API_MIN_INTERVAL_SECONDS, API_COOLDOWN_SECONDS
except Exception:
    API_CACHE_DIR = ".api_cache"
    API_CACHE_TTL_SECONDS = 21600
    API_MIN_INTERVAL_SECONDS = 1.0
    API_COOLDOWN_SECONDS = 86400


class ApiLimitError(Exception):
    pass


class CachedApiClient:
    def __init__(self, namespace="default", session=None):
        self.namespace = namespace
        self.session = session or requests.Session()
        self.cache_dir = Path(API_CACHE_DIR) / namespace
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.state_path = self.cache_dir / "_state.json"
        self.state = self._load_state()

    def _load_state(self):
        try:
            return json.loads(self.state_path.read_text(encoding="utf-8"))
        except Exception:
            return {"last_request_at": 0, "cooldowns": {}}

    def _save_state(self):
        self.state_path.write_text(json.dumps(self.state, ensure_ascii=False, indent=2), encoding="utf-8")

    def _cache_key(self, method, url, params=None, json_body=None):
        normalized = {
            "method": method.upper(),
            "url": url,
            "params": params or {},
            "json": json_body or {},
        }
        raw = json.dumps(normalized, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def _cache_path(self, key):
        return self.cache_dir / f"{key}.json"

    def _read_cache(self, key, allow_stale=False):
        path = self._cache_path(key)
        if not path.exists():
            return None
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            age = time.time() - payload.get("saved_at", 0)
            if allow_stale or age <= API_CACHE_TTL_SECONDS:
                return payload.get("data")
        except Exception:
            return None
        return None

    def _write_cache(self, key, data):
        path = self._cache_path(key)
        payload = {"saved_at": time.time(), "data": data}
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    def _rate_limit_sleep(self):
        elapsed = time.time() - float(self.state.get("last_request_at", 0))
        wait = max(0.0, float(API_MIN_INTERVAL_SECONDS) - elapsed)
        if wait > 0:
            time.sleep(wait)

    def _cooldown_key(self, url, headers=None):
        host = url.split("//", 1)[-1].split("/", 1)[0]
        token = ""
        auth = (headers or {}).get("Authorization", "")
        if auth:
            token = hashlib.sha256(auth.encode("utf-8")).hexdigest()[:12]
        return f"{host}:{token}"

    def _is_on_cooldown(self, url, headers=None):
        key = self._cooldown_key(url, headers)
        until = float(self.state.get("cooldowns", {}).get(key, 0))
        return time.time() < until

    def _set_cooldown(self, url, headers=None, retry_after=None):
        seconds = API_COOLDOWN_SECONDS
        if retry_after:
            try:
                seconds = max(seconds, int(retry_after))
            except Exception:
                pass
        key = self._cooldown_key(url, headers)
        self.state.setdefault("cooldowns", {})[key] = time.time() + seconds
        self._save_state()

    def request_json(self, method, url, *, params=None, headers=None, json_body=None, timeout=(3, 10), cache_ttl=None, allow_stale=True):
        key = self._cache_key(method, url, params, json_body)
        cached = self._read_cache(key, allow_stale=False)
        if cached is not None:
            return cached

        if self._is_on_cooldown(url, headers):
            stale = self._read_cache(key, allow_stale=allow_stale)
            if stale is not None:
                return stale
            raise ApiLimitError(f"API is on cooldown for {url}")

        self._rate_limit_sleep()
        try:
            response = self.session.request(method, url, params=params, headers=headers, json=json_body, timeout=timeout)
            self.state["last_request_at"] = time.time()
            self._save_state()
            if response.status_code in (401, 403, 429):
                self._set_cooldown(url, headers, response.headers.get("Retry-After"))
                stale = self._read_cache(key, allow_stale=allow_stale)
                if stale is not None:
                    return stale
                raise ApiLimitError(f"API limit/auth response {response.status_code}: {response.text[:200]}")
            response.raise_for_status()
            data = response.json()
            self._write_cache(key, data)
            return data
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError, ApiLimitError):
            stale = self._read_cache(key, allow_stale=allow_stale)
            if stale is not None:
                return stale
            raise


def split_keys(value):
    if isinstance(value, (list, tuple)):
        return [str(v).strip() for v in value if str(v).strip()]
    return [v.strip() for v in str(value or "").replace(";", ",").split(",") if v.strip()]
