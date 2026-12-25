import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app

BELL = {"num_qubits": 2, "ops": [{"gate": "H", "qubits": [0]}, {"gate": "CNOT", "qubits": [0, 1]}]}
KEY = {"X-Workspace-Key": "a" * 32}


@pytest.fixture()
def client(tmp_path):
    settings = Settings(
        allowed_origins=("http://example.test",),
        database_path=tmp_path / "test.db",
        frontend_dist=tmp_path / "no-dist",
    )
    with TestClient(create_app(settings)) as test_client:
        yield test_client


def test_health_and_swagger(client):
    assert client.get("/api/health").json()["status"] == "ok"
    assert client.get("/api/docs").status_code == 200
    assert "/api/circuit/simulate" in client.get("/api/openapi.json").json()["paths"]
    assert "CNOT" in client.get("/api/gates").json()


def test_simulate_shots_export_and_reduced(client):
    sim = client.post("/api/circuit/simulate", json=BELL).json()
    assert sim["depth"] == 2 and sim["gate_count"] == 2
    assert sim["probabilities"] == pytest.approx([0.5, 0, 0, 0.5])
    assert sim["max_engine_difference"] < 1e-12
    shots = client.post("/api/circuit/shots", json={**BELL, "shots": 500, "seed": 5}).json()
    assert sum(shots["counts"].values()) == 500
    assert "qc.cx(0, 1)" in client.post("/api/circuit/export", json=BELL).json()["qiskit"]
    reduced = client.post("/api/state/reduced", json={**BELL, "keep": [0]}).json()
    assert reduced["entropy"] == pytest.approx(1)
    sample = client.post("/api/measurement/sample", json={**BELL, "qubit": 0, "shots": 100}).json()
    assert sum(sample["counts"]) == 100


def test_algorithm_endpoints(client):
    assert client.post("/api/algorithms/grover", json={"num_qubits": 3, "marked": [5]}).status_code == 200
    assert client.post("/api/algorithms/shor", json={"n": 15, "a": 7, "seed": 1}).status_code == 200
    assert client.post("/api/algorithms/teleport", json={"theta": 1, "phi": 1}).json()["fidelity"] == pytest.approx(1)
    dj = client.post("/api/algorithms/deutsch-jozsa", json={"num_qubits": 2, "table": [0, 1, 1, 0]}).json()
    assert dj["verdict"] == "balanced"
    assert len(client.post("/api/algorithms/qft", json={"num_qubits": 3, "input": 5}).json()["statevector"]) == 8


@pytest.mark.parametrize("payload", [
    {"num_qubits": 50, "ops": []},
    {"num_qubits": 2, "ops": [{"gate": "NOPE", "qubits": [0]}]},
    {"num_qubits": 2, "ops": [{"gate": "X", "qubits": [5]}]},
    {"num_qubits": 2, "ops": [{"gate": "CNOT", "qubits": [1, 1]}]},
    {"num_qubits": 2, "ops": [], "unexpected": 1},
])
def test_invalid_circuits_are_rejected(client, payload):
    response = client.post("/api/circuit/simulate", json=payload)
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], str)


def test_oversized_body_is_rejected(client):
    assert client.post("/api/experiments", headers=KEY, content=b"x" * 300_000).status_code == 413


def test_experiments_are_isolated_per_workspace_and_exportable(client):
    body = {"title": "=HYPERLINK(1)", "notes": "Bell run", "data": {"00": 51, "11": 49}}
    created = client.post("/api/experiments", json=body, headers=KEY)
    assert created.status_code == 201
    assert len(client.get("/api/experiments", headers=KEY).json()) == 1
    other = {"X-Workspace-Key": "b" * 32}
    assert client.get("/api/experiments", headers=other).json() == []
    assert client.delete(f"/api/experiments/{created.json()['id']}", headers=other).status_code == 404
    csv_text = client.get("/api/experiments/export?format=csv", headers=KEY).text
    assert "'=HYPERLINK(1)" in csv_text
    assert client.get("/api/experiments/export?format=json", headers=KEY).json()[0]["data"]["00"] == 51
    assert client.delete(f"/api/experiments/{created.json()['id']}", headers=KEY).status_code == 204
    assert client.get("/api/experiments").status_code == 422


def test_cors_allows_only_configured_origins(client):
    allowed = client.get("/api/health", headers={"Origin": "http://example.test"})
    assert allowed.headers["access-control-allow-origin"] == "http://example.test"
    denied = client.get("/api/health", headers={"Origin": "http://evil.test"})
    assert "access-control-allow-origin" not in denied.headers


def test_frontend_serving_blocks_traversal(tmp_path):
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text("<p>app</p>")
    (tmp_path / "secret.txt").write_text("secret")
    app = create_app(Settings(allowed_origins=(), database_path=tmp_path / "t.db", frontend_dist=dist))
    with TestClient(app) as test_client:
        assert "app" in test_client.get("/circuits").text
        assert "secret" not in test_client.get("/%2e%2e/secret.txt").text
        assert test_client.get("/api/unknown").status_code == 404


def test_origin_setting_accepts_bare_hostnames(monkeypatch):
    from app.core.config import load_settings

    monkeypatch.setenv("ALLOWED_ORIGINS", "my-site.onrender.com, http://localhost:5173/")
    assert load_settings().allowed_origins == ("https://my-site.onrender.com", "http://localhost:5173")
