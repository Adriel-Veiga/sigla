from fastapi.testclient import TestClient

from app.main import create_app


def test_serves_frontend_and_api_from_the_same_app(tmp_path):
    (tmp_path / "index.html").write_text("<h1>SIGLA</h1>")
    assets = tmp_path / "assets"
    assets.mkdir()
    (assets / "app.js").write_text("console.log('sigla')")

    app = create_app(frontend_dist=tmp_path)

    with TestClient(app) as client:
        root = client.get("/")
        assert root.status_code == 200
        assert "SIGLA" in root.text

        asset = client.get("/assets/app.js")
        assert asset.status_code == 200
        assert "console.log('sigla')" in asset.text

        health = client.get("/api/v1/health")
        assert health.status_code == 200
        assert health.json() == {"status": "ok"}


def test_does_not_mount_frontend_when_dist_is_missing(tmp_path):
    app = create_app(frontend_dist=tmp_path / "missing")

    with TestClient(app) as client:
        assert client.get("/").status_code == 404
        assert client.get("/api/v1/health").status_code == 200
