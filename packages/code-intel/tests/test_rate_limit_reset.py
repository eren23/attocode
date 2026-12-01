"""Rate-limit headers report the oldest live request's expiry."""

from types import SimpleNamespace

import httpx
import pytest
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

from attocode_intel.api import middleware


@pytest.mark.parametrize("case,prime,now,status,remaining,reset", [
    pytest.param("second-allowed", False, 1010.25, 200, 0, 50, id="second-allowed"),
    pytest.param("denied", True, 1020.5, 429, 0, 40, id="denied"),
    pytest.param("oldest-expired", True, 1060.0, 200, 0, 11, id="oldest-expired"),
    pytest.param("window-empty", True, 1070.25, 200, 1, 60, id="window-empty"),
    pytest.param("denied-whole-second", True, 1020.0, 429, 0, 40, id="denied-whole-second"),
])
async def test_rate_limit_response_waits_for_oldest_request(
    monkeypatch, record_property, case, prime, now, status, remaining, reset
):
    monkeypatch.delenv("ATTOCODE_RATE_LIMIT_RPM", raising=False)
    clock = SimpleNamespace(now=1000.0)
    monkeypatch.setattr(middleware, "time", SimpleNamespace(monotonic=lambda: clock.now))

    async def query(request):
        return JSONResponse({"ok": True})

    app = Starlette(routes=[Route("/query", query)])
    app.add_middleware(middleware.RateLimitMiddleware, requests_per_minute=2)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://testserver"
    ) as client:
        first = await client.get("/query")
        assert first.status_code == 200
        assert first.headers["X-RateLimit-Remaining"] == "1"
        assert first.headers["X-RateLimit-Reset"] == "60"
        if prime:
            clock.now = 1010.25
            second = await client.get("/query")
            assert second.status_code == 200
            assert second.headers["X-RateLimit-Remaining"] == "0"
        clock.now = now
        response = await client.get("/query")
        assert response.status_code == status, response.text
        assert response.headers["X-RateLimit-Remaining"] == str(remaining)
        actual = response.headers["X-RateLimit-Reset"]
        record_property("case", case)
        record_property("status", str(response.status_code))
        record_property("remaining", str(remaining))
        record_property("actual_reset", actual)
        record_property("expected_reset", str(reset))
        record_property("actual_retry_after", response.headers.get("Retry-After", "absent"))
        assert actual == str(reset), "REGRESSION: rate limit reset ignores the oldest live request"
        if status == 429:
            assert response.headers["Retry-After"] == str(reset)
            clock.now = now + int(response.headers["Retry-After"])
            assert (await client.get("/query")).status_code == 200
        else:
            assert "Retry-After" not in response.headers
