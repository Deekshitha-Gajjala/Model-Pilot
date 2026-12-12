from frontend.api_client import get_backend_url


def test_backend_url_keeps_explicit_scheme(monkeypatch):
    monkeypatch.setenv("BACKEND_URL", "http://backend:8000/")

    assert get_backend_url() == "http://backend:8000"


def test_backend_url_adds_https_for_render_hostname(monkeypatch):
    monkeypatch.setenv("BACKEND_URL", "modelpilot-api-deekshitha.onrender.com")

    assert get_backend_url() == "https://modelpilot-api-deekshitha.onrender.com"
