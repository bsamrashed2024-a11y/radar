from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_frontend_registers_service_worker_inside_its_own_scope():
    source = (ROOT / "frontend" / "js" / "main.js").read_text(encoding="utf-8")
    assert "navigator.serviceWorker.register('./service-worker.js')" in source
    assert "navigator.serviceWorker.register('../service-worker.js')" not in source


def test_service_worker_file_exists_at_registered_relative_path():
    assert (ROOT / "frontend" / "service-worker.js").is_file()


def test_service_worker_uses_network_first_for_navigation_and_dynamic_data():
    source = (ROOT / "frontend" / "service-worker.js").read_text(encoding="utf-8")
    assert "request.mode === 'navigate'" in source
    assert "url.pathname.endsWith('/data/metals.json')" in source
    assert "url.pathname.includes('/api/')" in source
    assert "async function networkFirst(request)" in source
    assert "await cache.match(request)" in source


def test_pages_deployment_stamps_a_unique_cache_build_id():
    workflow = (ROOT / ".github" / "workflows" / "static.yml").read_text(encoding="utf-8")
    service_worker = (ROOT / "frontend" / "service-worker.js").read_text(encoding="utf-8")
    assert "__RADAR_BUILD_ID__" in service_worker
    assert "GITHUB_SHA" in workflow
    assert "GITHUB_RUN_ID" in workflow


def test_metals_api_timeout_is_bounded_and_snapshot_starts_in_parallel():
    source = (ROOT / "frontend" / "js" / "metals.js").read_text(encoding="utf-8")
    assert "const API_TIMEOUT_MS = 3_000;" in source
    assert "AbortSignal.timeout(API_TIMEOUT_MS)" in source
    assert "const [apiRows, snapshotResult] = await Promise.all([" in source


def test_legal_route_is_registered_and_service_worker_caches_legal_view():
    router = (ROOT / "frontend" / "js" / "router.js").read_text(encoding="utf-8")
    service_worker = (ROOT / "frontend" / "service-worker.js").read_text(encoding="utf-8")
    legal = (ROOT / "frontend" / "js" / "views" / "legal.js").read_text(encoding="utf-8")
    i18n = (ROOT / "frontend" / "js" / "i18n.js").read_text(encoding="utf-8")
    assert "renderLegal" in router
    assert "'/legal'" in router
    assert "'./js/views/legal.js'" in service_worker
    assert "disclaimer1" in legal
    assert "ليست نصيحة مالية أو استثمارية" in i18n
    assert "privacyTitle" in legal
    assert "الخصوصية" in i18n


def test_api_base_is_configurable_without_changing_default_route():
    index = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    metals = (ROOT / "frontend" / "js" / "metals.js").read_text(encoding="utf-8")
    assert 'name="radar-api-base"' in index
    assert "document.querySelector('meta[name=\"radar-api-base\"]')" in metals
    assert "'/api/v1/markets/metals/spot/'" in metals
