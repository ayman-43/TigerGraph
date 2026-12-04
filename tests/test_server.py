import pytest

from graphsentinel.server import create_from_env


def test_demo_mode_must_be_explicit(monkeypatch, tmp_path):
    monkeypatch.delenv("GRAPHSENTINEL_MODE", raising=False)
    monkeypatch.delenv("TIGERGRAPH_URL", raising=False)
    monkeypatch.delenv("TIGERGRAPH_TOKEN", raising=False)
    monkeypatch.setenv("GRAPHSENTINEL_DB", str(tmp_path / "cases.sqlite"))
    with pytest.raises(RuntimeError, match="TIGERGRAPH_URL"):
        create_from_env()
    monkeypatch.setenv("GRAPHSENTINEL_MODE", "demo")
    app = create_from_env()
    assert app.title == "GraphSentinel"


def test_blog_route_serves_with_app_links(monkeypatch, tmp_path):
    from fastapi.testclient import TestClient

    monkeypatch.setenv("GRAPHSENTINEL_MODE", "demo")
    monkeypatch.setenv("GRAPHSENTINEL_DB", str(tmp_path / "cases.sqlite"))
    client = TestClient(create_from_env())
    response = client.get("/blog")
    assert response.status_code == 200
    assert 'href="/static/blog.css"' in response.text
    assert 'href="/benchmark"' in response.text
    assert "onrender.com" not in response.text
