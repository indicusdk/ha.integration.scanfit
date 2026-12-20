"""Lille klient til Scanfits Firebase-backend (uofficiel)."""
from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import Any

import aiohttp

from .const import (
    ACTIVITY_SOURCES,
    COLLECTION,
    FIRESTORE_BASE,
    REFRESH_URL,
    SIGNIN_URL,
    WEIGHT_KEY,
)


class ScanfitAuthError(Exception):
    """Forkert login."""


class ScanfitApiError(Exception):
    """Anden fejl fra Scanfit/Firebase."""


def _val(v: dict[str, Any]) -> Any:
    """Afkod en Firestore REST-værdi."""
    if "doubleValue" in v:
        return float(v["doubleValue"])
    if "integerValue" in v:
        return int(v["integerValue"])
    if "stringValue" in v:
        return v["stringValue"]
    if "booleanValue" in v:
        return v["booleanValue"]
    if "timestampValue" in v:
        return datetime.fromisoformat(v["timestampValue"].replace("Z", "+00:00"))
    if "mapValue" in v:
        return {k: _val(x) for k, x in v["mapValue"].get("fields", {}).items()}
    if "arrayValue" in v:
        return [_val(x) for x in v["arrayValue"].get("values", [])]
    return None


def _as_dt(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        return value
    if isinstance(value, (int, float)):
        secs = value / 1000 if value > 1e11 else value
        return datetime.fromtimestamp(secs, tz=timezone.utc)
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    return None


class ScanfitApi:
    def __init__(self, session: aiohttp.ClientSession, email: str, password: str) -> None:
        self._s = session
        self._email = email
        self._password = password
        self._id_token: str | None = None
        self._refresh: str | None = None
        self._expires = 0.0
        self.uid: str | None = None

    async def login(self) -> None:
        async with self._s.post(
            SIGNIN_URL,
            json={"email": self._email, "password": self._password, "returnSecureToken": True},
        ) as r:
            data = await r.json(content_type=None)
            if r.status != 200:
                msg = (data or {}).get("error", {}).get("message", str(r.status))
                if any(x in msg for x in ("INVALID", "EMAIL_NOT_FOUND", "PASSWORD", "USER_DISABLED")):
                    raise ScanfitAuthError(msg)
                raise ScanfitApiError(msg)
        self._store(data["idToken"], data["refreshToken"], data["expiresIn"], data["localId"])

    def _store(self, token: str, refresh: str, expires_in: str | int, uid: str) -> None:
        self._id_token = token
        self._refresh = refresh
        self._expires = time.time() + int(expires_in) - 120
        self.uid = uid

    async def _token(self) -> str:
        if self._id_token and time.time() < self._expires:
            return self._id_token
        if self._refresh:
            async with self._s.post(
                REFRESH_URL,
                data={"grant_type": "refresh_token", "refresh_token": self._refresh},
            ) as r:
                if r.status == 200:
                    d = await r.json(content_type=None)
                    self._store(d["id_token"], d["refresh_token"], d["expires_in"], d["user_id"])
                    return self._id_token  # type: ignore[return-value]
        await self.login()
        return self._id_token  # type: ignore[return-value]

    async def _run_query(self, ordered: bool) -> list[dict[str, Any]]:
        q: dict[str, Any] = {
            "from": [{"collectionId": COLLECTION}],
            "where": {
                "fieldFilter": {
                    "field": {"fieldPath": "ownerId"},
                    "op": "EQUAL",
                    "value": {"stringValue": self.uid},
                }
            },
        }
        if ordered:
            q["orderBy"] = [{"field": {"fieldPath": "date"}, "direction": "DESCENDING"}]
            q["limit"] = 50
        headers = {"Authorization": f"Bearer {await self._token()}"}
        async with self._s.post(
            f"{FIRESTORE_BASE}:runQuery", json={"structuredQuery": q}, headers=headers
        ) as r:
            data = await r.json(content_type=None)
            if r.status in (401, 403):
                raise ScanfitAuthError(str(data)[:300])
            if r.status != 200:
                raise ScanfitApiError(f"{r.status}: {str(data)[:300]}")
        docs = []
        for row in data if isinstance(data, list) else []:
            doc = row.get("document")
            if not doc:
                continue
            fields = {k: _val(v) for k, v in doc.get("fields", {}).items()}
            fields["_id"] = doc["name"].rsplit("/", 1)[-1]
            docs.append(fields)
        return docs

    async def latest_weighing(self) -> dict[str, Any] | None:
        """Seneste vejning (dokument med vægt, ikke aktivitetsdata)."""
        if not self.uid:
            await self.login()
        try:
            docs = await self._run_query(ordered=True)
        except ScanfitApiError as err:
            # Mangler der et sammensat indeks, henter vi uden sortering og sorterer selv.
            if "FAILED_PRECONDITION" not in str(err) and "index" not in str(err).lower():
                raise
            docs = await self._run_query(ordered=False)
        best = None
        best_dt = None
        for d in docs:
            vals = d.get("values")
            if not isinstance(vals, dict) or WEIGHT_KEY not in vals:
                continue
            if d.get("source") in ACTIVITY_SOURCES:
                continue
            dt = _as_dt(d.get("date"))
            if dt is None:
                continue
            if best_dt is None or dt > best_dt:
                best, best_dt = d, dt
        if best is None:
            return None
        return {"date": best_dt, "values": best["values"], "source": best.get("source"), "id": best["_id"]}
