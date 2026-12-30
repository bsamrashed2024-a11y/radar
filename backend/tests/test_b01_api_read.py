from fastapi.testclient import TestClient

from radar.api import app
from radar.db.connection import open_connection
from radar.db.migrations import reset_and_apply

NOW = "2026-12-29T00:00:00.000Z"


def _seed_db(tmp_path):
    path = tmp_path / "b01-api.db"
    reset_and_apply(str(path))
    conn = open_connection(path)
    conn.execute(
        "INSERT INTO exchanges(id,ccxt_id,display_name,created_at) VALUES('binance','binance','Binance',?)",
        (NOW,),
    )
    conn.execute("INSERT INTO data_sources(id,name,kind) VALUES('binance','Binance exchange','exchange')")
    conn.execute(
        "INSERT INTO coins(id,symbol,name,created_at,updated_at) VALUES('btc','BTC','Bitcoin',?,?)",
        (NOW, NOW),
    )
    conn.execute(
        "INSERT INTO coins(id,symbol,name,created_at,updated_at) VALUES('usdt','USDT','Tether',?,?)",
        (NOW, NOW),
    )
    conn.execute(
        """INSERT INTO markets(id,exchange_id,base_coin_id,quote_coin_id,symbol,market_type,created_at)
           VALUES('market-1','binance','btc','usdt','BTC/USDT','spot',?)""",
        (NOW,),
    )
    conn.execute(
        """INSERT INTO markets(id,exchange_id,base_coin_id,quote_coin_id,symbol,market_type,created_at)
           VALUES('market-2','binance','btc','usdt','BTC/USDT:USDT','swap',?)""",
        (NOW,),
    )
    conn.commit()
    conn.close()
    return path


def test_liquidity_latest_missing_returns_404(tmp_path, monkeypatch):
    monkeypatch.setenv("RADAR_DB_PATH", str(_seed_db(tmp_path)))
    response = TestClient(app).get(
        "/api/v1/b01/liquidity/latest",
        params={"market_id": "market-1", "source_id": "binance"},
    )
    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "b01_orderbook_not_found"


def test_liquidity_latest_unknown_market_returns_400(tmp_path, monkeypatch):
    monkeypatch.setenv("RADAR_DB_PATH", str(_seed_db(tmp_path)))
    response = TestClient(app).get(
        "/api/v1/b01/liquidity/latest",
        params={"market_id": "nope", "source_id": "binance"},
    )
    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "unknown_market"


def test_derivatives_reject_spot_and_unknown_metric(tmp_path, monkeypatch):
    monkeypatch.setenv("RADAR_DB_PATH", str(_seed_db(tmp_path)))
    client = TestClient(app)
    spot = client.get(
        "/api/v1/b01/derivatives/latest",
        params={"metric": "funding", "market_id": "market-1", "source_id": "binance"},
    )
    assert spot.status_code == 400
    assert spot.json()["detail"]["code"] == "derivatives_market_required"
    bad = client.get(
        "/api/v1/b01/derivatives/latest",
        params={"metric": "bogus", "market_id": "market-2", "source_id": "binance"},
    )
    assert bad.status_code == 400
    assert bad.json()["detail"]["code"] == "unsupported_derivative_metric"


def test_liquidity_db_unavailable_fails_closed(tmp_path, monkeypatch):
    monkeypatch.setenv("RADAR_DB_PATH", str(tmp_path / "missing.db"))
    response = TestClient(app).get(
        "/api/v1/b01/liquidity/latest",
        params={"market_id": "market-1", "source_id": "binance"},
    )
    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "b01_storage_unavailable"


def test_health_liveness_and_database_readiness_are_separate(tmp_path, monkeypatch):
    client = TestClient(app)
    assert client.get("/health").json()["status"] == "ok"

    monkeypatch.setenv("RADAR_DB_PATH", str(tmp_path / "missing.db"))
    not_ready = client.get("/health/ready")
    assert not_ready.status_code == 503
    assert not_ready.json()["detail"]["code"] == "database_not_ready"

    monkeypatch.setenv("RADAR_DB_PATH", str(_seed_db(tmp_path)))
    ready = client.get("/health/ready")
    assert ready.status_code == 200
    assert ready.json()["status"] == "ready"
    assert ready.json()["database"] == "ok"
    assert ready.json()["schema_version"] >= 1


def test_request_id_is_returned_without_logging_query_values(caplog):
    with caplog.at_level('INFO', logger='radar.api'):
        response = TestClient(app).get(
            "/health",
            params={"token": "must-not-be-logged"},
            headers={"X-Request-ID": "radar-test-123"},
        )
    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "radar-test-123"
    assert "must-not-be-logged" not in caplog.text
