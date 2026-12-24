"""Real public connectivity probe for the ten exchange adapters.

Runs from the GitHub-hosted runner. It does not use credentials, VPNs, or
trading endpoints. Results identify the probe network and must not be
misrepresented as Yemen-local connectivity.
"""
from __future__ import annotations

import asyncio
import importlib
import json
import os
import platform
import socket
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from radar.connectors.registry import EXCHANGES, default_registry


async def probe_one(exchange_id: str) -> dict:
    connector = default_registry.create(exchange_id)

    async def safe_call(method):
        try:
            result = await asyncio.wait_for(method(), timeout=18)
            return {
                "status": result.status,
                "latency_ms": result.latency_ms,
                "error": result.error,
                "details": result.details,
                "tested_at": result.tested_at,
            }
        except Exception as exc:
            return {"status": "probe_error", "error": f"{type(exc).__name__}: {exc}"}

    rest, ws = await asyncio.gather(
        safe_call(connector.test_rest),
        safe_call(connector.test_ws),
    )
    result = {"exchange": exchange_id, "rest": rest, "websocket": ws}
    if rest["status"] != "ok" or ws["status"] != "ok":
        # One DNS diagnostic per failed exchange; never bypasses regional blocks.
        module = importlib.import_module(f"radar.connectors.{exchange_id}_connector")
        endpoint = urlparse(module.REST_BASE)
        result["dns"] = await connector.diagnose_endpoint_dns(
            endpoint.hostname, port=endpoint.port or 443
        )
    return result


async def main() -> None:
    results = await asyncio.gather(*(probe_one(x) for x in EXCHANGES))
    report = {
        "probe_type": "REAL_PUBLIC_NETWORK_PROBE",
        "network_location": "GitHub-hosted Ubuntu runner; NOT the user's Yemen ISP",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "platform": platform.platform(),
        "hostname": socket.gethostname(),
        "results": results,
        "summary": {
            "rest_ok": sum(x["rest"]["status"] == "ok" for x in results),
            "rest_total": len(results),
            "ws_ok": sum(x["websocket"]["status"] == "ok" for x in results),
            "ws_total": len(results),
        },
    }
    out = Path(os.environ.get("CONNECTIVITY_REPORT", "exchange-connectivity.json"))
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False))
    for item in results:
        print(json.dumps(item, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    asyncio.run(main())
