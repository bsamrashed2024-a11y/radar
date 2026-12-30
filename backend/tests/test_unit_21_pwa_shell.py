from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_frontend_registers_service_worker_inside_its_own_scope():
    source = (ROOT / "frontend" / "js" / "main.js").read_text(encoding="utf-8")
    assert "navigator.serviceWorker.register('./service-worker.js')" in source
    assert "navigator.serviceWorker.register('../service-worker.js')" not in source


def test_service_worker_file_exists_at_registered_relative_path():
    assert (ROOT / "frontend" / "service-worker.js").is_file()
