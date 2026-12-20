from __future__ import annotations


def test_frontend_served_regardless_of_working_directory(client, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
