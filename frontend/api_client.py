import os


def get_backend_url() -> str:
    backend_url = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")
    if not backend_url.startswith(("http://", "https://")):
        backend_url = f"https://{backend_url}"
    return backend_url
